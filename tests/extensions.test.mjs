import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';
import test from 'node:test';
import { randomBytes } from 'node:crypto';

const root = new URL('../', import.meta.url);
const read = name => readFileSync(new URL(name, root), 'utf8').trim();
const json = name => JSON.parse(read(name));
const rpc = (id, method, params = {}) => ({ jsonrpc: '2.0', id, method, params });
const init = rpc(1, 'initialize', {
  protocolVersion: '2025-11-25', capabilities: {}, clientInfo: { name: 'test', version: '1' }
});
const initialized = { jsonrpc: '2.0', method: 'notifications/initialized' };
const tool = text => ({ name: 'lint_response', arguments: { text } });
const modern = {
  'io.modelcontextprotocol/protocolVersion': '2026-07-28',
  'io.modelcontextprotocol/clientCapabilities': {}
};
const dirty = 'Happy to help! File verified.';
const clean = 'File verified.';

function temporary(t) {
  const dir = mkdtempSync(join(tmpdir(), 'xp-'));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  return join(dir, 'bundle');
}
function execute(name, args = [], input) {
  const { status, stderr, stdout } = spawnSync(process.execPath, [name, ...args], {
    cwd: root, encoding: 'utf8', input, timeout: 10000
  });
  assert.equal(status, 0, stderr || name);
  return stdout.trim();
}
function exchange(messages, file = 'mcp-server/stdio.mjs') {
  const data = messages.map(m => typeof m === 'string' ? m : JSON.stringify(m)).join('\n');
  return execute(file, [], data + '\n').split('\n').map(line => JSON.parse(line));
}
test('MCP stdio handshake, lint, exact rules, prompt and no notification response', () => {
  const results = exchange([
    init, initialized, rpc(2, 'tools/list'), rpc(3, 'tools/call', tool(dirty)),
    rpc(4, 'tools/call', tool(clean)), rpc(5, 'resources/list'),
    rpc(6, 'resources/read', { uri: 'executor://rules' }), rpc(7, 'prompts/list'),
    rpc(8, 'prompts/get', { name: 'executor', arguments: { command: 'List the items.' } }),
    rpc(9, 'ping'), rpc(10, 'resources/templates/list')
  ]);
  assert.deepEqual(results.map(r => r.id), [1,2,3,4,5,6,7,8,9,10]);
  const [hello, list, bad, good, resources, body, prompts, prompt, ping, templates] =
    results.map(r => r.result);
  assert.equal(hello.protocolVersion, '2025-11-25');
  assert.equal(hello.serverInfo.name, 'executor-protocol-mcp');
  assert.deepEqual(Object.keys(hello.capabilities).sort(), ['prompts', 'resources', 'tools']);
  assert.equal(list.tools[0].name, 'lint_response');
  assert.equal(list.tools[0].annotations.readOnlyHint, true);
  assert.equal(bad.structuredContent.flagged, true);
  assert.ok(bad.structuredContent.count > 0);
  assert.equal(JSON.stringify(bad).includes(dirty), false);
  assert.match(bad.content[0].text, /^Done: .+\nResult: .+\nBlocked: None\nNeeded: None$/);
  assert.equal(good.structuredContent.flagged, false);
  assert.equal(resources.resources[0].name, 'rules');
  assert.equal(body.contents[0].text, read('rules/core.md'));
  assert.equal(prompts.prompts[0].arguments[0].required, true);
  assert.equal(prompt.messages[0].content.text, read('rules/nano.md'));
  assert.equal(prompt.messages[1].content.text, 'List the items.');
  assert.deepEqual(ping, {});
  assert.deepEqual(templates.resourceTemplates, []);
});
test('MCP modern discovery, metadata and protocol mismatch', () => {
  const [hello, linted, missing, future, noVersion] = exchange([
    rpc(1, 'server/discover', { _meta: modern }),
    rpc(2, 'tools/call', { ...tool(dirty), _meta: modern }),
    rpc(3, 'tools/list', { _meta: { 'io.modelcontextprotocol/protocolVersion': '2026-07-28' } }),
    rpc(4, 'tools/list', { _meta: { ...modern, 'io.modelcontextprotocol/protocolVersion': '2099-01-01' } }),
    rpc(5, 'server/discover')
  ]);
  assert.ok(hello.result.supportedVersions.includes('2026-07-28'));
  assert.equal(linted.result.resultType, 'complete');
  assert.equal(linted.result.structuredContent.flagged, true);
  assert.equal(missing.error.code, -32602);
  assert.equal(future.error.code, -32022);
  assert.equal(noVersion.error.code, -32602);
});
test('Modern discovery, lists and public rules advertise cache scope and freshness', () => {
  const methods = ['server/discover','tools/list','resources/list','resources/read',
    'prompts/list','resources/templates/list'];
  const replies = exchange(methods.map((name, i) => rpc(i, name, {
    _meta: modern, ...(name === 'resources/read' ? { uri: 'executor://rules' } : {})
  })));
  for (const { result } of replies) {
    assert.equal(result.cacheScope, 'public');
    assert.ok(Number.isInteger(result.ttlMs) && result.ttlMs >= 0);
  }
});
test('MCP rejects malformed and oversized messages, recovers without echoing input', () => {
  const replies = exchange([
    '{', null, rpc(0, 'tools/list'), init, initialized, rpc(2, 'invalid'),
    rpc(3, 'tools/call', { name: 'other' }), rpc(4, 'tools/call', tool(0)),
    rpc(5, 'tools/call', tool('x'.repeat(32769))),
    rpc(6, 'resources/read', { uri: 'file:///private' }),
    rpc(7, 'prompts/get', { name: 'executor', arguments: { command: '' } }),
    'x'.repeat(300000), rpc(8, 'ping')
  ]);
  assert.deepEqual(replies.map(r => r.error?.code), [
    -32700, -32600, -32600, undefined, -32601, -32602, -32602,
    -32602, -32002, -32602, -32600, undefined
  ]);
  assert.equal(replies.at(-1).id, 8);
});
test('Registry ownership metadata, dependency and command match package', () => {
  const pkg = json('mcp-server/package.json');
  const server = json('mcp-server/server.json');
  assert.equal(pkg.bin[pkg.name], './stdio.mjs');
  assert.equal(server.name, pkg.mcpName);
  assert.equal(server.version, pkg.version);
  assert.equal(server.packages[0].identifier, pkg.name);
  assert.equal(server.packages[0].version, pkg.version);
  assert.equal(pkg.dependencies['executor-protocol'], json('packages/npm/package.json').version);
});

async function start(t, server) {
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  t.after(() => server.close());
  const address = 'http://127.0.0.1:' + server.address().port;
  return (path, body, headers = {}) => fetch(address + path, {
    method: 'POST', body: JSON.stringify(body),
    headers: { 'content-type': 'application/json', accept: 'application/json, text/event-stream', ...headers }
  });
}
test('GPT Actions authenticates the exact legacy OpenAPI request and rejects extra data', async t => {
  const { actionServer, schema } = await import('../adapters/openai-gpt-actions/action.mjs');
  assert.throws(() => actionServer(''));
  assert.throws(() => schema('http://service.test'));
  assert.throws(() => schema('https://a:b@service.test'));
  const ov = schema('https://service.test');
  assert.equal(ov.paths['/lint'].post.operationId, 'lint_response');
  assert.deepEqual(ov.security, [{ bearerAuth: [] }]);
  const key = randomBytes(32).toString('hex');
  const send = await start(t, actionServer(key));
  const auth = { authorization: 'Bearer ' + key };
  assert.equal((await send('/lint', {})).status, 401);
  assert.equal((await send('/lint', {}, { authorization: 'Bearer x' })).status, 401);
  assert.equal((await send('/lint', {}, { ...auth, origin: 'https://other.test' })).status, 403);
  assert.equal((await send('/lint', { text: clean, token: 'extra' }, auth)).status, 400);
  assert.equal((await send('/lint', { text: 'x'.repeat(270000) }, auth)).status, 413);
  assert.equal((await send('/lint', { text: clean }, auth)).status, 200);
  const result = await send('/lint', { text: dirty }, auth);
  assert.equal(result.headers.get('cache-control'), 'no-store');
  assert.equal((await result.json()).flagged, true);
});
test('ChatGPT plugin serves legacy and modern MCP over local HTTP and validates headers', async t => {
  const { appServer, connection } = await import('../adapters/chatgpt-apps/app.mjs');
  assert.throws(() => connection('http://service.test'));
  const endpoint = connection('https://service.test');
  assert.equal(endpoint.mcpServers.executor.type, 'streamable-http');
  assert.equal(endpoint.mcpServers.executor.url, 'https://service.test/mcp');
  const send = await start(t, appServer());
  assert.equal((await send('/other', init)).status, 404);
  assert.equal((await send('/mcp', init, { origin: 'https://other.test' })).status, 403);
  assert.equal((await send('/mcp', init, { 'content-type': 'text/plain' })).status, 415);
  assert.equal((await send('/mcp', init)).status, 200);
  assert.equal((await send('/mcp', initialized)).status, 202);
  const list = await send('/mcp', rpc(3, 'tools/list'));
  assert.equal((await list.json()).result.tools[0].annotations.openWorldHint, false);
  const headers = { 'mcp-protocol-version': '2026-07-28', 'mcp-method': 'tools/call', 'mcp-name': 'lint_response' };
  const msg = rpc(4, 'tools/call', { ...tool(dirty), _meta: modern });
  assert.equal((await send('/mcp', msg)).status, 400);
  const wrong = await send('/mcp', msg, { ...headers, 'mcp-name': 'different' });
  assert.equal((await wrong.json()).error.code, -32020);
  const badVersion = await send('/mcp', msg, { ...headers, 'mcp-protocol-version': '2099-01-01' });
  assert.equal((await badVersion.json()).error.code, -32022);
  const missing = await send('/mcp', rpc(8, 'missing', { _meta: modern }), {
    'mcp-method': 'missing', 'mcp-protocol-version': '2026-07-28'
  });
  assert.equal(missing.status, 404);
  const sentinel = '=?base64?' + Buffer.from('lint_response').toString('base64') + '?=';
  const encoded = await send('/mcp', msg, { ...headers, 'mcp-name': sentinel });
  assert.equal(encoded.status, 200);
  const ok = await send('/mcp', msg, headers);
  assert.equal((await ok.json()).result.structuredContent.flagged, true);
});
test('Gemini CLI copies portable context and resolves extensionPath to a running MCP tool', t => {
  const dir = temporary(t);
  execute('adapters/gemini-extensions/example.mjs', [dir]);
  const manifest = JSON.parse(readFileSync(join(dir, 'gemini-extension.json')));
  assert.equal(readFileSync(join(dir, manifest.contextFileName), 'utf8').trim(), read('rules/nano.md'));
  const server = manifest.mcpServers.executor;
  assert.equal(server.command, 'node');
  const path = server.args[0].replace('${extensionPath}', dir);
  const result = exchange([init, initialized, rpc(2, 'tools/call', tool(dirty))], path);
  assert.equal(result[1].result.structuredContent.flagged, true);
});

for (const platform of ['chrome','firefox','safari']) {
  test(platform + ' package requests access only on demand and lints streamed replies', async t => {
    const dir = temporary(t);
    execute('adapters/' + platform + '/example.mjs', [dir]);
    const manifest = JSON.parse(readFileSync(join(dir, 'manifest.json')));
    assert.deepEqual(manifest.permissions, ['activeTab', 'scripting']);
    assert.equal(Boolean(manifest.host_permissions || manifest.content_scripts), false);
    assert.match(readFileSync(join(dir, manifest.action.default_popup), 'utf8'), /popup.mjs/);
    const { inspect, readReply } = await import(pathToFileURL(join(dir, 'inspect.mjs')));
    const { lint } = await import(pathToFileURL(join(dir, 'sdk/index.mjs')));
    const reply = { innerText: 'Happy to', closest: () => null, getClientRects: () => [1] };
    const doc = { getSelection: () => '', querySelectorAll: () => [reply] };
    assert.equal(inspect(readReply(doc), lint).count, 0);
    assert.ok(inspect(readReply({ ...doc, querySelectorAll: () => [{...reply, innerText: dirty}] }), lint).count > 0);
    const checked = inspect(readReply({ ...doc, getSelection: () => dirty }), lint);
    assert.ok(checked.count > 0);
    assert.match(checked.detail, /filler/i);
    assert.equal(checked.detail.includes(dirty), false);
    const input = { matches: () => true };
    assert.equal(inspect(readReply({ ...doc, activeElement: input, getSelection: () => dirty }), lint).count, null);
    const hidden = { ...reply, checkVisibility: () => false };
    assert.equal(inspect(readReply({ ...doc, querySelectorAll: () => [hidden] }), lint).count, null);
    assert.equal(inspect(readReply({ ...doc, querySelectorAll: () => [] }), lint).count, null);
    assert.equal(inspect(readReply({ ...doc, getSelection: () => 'x'.repeat(33000) }), lint).count, null);
    assert.equal(inspect(readReply({ ...doc, querySelectorAll: () => [{...reply, closest: () => ({})}] }), lint).count, null);
  });
}
for (const slug of ['mcp', 'openai-gpt-actions', 'chatgpt-apps', 'gemini-extensions', 'chrome', 'firefox', 'safari']) {
  test('Example executes offline: ' + slug, () => {
    assert.match(execute('adapters/' + slug + '/example.mjs'), /^Done: .+\nResult: .+\nBlocked: None\nNeeded: None$/);
  });
}

test('Local MCP client configuration uses an executable and the existing stdio file', () => {
  const { executor } = JSON.parse(execute('adapters/mcp/example.mjs', ['--config'])).mcpServers;
  assert.equal(executor.command, process.execPath);
  assert.equal(pathToFileURL(executor.args[0]).href, new URL('mcp-server/stdio.mjs', root).href);
});

test('HTTP listeners reject unknown host, browser origin, malformed JSON and excess requests', async t => {
  const { appServer } = await import('../adapters/chatgpt-apps/app.mjs');
  const server = appServer();
  const send = await start(t, server);
  const address = 'http://127.0.0.1:' + server.address().port + '/mcp';
  assert.equal((await fetch(address)).status, 405);
  const invalid = await fetch(address, { method: 'POST', body: '{', headers: { 'content-type': 'application/json' } });
  assert.equal(invalid.status, 400);
  assert.equal((await send('/mcp', init, { origin: 'null' })).status, 403);
  const { request } = await import('node:http');
  const refused = await new Promise((resolve, reject) => {
    const req = request(address, { method: 'POST', headers: { host: 'other.test' } }, res => {
      res.resume();
      resolve(res.statusCode);
    });
    req.on('error', reject);
    req.end('{}');
  });
  assert.equal(refused, 403);
  for (let i = 0; i < 116; i++) {
    const reply = await send('/mcp', initialized);
    assert.equal(reply.status, 202);
  }
  assert.equal((await send('/mcp', initialized)).status, 429);
});
