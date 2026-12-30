import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
const config = {
  command: process.execPath,
  args: [fileURLToPath(new URL('../../mcp-server/stdio.mjs', import.meta.url))]
};
if (process.argv.includes('--config')) {
  console.log(JSON.stringify({ mcpServers: { executor: config } }, null, 2));
} else {
  const message = { jsonrpc: '2.0', id: 1, method: 'tools/call', params: {
    _meta: { 'io.modelcontextprotocol/protocolVersion': '2026-07-28',
      'io.modelcontextprotocol/clientCapabilities': {} },
    name: 'lint_response', arguments: { text: 'Result: 13 records exported.' }
  }};
  const response = JSON.parse(execFileSync(config.command, config.args, {
    input: JSON.stringify(message) + '\n', timeout: 5000, encoding: 'utf8'
  }));
  if (!response.result) throw new Error(response.error.message);
  console.log(response.result.content[0].text);
}
