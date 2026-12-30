import { appServer, connection } from './app.mjs';
import { exercise, listen } from '../mcp/http.mjs';

if (process.argv[2] === '--serve') {
  listen(appServer(), 8788);
} else if (process.argv[2] === '--connection') {
  console.log(JSON.stringify(connection(process.env.XP_PUBLIC_ORIGIN), null, 2));
} else {
  const body = await exercise(appServer(), '/mcp', {
    jsonrpc: '2.0', id: 1, method: 'tools/call',
    params: { name: 'lint_response', arguments: { text: 'Query returned 7 rows.' } }
  }, { 'mcp-protocol-version': '2025-11-25' });
  if (!body.result) throw new Error(body.error.message);
  console.log(body.result.content[0].text);
}
