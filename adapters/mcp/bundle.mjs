import { copyFileSync, mkdtempSync, mkdirSync, readdirSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';

const sdk = new URL('../../packages/npm/', import.meta.url);

// Only distribute local modules. Never copy package caches or a caller's configuration.
export function copySdk(destination) {
  mkdirSync(destination, { recursive: true });
  for (const name of ['data.mjs', 'index.mjs', 'LICENSE'])
    copyFileSync(new URL(name, sdk), join(destination, name));
}

export function buildExample(label, build) {
  const supplied = process.argv[2];
  const temp = supplied ? null : mkdtempSync(join(tmpdir(), 'xp-example-'));
  const dir = supplied ? resolve(supplied) : join(temp, label);
  let count;
  try {
    mkdirSync(dir);
    build(dir);
    count = readdirSync(dir, { recursive: true, withFileTypes: true }).filter(f => f.isFile()).length;
  } finally {
    if (temp) rmSync(temp, { recursive: true, force: true });
  }
  const retention = temp ? 'Temporary copy removed after inspection.' : 'Created the specified directory.';
  console.log('Done: Built ' + label + '.\nResult: ' + count + ' files. ' + retention +
    '\nBlocked: None\nNeeded: None');
}
