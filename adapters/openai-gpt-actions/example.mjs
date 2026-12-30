import { randomBytes } from 'node:crypto';
import { actionServer, schema } from './action.mjs';
import { exercise, listen } from '../mcp/http.mjs';

if (process.argv[2] === '--serve') {
  listen(actionServer(process.env.XP_ACTION_KEY), 8787);
} else if (process.argv[2] === '--schema') {
  console.log(JSON.stringify(schema(process.env.XP_PUBLIC_ORIGIN), null, 2));
} else {
  const key = randomBytes(32).toString('hex');
  const result = await exercise(actionServer(key), '/lint', { text: 'Input missing.' },
    { authorization: 'Bearer ' + key });
  console.log('Done: Called the local Action endpoint.\nResult: ' + result.count +
    ' language matches.\nBlocked: None\nNeeded: None');
}
