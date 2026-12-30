import { timingSafeEqual } from 'node:crypto';
import { inputSchema, outputSchema, score } from '../../mcp-server/protocol.mjs';
import { localServer, publicOrigin } from '../mcp/http.mjs';

export function schema(origin) {
  return {
    openapi: '3.1.0',
    info: { title: 'Executor Protocol', version: '0.1.0' },
    servers: [{ url: publicOrigin(origin) }],
    components: { securitySchemes: { bearerAuth: { type: 'http', scheme: 'bearer' } } },
    security: [{ bearerAuth: [] }],
    paths: { '/lint': { post: {
      operationId: 'lint_response', summary: 'Count persona and filler matches in one response',
      'x-openai-isConsequential': false,
      requestBody: { required: true, content: { 'application/json': { schema: inputSchema } } },
      responses: {
        200: { description: 'Flag and count', content: { 'application/json': { schema: outputSchema } } },
        400: { description: 'Exactly one text field required' },
        401: { description: 'Bearer token missing or invalid' },
        413: { description: 'Request too large' },
        429: { description: 'Request rate limit reached' }
      }
    } } }
  };
}

export function actionServer(key) {
  if (typeof key !== 'string' || !/^[A-Za-z0-9._~-]{32,256}$/.test(key))
    throw new Error('XP_ACTION_KEY requires a random 32–256 character token.');
  const expected = Buffer.from('Bearer ' + key);
  return localServer('/lint', args => {
    const result = score(args);
    return result ? { status: 200, body: result } :
      { status: 400, body: { error: 'Submit only text of length 1–32768.' } };
  }, headers => {
    const actual = Buffer.from(headers.authorization || '');
    return expected.length === actual.length && timingSafeEqual(actual, expected);
  });
}
