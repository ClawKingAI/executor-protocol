import { lint } from './sdk/index.mjs';
import { readReply, inspect } from './inspect.mjs';

const api = globalThis.browser ?? globalThis.chrome;
const summary = document.getElementById('summary');
const detail = document.getElementById('detail');
const monitor = document.getElementById('monitor');
let active = true;
let timer;
let generation = 0;

function display(status, description) {
  if (summary.textContent !== status) summary.textContent = status;
  if (detail.textContent !== description) detail.textContent = description;
}

async function refresh(cycle) {
  try {
    const [tab] = await api.tabs.query({ active: true, currentWindow: true });
    if (cycle !== generation) return;
    const [frame] = await api.scripting.executeScript({ target: { tabId: tab.id }, func: readReply });
    if (cycle !== generation) return;
    if (frame?.error || !frame?.result) throw new Error('Page unavailable');
    const result = inspect(frame.result, lint);
    display(result.count === null ? 'No text checked' : result.message, result.detail ?? result.message);
    timer = setTimeout(() => refresh(cycle), 900);
  } catch {
    if (cycle !== generation) return;
    display('No text checked', 'Page access or processing failed. Open a supported chat and retry.');
    active = false;
    monitor.textContent = 'Retry check';
    monitor.setAttribute('aria-pressed', 'false');
  }
}

monitor.addEventListener('click', () => {
  clearTimeout(timer);
  generation += 1;
  active = !active;
  monitor.setAttribute('aria-pressed', String(active));
  monitor.textContent = active ? 'Pause checks' : 'Resume checks';
  if (active) refresh(generation);
});
refresh(generation);
