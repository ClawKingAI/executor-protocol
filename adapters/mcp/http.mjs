import { createServer } from 'node:http';

export function publicOrigin(origin) {
  const url = new URL(origin);
  if (url.protocol !== 'https:' || url.username || url.password ||
      url.pathname !== '/' || url.search || url.hash || url.port)
    throw new Error('Supply a secure HTTPS origin without credentials, port, path, query or fragment.');
  return url.origin;
}

const limit = 262144;
function reply(res, status, body) {
  res.writeHead(status, { 'content-type': 'application/json', 'cache-control': 'no-store',
    'x-content-type-options': 'nosniff', ...(status === 405 ? { allow: 'POST' } : {}) });
  res.end(body === undefined ? undefined : JSON.stringify(body));
}

async function read(req) {
  const chunks = [];
  let size = 0;
  for await (const bytes of req.iterator({ destroyOnReturn: false })) {
    size += bytes.length;
    if (size > limit) return { status: 413, error: 'Request too large' };
    chunks.push(bytes);
  }
  try {
    return { data: JSON.parse(new TextDecoder('utf-8', { fatal: true }).decode(Buffer.concat(chunks))) };
  } catch {
    return { status: 400, error: 'Invalid JSON' };
  }
}

// One loopback listener per service. A public reverse proxy must set the upstream Host to loopback.
export function localServer(path, handler, authorize = () => true) {
  let remaining = 120;
  let reset = Date.now() + 60000;
  const server = createServer({ requestTimeout: 15000, headersTimeout: 10000 }, async (req, res) => {
    function reject(code, error) {
      req.resume();
      reply(res, code, { error });
    }
    try {
      if (Date.now() >= reset) { remaining = 120; reset = Date.now() + 60000; }
      if (--remaining < 0) return reject(429, 'Rate limit reached');
      const local = ['127.0.0.1', 'localhost'].map(host => host + ':' + req.socket.localPort);
      if (req.headers.origin || !local.includes(req.headers.host)) return reject(403, 'Access denied');
      if (req.url !== path) return reject(404, 'Unknown route');
      if (req.method !== 'POST') return reject(405, 'POST required');
      if (!authorize(req.headers)) return reject(401, 'Authentication required');
      if (req.headers['content-type']?.split(';')[0].trim().toLowerCase() !== 'application/json')
        return reject(415, 'JSON required');
      if (+req.headers['content-length'] > limit) return reject(413, 'Request too large');
      const parsed = await read(req);
      if (parsed.error) return reject(parsed.status, parsed.error);
      const { status, body } = handler(parsed.data, req.headers);
      reply(res, status, body);
    } catch {
      if (!res.headersSent && !res.destroyed) reject(500, 'Request processing failed');
    }
  });
  server.setTimeout(15000, socket => socket.destroy());
  return server;
}

export function listen(server, defaultPort) {
  const port = Number(process.env.PORT ?? defaultPort);
  if (!Number.isInteger(port) || port < 1 || port > 65535) throw new Error('Invalid port');
  server.listen(port, '127.0.0.1', () => console.error('Listening on 127.0.0.1:' + port));
}

export async function exercise(server, path, body, headers = {}) {
  await new Promise((resolve, reject) => server.once('error', reject).listen(0, '127.0.0.1', resolve));
  try {
    const response = await fetch('http://127.0.0.1:' + server.address().port + path, {
      method: 'POST', headers: {
        'content-type': 'application/json', accept: 'application/json, text/event-stream', ...headers
      }, body: JSON.stringify(body), signal: AbortSignal.timeout(4000)
    });
    if (!response.ok) throw new Error('Local HTTP response ' + response.status);
    return await response.json();
  } finally {
    server.close();
  }
}
