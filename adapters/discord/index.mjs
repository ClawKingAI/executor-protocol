import { boundedReport } from '../product.mjs';

export function discordMessage(text) {
  return {
    content: boundedReport(text, 2000),
    allowed_mentions: {parse: [], replied_user: false},
    flags: 4
  };
}
