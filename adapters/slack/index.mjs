import { boundedReport } from '../product.mjs';

export function slackMessage(channel, text) {
  if (typeof channel !== 'string' || !/^[CDG][A-Z0-9]{8,31}$/.test(channel)) {
    throw new TypeError('Invalid Slack channel ID');
  }
  const body = boundedReport(text, 4000);
  if (/<[!@#]|@(here|channel|everyone)\b/i.test(body)) throw new Error('Slack mention blocked');
  return {channel, text: body, mrkdwn: false, parse: 'none', unfurl_links: false, unfurl_media: false};
}
