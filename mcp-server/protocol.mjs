// Resolve the release dependency or the sibling package in a source checkout.
function sdkPath() {
  try {
    return import.meta.resolve('executor-protocol');
  } catch (error) {
    if (error.code !== 'ERR_MODULE_NOT_FOUND') throw error;
    return new URL('../packages/npm/index.mjs', import.meta.url).href;
  }
}
const { lint, CORE, NANO } = await import(sdkPath());
export const CURRENT = '2026-07-28';
export const LEGACY = ['2025-11-25', '2025-06-18', '2025-03-26', '2024-11-05'];
export const VERSION = 'io.modelcontextprotocol/protocolVersion';
export const SUPPORTED = [CURRENT, ...LEGACY];
const serverInfo = { name: 'executor-protocol-mcp', version: '0.1.0' };
const capabilities = { tools: {}, resources: {}, prompts: {} };
const resource = { name: 'rules', uri: 'executor://rules', mimeType: 'text/markdown' };
const template = {
  name: 'executor', description: 'Place a command after the four-line reporting rules.',
  arguments: [{ name: 'command', description: 'Operator instruction', required: true }]
};
export const inputSchema = {
  type: 'object', properties: { text: { type: 'string', minLength: 1, maxLength: 32768 } },
  additionalProperties: false, required: ['text']
};
export const outputSchema = {
  type: 'object', properties: { flagged: { type: 'boolean' }, count: { type: 'integer', minimum: 0 } },
  additionalProperties: false, required: ['flagged', 'count']
};
const tool = {
  name: 'lint_response', title: 'Check response language',
  description: 'Check one proposed assistant reply for simulated feelings or filler. Return counts only.',
  inputSchema, outputSchema,
  annotations: { readOnlyHint: true, destructiveHint: false, openWorldHint: false, idempotentHint: true }
};
export const isRecord = obj => Boolean(obj) && typeof obj === 'object' && !Array.isArray(obj);
const single = (args, key) => isRecord(args) && Object.keys(args).length === 1 &&
  typeof args[key] === 'string' && args[key].trim() !== '' && [...args[key]].length <= 32768;
export const failure = (id, code, message, data) => ({
  jsonrpc: '2.0', ...(id === undefined ? {} : { id }),
  error: { code, message, ...(data !== undefined ? { data } : {}) }
});
export function score(args) {
  if (!single(args, 'text')) return null;
  const count = lint(args.text).length;
  return { flagged: count > 0, count };
}
function evaluate(args) {
  const result = score(args);
  if (!result) return null;
  const text = [
    'Done: Checked one reply.',
    'Result: ' + result.count + ' language matches. Factual claims remain unchecked.',
    'Blocked: None',
    'Needed: None'
  ].join('\n');
  return { content: [{ type: 'text', text }], structuredContent: result, isError: false };
}

function content(method, params) {
  switch (method) {
    case 'ping': return {};
    case 'server/discover': return { supportedVersions: SUPPORTED, capabilities };
    case 'tools/list': return { tools: [tool] };
    case 'tools/call': return params.name === tool.name ? evaluate(params.arguments) : null;
    case 'resources/list': return { resources: [resource] };
    case 'resources/templates/list': return { resourceTemplates: [] };
    case 'resources/read':
      if (params.uri !== resource.uri) return null;
      return { contents: [{ uri: resource.uri, mimeType: resource.mimeType, text: CORE.trim() }] };
    case 'prompts/list': return { prompts: [template] };
    case 'prompts/get':
      if (params.name !== template.name || !single(params.arguments, 'command')) return null;
      return { messages: [NANO.trim(), params.arguments.command].map(text =>
        ({ role: 'user', content: { type: 'text', text } })) };
    default: return undefined;
  }
}

function initialize(id, params) {
  const { protocolVersion, capabilities: client, clientInfo } = params;
  if (typeof protocolVersion !== 'string' || !isRecord(client) ||
      !isRecord(clientInfo) || typeof clientInfo.name !== 'string' ||
      typeof clientInfo.version !== 'string') return failure(id, -32602, 'Invalid initialization');
  const version = LEGACY.includes(protocolVersion) ? protocolVersion : LEGACY[0];
  return { jsonrpc: '2.0', id, result: { protocolVersion: version, serverInfo, capabilities } };
}

function modernError(meta, id) {
  if (typeof meta?.[VERSION] !== 'string') return failure(id, -32602, 'Missing protocol version');
  if (meta[VERSION] !== CURRENT) return failure(id, -32022, 'Unsupported protocol version',
    { requested: meta[VERSION], supported: SUPPORTED });
  if (!isRecord(meta['io.modelcontextprotocol/clientCapabilities']))
    return failure(id, -32602, 'Missing client capabilities');
}

// Stateless HTTP callers supply their version per request. Only legacy stdio tracks the handshake.
export function respond(message, legacyReady = false) {
  if (!isRecord(message) || message.jsonrpc !== '2.0' || typeof message.method !== 'string')
    return failure(undefined, -32600, 'Invalid request');
  const { id, method, params = {} } = message;
  if (id === undefined) return null;
  if (!Number.isSafeInteger(id) && typeof id !== 'string')
    return failure(undefined, -32600, 'Invalid request id');
  if (!isRecord(params) || (params._meta !== undefined && !isRecord(params._meta)))
    return failure(id, -32602, 'Invalid parameters');
  if (method === 'initialize') return initialize(id, params);
  const modern = params._meta?.[VERSION] !== undefined || method === 'server/discover';
  if (modern) {
    const error = modernError(params._meta, id);
    if (error) return error;
  } else if (!legacyReady && method !== 'ping') return failure(id, -32600, 'Initialize first');
  try {
    const value = content(method, params);
    if (value === undefined) return failure(id, -32601, 'Method not found');
    if (!value && !modern && method === 'resources/read')
      return failure(id, -32002, 'Resource not found');
    if (!value) return failure(id, -32602, 'Invalid request parameters');
    const cacheable = method.endsWith('/list') || method === 'server/discover' || method === 'resources/read';
    const hints = cacheable ? { ttlMs: 60000, cacheScope: 'public' } : {};
    const result = modern ? { ...value, ...hints, resultType: 'complete',
      _meta: { 'io.modelcontextprotocol/serverInfo': serverInfo } } : value;
    return { jsonrpc: '2.0', id, result };
  } catch {
    return failure(id, -32603, 'Response processing failed');
  }
}
