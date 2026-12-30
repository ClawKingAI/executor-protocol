import { prepare, review } from '../product.mjs';

export function exposeReports(contextBridge) {
  contextBridge.exposeInMainWorld('executorProtocol', {prepare, review});
}
