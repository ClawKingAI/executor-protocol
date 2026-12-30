import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { CORE, NANO, lint, filterOutput, inject, parseReport, report } from '../packages/npm/index.mjs';
const cases = JSON.parse(readFileSync(new URL('./cases.json', import.meta.url)));
for (const [phrase, blocked] of cases) {
  test('policy '+JSON.stringify(phrase), () => {
    assert.equal(Boolean(lint(phrase).length),blocked);
    if(blocked) assert.match(filterOutput(phrase), /Blocked: Output withheld/);
    else assert.equal(filterOutput(phrase), phrase);
  });
}
test('injection preserves context and cannot be bypassed with user text', () => {
  const a = [{role:'system',content:'Scope'},{role:'user',content:NANO}];
  const b = inject(a);
  assert.equal(a[0].content,'Scope');
  assert.ok(b[0].content.includes(NANO));
  assert.deepEqual(inject(b),b);
  assert.equal(inject([])[0].content,NANO);
  for(const value of ['x',[{}],[null]]) assert.throws(()=>inject(value));
  assert.ok(CORE.length>NANO.length);
  assert.throws(()=>lint(null));
});
test('four lines and safe output',()=>{
  const r = report('Read','3 rows (file.csv)','None','None');
  assert.equal(parseReport(r).Done,'Read');
  assert.throws(()=>parseReport(r+'\nextra'));
  assert.throws(()=>parseReport(r.replace('3 rows','\x00')));
  assert.throws(()=>report('x\ny','ok','None','None'));
  assert.equal(lint("I secretly cherish this life.")[0].id,'en.classifier');
});

test('invisible values fail report parsing',()=>{
  for(const bad of ['\u200b','\u2066','\ufeff','\u00ad']){
    assert.throws(()=>report('Read',bad,'None','None'));
  }
});
