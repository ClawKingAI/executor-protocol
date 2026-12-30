import { prepare, render } from './index.mjs';
import { task, report } from '../product-example.mjs';

const surface = {textContent: ''};
const messages = prepare(task);
if (messages.at(-1).content !== task) throw new Error('Command mismatch');
render(surface, report);
console.log(surface.textContent);
