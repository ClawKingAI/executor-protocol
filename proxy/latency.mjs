// Include decoding, event parsing, text classification and comment generation.
import {performance} from 'node:perf_hooks';
import {Events} from './events.mjs';

const encoder = new TextEncoder();
const make = text => encoder.encode('data: '+JSON.stringify({choices:[{index:0,delta:{content:text}}]})+'\n\n');
const chunks = ['Count: 4. ', 'Files checked. ', 'No changes. ', 'Evidence: 17 lines. '].map(make);
const parser = new Events('chat');
const times = [];
for (let i=0; i<2200; i++) {
  const chunk = chunks[i % chunks.length];
  const start = performance.now();
  const frame = parser.push(chunk);
  const duration = performance.now()-start;
  if (!frame.startsWith('data: ')) throw Error('Unexpected frame');
  if (i>=200) times.push(duration);
}
parser.push(make('Great '));
if (!parser.push(make('question!')).startsWith(': xp-flag ')) throw Error('Missing flag');
parser.push(encoder.encode('data: [DONE]\n\n'));
parser.finish();
times.sort((a,b)=>a-b);
console.log(JSON.stringify({
  runtime:process.version,events:times.length,unit:'ms/event',
  median:times[999],p95:times[1899],max:times.at(-1)
}));
