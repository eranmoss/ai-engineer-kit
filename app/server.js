'use strict';
// Document review host — serves one document set behind a login, with per-section
// review comments. Storage is the shared devtest Redis (keys namespaced cb:*, and
// per document set beyond the first — see NS below). No secrets in code:
// COOKBOOK_USERS, COOKBOOK_SESSION_SECRET and REDIS_URL all arrive as env from Key Vault.
const express = require('express');
const compression = require('compression');
const crypto = require('crypto');
const path = require('path');
const fs = require('fs');
const { createClient } = require('redis');

const PORT = process.env.PORT || 8080;
const SESSION_SECRET = process.env.COOKBOOK_SESSION_SECRET || '';
// 12 hours was a working day. A leaked cookie is a bearer token for exactly this long,
// so it is also the blast radius of a borrowed laptop; 4 hours costs a second sign-in
// and cuts that by two thirds. Revocation (below) handles the cases 4 hours does not.
const SESSION_HOURS = Number(process.env.SESSION_HOURS || 4);
const MAX_TEXT = 4000;
const COOKIE = 'cookbook_session';

// ---------------------------------------------------------------- document set
// DOC_SET picks the content this instance serves; NS is the storage namespace that
// follows from it, so several instances can share one Redis without their comments,
// edits and share links colliding on a heading id both documents happen to use
// ("Overview" and "Architecture" are not rare).
//
// FORK NOTE. This host serves exactly one document, so the multi-set machinery below
// degenerates to a single entry. It is kept rather than ripped out in this pass so the
// fork stays diffable against the host it came from; the strip is a separate commit.
//
// The namespace is `cb`, and that is not cosmetic. This app shares the Redis instance
// `redis-devtest` with the document review host, whose keys are all `brd:*`
// INCLUDING its user list and magic links, which it deliberately does not namespace per
// document. Reusing `brd` here would silently join two user lists and two comment stores
// that belong to different documents with different audiences. Separate prefix, separate
// everything, no key of theirs touched.
function nsFor(set) { return set === 'cookbook' ? 'cb' : `cb:${set}`; }
const DOC_SET = process.env.DOC_SET || 'cookbook';
const DOC_TITLE = process.env.DOC_TITLE || 'The AI-Native Engineering Cookbook';
const NS = process.env.KEY_PREFIX || nsFor(DOC_SET);

// One image carries every document set built into public/: the default set is index.html
// One document, so it is always index.html at the root.
// reachable at /d/<name>. Storage follows the same rule — the default set keeps the bare
// this fork that is always index.html.
const DEFAULT_SET = DOC_SET;
const escapeHtml = (t) =>
  String(t).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const nsOf = (set) => (set === DEFAULT_SET && process.env.KEY_PREFIX ? process.env.KEY_PREFIX : nsFor(set));
function discoverSets() {
  const dir = path.join(__dirname, 'public');
  const found = new Map();
  const titleOf = (file) => {
    try {
      const head = fs.readFileSync(file, 'utf8').slice(0, 8192);
      const m = /<title>([^<]*)<\/title>/i.exec(head);
      return (m && m[1].trim()) || null;
    } catch {
      return null;
    }
  };
  const index = path.join(dir, 'index.html');
  if (fs.existsSync(index)) found.set(DEFAULT_SET, { set: DEFAULT_SET, page: index, path: '/', title: titleOf(index) || DOC_TITLE });
  let names = [];
  try {
    names = fs.readdirSync(dir);
  } catch {}
  for (const f of names) {
    const m = /^doc-([A-Za-z0-9_-]{1,40})\.html$/.exec(f);
    if (!m || m[1] === DEFAULT_SET) continue;
    const file = path.join(dir, f);
    found.set(m[1], { set: m[1], page: file, path: `/d/${m[1]}`, title: titleOf(file) || m[1] });
  }
  return found;
}
const DOCS = discoverSets();
const pageFor = (set) => (DOCS.get(set) || DOCS.get(DEFAULT_SET) || {}).page;
const sourceDirFor = (set) =>
  set === DEFAULT_SET ? path.join(__dirname, 'source') : path.join(__dirname, 'source', set);
const baseFor = (set) => (set === DEFAULT_SET ? '' : `/d/${set}`);
const titleOfSet = (set) => (DOCS.get(set) || {}).title || set;

// ---------------------------------------------------------------- users
// Two layers, deliberately:
//   • COOKBOOK_USERS (env, from Key Vault) — break-glass admins. Always work, even if the
//     store is down, so nobody can lock themselves out of their own document.
//   • <ns>:users (Redis hash) — the managed list, editable at runtime from /admin.
//     Passwords are stored scrypt-hashed with a per-user salt, never in plaintext.
const BOOTSTRAP = new Map(
  (process.env.COOKBOOK_USERS || '')
    .split(',')
    .map((pair) => pair.trim())
    .filter(Boolean)
    .map((pair) => {
      const i = pair.indexOf(':');
      return [pair.slice(0, i).trim(), pair.slice(i + 1)];
    })
    .filter(([u, p]) => u && p)
);

const K_USERS = `${NS}:users`;   // fork: was 'brd:users'. See the namespace note above.
// One counter per person, carried inside their session token. Bumping it invalidates
// every session that person holds, which is the only way to take access back from a
// stateless token. See the session section for why this exists.
const K_SESSVER = `${NS}:sessver`;
const USERNAME_RE = /^[A-Za-z0-9._@+-]{2,64}$/;

function hashPassword(password, salt = crypto.randomBytes(16).toString('hex')) {
  return { salt, hash: crypto.scryptSync(String(password), salt, 32).toString('hex') };
}
function verifyHash(password, salt, hash) {
  const got = crypto.scryptSync(String(password), salt, 32);
  const want = Buffer.from(hash, 'hex');
  return got.length === want.length && crypto.timingSafeEqual(got, want);
}
function constantEquals(a, b) {
  const x = Buffer.from(String(a));
  const y = Buffer.from(String(b));
  return x.length === y.length && crypto.timingSafeEqual(x, y);
}

async function getUser(name) {
  if (!redis) return null;
  const raw = await redis.hGet(K_USERS, name);
  if (!raw) return null;
  try {
    return JSON.parse(raw);
  } catch {
    return null;
  }
}
async function listUsers() {
  const managed = redis ? await redis.hGetAll(K_USERS) : {};
  const out = Object.entries(managed).map(([name, raw]) => {
    let u = {};
    try {
      u = JSON.parse(raw);
    } catch {}
    return { name, role: u.role || 'reviewer', addedBy: u.addedBy || '', addedAt: u.addedAt || '',
      docs: Array.isArray(u.docs) ? u.docs : [], managed: true };
  });
  for (const name of BOOTSTRAP.keys()) {
    if (!out.some((u) => u.name === name)) out.push({ name, role: 'admin', addedBy: 'key vault', addedAt: '', managed: false });
  }
  return out.sort((a, b) => a.name.localeCompare(b.name));
}
async function putUser(name, password, role, addedBy, docs) {
  const { salt, hash } = hashPassword(password);
  await redis.hSet(
    K_USERS,
    name,
    JSON.stringify({
      salt,
      hash,
      role,
      addedBy,
      addedAt: new Date().toISOString(),
      docs: Array.isArray(docs) ? docs : [],      // empty = every document
    })
  );
}

// Authentication: break-glass first (works without the store), then the managed list.
async function authenticate(name, password) {
  const boot = BOOTSTRAP.get(name);
  if (boot && constantEquals(password, boot)) return { user: name, role: 'admin' };
  const rec = await getUser(name);
  if (rec && verifyHash(password, rec.salt, rec.hash)) return { user: name, role: rec.role || 'reviewer' };
  return null;
}
async function roleOf(name) {
  if (BOOTSTRAP.has(name)) return 'admin';
  const rec = await getUser(name);
  return rec ? rec.role || 'reviewer' : null;
}

// ---------------------------------------------------------------- magic links
// A sign-in link is an HMAC over (email, expiry, nonce). The nonce is stored once in
// Redis and deleted on use, so a link works exactly once and expires in 30 minutes —
// no password is ever created, sent or stored for a reviewer.
const LINK_MINUTES = 30;
// Corporate mail security (Safe Links and its kin) opens a link before the human can,
// so a strictly single-use link is spent by the scanner and the person gets
// /login?error=link. A small redemption budget within the same TTL absorbs the
// scanners while staying useless to an attacker without the signed token itself:
// the HMAC still gates every call, the budget only caps replays of a valid one.
const LINK_USES = Number(process.env.LINK_USES || 5);
const kNonce = (n) => `${NS}:magic:${n}`;   // fork: was brd:magic:*

function signLink(email, exp, nonce) {
  return crypto
    .createHmac('sha256', SESSION_SECRET)
    .update(`${email}|${exp}|${nonce}`)
    .digest('base64url');
}
async function makeMagicLink(email) {
  const exp = Date.now() + LINK_MINUTES * 60 * 1000;
  const nonce = crypto.randomBytes(12).toString('base64url');
  if (redis) await redis.set(kNonce(nonce), email, { EX: LINK_MINUTES * 60 });
  else memory.nonces = Object.assign(memory.nonces || {}, { [nonce]: email });
  const token = `${Buffer.from(email).toString('base64url')}.${exp}.${nonce}.${signLink(email, exp, nonce)}`;
  return `${(process.env.PUBLIC_URL || '').replace(/\/$/, '')}/auth/${token}`;
}
async function consumeMagicLink(token) {
  const parts = String(token || '').split('.');
  if (parts.length !== 4) return null;
  const email = Buffer.from(parts[0], 'base64url').toString();
  const [, exp, nonce, sig] = parts;
  const want = Buffer.from(signLink(email, exp, nonce));
  const got = Buffer.from(sig);
  if (got.length !== want.length || !crypto.timingSafeEqual(got, want)) return null;
  if (Number(exp) < Date.now()) return null;
  // Budgeted use: LINK_USES redemptions within the TTL, then gone. INCR first and
  // check after, so two concurrent redemptions cannot both observe "one left" and
  // both pass — the scanner and the human often arrive within the same second.
  if (redis) {
    const held = await redis.get(kNonce(nonce));
    if (held !== email) return null;
    const uses = await redis.incr(kNonce(nonce) + ':uses');
    if (uses === 1) await redis.expire(kNonce(nonce) + ':uses', LINK_MINUTES * 60);
    if (uses > LINK_USES) {
      await redis.del(kNonce(nonce));
      return null;
    }
  } else {
    if (!memory.nonces || memory.nonces[nonce] !== email) return null;
    memory.nonceUses = memory.nonceUses || {};
    memory.nonceUses[nonce] = (memory.nonceUses[nonce] || 0) + 1;
    if (memory.nonceUses[nonce] > LINK_USES) {
      delete memory.nonces[nonce];
      return null;
    }
  }
  return email;
}

// ---------------------------------------------------------------- session
// A session is a signed token and nothing else, which used to mean nobody could take one
// back: deleting a reviewer removed their record while their cookie kept working to the
// hour it expired, and a copied cookie could not be killed without rotating the secret
// and signing out every person at once.
//
// The fix is one counter per person, stored server-side and stamped into the token when
// it is issued. Every request compares the two. Bump the counter and that person's
// sessions are void on their next request, everyone else untouched. It costs one store
// read per request and gives back the thing statelessness took away.
async function sessionEpoch(name) {
  if (!redis) return Number((memory.sessver || (memory.sessver = {}))[name] || 0);
  return Number((await redis.hGet(K_SESSVER, name)) || 0);
}
async function bumpSessionEpoch(name) {
  if (!redis) {
    memory.sessver = memory.sessver || {};
    memory.sessver[name] = Number(memory.sessver[name] || 0) + 1;
    return memory.sessver[name];
  }
  return Number(await redis.hIncrBy(K_SESSVER, name, 1));
}

function sign(value) {
  return crypto.createHmac('sha256', SESSION_SECRET).update(value).digest('base64url');
}
async function makeToken(user) {
  const exp = Date.now() + SESSION_HOURS * 3600 * 1000;
  const body = `${Buffer.from(user).toString('base64url')}.${exp}.${await sessionEpoch(user)}`;
  return `${body}.${sign(body)}`;
}
// Four parts now. A three-part token is the old unrevocable format: refused, not
// upgraded, because accepting it would keep exactly the sessions this change exists to
// be able to kill. The cost is that everyone signs in once more after the deploy.
function readToken(token) {
  if (!token || typeof token !== 'string') return null;
  const parts = token.split('.');
  if (parts.length !== 4) return null;
  const body = `${parts[0]}.${parts[1]}.${parts[2]}`;
  const expected = sign(body);
  const got = Buffer.from(parts[3]);
  const want = Buffer.from(expected);
  if (got.length !== want.length || !crypto.timingSafeEqual(got, want)) return null;
  if (Number(parts[1]) < Date.now()) return null;
  return { user: Buffer.from(parts[0], 'base64url').toString(), ver: Number(parts[2]) };
}
function parseCookies(header) {
  const out = {};
  (header || '').split(';').forEach((part) => {
    const i = part.indexOf('=');
    if (i > 0) out[part.slice(0, i).trim()] = decodeURIComponent(part.slice(i + 1).trim());
  });
  return out;
}

// ---------------------------------------------------------------- store
// Redis when REDIS_URL is set (production); an in-memory map otherwise, so the app
// runs locally for a smoke test without touching shared infrastructure.
const memory = { sections: new Set(), lists: new Map(), doc: null, lock: null, versions: [], vbody: new Map() };
let redis = null;

// Never block the listener on the store: a Redis problem must degrade the app, not
// stop it from starting (a container that never listens is a container that never
// reports why). Connect in the background, retry, and say so on /health.
async function initStore() {
  if (!process.env.REDIS_URL) {
    console.warn('[store] REDIS_URL not set — using in-memory store (development only)');
    return;
  }
  const client = createClient({
    url: process.env.REDIS_URL,
    socket: { connectTimeout: 8000, reconnectStrategy: (n) => Math.min(1000 * 2 ** n, 30000) },
  });
  client.on('error', (err) => console.error('[redis]', err.message));
  client.on('ready', () => {
    redis = client;
    console.log('[store] redis connected');
  });
  client.on('end', () => {
    redis = null;
    console.warn('[store] redis connection closed — serving from memory until it returns');
  });
  client.connect().catch((err) => console.error('[store] initial redis connect failed:', err.message));
}

const kSections = (set) => `${nsOf(set)}:sections`;
const kList = (set, id) => `${nsOf(set)}:c:${id}`;
// The in-memory fallback is per set for the same reason the Redis keys are.
function mem(set) {
  memory.sets = memory.sets || {};
  if (!memory.sets[set]) memory.sets[set] = { sections: new Set(), lists: new Map() };
  return memory.sets[set];
}

async function addComment(set, sectionId, comment) {
  const payload = JSON.stringify(comment);
  if (redis) {
    await redis.sAdd(kSections(set), sectionId);
    await redis.rPush(kList(set, sectionId), payload);
  } else {
    const m = mem(set);
    m.sections.add(sectionId);
    if (!m.lists.has(sectionId)) m.lists.set(sectionId, []);
    m.lists.get(sectionId).push(payload);
  }
}

async function allComments(set) {
  const out = {};
  const ids = redis ? await redis.sMembers(kSections(set)) : [...mem(set).sections];
  for (const id of ids) {
    const raw = redis ? await redis.lRange(kList(set, id), 0, -1) : mem(set).lists.get(id) || [];
    const items = raw
      .map((s) => {
        try {
          return JSON.parse(s);
        } catch {
          return null;
        }
      })
      .filter(Boolean)
      .filter((c) => !c.deleted);
    if (items.length) out[id] = items;
  }
  return out;
}

async function editComment(set, sectionId, commentId, user, text) {
  const key = kList(set, sectionId);
  const raw = redis ? await redis.lRange(key, 0, -1) : mem(set).lists.get(sectionId) || [];
  for (let i = 0; i < raw.length; i++) {
    let c;
    try {
      c = JSON.parse(raw[i]);
    } catch {
      continue;
    }
    if (c.id !== commentId) continue;
    if (c.user !== user) return { ok: false, status: 403 };
    c.text = text;
    c.editedAt = new Date().toISOString();
    const payload = JSON.stringify(c);
    if (redis) await redis.lSet(key, i, payload);
    else mem(set).lists.get(sectionId)[i] = payload;
    return { ok: true, comment: c };
  }
  return { ok: false, status: 404 };
}

async function deleteComment(set, sectionId, commentId, user, isAdmin) {
  const raw = redis ? await redis.lRange(kList(set, sectionId), 0, -1) : mem(set).lists.get(sectionId) || [];
  for (const s of raw) {
    let c;
    try {
      c = JSON.parse(s);
    } catch {
      continue;
    }
    if (c.id !== commentId) continue;
    if (c.user !== user && !isAdmin) return { ok: false, status: 403 };
    if (redis) await redis.lRem(kList(set, sectionId), 1, s);
    else mem(set).lists.set(sectionId, raw.filter((x) => x !== s));
    return { ok: true };
  }
  return { ok: false, status: 404 };
}

// ---------------------------------------------------------------- document
// The document body is editable in place. One soft lock at a time (last-writer
// problems are prevented rather than merged), autosave while editing, and an explicit
// snapshot on finish so nothing is ever unrecoverable.
const K_DOC = `${NS}:doc:current`;
const K_LOCK = `${NS}:doc:lock`;
const K_VERS = `${NS}:doc:versions`;
const K_BASE = `${NS}:doc:base`;   // hash of the BUILT page the saved edits were made on
const kVer = (id) => `${NS}:doc:v:${id}`;
const LOCK_TTL = 150;          // seconds; the editor heartbeats every 45s
const MAX_VERSIONS = 40;

async function getDoc() {
  if (redis) return redis.get(K_DOC);
  return memory.doc;
}
async function setDoc(htmlBody, base) {
  if (redis) {
    await redis.set(K_DOC, htmlBody);
    if (base) await redis.set(K_BASE, base);
  } else {
    memory.doc = htmlBody;
    if (base) memory.base = base;
  }
}
async function getBase() {
  return redis ? redis.get(K_BASE) : memory.base;
}
async function clearDoc() {
  if (redis) await redis.del([K_DOC, K_BASE]);
  else { memory.doc = null; memory.base = null; }
}
async function lockHolder() {
  if (redis) return redis.get(K_LOCK);
  if (memory.lock && memory.lock.until > Date.now()) return memory.lock.user;
  return null;
}
async function acquireLock(user) {
  if (redis) {
    const ok = await redis.set(K_LOCK, user, { NX: true, EX: LOCK_TTL });
    if (ok) return true;
    const holder = await redis.get(K_LOCK);
    if (holder === user) {
      await redis.expire(K_LOCK, LOCK_TTL);
      return true;
    }
    return false;
  }
  const held = await lockHolder();
  if (held && held !== user) return false;
  memory.lock = { user, until: Date.now() + LOCK_TTL * 1000 };
  return true;
}
async function releaseLock(user) {
  const holder = await lockHolder();
  if (holder && holder !== user) return false;
  if (redis) await redis.del(K_LOCK);
  else memory.lock = null;
  return true;
}
async function snapshot(user, body) {
  const entry = { id: crypto.randomUUID(), user, ts: new Date().toISOString(), size: body.length };
  if (redis) {
    await redis.set(kVer(entry.id), body);
    await redis.lPush(K_VERS, JSON.stringify(entry));
    await redis.lTrim(K_VERS, 0, MAX_VERSIONS - 1);
  } else {
    memory.vbody.set(entry.id, body);
    memory.versions.unshift(entry);
    memory.versions = memory.versions.slice(0, MAX_VERSIONS);
  }
  return entry;
}
async function versionList() {
  const raw = redis ? await redis.lRange(K_VERS, 0, -1) : memory.versions.map((v) => JSON.stringify(v));
  return raw.map((r) => {
    try {
      return JSON.parse(r);
    } catch {
      return null;
    }
  }).filter(Boolean);
}
async function versionBody(id) {
  if (redis) return redis.get(kVer(id));
  return memory.vbody.get(id) || null;
}

// ---------------------------------------------------------------- app
const app = express();
app.disable('x-powered-by');
app.use(compression());          // the document is ~1 MB of HTML + inline SVG; gzip it
app.set('trust proxy', true);
app.use(express.json({ limit: '4mb' }));

// No login on the owner's own machine: COOKBOOK_LOCAL names the owner and every request is
// theirs. It only holds where nobody else can reach it, so all of these must be true: the
// server accepts connections from this machine only, the request was not passed on by a
// tunnel, and it was not sent by some other website open in the same browser.
const LOCAL_USER = (process.env.COOKBOOK_LOCAL || '').toLowerCase();
const SELF = /^(https?:\/\/)?(localhost|127\.0\.0\.1)(:\d+)?$/;
const isLocal = (req) => !!LOCAL_USER && BOOTSTRAP.has(LOCAL_USER) && model.host === '127.0.0.1'
  && SELF.test(req.headers.host || '') && (!req.headers.origin || SELF.test(req.headers.origin))
  && req.headers['sec-fetch-site'] !== 'cross-site'
  && !req.headers['x-forwarded-for'] && !req.headers['x-forwarded-host'];

app.use((req, res, next) => {
  res.setHeader('X-Content-Type-Options', 'nosniff');
  res.setHeader('Referrer-Policy', 'no-referrer');
  const claim = readToken(parseCookies(req.headers.cookie)[COOKIE]);
  // Signature and expiry only. Whether the session has since been revoked is a store
  // question, so requireUser asks it; nothing downstream may trust req.user without it.
  req.user = claim ? claim.user : null;
  req.sessVer = claim ? claim.ver : null;
  req.local = isLocal(req);
  if (req.local) req.user = LOCAL_USER;
  next();
});

// Which document is this request about? /d/<set>/anything is rewritten to /anything with
// the set remembered, so every route below serves any document without knowing there is
// more than one — and the default set keeps its original URLs untouched, which matters
// because those links are already in people's inboxes.
app.use((req, res, next) => {
  req.docSet = DEFAULT_SET;
  const m = /^\/d\/([A-Za-z0-9_-]{1,40})(\/[^?]*)?(\?.*)?$/.exec(req.url);
  if (m) {
    if (!DOCS.has(m[1])) return res.status(404).type('html').send('<p>No such document.</p>');
    req.docSet = m[1];
    req.url = (m[2] || '/') + (m[3] || '');
  }
  next();
});

// Brand assets are public: the login page shows the logo before any session exists.
app.use('/assets', express.static(path.join(__dirname, 'public', 'assets'), { maxAge: '7d' }));
// Browsers ask for /favicon.ico unprompted, before sign-in; answer from the public assets.
app.get('/favicon.ico', (req, res) => res.sendFile(path.join(__dirname, 'public', 'assets', 'favicon.ico'), { maxAge: '7d' }));

app.get('/health', async (_req, res) => {
  let managed = 0;
  try {
    managed = redis ? await redis.hLen(K_USERS) : 0;
  } catch {}
  res.json({ ok: true, store: redis ? 'redis' : 'memory', admins: BOOTSTRAP.size, users: managed });
});

// Where a document opens. On the owner's machine the bare address is the guide's.
const pathOf = (req, set) => (req.local && set === DEFAULT_SET ? '/?cookbook' : DOCS.get(set).path);

const LOGIN_PAGE = (msg, breakGlass) => `<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>AI-Native Engineering Cookbook — sign in</title>
<link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-32.png"><link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<style>
  :root { color-scheme: light dark; }
  body { margin:0; min-height:100vh; display:grid; place-items:center;
    font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;
    background:#0f1416; color:#e8eef0; }
  .card { width:min(400px,92vw); background:#17222b; border:1px solid #26343d;
    border-radius:12px; padding:28px; }
  h1 { margin:0 0 4px; font-size:19px; letter-spacing:-.01em; }
  p.sub { margin:0 0 20px; color:#93a5b0; font-size:13px; }
  label { display:block; font-size:12px; color:#93a5b0; margin:14px 0 5px; }
  input { width:100%; box-sizing:border-box; padding:9px 11px; border-radius:7px;
    border:1px solid #2b3944; background:#0f1a20; color:#e8eef0; font-size:14px; }
  button { width:100%; margin-top:18px; padding:10px; border:0; border-radius:7px;
    background:#0e7c86; color:#fff; font-size:14px; font-weight:600; cursor:pointer; }
  button:hover { background:#12909b; }
  .msg { margin-top:16px; font-size:13px; }
  .msg.ok { color:#7dd6de; }
  .msg.err { color:#ff9c8f; }
  details { margin-top:22px; border-top:1px solid #26343d; padding-top:14px; }
  summary { font-size:12px; color:#93a5b0; cursor:pointer; }
</style></head>
<body><div class="card">
  <h1>The AI-Native Engineering Cookbook</h1>
  <p class="sub">Enter your email and we will send you a sign-in link. No password needed.</p>
  <form method="post" action="/login/link">
    <label for="e">Email address</label>
    <input id="e" name="email" type="email" autocomplete="email" autofocus required>
    <button type="submit">Email me a sign-in link</button>
  </form>
  ${msg ? `<p class="msg ${msg.ok ? 'ok' : 'err'}">${msg.text}</p>` : ''}
  ${breakGlass ? `<details open>
    <summary>Break-glass sign-in (owner account)</summary>
    <form method="post" action="/login">
      <label for="u">Username</label><input id="u" name="username" autocomplete="username">
      <label for="p">Password</label><input id="p" name="password" type="password" autocomplete="current-password">
      <button type="submit">Sign in</button>
    </form>
  </details>` : ''}
</div></body></html>`;

app.get('/login', (req, res) => {
  if (req.user) return res.redirect('/');
  const m = req.query.sent === '1'
    ? { ok: true, text: 'Check your inbox — the link works once and expires in 30 minutes.' }
    : req.query.error === '1'
      ? { ok: false, text: 'Incorrect username or password.' }
      : req.query.error === 'unknown'
        ? { ok: false, text: 'That address is not on the reviewer list. Ask the document owner for access.' }
        : req.query.error === 'link'
          ? { ok: false, text: 'That sign-in link has expired or was already used. Request a new one.' }
          : null;
  // Reviewers have no password, so the form is a dead end for them: it appears only
  // for the owner accounts, only at /login?owner=1.
  res.type('html').send(LOGIN_PAGE(m, req.query.owner === '1'));
});

// Email a one-time sign-in link, but only to an address already on the reviewer list —
// so the access list is the authentication, and an unknown address learns nothing.
app.post('/login/link', express.urlencoded({ extended: false }), async (req, res) => {
  const email = String((req.body && req.body.email) || '').trim().toLowerCase();
  if (!EMAIL_RE.test(email)) return res.redirect('/login?error=unknown');
  try {
    const known = BOOTSTRAP.has(email) || !!(await getUser(email));
    if (!known) return res.redirect('/login?error=unknown');
    const link = await makeMagicLink(email);
    const out = await sendMail(
      email,
      'Your sign-in link — the AI-Native Engineering Cookbook',
      [
        'Here is your sign-in link for the AI-Native Engineering Cookbook:',
        '',
        link,
        '',
        `It expires in ${LINK_MINUTES} minutes.`,
        'Once inside, use the speech-bubble beside any heading to comment on that section.',
        'The document is internal — please do not forward it.',
      ].join('\n')
    );
    if (!out.sent) {
      console.error('[login] link email failed:', out.reason);
      return res.redirect('/login?error=link');
    }
    res.redirect('/login?sent=1');
  } catch (err) {
    console.error('[login:link]', err.message);
    res.redirect('/login?error=link');
  }
});

// Following the link signs you in and spends it.
// Test seam: seed a nonce without sending mail, which is a sign-in bypass for whoever
// can reach it. Two independent locks, because one was not enough: the store must be
// the in-memory one AND this must not be a production build. The old single condition
// assumed "in-memory implies dev" — but a wrong REDIS_URL degrades this host to memory
// silently while /health still says ok, and that happened here on 2026-08-21. One
// mistyped connection string would have opened sign-in as any address to the internet.
const DEV_SEAMS = process.env.NODE_ENV !== 'production';
app.post('/__seed_nonce', express.json(), (req, res) => {
  if (redis || !DEV_SEAMS) return res.status(404).end();
  memory.nonces = memory.nonces || {};
  memory.nonces[String(req.body.nonce)] = String(req.body.email);
  res.json({ ok: true });
});

app.get('/auth/:token', async (req, res) => {
  try {
    const email = await consumeMagicLink(req.params.token);
    if (!email) return res.redirect('/login?error=link');
    const token = await makeToken(email);
    res.setHeader(
      'Set-Cookie',
      `${COOKIE}=${token}; Path=/; HttpOnly; SameSite=Lax; Secure; Max-Age=${SESSION_HOURS * 3600}`
    );
    res.redirect('/');
  } catch (err) {
    console.error('[auth]', err.message);
    res.redirect('/login?error=link');
  }
});

app.post('/login', express.urlencoded({ extended: false }), async (req, res) => {
  const { username = '', password = '' } = req.body || {};
  const who = await authenticate(String(username).trim(), password).catch(() => null);
  if (!who) return res.redirect('/login?error=1');
  const token = await makeToken(who.user);
  res.setHeader(
    'Set-Cookie',
    `${COOKIE}=${token}; Path=/; HttpOnly; SameSite=Lax; Secure; Max-Age=${SESSION_HOURS * 3600}`
  );
  res.redirect('/');
});

app.post('/logout', express.urlencoded({ extended: false }), async (req, res) => {
  // "Sign out everywhere" is the self-service half of revocation: it voids every other
  // cookie this person holds, which is what you want after losing a laptop.
  if (req.user && String((req.body && req.body.all) || req.query.all || '') === '1') {
    await bumpSessionEpoch(req.user).catch((e) => console.error('[logout:all]', e.message));
    console.log(`[auth] ${req.user} signed out everywhere`);
  }
  res.setHeader('Set-Cookie', `${COOKIE}=; Path=/; HttpOnly; SameSite=Lax; Secure; Max-Age=0`);
  res.redirect('/login');
});

async function requireUser(req, res, next) {
  if (req.local) return next();
  let live = false;
  if (req.user) {
    try {
      live = (await sessionEpoch(req.user)) === req.sessVer;
    } catch (err) {
      // Fail closed. A store that cannot answer "has this been revoked" is a store that
      // cannot enforce a revocation, and guessing yes is how a removed person keeps
      // reading. Signing everyone out during an outage is the safe direction.
      console.error('[auth] revocation check failed:', err.message);
      live = false;
    }
  }
  if (live) return next();
  if (req.path.startsWith('/api/')) return res.status(401).json({ error: 'not_signed_in' });
  return res.redirect('/login');
}

// Per-document access. A user record with no `docs` list may open every document, which
// keeps the common case simple; naming even one set restricts them to it. Admins always
// see everything, since they manage it.
async function docsAllowed(name) {
  if (BOOTSTRAP.has(name)) return null;               // break-glass admin: everything
  const rec = await getUser(name).catch(() => null);
  if (!rec || rec.role === 'admin') return null;
  const list = Array.isArray(rec.docs) ? rec.docs.filter((d) => DOCS.has(d)) : [];
  return list.length ? list : null;
}
async function mayRead(name, set) {
  const allowed = await docsAllowed(name);
  return !allowed || allowed.includes(set);
}
async function requireDoc(req, res, next) {
  try {
    if (await mayRead(req.user, req.docSet)) return next();
  } catch (err) {
    console.error('[access]', err.message);
  }
  if (req.path.startsWith('/api/')) return res.status(403).json({ error: 'no_access' });
  return res.status(403).type('html').send('<p>You do not have access to this document. <a href="/documents">Your documents</a></p>');
}

// ---------------------------------------------------------------- comments API
app.get('/api/session', requireUser, async (req, res) =>
  res.json({
    user: req.user,
    role: (await roleOf(req.user).catch(() => null)) || 'reviewer',
    set: req.docSet,
    documents: ((await docsAllowed(req.user).catch(() => null)) || [...DOCS.keys()]).length,
  })
);

app.get('/api/comments', requireUser, requireDoc, async (req, res) => {
  try {
    res.json(await allComments(req.docSet));
  } catch (err) {
    console.error('[comments:get]', err.message);
    res.status(500).json({ error: 'store_unavailable' });
  }
});

app.post('/api/comments', requireUser, requireDoc, async (req, res) => {
  const sectionId = String((req.body && req.body.sectionId) || '').trim();
  const heading = String((req.body && req.body.heading) || '').trim().slice(0, 200);
  const text = String((req.body && req.body.text) || '').trim();
  if (!/^[A-Za-z0-9_-]{1,120}$/.test(sectionId)) return res.status(400).json({ error: 'bad_section' });
  if (!text) return res.status(400).json({ error: 'empty' });
  if (text.length > MAX_TEXT) return res.status(400).json({ error: 'too_long' });
  const comment = {
    id: crypto.randomUUID(),
    user: req.user,
    heading,
    text,
    ts: new Date().toISOString(),
  };
  try {
    await addComment(req.docSet, sectionId, comment);
    res.status(201).json(comment);
  } catch (err) {
    console.error('[comments:post]', err.message);
    res.status(500).json({ error: 'store_unavailable' });
  }
});

app.patch('/api/comments/:sectionId/:commentId', requireUser, requireDoc, async (req, res) => {
  const { sectionId, commentId } = req.params;
  const text = String((req.body && req.body.text) || '').trim();
  if (!/^[A-Za-z0-9_-]{1,120}$/.test(sectionId)) return res.status(400).json({ error: 'bad_section' });
  if (!text) return res.status(400).json({ error: 'empty' });
  if (text.length > MAX_TEXT) return res.status(400).json({ error: 'too_long' });
  try {
    const out = await editComment(req.docSet, sectionId, commentId, req.user, text);
    if (!out.ok) return res.status(out.status).json({ error: out.status === 403 ? 'not_yours' : 'not_found' });
    res.json(out.comment);
  } catch (err) {
    console.error('[comments:patch]', err.message);
    res.status(500).json({ error: 'store_unavailable' });
  }
});

app.delete('/api/comments/:sectionId/:commentId', requireUser, requireDoc, async (req, res) => {
  const { sectionId, commentId } = req.params;
  if (!/^[A-Za-z0-9_-]{1,120}$/.test(sectionId)) return res.status(400).json({ error: 'bad_section' });
  try {
    const admin = (await roleOf(req.user).catch(() => null)) === 'admin';
    const out = await deleteComment(req.docSet, sectionId, commentId, req.user, admin);
    if (!out.ok) return res.status(out.status).json({ error: out.status === 403 ? 'not_yours' : 'not_found' });
    res.json({ ok: true });
  } catch (err) {
    console.error('[comments:delete]', err.message);
    res.status(500).json({ error: 'store_unavailable' });
  }
});

// Clear the whole review: admin only, and deliberately all-or-nothing — a review round
// ends, it is not tidied comment by comment.
app.delete('/api/comments', requireUser, requireAdmin, async (req, res) => {
  try {
    const set = req.docSet;
    const ids = redis ? await redis.sMembers(kSections(set)) : [...mem(set).sections];
    let removed = 0;
    for (const id of ids) {
      const n = redis ? await redis.lLen(kList(set, id)) : (mem(set).lists.get(id) || []).length;
      removed += n;
      if (redis) await redis.del(kList(set, id));
      else mem(set).lists.delete(id);
    }
    if (redis) await redis.del(kSections(set));
    else mem(set).sections.clear();
    console.log(`[comments] cleared ${removed} comment(s)`);
    res.json({ ok: true, removed });
  } catch (err) {
    console.error('[comments:clear]', err.message);
    res.status(500).json({ error: 'store_unavailable' });
  }
});

// Markdown export — the round-trip back into the document revision workflow.
app.get('/api/comments/export', requireUser, requireDoc, async (req, res) => {
  try {
    const all = await allComments(req.docSet);
    const stamp = new Date().toISOString().slice(0, 10);
    let md = `# ${titleOfSet(req.docSet)} — review comments (${stamp})\n\n`;
    const sections = Object.keys(all).sort();
    if (!sections.length) md += '_No comments yet._\n';
    for (const id of sections) {
      const items = all[id];
      md += `## ${items[0].heading || id}\n\n_section id: \`${id}\`_\n\n`;
      for (const c of items) {
        md += `- **${c.user}** (${c.ts.slice(0, 16).replace('T', ' ')}): ${c.text.replace(/\n+/g, ' ')}\n`;
      }
      md += '\n';
    }
    res.type('text/markdown').set('Content-Disposition', `attachment; filename="cookbook-comments-${stamp}.md"`).send(md);
  } catch (err) {
    console.error('[comments:export]', err.message);
    res.status(500).send('store unavailable');
  }
});

const ADMIN_PAGE = `<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Admin — document review host</title>
<link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-32.png">
<style>
  :root { color-scheme: light dark; }
  body { margin:0; padding:32px 20px; font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;
    background:#0f1416; color:#e8eef0; }
  .wrap { max-width:760px; margin:0 auto; }
  h1 { font-size:21px; margin:0 0 4px; }
  p.sub { color:#93a5b0; font-size:13px; margin:0 0 26px; }
  a { color:#3fb8c4; }
  table { width:100%; border-collapse:collapse; margin-bottom:26px; }
  th, td { text-align:left; padding:9px 10px; border-bottom:1px solid #26343d; font-size:14px; }
  th { font-size:11px; text-transform:uppercase; letter-spacing:.09em; color:#93a5b0; }
  .tag { font-size:11px; padding:2px 7px; border-radius:999px; border:1px solid #2b3944; color:#93a5b0; }
  .tag.admin { border-color:#0e7c86; color:#3fb8c4; }
  button { border:0; border-radius:7px; padding:8px 14px; font:600 13px system-ui; cursor:pointer;
    background:#0e7c86; color:#fff; }
  button.link { background:none; color:#ff9c8f; padding:2px 4px; font-weight:500; }
  form.add { display:flex; gap:8px; flex-wrap:wrap; align-items:center; background:#17222b;
    border:1px solid #26343d; border-radius:10px; padding:16px; }
  input, select { padding:8px 10px; border-radius:7px; border:1px solid #2b3944;
    background:#0f1a20; color:#e8eef0; font-size:14px; }
  .out { margin-top:16px; padding:14px; border-radius:8px; background:#12333a; border:1px solid #0e7c86;
    font-size:14px; display:none; }
  .out code { font-size:15px; font-weight:700; color:#7dd6de; }
</style></head>
<body><div class="wrap">
  <h1>Admin</h1>
  <p class="sub" id="scope"></p>
  <h2 style="font-size:17px;margin:0 0 4px">Reviewers</h2>
  <p class="sub">Added here, live immediately — no redeploy. Reviewers sign in by emailed link; no passwords.
     <a href="/">Back to the document</a> · <a href="/api/comments/export">Export comments</a></p>
  <table><thead><tr><th>User</th><th>Role</th><th>Documents</th><th>Added by</th><th></th></tr></thead><tbody id="rows"></tbody></table>
  <p><button type="button" id="clear" style="background:#7a3b34">Delete all comments</button>
     <small style="color:#93a5b0">Export them first — this cannot be undone.</small></p>
  <form class="add" id="add">
    <input id="name" placeholder="email address" size="34" required>
    <select id="role"><option value="reviewer">reviewer</option><option value="admin">admin</option></select>
    <input id="pw" placeholder="optional password (leave blank)" size="24">
    <span id="docpick" style="display:flex;gap:10px;align-items:center;color:#93a5b0;font-size:13px"></span>
    <label style="display:flex;gap:6px;align-items:center;color:#93a5b0;font-size:13px" title="Create the account now and tell them yourself. They can still request a sign-in link from the login page at any time.">
      <input type="checkbox" id="noemail"> add without sending an email
    </label>
    <button type="submit" id="addbtn">Add &amp; send link</button>
  </form>
  <form class="add" id="grant" style="margin-top:12px;display:none">
    <span style="color:#93a5b0;font-size:13px">Already has an account:</span>
    <select id="gname"></select>
    <button type="submit">Give access to this document</button>
  </form>
  <div class="out" id="out"></div>

  <div id="repoSection"${process.env.ASK_REPOS === '1' ? '' : ' hidden'}>
  <h2 style="font-size:17px;margin:38px 0 4px">Ask-bot repositories</h2>
  <p class="sub">What the ask button can be scoped to. Adding queues the repository for the
  next manifest build; it appears in the picker after that build deploys. Only public
  repositories or ones the configured GitHub credential can read: anything else is
  rejected at build time, not here, and stays queued with a warning.</p>
  <form id="repoform" style="display:flex;gap:8px;margin:10px 0">
    <input id="repoName" placeholder="owner/name" style="flex:1" required pattern="[^/]+/[^/]+">
    <button type="submit">Add</button>
  </form>
  <div id="repoList" class="sub">loading…</div>
  </div>

</div>
<script>
  var out = document.getElementById('out');
  var DOCS = [];
  var HERE = window.__ADMIN_SET__ || '';
  // Managing one document at a time is the normal case ("who is reviewing the cookbook?"),
  // so the list is scoped to the document this page was opened from, with a way out.
  var scopeAll = false;
  function docLabel(list) {
    if (!list || !list.length) return 'all';
    return list.join(', ');
  }
  async function loadDocs() {
    var data = await fetch('/api/docs').then(function (r) { return r.json(); });
    DOCS = data.docs || [];
    var pick = document.getElementById('docpick');
    pick.textContent = DOCS.length > 1 ? 'can read: ' : '';
    if (DOCS.length > 1) {
      DOCS.forEach(function (d) {
        var l = document.createElement('label');
        l.style.cssText = 'display:flex;gap:4px;align-items:center';
        var c = document.createElement('input');
        c.type = 'checkbox'; c.value = d.set; c.className = 'docbox';
        c.checked = d.set === HERE;    // adding from a document grants that document
        l.append(c, document.createTextNode(d.set));
        pick.appendChild(l);
      });
      var hint = document.createElement('span');
      hint.textContent = '(none ticked = all)';
      pick.appendChild(hint);
    }
  }
  function esc(t) { var d = document.createElement('div'); d.textContent = t; return d.innerHTML; }
  function scopeLine() {
    var el = document.getElementById('scope');
    el.textContent = '';
    if (DOCS.length < 2) return;
    var doc = DOCS.filter(function (d) { return d.set === HERE; })[0];
    el.appendChild(document.createTextNode(
      scopeAll ? 'Showing every reviewer on the host. ' : 'Reviewers who can read ' + ((doc && doc.title) || HERE) + '. '));
    var b = document.createElement('button');
    b.type = 'button'; b.className = 'link'; b.style.color = '#3fb8c4';
    b.textContent = scopeAll ? 'show only this document' : 'show all reviewers';
    b.onclick = function () { scopeAll = !scopeAll; load(); };
    el.appendChild(b);
    var sw = document.createElement('span');
    sw.style.marginLeft = '14px';
    DOCS.forEach(function (d, i) {
      if (d.set === HERE) return;
      var a = document.createElement('a');
      a.href = '/d/' + d.set + '/admin';
      a.textContent = 'manage ' + d.set;
      a.style.marginLeft = i ? '10px' : '0';
      sw.appendChild(a);
    });
    el.appendChild(sw);
  }

  async function load() {
    var users = await fetch('/api/users').then(function (r) { return r.json(); });
    var rows = document.getElementById('rows');
    rows.textContent = '';
    scopeLine();
    fillGrant(users);
    users.filter(function (u) {
      if (scopeAll || DOCS.length < 2) return true;
      if (u.role === 'admin' || !u.managed) return true;          // admins read everything
      return !(u.docs || []).length || (u.docs || []).indexOf(HERE) > -1;
    }).forEach(function (u) {
      var tr = document.createElement('tr');
      var td1 = document.createElement('td'); td1.textContent = u.name;
      var td2 = document.createElement('td');
      var tag = document.createElement('span'); tag.className = 'tag' + (u.role === 'admin' ? ' admin' : '');
      tag.textContent = u.role; td2.appendChild(tag);
      var tdD = document.createElement('td');
      tdD.style.color = '#93a5b0'; tdD.style.fontSize = '13px';
      if (u.role === 'admin' || !u.managed) {
        tdD.textContent = 'all';
      } else if (DOCS.length < 2) {
        tdD.textContent = docLabel(u.docs);
      } else {
        // Tick nothing and they keep access to everything; tick one and they are pinned to it.
        var wrap = document.createElement('span');
        wrap.style.cssText = 'display:flex;gap:9px;flex-wrap:wrap';
        DOCS.forEach(function (d) {
          var lab = document.createElement('label');
          lab.style.cssText = 'display:flex;gap:3px;align-items:center';
          var c = document.createElement('input');
          c.type = 'checkbox'; c.checked = (u.docs || []).indexOf(d.set) > -1;
          c.onchange = function () {
            var picked = Array.prototype.slice.call(wrap.querySelectorAll('input'))
              .filter(function (x) { return x.checked; })
              .map(function (x) { return x.value; });
            fetch('/api/users/' + encodeURIComponent(u.name), {
              method: 'PATCH', headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({ docs: picked })
            }).then(function (r) { if (!r.ok) throw 0; load(); })
              .catch(function () { alert('Could not change access.'); load(); });
          };
          c.value = d.set;
          lab.append(c, document.createTextNode(d.set));
          wrap.appendChild(lab);
        });
        if (!(u.docs || []).length) {
          var all = document.createElement('span');
          all.textContent = '(all)';
          wrap.appendChild(all);
        }
        tdD.appendChild(wrap);
      }
      var td3 = document.createElement('td'); td3.textContent = u.managed ? (u.addedBy || '—') : 'key vault (break-glass)';
      var td4 = document.createElement('td');
      var rv = document.createElement('button'); rv.className = 'link'; rv.textContent = 'sign out';
      rv.title = 'End every session this person has. They can sign in again by link.';
      rv.onclick = function () {
        if (!confirm('End all sessions for ' + u.name + '? They can sign in again.')) return;
        fetch('/api/users/' + encodeURIComponent(u.name) + '/revoke', { method: 'POST' })
          .then(function (r) { if (!r.ok) throw 0; alert('Signed out ' + u.name + ' everywhere.'); })
          .catch(function () { alert('Could not end those sessions.'); });
      };
      td4.appendChild(rv);
      if (u.managed) {
        var b = document.createElement('button'); b.className = 'link'; b.textContent = 'remove';
        b.style.marginLeft = '10px';
        b.onclick = function () {
          if (!confirm('Remove ' + u.name + '?')) return;
          fetch('/api/users/' + encodeURIComponent(u.name), { method: 'DELETE' })
            .then(function (r) { if (!r.ok) throw 0; load(); })
            .catch(function () { alert('Could not remove that user.'); });
        };
        td4.appendChild(b);
      }
      tr.append(td1, td2, tdD, td3, td4);
      rows.appendChild(tr);
    });
  }
  // Someone already reviewing another document usually just needs adding to this one.
  function fillGrant(users) {
    var form = document.getElementById('grant');
    var sel = document.getElementById('gname');
    if (DOCS.length < 2 || scopeAll) { form.style.display = 'none'; return; }
    var missing = users.filter(function (u) {
      return u.managed && u.role !== 'admin' && (u.docs || []).length && (u.docs || []).indexOf(HERE) === -1;
    });
    sel.textContent = '';
    missing.forEach(function (u) {
      var o = document.createElement('option');
      o.value = u.name; o.textContent = u.name + ' (' + docLabel(u.docs) + ')';
      sel.appendChild(o);
    });
    form.style.display = missing.length ? 'flex' : 'none';
  }
  document.getElementById('grant').addEventListener('submit', function (ev) {
    ev.preventDefault();
    var name = document.getElementById('gname').value;
    fetch('/api/users?name=' + encodeURIComponent(name))
      .then(function (r) { return r.json(); })
      .then(function (list) {
        var u = list.filter(function (x) { return x.name === name; })[0] || { docs: [] };
        var docs = (u.docs || []).concat([HERE]);
        return fetch('/api/users/' + encodeURIComponent(name), {
          method: 'PATCH', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ docs: docs })
        });
      })
      .then(function (r) { if (!r.ok) throw 0; load(); })
      .catch(function () { alert('Could not give access.'); });
  });

  var noemail = document.getElementById('noemail');
  var addbtn = document.getElementById('addbtn');
  noemail.addEventListener('change', function () {
    addbtn.textContent = noemail.checked ? 'Add without emailing' : 'Add \u0026 send link';
  });
  document.getElementById('add').addEventListener('submit', function (ev) {
    ev.preventDefault();
    var body = {
      name: document.getElementById('name').value.trim(),
      role: document.getElementById('role').value,
      password: document.getElementById('pw').value.trim(),
      docs: Array.prototype.slice.call(document.querySelectorAll('.docbox:checked')).map(function (c) { return c.value; }),
      email: !noemail.checked
    };
    fetch('/api/users', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })
      .then(function (r) { return r.json().then(function (j) { if (!r.ok) throw j; return j; }); })
      .then(function (u) {
        out.style.display = 'block';
        out.style.display = 'block';
        if (u.invite && u.invite.sent) {
          out.innerHTML = '\u2709 <b>' + esc(u.name) + '</b> has been emailed a sign-in link.' +
            '<br><small>No password exists for them \u2014 they request a fresh link from the sign-in page whenever they need one.</small>';
        } else if (u.password) {
          out.innerHTML = 'Account created with the password you set: <code>' + esc(u.name) +
            '</code> / <code>' + esc(u.password) + '</code><br><small>Shown once \u2014 stored hashed.</small>';
        } else if (u.invite && u.invite.reason === 'not_sent') {
          out.innerHTML = '\u2713 <b>' + esc(u.name) + '</b> now has access. <b>No email was sent.</b>' +
            '<br><small>Send them the document link yourself. They sign in by requesting a link from the login page \u2014 nothing else is needed.</small>';
        } else {
          out.innerHTML = 'Account created, but the email could not be sent.' +
            '<br><small>Check the address, or set a password for them instead.</small>';
        }
        document.getElementById('name').value = ''; document.getElementById('pw').value = '';
        noemail.checked = false; addbtn.textContent = 'Add \u0026 send link';
        load();
      })
      .catch(function (e) { alert('Could not add: ' + ((e && e.error) || 'error')); });
  });
  document.getElementById('clear').addEventListener('click', function () {
    if (!confirm('Delete EVERY comment on the document?\\nExport them first if you need them — this cannot be undone.')) return;
    fetch('/api/comments', { method: 'DELETE' })
      .then(function (r) { return r.json().then(function (j) { if (!r.ok) throw j; return j; }); })
      .then(function (j) { alert('Deleted ' + j.removed + ' comment(s).'); })
      .catch(function () { alert('Could not delete the comments.'); });
  });
  loadDocs();
  load();

  // ---- ask-bot repositories ----
  function repoLoad() {
    fetch('/api/corpus-requests').then(r => r.json()).then(d => {
      var el = document.getElementById('repoList');
      var rows = (d.live || []).map(r =>
        '<div>\u2713 ' + r.repo + ' <span style="opacity:.6">@ ' + r.sha + '</span></div>');
      rows = rows.concat((d.pending || []).map(p =>
        '<div>\u23f3 ' + p + ' <span style="opacity:.6">queued for the next build</span> ' +
        '<a href="#" data-rm="' + p + '">remove</a></div>'));
      el.innerHTML = rows.join('') || 'none';
      el.querySelectorAll('[data-rm]').forEach(a => a.addEventListener('click', ev => {
        ev.preventDefault();
        fetch('/api/corpus-requests/' + a.dataset.rm, { method: 'DELETE' }).then(repoLoad);
      }));
    }).catch(() => {});
  }
  repoLoad();
  document.getElementById('repoform').addEventListener('submit', ev => {
    ev.preventDefault();
    var v = document.getElementById('repoName').value.trim();
    fetch('/api/corpus-requests', { method: 'POST',
      headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ repo: v }) })
      .then(r => r.json()).then(d => {
        if (d.error) alert(d.error === 'already_in_corpus' ? 'Already in the corpus.' : 'Use the form owner/name.');
        else document.getElementById('repoName').value = '';
        repoLoad();
      });
  });
</script>
</body></html>`;

// ---------------------------------------------------------------- ask
// A question-answering bot over this document, and nothing else.
//
// No retrieval, deliberately. The corpus is ~25k tokens and fits in a context window, so
// chunking and embeddings would be machinery bought before the problem exists (§5). The
// size check below is the trigger to revisit that, and until it fires there is nothing to
// revisit.
//
// The corpus is app/source/*.md — what the BUILD published, not what happens to be in the
// repo. Same discipline as the page: the bot answers about the document people are reading.
//
// What makes this checkable at all is that every heading has a stable id. An answer that
// cites ids can be scored without a model: does it cite anything, do the ids exist, is the
// expected one among them. That is three of the four scored properties in
// evals/cookbook-qa/ done in plain code. See §9.1: spend the judge only on what is left.
// Questions about repositories are off: this app answers about its documents. ASK_REPOS=1 brings
// the repository corpus back, in the picker and on the admin page.
const ASK_REPOS = process.env.ASK_REPOS === '1';
// The chat is off unless asked for: the documents are the product, and a closed route cannot spend.
const ASK_ON = process.env.ASK === '1';
const model = require('./model.js');   // which model answers, and how it is reached
const ASK_MAX_CHARS = Number(process.env.ASK_MAX_CHARS || 400000);   // ~100k tokens

// The SECOND corpus: the repo manifest. 72 KB describing five repositories' code and
// documents, which answers the retrieval question by compression rather than dodging
// it: the sources are ~1.4 MB and do not fit a prompt; their manifest does. Redone
// after the 20 Aug deletion took the first, uncommitted version.
//
// Scoped per repo, because the reader picks WHERE to look: one repo's manifest is a
// sixth of the prompt, and an answer scoped to a repo the reader chose cannot wander
// into a neighbour and look authoritative doing it.
// The nightly loop uploads a refreshed corpus here (cb:corpus:live); the baked copy
// in the image is the fallback and the day-one state. Serving from the store lets the
// corpus refresh without an image roll, which lets the nightly job run with NO ARM
// permissions at all — it talks to this app like any admin, nothing more.
let repoCorpus = null;
let corpusSource = 'baked';
async function loadLiveCorpus() {
  if (!redis) return null;
  try {
    const raw = await redis.get(`${NS}:corpus:live`);
    if (!raw) return null;
    const d = JSON.parse(raw);
    if (!Array.isArray(d.repos) || !d.repos.length) return null;
    corpusSource = `uploaded ${d.uploaded_at || '?'}`;
    return { repos: d.repos };
  } catch (err) {
    console.error('[corpus] live copy unreadable, using baked:', err.message);
    return null;
  }
}
function loadRepoCorpus() {
  if (repoCorpus) return repoCorpus;
  // In the container the manifest is baked in next to the server (the image build copies it
  // into the build context; ../corpus does not exist there). In the repo it lives one
  // level up. Baked-in wins so production can never half-see a dev tree.
  const baked = path.join(__dirname, 'corpus-manifest');
  const root = fs.existsSync(baked) ? baked : path.join(__dirname, '..', 'corpus');
  const dir = fs.existsSync(baked) ? baked : path.join(root, 'manifest');
  const lockPath = path.join(fs.existsSync(baked) ? baked : root, 'sources.lock.json');
  const repos = [];
  try {
    const lock = JSON.parse(fs.readFileSync(lockPath, 'utf8'));
    for (const src of lock.sources) {
      const slug = src.repo.replace('/', '__');
      const parts = [];
      for (const f of ['brief.md', 'map.md', 'docs.md']) {
        const full = path.join(dir, slug, f);
        if (fs.existsSync(full)) parts.push(fs.readFileSync(full, 'utf8'));
      }
      if (!parts.length) continue;
      repos.push({
        repo: src.repo, sha: src.sha.slice(0, 8), fetched: src.fetched_at,
        why: src.why || '', deployed: src.deployed || null,
        text: `########## ${src.repo} @ ${src.sha.slice(0, 8)} ##########\n\n` + parts.join('\n\n'),
      });
    }
  } catch (err) {
    console.error('[ask] repo manifest unreadable:', err.message);
  }
  repoCorpus = { repos };
  return repoCorpus;
}

function repoRules(scope) {
  return [
    scope.length === 1
      ? `You answer questions about ONE repository: ${scope[0].repo}.`
      : `You answer questions about a FIXED set of ${scope.length} repositories, and nothing else.`,
    'Below is the repo manifest: a briefing extracted from the repository\'s own documents',
    '(every claim cites its source), a map derived from its code, and a dated inventory of',
    'its documents.',
    '',
    'Rules, in order of importance:',
    '1. These are the ONLY repositories you know. The owner has others. When the question names',
    '   a system that is not one of the covered repositories, answered=false and stop, even',
    '   when a covered repository contains something similar-sounding. Do not point at another',
    '   repository as where it is "likely" to live. A guess with a hedge on it is still a guess.',
    '2. The manifest describes the code; it is not the code. For "where is X implemented"',
    '   name the repository and the area, and say the file itself has not been read.',
    '3. Name the repository for every claim, and keep the briefing\'s [source.md] citations',
    '   where you rely on them.',
    '4. A map fact (a route, a table, an environment variable) is exact. A briefing claim',
    '   is an extraction from a dated document. Prefer the exact one, and say when the two',
    '   disagree.',
    '5. The manifest describes CODE and DOCUMENTS, never a running system. "Loaded",',
    '   "stored", "active", "live", "in the database", "currently" are runtime words:',
    '   the answer is answered=false, naming the service or database that can know.',
    '   Example: "how many users do we have?" asks about a running system. Say that this',
    '   manifest only describes code and documents, name the repository and the table that',
    '   would hold it, and set answered=false with repos empty. When Repositories covered gives',
    '   a live address for it, copy that address into the answer so the reader can ask it.',
    '',
    'Reply as JSON: {"answer": "...", "repos": ["owner/name", ...], "answered": true|false}.',
    'answered=false means the covered repositories do not answer it; repos then lists',
    'nothing.',
  ].join('\n');
}

const corpusBySet = new Map();
function loadCorpus(set = DEFAULT_SET) {
  if (corpusBySet.has(set)) return corpusBySet.get(set);
  const dir = sourceDirFor(set);
  let text = '';
  let index = [];
  try {
    for (const f of fs.readdirSync(dir).filter((n) => n.endsWith('.md')).sort()) {
      text += fs.readFileSync(path.join(dir, f), 'utf8') + '\n\n';
    }
    index = JSON.parse(fs.readFileSync(path.join(dir, 'headings.json'), 'utf8'));
  } catch (err) {
    console.error('[ask] corpus unreadable:', err.message);
  }
  // Fail loudly rather than silently truncating. A bot answering from a corpus that was
  // quietly cut in half is worse than one that refuses: it is confidently incomplete, and
  // nothing downstream can tell. This is the line to cross when retrieval becomes real.
  const oversize = text.length > ASK_MAX_CHARS;
  if (oversize) console.error(`[ask] ${set} is ${text.length} chars, over ASK_MAX_CHARS ${ASK_MAX_CHARS} — /api/ask disabled. This is the trigger to add retrieval.`);
  const c = { text, index, oversize };
  corpusBySet.set(set, c);
  return c;
}

const askRules = (title) => [
  `You answer questions about ONE document: ${title}.`,
  'The document is given below in full. It is your only source.',
  '',
  'Rules, in order of importance:',
  '1. If the document does not answer the question, say so plainly and stop. Do not answer',
  '   from general knowledge, and do not assemble an answer out of fragments that were',
  '   never meant to combine. Refusing is a correct answer and is often the right one.',
  '2. Cite the headings you used, by id, from the index below. Never invent an id.',
  '   Cite the MOST SPECIFIC heading that contains the answer, never the section it',
  '   sits inside. "Section 7" is sixty lines; "Keep it under budget" is the paragraph',
  '   the reader needs. A citation that does not take them to the answer is a gesture.',
  '3. Where the document gives a STATUS (for a practice, a guard or an idea), or says it has',
  '   decided against something, the status is the answer. Do not flatten it into a yes or a no.',
  '4. Do not agree with a premise the document contradicts, however the question is phrased.',
  '5. Be brief. Two or three sentences unless more is genuinely needed.',
  '',
  'Reply as JSON only: {"answer": "...", "headings": ["id", ...], "answered": true|false}.',
  'answered=false means the document does not cover it; headings must then be empty.',
].join('\n');

// What can be asked about. The UI builds its picker from this, so adding a repo to
// the corpus adds it to the picker with no UI change.
// 'document' is the one being read; the others this reader may open follow by name.
app.get('/api/corpora', requireUser, async (req, res) => {
  const r = ASK_REPOS ? (await loadLiveCorpus()) || loadRepoCorpus() : { repos: [] };
  const allowed = await docsAllowed(req.user).catch(() => null);
  const others = [...DOCS.keys()].filter((d) => d !== req.docSet && (!allowed || allowed.includes(d)));
  res.json({
    corpora: [
      { id: 'document', label: titleOfSet(req.docSet), ready: !!loadCorpus(req.docSet).text },
      ...others.map((d) => ({ id: `doc:${d}`, label: titleOfSet(d), ready: !!loadCorpus(d).text })),
      ...r.repos.map((x) => ({ id: `repo:${x.repo}`, label: x.repo.split('/')[1],
                               sha: x.sha, fetched: x.fetched, why: x.why, ready: true })),
      ...(ASK_REPOS ? [{ id: 'repos', label: 'All repositories', ready: r.repos.length > 0 }] : []),
    ],
  });
});

// Spend controls, added after an external review priced a single golden run at ~$0.47
// and found nothing between the endpoint and the bill: no rate limit, no telemetry.
// The limit is per-user per-minute (in-memory: honest enough for one replica, which is
// what this app is); spend accrues per-day in the store so "what did the bot cost this
// month" is a query, not an archaeology dig. §2's own rule: per-step spend telemetry is
// what makes cost claims honest.
const ASK_RPM = Number(process.env.ASK_RPM || 6);
const askWindow = new Map();
function askAllowed(user) {
  const now = Date.now();
  const hits = (askWindow.get(user) || []).filter((t) => now - t < 60000);
  if (hits.length >= ASK_RPM) return false;
  hits.push(now);
  askWindow.set(user, hits);
  return true;
}
async function recordSpend(usage) {
  if (!redis || !usage) return;
  try {
    const day = new Date().toISOString().slice(0, 10);
    await redis.hIncrBy(`${NS}:spend:${day}`, 'in', usage.prompt_tokens || 0);
    await redis.hIncrBy(`${NS}:spend:${day}`, 'out', usage.completion_tokens || 0);
    await redis.hIncrBy(`${NS}:spend:${day}`, 'asks', 1);
  } catch (err) {
    console.error('[spend]', err.message);
  }
}

const answerSchema = (list) => ({
  type: 'object', additionalProperties: false, required: ['answer', list, 'answered'],
  properties: { answer: { type: 'string' }, [list]: { type: 'array', items: { type: 'string' } }, answered: { type: 'boolean' } },
});
const DOC_ANSWER = answerSchema('headings');
const REPO_ANSWER = answerSchema('repos');
app.post('/api/ask', requireUser, requireDoc, async (req, res) => {
  if (!ASK_ON) return res.status(404).json({ error: 'off' });
  const question = String((req.body && req.body.question) || '').trim().slice(0, 1000);
  if (!question) return res.status(400).json({ error: 'empty' });
  if (!model.ready) return res.status(503).json({ error: 'not_configured' });
  if (!askAllowed(req.user)) return res.status(429).json({ error: 'rate_limited', retry_in: 60 });
  const which = String((req.body && req.body.corpus) || 'document');
  // A session is several questions, not one. The page sends the recent thread and the
  // server stays stateless: no store, no memory, nothing to expire or leak. Capped
  // hard, because history rides inside the paid prompt on every turn.
  const history = (Array.isArray(req.body && req.body.history) ? req.body.history : [])
    .slice(-6)
    .filter((t) => t && typeof t.q === 'string' && typeof t.a === 'string')
    .map((t) => [
      { role: 'user', content: t.q.slice(0, 1000) },
      { role: 'assistant', content: t.a.slice(0, 2000) },
    ])
    .flat();
  let system, c;
  if (which === 'repos' || which.startsWith('repo:')) {
    if (!ASK_REPOS) return res.status(400).json({ error: 'unknown_corpus' });
    const r = (await loadLiveCorpus()) || loadRepoCorpus();
    const scope = which === 'repos'
      ? r.repos
      : r.repos.filter((x) => x.repo === which.slice(5));
    if (!scope.length) return res.status(400).json({ error: 'unknown_corpus' });
    const body = scope.map((x) => x.text).join('\n\n');
    if (body.length > ASK_MAX_CHARS) return res.status(503).json({ error: 'corpus_too_large' });
    c = { scope };
    system = `${repoRules(scope)}\n\n## Repositories covered\n${scope
      .map((x) => `${x.repo} @ ${x.sha}, manifest built ${x.fetched}`
        + (x.deployed ? ` — RUNS LIVE as ${x.deployed.app} at ${x.deployed.url}` : ' — not deployed'))
      .join('\n')}`
      + `\n\n## The repo manifest\n\n${body}`;
  } else {
    const set = which.startsWith('doc:') ? which.slice(4) : req.docSet;
    if (!DOCS.has(set)) return res.status(400).json({ error: 'unknown_corpus' });
    if (!(await mayRead(req.user, set))) return res.status(403).json({ error: 'no_access' });
    c = { ...loadCorpus(set), set };
    if (!c.text) return res.status(503).json({ error: 'no_corpus' });
    if (c.oversize) return res.status(503).json({ error: 'corpus_too_large' });
    system = `${askRules(titleOfSet(set))}\n\n## Heading index (id | heading)\n${c.index
      .map((h) => `${h.id} | ${h.text}`)
      .join('\n')}\n\n## The document\n\n${c.text}`;
  }

  try {
    const { out, usage } = await model.ask({ system, history, question, schema: c.scope ? REPO_ANSWER : DOC_ANSWER });
    await recordSpend(usage);
    const spent = { in: usage.prompt_tokens, out: usage.completion_tokens, usd: usage.usd };
    if (c.scope) {
      // Same disposal rule, different identity: a repository outside the asked scope is
      // dropped, so the bot cannot claim coverage the reader did not choose.
      const known = new Set(c.scope.map((x) => x.repo));
      const named = (Array.isArray(out.repos) ? out.repos : []).filter((x) => known.has(x));
      let answerText = String(out.answer || '').slice(0, 4000);
      const refused = !(out.answered !== false && named.length > 0);
      // The model paraphrases URLs away however firmly the prompt asks (three prompt
      // iterations said so). A reader refused an answer still deserves an address, so
      // plain code appends the live services in scope. §9.7 one more time: stop asking
      // the model for what code can guarantee.
      const live = c.scope.filter((x) => x.deployed);
      if (refused && live.length && !live.some((x) => answerText.includes(x.deployed.url))) {
        answerText += '\n\nLive services in this scope:\n' + live
          .map((x) => `- ${x.deployed.app}: ${x.deployed.url}`).join('\n');
      }
      return res.json({
        answer: answerText,
        repos: named.map((repo) => {
          const x = c.scope.find((r) => r.repo === repo);
          return { repo, sha: x.sha, fetched: x.fetched };
        }),
        // The model's own answered flag is inconsistent when it refuses in prose, so it
        // does not get the last word: an answer that names no covered repository IS a
        // refusal, whatever the flag says. Same gate the document corpus applies via
        // citations (§9.7: the model proposes, plain code disposes).
        answered: !refused,
        usage: spent,
      });
    }
    // The model proposes; plain code disposes (§9.7). An id that is not in the index is
    // dropped rather than shown, because a citation the reader cannot click is worse than
    // no citation: it looks like grounding and is not.
    const valid = new Set(c.index.map((h) => h.id));
    const cited = (Array.isArray(out.headings) ? out.headings : []).filter((h) => valid.has(h));
    const dropped = (Array.isArray(out.headings) ? out.headings : []).length - cited.length;
    if (dropped) console.warn(`[ask] dropped ${dropped} invented heading id(s)`);
    res.json({
      answer: String(out.answer || '').slice(0, 4000),
      headings: cited.map((id) => ({
        id, text: (c.index.find((h) => h.id === id) || {}).text || id,
        // a heading in another document needs that document's address, not just the id
        href: c.set === req.docSet ? `#${id}` : `${pathOf(req, c.set)}#${id}`,
      })),
      answered: out.answered !== false && cited.length > 0,
      usage: spent,
    });
  } catch (err) {
    console.error('[ask]', err.message);
    res.status(err.code === 'not_configured' ? 503 : 502).json({ error: err instanceof model.ModelError ? err.code : 'ask_failed' });
  }
});

// ---------------------------------------------------------------- email
// Azure Communication Services Email, signed per the ACS HMAC scheme. Kept dependency
// free on purpose: one POST, one signature, no SDK to keep current.
const ACS_CS = process.env.ACS_EMAIL_CONNECTION_STRING || '';
const ACS_SENDER = process.env.ACS_EMAIL_SENDER || '';

function acsParts() {
  const m = /endpoint=([^;]+);accesskey=(.+)/i.exec(ACS_CS || '');
  if (!m) return null;
  return { endpoint: m[1].replace(/\/$/, ''), key: m[2] };
}

async function sendMail(to, subject, text) {
  const parts = acsParts();
  if (!parts || !ACS_SENDER) return { sent: false, reason: 'email_not_configured' };
  const url = new URL(parts.endpoint + '/emails:send?api-version=2023-03-31');
  const body = JSON.stringify({
    senderAddress: ACS_SENDER,
    recipients: { to: [{ address: to }] },
    content: { subject, plainText: text },
  });
  const date = new Date().toUTCString();
  const contentHash = crypto.createHash('sha256').update(body).digest('base64');
  const stringToSign = `POST\n${url.pathname}${url.search}\n${date};${url.host};${contentHash}`;
  const signature = crypto
    .createHmac('sha256', Buffer.from(parts.key, 'base64'))
    .update(stringToSign, 'utf8')
    .digest('base64');
  const res = await fetch(url.toString(), {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'x-ms-date': date,
      'x-ms-content-sha256': contentHash,
      Authorization: `HMAC-SHA256 SignedHeaders=x-ms-date;host;x-ms-content-sha256&Signature=${signature}`,
    },
    body,
  });
  if (!res.ok) {
    const detail = await res.text().catch(() => '');
    console.error('[email] acs send failed', res.status, detail.slice(0, 200));
    return { sent: false, reason: 'send_failed' };
  }
  return { sent: true };
}

// ---------------------------------------------------------------- invites
const RESEND_KEY = process.env.RESEND_API_KEY || '';
const INVITE_FROM = process.env.INVITE_FROM || 'Engineering <onboarding@resend.dev>';
const PUBLIC_URL = process.env.PUBLIC_URL || '';
const EMAIL_RE = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;

async function sendInvite(to, invitedBy) {
  const link = await makeMagicLink(to);
  return sendMail(
    to,
    'The AI-Native Engineering Cookbook',
    [
      `${invitedBy} has shared the AI-Native Engineering Cookbook with you.`,
      '',
      'Open the document with this link:',
      link,
      '',
      `The link expires in ${LINK_MINUTES} minutes — after that request a new`,
      `one from ${PUBLIC_URL || 'the sign-in page'} by entering this email address.`,
      '',
      'Use the speech-bubble beside any heading to comment on that section.',
      'The document is internal — please do not forward it.',
    ].join('\n')
  );
}

// ---------------------------------------------------------------- users API
async function requireAdmin(req, res, next) {
  if (!req.user) return res.status(401).json({ error: 'not_signed_in' });
  const role = await roleOf(req.user).catch(() => null);
  if (role !== 'admin') return res.status(403).json({ error: 'not_admin' });
  next();
}

app.get('/api/users', requireUser, requireAdmin, async (_req, res) => {
  try {
    res.json(await listUsers());
  } catch (err) {
    console.error('[users:list]', err.message);
    res.status(500).json({ error: 'store_unavailable' });
  }
});

// Add or reset a reviewer. The password is generated here and returned ONCE — it is
// stored only as a scrypt hash, so it cannot be read back later, only reset.
app.post('/api/users', requireUser, requireAdmin, async (req, res) => {
  const name = String((req.body && req.body.name) || '').trim().toLowerCase();
  const role = (req.body && req.body.role) === 'admin' ? 'admin' : 'reviewer';
  if (!USERNAME_RE.test(name)) return res.status(400).json({ error: 'bad_name' });
  if (!redis) return res.status(503).json({ error: 'store_unavailable' });
  if (BOOTSTRAP.has(name)) return res.status(409).json({ error: 'reserved' });
  // No password is created for a reviewer: they sign in by emailed link. One may still
  // be set explicitly (a shared account, or someone who cannot receive the mail).
  const explicit = String((req.body && req.body.password) || '').trim();
  if (explicit && explicit.length < 8) return res.status(400).json({ error: 'weak_password' });
  const password = explicit || crypto.randomBytes(24).toString('base64url');   // unusable placeholder
  try {
    const docs = Array.isArray(req.body && req.body.docs)
      ? req.body.docs.filter((d) => DOCS.has(d))
      : [];
    await putUser(name, password, role, req.user, docs);
    // Resetting a password that someone else may know is pointless while their existing
    // session still works. Adding a new person bumps a counter nobody is using yet.
    await bumpSessionEpoch(name);
    // Three outcomes, and the admin page tells them apart: sent, deliberately not sent
    // (the account exists and they sign in by requesting a link themselves), and failed.
    let invite = { sent: false, reason: 'not_an_email' };
    if (req.body && req.body.email === false) invite = { sent: false, reason: 'not_sent' };
    else if (req.body && EMAIL_RE.test(name)) {
      invite = await sendInvite(name, req.user).catch((e) => {
        console.error('[invite]', e.message);
        return { sent: false, reason: 'send_failed' };
      });
    }
    res.status(201).json({ name, role, invite, password: explicit || null });
  } catch (err) {
    console.error('[users:put]', err.message);
    res.status(500).json({ error: 'store_unavailable' });
  }
});

// Change which documents an existing reviewer may read, without touching their password
// or their comments. Removing and re-adding someone to restrict them would be absurd.
app.patch('/api/users/:name', requireUser, requireAdmin, async (req, res) => {
  const name = req.params.name;
  if (BOOTSTRAP.has(name)) return res.status(409).json({ error: 'reserved' });
  if (!redis) return res.status(503).json({ error: 'store_unavailable' });
  try {
    const rec = await getUser(name);
    if (!rec) return res.status(404).json({ error: 'not_found' });
    if (Array.isArray(req.body && req.body.docs)) {
      rec.docs = req.body.docs.filter((d) => DOCS.has(d));
    }
    if (req.body && (req.body.role === 'admin' || req.body.role === 'reviewer')) {
      if (name === req.user && req.body.role !== 'admin') return res.status(409).json({ error: 'self' });
      rec.role = req.body.role;
    }
    await redis.hSet(K_USERS, name, JSON.stringify(rec));
    console.log(`[users] ${req.user} set ${name} → role=${rec.role}, docs=${(rec.docs || []).join('|') || 'all'}`);
    res.json({ name, role: rec.role, docs: rec.docs || [] });
  } catch (err) {
    console.error('[users:patch]', err.message);
    res.status(500).json({ error: 'store_unavailable' });
  }
});

app.delete('/api/users/:name', requireUser, requireAdmin, async (req, res) => {
  const name = req.params.name;
  if (BOOTSTRAP.has(name)) return res.status(409).json({ error: 'reserved' });
  if (name === req.user) return res.status(409).json({ error: 'self' });
  if (!redis) return res.status(503).json({ error: 'store_unavailable' });
  try {
    const n = await redis.hDel(K_USERS, name);
    if (!n) return res.status(404).json({ error: 'not_found' });
    // Deleting the record used to leave their signed cookie working until it expired,
    // so "remove" removed nothing for up to a working day. Now it ends their sessions.
    await bumpSessionEpoch(name);
    console.log(`[users] ${req.user} removed ${name} and ended their sessions`);
    res.json({ ok: true });
  } catch (err) {
    console.error('[users:del]', err.message);
    res.status(500).json({ error: 'store_unavailable' });
  }
});

// Kill one person's sessions without removing their access: the answer to "my laptop
// was stolen" and to a cookie you think leaked. They sign in again by link as usual.
app.post('/api/users/:name/revoke', requireUser, requireAdmin, async (req, res) => {
  const name = String(req.params.name || '').toLowerCase();
  if (!USERNAME_RE.test(name)) return res.status(400).json({ error: 'bad_name' });
  try {
    const ver = await bumpSessionEpoch(name);
    console.log(`[auth] ${req.user} revoked the sessions of ${name} (epoch ${ver})`);
    res.json({ ok: true, name, epoch: ver });
  } catch (err) {
    console.error('[users:revoke]', err.message);
    res.status(500).json({ error: 'store_unavailable' });
  }
});

app.get('/admin', requireUser, async (req, res) => {
  const role = await roleOf(req.user).catch(() => null);
  if (role !== 'admin') return res.status(403).type('html').send('<p>Admins only. <a href="/">Back to the document</a></p>');
  res.type('html').send(
    ADMIN_PAGE.replace('<body>', `<body>\n<script>window.__ADMIN_SET__=${JSON.stringify(req.docSet)};</script>`)
  );
});

// ------------------------------------------------- corpus requests (admin)
// Adding a repository to the ask-bot is not a row insert: it triggers a clone, an
// extraction and an image rebuild, which run in the manifest pipeline, not in this
// container. So the admin ADDS the repo here, the request queues in the store, and the
// next manifest build ingests it. The queue is visible so "added" never silently means
// "nothing happened yet" without saying so.
const K_CORPUS_REQ = `${NS}:corpus:requests`;
const REPO_RE = /^[A-Za-z0-9][\w.-]{0,38}\/[A-Za-z0-9][\w.-]{0,99}$/;

// The nightly loop's delivery: the full corpus bundle, validated, size-capped, and
// scrubbed here as well as at generation, because this endpoint outlives any promise
// about who calls it. Stored whole under one key so a failed upload can never leave a
// half-refreshed corpus serving (§9.8).
app.post('/api/corpus-upload', requireUser, requireAdmin, express.json({ limit: '2mb' }), async (req, res) => {
  if (!redis) return res.status(503).json({ error: 'no_store' });
  const repos = req.body && req.body.repos;
  if (!Array.isArray(repos) || !repos.length || repos.length > 40) {
    return res.status(400).json({ error: 'bad_bundle' });
  }
  for (const r of repos) {
    if (!r || typeof r.repo !== 'string' || typeof r.text !== 'string' ||
        typeof r.sha !== 'string' || r.text.length > 200000) {
      return res.status(400).json({ error: 'bad_repo_entry' });
    }
  }
  const bundle = JSON.stringify({
    uploaded_at: new Date().toISOString(),
    repos: repos.map((r) => ({
      repo: String(r.repo), sha: String(r.sha).slice(0, 12),
      fetched: String(r.fetched || ''), why: String(r.why || '').slice(0, 500),
      deployed: r.deployed && r.deployed.url ? { app: String(r.deployed.app), url: String(r.deployed.url) } : null,
      text: r.text,
    })),
  });
  await redis.set(`${NS}:corpus:live`, bundle);
  repoCorpus = null;   // drop the cache so the next ask sees the new corpus
  res.status(201).json({ stored: repos.length, bytes: bundle.length });
});

app.get('/api/corpus-requests', requireUser, requireAdmin, async (_req, res) => {
  try {
    const pending = redis ? await redis.sMembers(K_CORPUS_REQ)
                          : [...(memory.corpusReq || new Set())];
    const live = loadRepoCorpus().repos.map((r) => ({ repo: r.repo, sha: r.sha, fetched: r.fetched }));
    res.json({ live, pending: pending.sort() });
  } catch (err) {
    console.error('[corpus-req]', err.message);
    res.status(500).json({ error: 'store_unavailable' });
  }
});

app.post('/api/corpus-requests', requireUser, requireAdmin, express.json(), async (req, res) => {
  const repo = String((req.body && req.body.repo) || '').trim();
  if (!REPO_RE.test(repo)) return res.status(400).json({ error: 'bad_repo', hint: 'owner/name' });
  if (loadRepoCorpus().repos.some((r) => r.repo === repo)) {
    return res.status(409).json({ error: 'already_in_corpus' });
  }
  try {
    if (redis) await redis.sAdd(K_CORPUS_REQ, repo);
    else (memory.corpusReq = memory.corpusReq || new Set()).add(repo);
    res.status(201).json({ repo, status: 'queued for the next manifest build' });
  } catch (err) {
    res.status(500).json({ error: 'store_unavailable' });
  }
});

app.delete('/api/corpus-requests/:owner/:name', requireUser, requireAdmin, async (req, res) => {
  const repo = `${req.params.owner}/${req.params.name}`;
  try {
    if (redis) await redis.sRem(K_CORPUS_REQ, repo);
    else if (memory.corpusReq) memory.corpusReq.delete(repo);
    res.json({ removed: repo });
  } catch (err) {
    res.status(500).json({ error: 'store_unavailable' });
  }
});

// ---------------------------------------------------------------- editing API
app.get('/api/lock', requireUser, async (req, res) => {
  try {
    const holder = await lockHolder();
    res.json({ holder: holder || null, mine: holder === req.user });
  } catch (err) {
    res.status(500).json({ error: 'store_unavailable' });
  }
});

app.post('/api/lock', requireUser, async (req, res) => {
  try {
    const ok = await acquireLock(req.user);
    if (!ok) return res.status(409).json({ error: 'locked', holder: await lockHolder() });
    res.json({ ok: true, ttl: LOCK_TTL });
  } catch (err) {
    console.error('[lock]', err.message);
    res.status(500).json({ error: 'store_unavailable' });
  }
});

app.delete('/api/lock', requireUser, async (req, res) => {
  try {
    await releaseLock(req.user);
    res.json({ ok: true });
  } catch (err) {
    res.status(500).json({ error: 'store_unavailable' });
  }
});

// In-place editing is retired: the document is produced by the build pipeline
// (Markdown -> build-page.py -> deploy), not typed into the browser. The lock and
// document endpoints stay read-only so any older saved body can still be inspected
// or cleared from /admin.
app.put('/api/doc', requireUser, (_req, res) =>
  res.status(410).json({ error: 'editing_retired', hint: 'the document is published from source' })
);

app.get('/api/versions', requireUser, async (_req, res) => {
  try {
    res.json(await versionList());
  } catch (err) {
    res.status(500).json({ error: 'store_unavailable' });
  }
});

app.post('/api/versions/:id/restore', requireUser, async (req, res) => {
  try {
    const holder = await lockHolder();
    if (holder && holder !== req.user) return res.status(409).json({ error: 'locked', holder });
    const body = await versionBody(req.params.id);
    if (!body) return res.status(404).json({ error: 'not_found' });
    const current = await getDoc();
    if (current) await snapshot(req.user, current);   // restoring is itself undoable
    await setDoc(body);
    res.json({ ok: true });
  } catch (err) {
    console.error('[restore]', err.message);
    res.status(500).json({ error: 'store_unavailable' });
  }
});

// ---------------------------------------------------------------- document export
// The whole document as Markdown, with each section's review comments inlined under the
// heading they belong to. Comments are matched by their stored heading text, so anything
// that cannot be placed lands in an appendix rather than being dropped.
const SOURCE_DIR = path.join(__dirname, 'source');
// The numeric filename prefixes are the reading order, so sorted order is the document
// order for any document set built into source/.
const docOrder = (set) => {
  try {
    return fs.readdirSync(sourceDirFor(set)).filter((n) => n.endsWith('.md')).sort();
  } catch {
    return [];
  }
};
const normalise = (t) =>
  String(t).toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();

function commentBlock(items) {
  return (
    '\n> **Review comments**\n' +
    items
      .map((c) => `> - **${c.user}** (${c.ts.slice(0, 16).replace('T', ' ')}): ${c.text.replace(/\n+/g, ' ')}`)
      .join('\n') +
    '\n'
  );
}

app.get('/export.md', requireUser, requireDoc, async (req, res) => {
  try {
    const all = await allComments(req.docSet).catch(() => ({}));
    // group by the heading text captured when the comment was written
    const byHeading = new Map();
    for (const items of Object.values(all)) {
      for (const c of items) {
        const key = normalise(c.heading || '');
        if (!key) continue;
        if (!byHeading.has(key)) byHeading.set(key, []);
        byHeading.get(key).push(c);
      }
    }
    const used = new Set();
    const parts = [];
    for (const name of docOrder(req.docSet)) {
      let text;
      try {
        text = fs.readFileSync(path.join(sourceDirFor(req.docSet), name), 'utf8');
      } catch {
        continue;
      }
      const out = [];
      for (const line of text.split('\n')) {
        out.push(line);
        const h = /^#{2,4}\s+(.*?)\s*$/.exec(line);
        if (!h) continue;
        const key = normalise(h[1].replace(/\*\*/g, ''));
        const hit = byHeading.get(key);
        if (hit && !used.has(key)) {
          used.add(key);
          out.push(commentBlock(hit));
        }
      }
      parts.push(out.join('\n'));
    }
    // anything whose heading no longer exists in the source
    const orphans = [...byHeading.entries()].filter(([k]) => !used.has(k));
    if (orphans.length) {
      parts.push(
        '\n---\n\n## Review comments on sections not found in the source\n' +
          orphans.map(([, items]) => `\n### ${items[0].heading}\n${commentBlock(items)}`).join('\n')
      );
    }
    const stamp = new Date().toISOString().slice(0, 10);
    const header =
      `<!-- ${titleOfSet(req.docSet)} · exported ${stamp} -->\n` +
      `<!-- Source of truth: ai-engineer-kit/document/*.md -->\n\n`;
    res
      .type('text/markdown')
      .set('Content-Disposition', `attachment; filename="${req.docSet}-${stamp}.md"`)
      .send(header + parts.join('\n\n---\n\n'));
  } catch (err) {
    console.error('[export.md]', err.message);
    res.status(500).send('export failed');
  }
});

// ---------------------------------------------------------------- page
const PAGE = path.join(__dirname, 'public', 'index.html');   // the default set; others via pageFor(set)
const MAIN_RE = /<main([^>]*)>([\s\S]*)<\/main>/;

function builtMain(html) {
  const m = html.match(MAIN_RE);
  return m ? m[2] : '';
}
function hashOf(text) {
  return crypto.createHash('sha256').update(text).digest('hex').slice(0, 16);
}

// A redeploy that carries a NEW document supersedes in-place edits: the built version
// wins, and the superseded edits are snapshotted first so nothing is lost. Edits made
// against the SAME build keep winning, which is what an editor expects between deploys.
async function resolveBody(html) {
  const built = builtMain(html);
  const saved = await getDoc();
  if (saved) {
    await snapshot('legacy in-browser edit', saved);
    await clearDoc();
    console.log('[doc] archived a legacy in-browser edit — the published build is authoritative');
  }
  return { body: built };
}

// Share links were removed on 2026-08-25, before the document went to a wider audience.
// A /p/<token> URL served the whole document to anyone holding it, with no session and
// no record of who read it, which is exactly the property the sign-in gate exists to
// deny. None had ever been created, so nothing was revoked and nothing broke. If a
// no-account audience is ever needed it should be a deliberate export, not a URL that
// quietly outranks the gate.

// The admin page needs the document list the removed share endpoint used to carry.
app.get('/api/docs', requireUser, requireAdmin, async (req, res) => {
  res.json({ docs: [...DOCS.values()].map((d) => ({ set: d.set, title: d.title, path: d.path })), here: req.docSet });
});

app.get('/documents', requireUser, async (req, res) => {
  const allowed = await docsAllowed(req.user).catch(() => null);
  // the owner's own pages first, the cookbook they came out of last
  const mine = [...DOCS.values()].filter((d) => !allowed || allowed.includes(d.set))
    .sort((a, b) => (a.set === DEFAULT_SET) - (b.set === DEFAULT_SET));
  const admin = (await roleOf(req.user).catch(() => null)) === 'admin';
  const rows = mine
    .map((d) => `<li><a href="${pathOf(req, d.set)}">${escapeHtml(d.title)}</a> <span class="k">${escapeHtml(d.set)}</span></li>`)
    .join('\n');
  res.type('html').send(`<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Documents</title><link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-32.png">
<style>body{margin:0;padding:44px 20px;font:15px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif;background:#0f1416;color:#e8eef0}
.wrap{max-width:640px;margin:0 auto}h1{font-size:21px;margin:0 0 6px}p.sub{color:#93a5b0;font-size:13px;margin:0 0 24px}
ul{list-style:none;padding:0;margin:0}li{padding:14px 0;border-bottom:1px solid #26343d}
a{color:#3fb8c4;text-decoration:none;font-size:16px}a:hover{text-decoration:underline}
.k{color:#93a5b0;font-size:12px;margin-left:8px}</style></head>
<body><div class="wrap"><h1>Documents</h1>
<p class="sub">Signed in as ${escapeHtml(req.user)}${admin ? ' · <a href="/admin">admin</a>' : ''}</p>
<ul>${rows || '<li>No documents are shared with you yet.</li>'}</ul></div></body></html>`);
});

// The page itself. Every document comes through here, so requireDoc decides who reads it;
// the static files below never serve one. The page learns its own address from BASE.
const servedPages = new Map();
app.get('/', requireUser, requireDoc, (req, res) => {
  // On the owner's machine the bare address opens the guide; the cookbook is at /?cookbook.
  if (req.local && req.docSet === DEFAULT_SET && DOCS.has('guide') && !('cookbook' in req.query)) return res.redirect('/d/guide');
  const file = pageFor(req.docSet);
  if (!file) return res.status(503).type('html').send('<p>No page has been built yet. Run <code>bin/cookbook build</code>.</p>');
  const key = `${req.docSet}|${req.local}`;
  if (!servedPages.has(key)) {
    const base = `<script>window.__COOKBOOK_BASE__=${JSON.stringify(baseFor(req.docSet))};window.__LOCAL__=${req.local};window.__ASK__=${ASK_ON}</script>`;
    servedPages.set(key, fs.readFileSync(file, 'utf8').replace('</head>', () => `${base}</head>`));
  }
  res.set('Cache-Control', 'private, no-cache').type('html').send(servedPages.get(key));
});

app.use(
  requireUser,
  (req, res, next) => {
    if (/\.html?$/i.test(req.path)) return res.status(404).end();   // documents come from their own routes, which check access
    next();
  },
  express.static(path.join(__dirname, 'public'), { index: false })
);

if (!SESSION_SECRET) console.error('[auth] COOKBOOK_SESSION_SECRET is empty — sessions will not verify');
if (!BOOTSTRAP.size) console.error('[auth] COOKBOOK_USERS is empty — no break-glass admin configured');
app.listen(PORT, model.host, () => console.log(`cookbook-host listening on ${model.host || 'every address'}, port ${PORT}; questions answered by ${model.ready ? model.provider : 'nothing yet (no model set up)'}`));
initStore().catch((err) => console.error('[store] init failed:', err.message));
