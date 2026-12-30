import {gateway} from '../../proxy/gateway.mjs';

export default {
  fetch(request, env) { return gateway(request, env); }
};
