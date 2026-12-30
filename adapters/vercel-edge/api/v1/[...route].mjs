import {gateway} from '../../../../proxy/gateway.mjs';

export const config = {runtime:'edge'};

export default function handler(request) {
  const url = new URL(request.url);
  url.pathname = url.pathname.replace(/^\/api\//, '/');
  return gateway(new Request(url,request),process.env);
}
