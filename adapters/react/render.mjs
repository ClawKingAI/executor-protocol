import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {createUseReport} from './index.mjs';
import {report} from '../product-example.mjs';

const require = createRequire(import.meta.url);
const {createElement, useMemo} = require('react');
const {renderToStaticMarkup} = require('react-dom/server');
const useReport = createUseReport(useMemo);

function Report({reply}) {
  const {text, error} = useReport(reply);
  return error ? createElement('p', {role: 'alert'}, error) : createElement('pre', null, text);
}

const render = reply => renderToStaticMarkup(createElement(Report, {reply}));
assert.equal(render(report), '<pre>' + report + '</pre>');
assert.ok(render(report.replace('5', '<b>5</b>')).includes('&lt;b&gt;5&lt;/b&gt;'));
assert.equal(render(report + ' Great question!'), '<p role="alert">Response rejected by language policy</p>');
console.log('React render PASS: accepted, escaped and withheld');
