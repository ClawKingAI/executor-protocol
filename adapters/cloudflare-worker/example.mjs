import worker from './worker.mjs';
import {demo} from '../../proxy/demo.mjs';

await demo('Cloudflare Worker handler', async (env,init) => {
  const request = new Request('https://gateway.invalid/v1/chat/completions',init);
  const reply = await worker.fetch(request,env);
  return reply.text();
});
