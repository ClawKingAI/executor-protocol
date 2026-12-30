import {createServer} from 'node:http';
import {Readable} from 'node:stream';
import {pipeline} from 'node:stream/promises';
import {pathToFileURL} from 'node:url';
import {gateway} from './gateway.mjs';

export function createProxy(env) {
  const server = createServer(async (req, res) => {
    const abort = new AbortController();
    res.once('close', () => { if (!res.writableFinished) abort.abort(); });
    try {
      const request = new Request('http://127.0.0.1' + req.url, {
        method:req.method, headers:req.headers, signal:abort.signal,
        body:req.method === 'POST' ? Readable.toWeb(req) : undefined, duplex:'half'
      });
      const response = await gateway(request,env);
      res.writeHead(response.status,Object.fromEntries(response.headers));
      if (response.body) await pipeline(Readable.fromWeb(response.body),res);
      else res.end();
    } catch {
      if (res.headersSent) res.destroy();
      else res.writeHead(400).end();
    }
  });
  server.maxConnections = 32;
  server.headersTimeout = 15000;
  server.requestTimeout = 30000;
  server.setTimeout(120000, socket => socket.destroy());
  return server;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  createProxy(process.env).listen(Number(process.env.XP_PORT ?? 8787),'127.0.0.1');
}
