"""One call to a model, for the scripts in this folder.

cookbook §2 (the cheapest model that passes) · status: Adopting · purpose: Lets the corpus scripts use the owner's Claude login or an Azure OpenAI key

The same choice as app/model.js: ASK_PROVIDER is claude (the Claude Code command, the
owner's login) or azure (AI_CHAT_* keys). Unset means azure where its key is present.
"""
import json
import os
import subprocess
import tempfile
import urllib.request

ENDPOINT = os.environ.get('AI_CHAT_BULK_ENDPOINT') or os.environ.get('AI_CHAT_ENDPOINT', '')
KEY = os.environ.get('AI_CHAT_BULK_KEY') or os.environ.get('AI_CHAT_KEY', '')
MODEL = os.environ.get('AI_CHAT_BULK_MODEL', 'gpt-5-mini')
API = os.environ.get('AI_CHAT_API_VERSION', '2024-12-01-preview')
PROVIDER = os.environ.get('ASK_PROVIDER') or ('azure' if ENDPOINT and KEY else '')
READY = PROVIDER == 'claude' or (PROVIDER == 'azure' and bool(ENDPOINT and KEY))
PASS_ENV = ('HOME', 'PATH', 'LANG', 'LC_ALL', 'TMPDIR', 'USER', 'CLAUDE_CONFIG_DIR')


def ask(system, user, schema):
    """(the answer as a dict, {'prompt_tokens', 'completion_tokens', 'usd'})"""
    return _claude(system, user, schema) if PROVIDER == 'claude' else _azure(system, user)


def _claude(system, user, schema):
    with tempfile.TemporaryDirectory(prefix='corpus-ask-') as work:
        prompt = os.path.join(work, 'system.txt')
        with open(prompt, 'w', encoding='utf-8') as fh:
            fh.write(system)
        r = subprocess.run(
            ['claude', '-p', '--restricted', '--strict-mcp-config', '--no-session-persistence', '--tools', '',
             '--system-prompt-file', prompt, '--model', os.environ.get('ASK_CLAUDE_MODEL', 'haiku'), '--effort', 'low',
             '--output-format', 'json', '--json-schema', json.dumps(schema), '--max-budget-usd', '0.5'],
            input=user, cwd=work, capture_output=True, text=True, timeout=300,
            env={'DISABLE_AUTOUPDATER': '1', **{k: os.environ[k] for k in PASS_ENV if k in os.environ}})
    try:
        d = json.loads(r.stdout)
    except ValueError:
        raise RuntimeError(f'claude exited {r.returncode}: {(r.stderr or r.stdout)[:200]}')
    if d.get('is_error') or d.get('structured_output') is None:
        raise RuntimeError(f"claude {d.get('subtype')}: {str(d.get('result'))[:200]}")
    u = d.get('usage', {})
    return d['structured_output'], {
        'prompt_tokens': sum(u.get(k) or 0 for k in ('input_tokens', 'cache_creation_input_tokens', 'cache_read_input_tokens')),
        'completion_tokens': u.get('output_tokens') or 0, 'usd': d.get('total_cost_usd') or 0}


def _azure(system, user):
    body = json.dumps({
        'messages': [{'role': 'system', 'content': system}, {'role': 'user', 'content': user}],
        'max_completion_tokens': 4000, 'reasoning_effort': 'low', 'response_format': {'type': 'json_object'},
    }).encode()
    req = urllib.request.Request(f'{ENDPOINT}/openai/deployments/{MODEL}/chat/completions?api-version={API}',
                                 data=body, headers={'api-key': KEY, 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=300) as r:
        d = json.loads(r.read())
    u = d.get('usage', {})
    i, o = u.get('prompt_tokens', 0), u.get('completion_tokens', 0)
    return json.loads(d['choices'][0]['message']['content']), {
        'prompt_tokens': i, 'completion_tokens': o, 'usd': (i * 0.45 + o * 3.6) / 1e6}
