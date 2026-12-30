import data from './data.mjs';

export const NANO = data.rules.nano;
export const CORE = data.rules.core;
const keys = ['Done','Result','Blocked','Needed'];
const policy = data.policy.map(({id, language, pattern}) =>
  ({id,language,rx: new RegExp(pattern,'u')}));

function classify(text) {
  const {weights,threshold} = data.classifier;
  for(const m of text.matchAll(/\bi(?:'m|'d)? ((?:[a-z'-]+ ){0,4}[a-z'-]+)/gu)){
    const words = [...new Set(m[1].split(' '))];
    if(words.some(w=>['not','never','no',"don't",'cannot'].includes(w))) continue;
    const score = words.reduce((sum,w)=> sum+(Object.hasOwn(weights,w)?weights[w]:0),0);
    if(score>=threshold) return true;
  }
  return false;
}

export function lint(text) {
  if(typeof text!=='string') throw new TypeError('Expected text');
  const s = text.normalize('NFKC').toLowerCase()
    .replace(/[\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufeff\u00ad]/gu,'')
    .replace(/[’‘ʼ]/gu,"'").replace(/\s+/gu,' ').trim();
  const matches = policy.filter(row=>row.rx.test(s)).map(({id,language})=>({id,language}));
  if(!matches.some(row=>row.language==='en') && classify(s)){
    return [...matches,{id:'en.classifier',language:'en'}];
  }
  return matches;
}

export function filterOutput(text){
  const matches = lint(text);
  return matches.length ? report('None','Unverified (language check failed)',
    'Output withheld by '+matches[0].id,'None') : text;
}

export function inject(messages){
  if(!Array.isArray(messages) || messages.some(m=>typeof m?.role!=='string')){
    throw new TypeError('Expected a message list with string roles');
  }
  const [first,...rest] = messages;
  if(first?.role==='system' && typeof first.content==='string'){
    const s=first.content;
    const content=(s===NANO||s.startsWith(NANO+'\n'))?s:NANO+'\n'+s;
    return [{...first,content},...rest];
  }
  return [{role:'system',content:NANO},...messages];
}

export function parseReport(text){
  if(typeof text!=='string') throw new TypeError('Expected a four-line report');
  const lines = text.replace(/\n$/u,'').split('\n');
  if(lines.length!==4) throw new Error('Expected four lines');
  return Object.fromEntries(keys.map((k,i)=>{
    const prefix=k+': ';
    const v=lines[i].slice(prefix.length);
    if(!lines[i].startsWith(prefix)||!v.trim()||v!==v.trim()||/[\x00-\x1f\x7f-\x9f\u00ad\u200b-\u200f\u2028-\u202e\u2060-\u2069\ufeff\ufffe\uffff]/u.test(v)){
      throw new Error('Invalid '+k+' line');
    }
    return [k,v];
  }));
}

export function report(...fields){
  if(fields.length!==4||fields.some(x=>typeof x!=='string'||x.includes('\n'))){
    throw new TypeError('Expected four single-line strings');
  }
  const text = fields.map((v,i)=>keys[i]+': '+v).join('\n');
  parseReport(text);
  return text;
}
