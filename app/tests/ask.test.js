// The question box, end to end, with a stand-in for the Claude command: no login, no cost.
// cookbook §9.3 (a gate, not a promise) · status: Adopting
const test = require('node:test');
const assert = require('node:assert/strict');
const { spawn } = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');

const APP = path.join(__dirname, '..');
const PORT = 8096;
const BASE = `http://127.0.0.1:${PORT}`;
const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'ask-test-'));
const callLog = path.join(dir, 'call.json');
let server, cookie;

// Records how it was called, and answers as the question tells it to.
const fake = path.join(dir, 'claude');
fs.writeFileSync(fake, `#!${process.execPath}
const fs = require('fs');
const a = process.argv.slice(2), arg = (n) => a[a.indexOf(n) + 1];
const q = fs.readFileSync(0, 'utf8'), system = fs.readFileSync(arg('--system-prompt-file'), 'utf8');
fs.writeFileSync(${JSON.stringify(callLog)}, JSON.stringify({ a, q, system, env: Object.keys(process.env) }));
if (q.includes('FAIL')) { console.error('no login'); process.exit(1); }
if (q.includes('HANG')) setTimeout(() => {}, 60000);
else console.log(JSON.stringify({ subtype: 'success', is_error: false, total_cost_usd: 0.002,
  usage: { input_tokens: 2, cache_read_input_tokens: 5000, output_tokens: 40 },
  structured_output: { answer: 'From the page.', headings: ['the-gate-ready-to-build', '5-connect-the-guards-that-are-off', 'made-up'], answered: true } }));
`, { mode: 0o755 });

const call = (url, body) => fetch(BASE + url, {
  method: body ? 'POST' : 'GET', redirect: 'manual',
  headers: { cookie, 'content-type': 'application/json' }, body: body && JSON.stringify(body),
});
const ask = async (url, body) => { const r = await call(`${url}/api/ask`, body); return { status: r.status, d: await r.json() }; };
const lastCall = () => JSON.parse(fs.readFileSync(callLog, 'utf8'));

test.before(async () => {
  server = spawn(process.execPath, ['server.js'], {
    cwd: APP, stdio: ['ignore', 'pipe', 'inherit'],
    env: { ...process.env, PORT, COOKBOOK_USERS: 'dev@local:dev', COOKBOOK_SESSION_SECRET: 'test', REDIS_URL: '', AI_CHAT_KEY: 'never-pass-this-on',
      ASK: '1', ASK_PROVIDER: 'claude', ASK_CLAUDE_BIN: fake, ASK_TIMEOUT_MS: '1500', ASK_RPM: '50' },
  });
  let out = '';
  server.stdout.on('data', (d) => { out += d; });
  for (let i = 0; i < 80 && !out.includes('listening'); i++) await new Promise((r) => setTimeout(r, 100));
  assert.match(out, /listening on 127\.0\.0\.1/, 'a personal login must never answer another machine');
  const r = await fetch(`${BASE}/login`, { method: 'POST', redirect: 'manual', body: new URLSearchParams({ username: 'dev@local', password: 'dev' }) });
  cookie = r.headers.get('set-cookie').split(';')[0];
});
test.after(() => {
  server.kill();
  assert.ok(dir.startsWith(os.tmpdir() + path.sep));
  fs.rmSync(dir, { recursive: true });
});

test('each address serves its own document, and only to someone signed in', async () => {
  for (const [url, title] of [['/', 'AI-Native Engineering Cookbook'], ['/d/guide', 'The AI Development Guide'], ['/d/how-i-work', 'How I work'], ['/d/suggestions', 'Suggestions']]) {
    assert.match(await (await call(url)).text(), new RegExp(`<title>${title}`), url);
    assert.equal((await fetch(BASE + url, { redirect: 'manual' })).status, 302, `${url} without a session`);
  }
  assert.match(await (await call('/d/how-i-work')).text(), /__COOKBOOK_BASE__="\/d\/how-i-work"/);
  assert.equal((await call('/d/nothing-here')).status, 404);
});

test('on the owner\'s machine there is no login, and that holds for nobody else', async () => {
  const port = PORT + 1, env = { ...process.env, PORT: port, COOKBOOK_USERS: 'me@example.com:x', COOKBOOK_LOCAL: 'me@example.com',
    COOKBOOK_SESSION_SECRET: 'test', REDIS_URL: '', ASK_PROVIDER: 'claude', ASK_CLAUDE_BIN: fake };
  const own = spawn(process.execPath, ['server.js'], { cwd: APP, env, stdio: ['ignore', 'pipe', 'inherit'] });
  try {
    await new Promise((r) => own.stdout.on('data', (d) => String(d).includes('listening') && r()));
    // node:http, because fetch will not let a test set the Host header
    const get = (headers = {}, url = '/api/corpora', method = 'GET') => new Promise((ok, no) => require('node:http')
      .request({ host: '127.0.0.1', port, path: url, method, headers }, (r) => { r.resume(); ok({ status: r.statusCode, to: r.headers.location }); }).on('error', no).end());
    assert.equal((await get()).status, 200);
    assert.deepEqual(await get({}, '/'), { status: 302, to: '/d/guide' });
    assert.equal((await get({}, '/?cookbook')).status, 200);
    for (const [why, h] of Object.entries({
      'through a tunnel': { 'x-forwarded-for': '203.0.113.5' }, 'another host name': { host: 'evil.example' },
      'another website': { origin: 'https://evil.example' }, 'another website, no origin': { 'sec-fetch-site': 'cross-site' },
    })) assert.equal((await get(h)).status, 401, why);
  } finally { own.kill(); }
  assert.equal((await fetch(`${BASE}/api/corpora`)).status, 401, 'a host without COOKBOOK_LOCAL still asks');
});

test('a question is answered from the document being read, citing only headings it has', async () => {
  const { status, d } = await ask('/d/how-i-work', { question: 'What is the gate?' });
  assert.equal(status, 200);
  assert.deepEqual(d.headings.map((h) => h.href), ['#the-gate-ready-to-build']);
  assert.equal(d.usage.usd, 0.002);
  assert.match(lastCall().system, /Evaluation-Driven Systems/);
});

test('another document can be asked from here, and its links go there', async () => {
  const { d } = await ask('/d/how-i-work', { question: 'What is off?', corpus: 'doc:suggestions' });
  assert.deepEqual(d.headings.map((h) => h.href), ['/d/suggestions#5-connect-the-guards-that-are-off']);
  assert.equal((await ask('', { question: 'x', corpus: 'doc:nothing' })).status, 400);
});

test('the guide is one page: chapter headings keep their own ids, and repositories are not offered', async () => {
  const html = await (await call('/d/guide')).text();
  assert.match(html, /<h2[^>]*id="evaluation-driven-systems"/);
  assert.match(html, /<h3[^>]*id="evaluation-driven-systems--common-mistakes"/);
  const ids = new Set([...html.matchAll(/ id="([^"]+)"/g)].map((m) => m[1]));
  const main = html.slice(html.indexOf('<main>'), html.indexOf('</main>'));
  for (const [, to] of main.matchAll(/href="#([^"]+)"/g)) assert.ok(ids.has(to), `link to a missing heading: ${to}`);
  assert.ok(!/href="[^"#:]*\.md/.test(main), 'a link still points at a Markdown file');
  const { corpora } = await (await call('/d/guide/api/corpora')).json();
  assert.ok(!corpora.some((c) => c.id.startsWith('repo')), JSON.stringify(corpora));
  assert.equal((await ask('/d/guide', { question: 'x', corpus: 'repos' })).status, 400);
});

test('the model gets no tools, no settings and none of the app\'s secrets', async () => {
  await ask('', { question: 'hello', history: [{ q: 'first', a: 'reply' }] });
  const c = lastCall();
  assert.equal(c.a[c.a.indexOf('--tools') + 1], '');
  assert.ok(c.a.includes('--restricted') && c.a.includes('--strict-mcp-config') && c.a.includes('--max-budget-usd'));
  assert.ok(!c.env.some((k) => /SECRET|KEY|COOKBOOK|AI_CHAT/.test(k)), c.env.join(' '));
  assert.match(c.q, /Reader: first[\s\S]*You: reply[\s\S]*hello/);
});

test('a failed or silent model says so instead of hanging', async () => {
  assert.deepEqual(await ask('', { question: 'FAIL' }), { status: 502, d: { error: 'upstream' } });
  assert.deepEqual(await ask('', { question: 'HANG' }), { status: 502, d: { error: 'timeout' } });
});

test('the chat is off unless the host was started with ASK=1', async () => {
  const port = PORT - 1, base = `http://127.0.0.1:${port}`;
  const off = spawn(process.execPath, ['server.js'], {
    cwd: APP, stdio: ['ignore', 'pipe', 'inherit'],
    env: { ...process.env, PORT: port, COOKBOOK_USERS: 'dev@local:dev', COOKBOOK_SESSION_SECRET: 'test', REDIS_URL: '', ASK: '',
      ASK_PROVIDER: 'claude', ASK_CLAUDE_BIN: fake },
  });
  try {
    let out = '';
    off.stdout.on('data', (d) => { out += d; });
    for (let i = 0; i < 80 && !out.includes('listening'); i++) await new Promise((r) => setTimeout(r, 100));
    const login = await fetch(`${base}/login`, { method: 'POST', redirect: 'manual', body: new URLSearchParams({ username: 'dev@local', password: 'dev' }) });
    const headers = { cookie: login.headers.get('set-cookie').split(';')[0], 'content-type': 'application/json' };
    const r = await fetch(`${base}/api/ask`, { method: 'POST', headers, body: JSON.stringify({ question: 'What is the gate?' }) });
    assert.equal(r.status, 404);
    assert.deepEqual(await r.json(), { error: 'off' });
    assert.match(await (await fetch(`${base}/`, { headers })).text(), /window\.__ASK__=false/, 'the page must not offer the button');
  } finally { off.kill(); }
});
