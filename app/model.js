// How the app reaches a model. cookbook §2 (route by need, cheapest that passes) · §9.1 · status: Adopting · purpose: One call for every question, through the owner's Claude login or an Azure OpenAI key
//
// Two ways, and everything above this file is the same for both:
//   claude  The Claude Code command on this machine, under the owner's own login. No key.
//           For one person on their own machine: the server then listens on 127.0.0.1 only,
//           because anyone who could reach it would be spending the owner's plan.
//   azure   Azure OpenAI with AI_CHAT_* keys. The choice for a host other people use.
// ASK_PROVIDER picks one. Unset: azure where its key is present, otherwise none, because a
// personal login is used on purpose and never as a fallback.
const { spawn } = require('child_process');
const crypto = require('crypto');
const fs = require('fs');
const os = require('os');
const path = require('path');

const AZURE = {
  endpoint: process.env.AI_CHAT_BULK_ENDPOINT || process.env.AI_CHAT_ENDPOINT || '',
  key: process.env.AI_CHAT_BULK_KEY || process.env.AI_CHAT_KEY || '',
  model: process.env.AI_CHAT_BULK_MODEL || process.env.AI_CHAT_MODEL || 'gpt-5-mini',
  version: process.env.AI_CHAT_API_VERSION || '2024-12-01-preview',
};
const CLAUDE_BIN = process.env.ASK_CLAUDE_BIN || 'claude';
// Haiku, measured 2026-12-17 on the whole cookbook: about 8 s, 1.4 cents for the first
// question and 0.2 for the next (Sonnet: 7 s, 27 cents and 1.7).
const CLAUDE_MODEL = process.env.ASK_CLAUDE_MODEL || 'haiku';
const CLAUDE_BUDGET_USD = Number(process.env.ASK_BUDGET_USD || 0.5);
const TIMEOUT_MS = Number(process.env.ASK_TIMEOUT_MS || 90000);

const azureReady = !!(AZURE.endpoint && AZURE.key);
const provider = process.env.ASK_PROVIDER || (azureReady ? 'azure' : '');
if (provider && !['azure', 'claude'].includes(provider)) throw new Error(`ASK_PROVIDER must be azure or claude, not "${provider}"`);

class ModelError extends Error {
  constructor(code, message) { super(message); this.code = code; }
}

// The instructions and the document are too long for a command line, so they go in a file.
// One folder per server run, made here and removed on exit; nothing else is ever deleted.
let promptDir = null;
function promptFile(system) {
  if (!promptDir) {
    promptDir = fs.mkdtempSync(path.join(os.tmpdir(), 'workbook-ask-'));
    process.on('exit', () => fs.rmSync(promptDir, { recursive: true }));
    for (const sig of ['SIGINT', 'SIGTERM']) process.once(sig, () => process.exit(0));
  }
  const file = path.join(promptDir, crypto.createHash('sha256').update(system).digest('hex').slice(0, 24) + '.txt');
  if (!fs.existsSync(file)) fs.writeFileSync(file, system, { mode: 0o600 });
  return file;
}

// Only what the command needs to run and find its login. No key of this app goes with it.
function claudeEnv() {
  const out = { DISABLE_AUTOUPDATER: '1' };
  for (const k of ['HOME', 'PATH', 'LANG', 'LC_ALL', 'TMPDIR', 'USER', 'CLAUDE_CONFIG_DIR']) if (process.env[k]) out[k] = process.env[k];
  return out;
}

function askClaude({ system, history, question, schema }) {
  const thread = history.map((t) => `${t.role === 'user' ? 'Reader' : 'You'}: ${t.content}`).join('\n\n');
  const prompt = thread ? `The conversation so far:\n\n${thread}\n\nThe reader now asks:\n${question}` : question;
  const file = promptFile(system);
  const args = [
    '-p', '--restricted', '--strict-mcp-config', '--no-session-persistence',
    '--tools', '',                       // it answers from the text it is given: no files, no web, no commands
    '--system-prompt-file', file, '--model', CLAUDE_MODEL, '--effort', 'low',
    '--output-format', 'json', '--json-schema', JSON.stringify(schema),
    '--max-budget-usd', String(CLAUDE_BUDGET_USD),
  ];
  return new Promise((resolve, reject) => {
    const child = spawn(CLAUDE_BIN, args, { cwd: promptDir, env: claudeEnv(), stdio: ['pipe', 'pipe', 'pipe'] });
    let out = '', err = '', late = false;
    const timer = setTimeout(() => { late = true; child.kill('SIGKILL'); }, TIMEOUT_MS);
    child.on('error', (e) => { clearTimeout(timer); reject(new ModelError('not_configured', e.code === 'ENOENT' ? `the "${CLAUDE_BIN}" command was not found` : e.message)); });
    child.stdout.on('data', (d) => { out += d; });
    child.stderr.on('data', (d) => { err += d; });
    child.stdin.on('error', () => {});   // the command may stop before reading; its exit says why
    child.on('close', (code) => {
      clearTimeout(timer);
      if (late) return reject(new ModelError('timeout', `no answer after ${Math.round(TIMEOUT_MS / 1000)} s`));
      let d;
      try { d = JSON.parse(out); } catch { return reject(new ModelError('upstream', `claude exited ${code}: ${(err || out).slice(0, 300)}`)); }
      if (d.is_error || d.subtype !== 'success' || !d.structured_output) {
        return reject(new ModelError('upstream', `claude ${d.subtype}: ${String(d.result || '').slice(0, 300)}`));
      }
      const u = d.usage || {};
      resolve({
        out: d.structured_output,
        usage: {
          prompt_tokens: (u.input_tokens || 0) + (u.cache_creation_input_tokens || 0) + (u.cache_read_input_tokens || 0),
          completion_tokens: u.output_tokens || 0,
          usd: typeof d.total_cost_usd === 'number' ? d.total_cost_usd : null,
        },
      });
    });
    child.stdin.end(prompt);
  });
}

async function askAzure({ system, history, question }) {
  let r, data;
  try {
    r = await fetch(`${AZURE.endpoint}/openai/deployments/${AZURE.model}/chat/completions?api-version=${AZURE.version}`, {
      method: 'POST',
      headers: { 'api-key': AZURE.key, 'Content-Type': 'application/json' },
      // Effort pinned low on purpose. §2 measured a 10x completion-token cut from this on
      // the cheap tier, and this task is retrieval and quotation, not reasoning.
      body: JSON.stringify({
        messages: [{ role: 'system', content: system }, ...history, { role: 'user', content: question }],
        max_completion_tokens: 1200,
        reasoning_effort: 'low',
        response_format: { type: 'json_object' },
      }),
      signal: AbortSignal.timeout(60000),
    });
    data = await r.json();
  } catch (e) {
    throw new ModelError(e.name === 'TimeoutError' ? 'timeout' : 'ask_failed', e.message);
  }
  if (!r.ok) throw new ModelError('upstream', `${r.status} ${JSON.stringify(data).slice(0, 300)}`);
  let out;
  try { out = JSON.parse(data.choices[0].message.content); } catch { throw new ModelError('unparseable', 'the answer was not JSON'); }
  const u = data.usage || {};
  const usd = ((u.prompt_tokens || 0) * 0.45 + (u.completion_tokens || 0) * 3.6) / 1e6;
  return { out, usage: { prompt_tokens: u.prompt_tokens || 0, completion_tokens: u.completion_tokens || 0, usd } };
}

module.exports = {
  ModelError,
  provider,
  ready: provider === 'claude' || (provider === 'azure' && azureReady),
  // a personal login never answers for another machine
  host: provider === 'claude' ? '127.0.0.1' : undefined,
  ask: (req) => (provider === 'claude' ? askClaude(req) : askAzure(req)),
};
