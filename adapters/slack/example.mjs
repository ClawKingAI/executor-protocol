import { slackMessage } from './index.mjs';
import { report } from '../product-example.mjs';

console.log(slackMessage('C12345678', report));
