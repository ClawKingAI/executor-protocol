import {useEffect, useState, type ReactNode} from 'react';
import {AbsoluteFill, Easing, continueRender, delayRender} from 'remotion';
import '@fontsource-variable/manrope/index.css';
import '@fontsource/ibm-plex-mono/latin-500.css';

export const c = {
  ink:'#08151d', dark:'#061017', panel:'#102933', line:'#30515c', muted:'#adc3ca',
  white:'#f7f7ed', paper:'#f6f1de', pencil:'#4a6263', mint:'#62f0be', pine:'#08775e',
  red:'#ff917a', printRed:'#bc3d29', blue:'#93baff', steel:'#718995', pale:'#d5e5e7'
};
const sans = '"Manrope Variable",sans-serif';
const mono = '"IBM Plex Mono",monospace';
export const clamp = (p:number) => Math.min(1, Math.max(0, p));
const slide = Easing.bezier(.65, 0, .35, 1);
export const ease = (t:number, start:number, end:number) => slide(clamp((t-start)/(end-start)));
export const mix = (a:number,b:number,p:number) => a + (b-a)*p;
export const seq = (n:number) => Array.from({length:n},(_,i)=>i);


export const Text = ({x,y,size,children,color=c.white,weight=720,code=false,space,anchor='start'}:{
  x:number;y:number;size:number;children:ReactNode;color?:string;weight?:number;code?:boolean;
  space?:number;anchor?:'start'|'middle'|'end';
}) => <text x={x} y={y} fontSize={size} fontFamily={code?mono:sans} textAnchor={anchor}
  fontWeight={code?500:weight} fill={color} letterSpacing={space??(code?0:-size*.035)}>{children}</text>;

// Four lines form a folded report. The check is cut into its lower corner.
export const Mark = ({x,y,s=1}:{x:number;y:number;s?:number}) =>
  <g transform={`translate(${x} ${y}) scale(${s})`} fill={c.mint}>
    <path d="M0 0h42v8H0z M0 14h30v8H0z M0 28h14v8H0z M0 42h16v8H0z"/>
    <path d="m21 33 10 10 23-26" stroke={c.mint} strokeWidth="8" fill="none"/>
  </g>;

export const Board = ({children,height=900}:{children:ReactNode;height?:number}) => {
  const [handle] = useState(()=>delayRender('Load local typefaces'));
  useEffect(()=>{
    Promise.all([document.fonts.load('800 100px '+sans),document.fonts.load('500 32px '+mono)])
      .then(()=>continueRender(handle));
  },[handle]);
  return <AbsoluteFill style={{background:c.ink}}>
    <svg viewBox={`0 0 1600 ${height}`} width="100%" height="100%">
      <defs>
        <radialGradient id="field" cx="76%" cy="31%" r="81%">
          <stop stopColor="#12363d"/><stop offset=".67" stopColor={c.ink}/><stop offset="1" stopColor={c.dark}/>
        </radialGradient>
        <pattern id="dots" width="28" height="28" patternUnits="userSpaceOnUse">
          <circle cx="2" cy="2" r="1.25" fill="#78b8bd" opacity=".23"/>
        </pattern>
        <linearGradient id="ticket" x2=".2" y2="1">
          <stop stopColor="#fffdef"/><stop offset=".82" stopColor={c.paper}/><stop offset="1" stopColor="#e6e3ce"/>
        </linearGradient>
      </defs>
      <rect width="100%" height="100%" fill="url(#field)"/>
      <rect width="100%" height="100%" fill="url(#dots)" opacity=".57"/>
      {children}
    </svg>
  </AbsoluteFill>;
};
