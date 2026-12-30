import handler from './api/v1/[...route].mjs';
import {demo} from '../../proxy/demo.mjs';

await demo('Vercel Edge handler', async (env,init) => {
  Object.assign(process.env,env);
  const request = new Request('https://gateway.invalid/api/v1/chat/completions',init);
  const reply = await handler(request);
  return reply.text();
});
