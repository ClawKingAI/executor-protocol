import { copyFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { buildExample, copySdk } from '../adapters/mcp/bundle.mjs';

export function buildBrowser(platform) {
  if (!['chrome', 'firefox', 'safari'].includes(platform)) throw new Error('Unknown browser');
  return buildExample(platform + ' extension', directory => {
    const settings = platform === 'firefox' ? {
      browser_specific_settings: { gecko: {
        id: '{62620167-b88f-4ac4-9a76-7f8557d00ba8}',
        data_collection_permissions: { required: ['none'] }
      } }
    } : {};
    const manifest = {
      manifest_version: 3, name: 'Executor Protocol', version: '0.1.0',
      description: 'Check selected text or the latest recognized assistant reply on this device.',
      permissions: ['activeTab', 'scripting'],
      action: { default_popup: 'popup.html', default_title: 'Check reply language' },
      content_security_policy: { extension_pages: "script-src 'self'; object-src 'none'; connect-src 'none'" },
      ...settings
    };
    writeFileSync(join(directory, 'manifest.json'), JSON.stringify(manifest, null, 2) + '\n');
    for (const file of ['popup.html', 'popup.css', 'popup.mjs', 'inspect.mjs'])
      copyFileSync(new URL(file, import.meta.url), join(directory, file));
    copySdk(join(directory, 'sdk'));
  });
}
