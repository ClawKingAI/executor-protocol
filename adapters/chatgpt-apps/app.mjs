import { CURRENT, LEGACY, VERSION, SUPPORTED, failure, respond } from '../../mcp-server/protocol.mjs';
import { localServer, publicOrigin } from '../mcp/http.mjs';

export function connection(origin) {
  return {
    $schema: 'https://agent-plugins.org/schemas/1.0.0/mcp.schema.json',
    mcpServers: { executor: { type: 'streamable-http', url: publicOrigin(origin) + '/mcp' } }
  };
}

function decodeName(value) {
  if (!value?.startsWith('=?base64?') || !value.endsWith('?=')) return value;
  const encoded = value.slice(9, -2);
  const bytes = Buffer.from(encoded, 'base64');
  return bytes.toString('base64') === encoded ? bytes.toString('utf8') : null;
}
function validateHeaders(message, headers) {
  const transportVersion = headers['mcp-protocol-version'];
  const version = message?.params?._meta?.[VERSION];
  if (version === undefined && (!transportVersion || LEGACY.includes(transportVersion))) return true;
  if (!version || version !== transportVersion || headers['mcp-method'] !== message?.method) return false;
  const field = { 'tools/call': 'name', 'prompts/get': 'name', 'resources/read': 'uri' }[message.method];
  if (field && (!headers['mcp-name'] || decodeName(headers['mcp-name']) !== message.params[field])) return false;
  return !Object.keys(headers).some(header => header.startsWith('mcp-param-'));
}
function handle(message, headers) {
  const transportVersion = headers['mcp-protocol-version'];
  if (transportVersion && !SUPPORTED.includes(transportVersion))
    return { status: 400, body: failure(message?.id, -32022, 'Unsupported protocol version',
      { supported: SUPPORTED, requested: transportVersion }) };
  if (!validateHeaders(message, headers))
    return { status: 400, body: failure(message?.id, -32020, 'Header mismatch') };
  const body = respond(message, true);
  if (!body) return { status: 202 };
  if (transportVersion === CURRENT && body.error) {
    return { status: body.error.code === -32601 ? 404 : 400, body };
  }
  return { status: 200, body };
}
export function appServer() {
  return localServer('/mcp', handle);
}
