import {createProxy} from '../../proxy/node.mjs';
import {demo, local} from '../../proxy/demo.mjs';

await demo('Node', async (env,init) => {
  const proxy = createProxy(env);
  const url = await local(proxy);
  try {
    const reply = await fetch(url+'/v1/chat/completions',init);
    return await reply.text();
  } finally {
    proxy.closeAllConnections();
    proxy.close();
  }
});
