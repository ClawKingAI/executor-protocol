import { review } from '../product.mjs';

export { review, prepare } from '../product.mjs';
export { lint, inject, NANO } from '../../packages/npm/index.mjs';

export function render(element, text) {
  element.textContent = '';
  element.textContent = review(text);
}
