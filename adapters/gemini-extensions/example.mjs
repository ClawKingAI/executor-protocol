import { copyFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';
import { buildExample, copySdk } from '../mcp/bundle.mjs';

buildExample('Gemini CLI extension', directory => {
  const root = new URL('../../', import.meta.url);
  copyFileSync(new URL('gemini-extension.json', import.meta.url), join(directory, 'gemini-extension.json'));
  copyFileSync(new URL('rules/nano.md', root), join(directory, 'GEMINI.md'));
  mkdirSync(join(directory, 'mcp-server'));
  for (const name of ['stdio.mjs', 'protocol.mjs'])
    copyFileSync(new URL('mcp-server/' + name, root), join(directory, 'mcp-server', name));
  copySdk(join(directory, 'packages', 'npm'));
});
