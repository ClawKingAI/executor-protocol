import { smsMessage } from './index.mjs';
import { report } from '../product-example.mjs';

console.log(smsMessage('+12025550123', '+12025550124', report));
