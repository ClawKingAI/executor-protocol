import { exposeReports } from './index.mjs';
import { report } from '../product-example.mjs';

exposeReports({exposeInMainWorld(name, methods) {
  if (name !== 'executorProtocol') throw new Error('Bridge name mismatch');
  console.log(methods.review(report));
}});
