import {Board, Mark, Text, c, seq} from './art';

// A square in local coordinates becomes a machined isometric plate.
const plane = 'matrix(.93 .46 -.93 .46 0 0)';
const Face = ({z,top=false}:{z:number;top?:boolean}) =>
  <g transform={`translate(0 ${z})`}>
    <g transform="translate(0 38)" opacity=".42">
      <g transform={plane}><rect x="-168" y="-168" width="336" height="336" rx="32" fill="#000a10"/></g>
    </g>
    {seq(22).map(i=><g key={i} transform={`translate(0 ${22-i}) ${plane}`}>
      <rect x="-168" y="-168" width="336" height="336" rx="32" fill={i===2?'#4de1bf':'url(#side)'}/>
    </g>)}
    <g transform={plane}>
      <rect x="-168" y="-168" width="336" height="336" rx="32" fill={top?'url(#glass)':'url(#surface)'}
        stroke={top?'#bcffea':'#54c4bb'} strokeWidth="3"/>
      <rect x="-154" y="-154" width="308" height="308" rx="24" fill="none" stroke="#a0ffea" opacity=".55" strokeWidth="2"/>
      {[-132,132].flatMap(x=>[-132,132].map(y=>
        <g transform={`translate(${x} ${y})`} key={x+':'+y}>
          <circle r="8" fill="#092732" stroke="#90f7d6" strokeWidth="2"/>
          <path d="M-4 0H4" stroke="#98ffda" strokeWidth="2.5"/>
        </g>))}
      {!top && seq(21).map(i=>
        <path key={i} d={`M${-120+i*12} 142v-24l-26-26v-40`} fill="none" stroke={c.mint} strokeWidth="2" opacity=".7"/>)}
      {top && <>
        <circle r="117" fill="#062b31" stroke="#d5ffef" strokeWidth="3"/>
        <circle r="104" stroke="#359284" strokeWidth="2" fill="none" strokeDasharray="2 6"/>
        <circle r="91" fill="url(#surface)" stroke="#7efada" strokeWidth="2"/>
        <g transform="rotate(-45) scale(1 1.23)"><path d="M-53 1L-15 39L55 -39" stroke="#096459" strokeWidth="25" fill="none" transform="translate(4 4)"/>
        <path d="M-53 1L-15 39L55 -39" stroke="#caffed" strokeWidth="25" fill="none"/></g>
      </>}
    </g>
    {seq(9).map(i=><path key={i} d={`M${30+i*8} ${151-(30+i*8)*.495}v11`} stroke="#aaffe7" strokeWidth="3"/>)}
    {[0,1,2].map(i=><ellipse key={i} cx={-72-i*20} cy={130-i*9.9} rx="5.5" ry="4.5" fill={i===2?c.blue:c.mint}/>)}
  </g>;

export const Cover = () => <Board height={720}>
  <defs>
    <linearGradient id="side">
      {['#135455','#267773','#10333d','#13675d','#122e39','#267774','#105456'].map((v,i)=>
        <stop key={i} offset={i/6} stopColor={v}/>)}
    </linearGradient>
    <linearGradient id="surface" x2="1" y2=".9">
      <stop stopColor="#2c7979"/><stop offset=".53" stopColor="#174a50"/><stop offset="1" stopColor="#0d333b"/>
    </linearGradient>
    <linearGradient id="glass" x1=".1" x2=".72" y2="1">
      <stop stopColor="#defff1"/><stop offset=".38" stopColor="#89faca"/><stop offset=".39" stopColor="#6ee7bd"/>
      <stop offset="1" stopColor="#129a8e"/>
    </linearGradient>
    <radialGradient id="aura">
      <stop stopColor="#34e5b3" stopOpacity=".65"/><stop offset="1" stopColor="#13b795" stopOpacity="0"/>
    </radialGradient>
    <linearGradient id="fade" gradientUnits="userSpaceOnUse" x1="-486" x2="-290">
      <stop stopColor="black"/><stop offset="1" stopColor="white"/>
    </linearGradient>
    <mask id="wires" maskUnits="userSpaceOnUse" x="-700" y="-400" width="1400" height="800">
      <rect x="-700" y="-400" width="1400" height="800" fill="url(#fade)"/>
    </mask>
    <linearGradient id="trace">
      <stop stopColor={c.mint} stopOpacity="0"/><stop offset=".4" stopColor={c.mint} stopOpacity=".55"/>
      <stop offset="1" stopColor={c.mint} stopOpacity=".2"/>
    </linearGradient>
  </defs>
  <g transform="translate(1175 364)">
    <ellipse rx="495" ry="394" fill="url(#aura)" opacity=".48"/>
    <g mask="url(#wires)">{[-1,1].map(sign=><g key={sign} transform={`scale(${sign} 1)`}>
      {seq(7).map(i=><g key={i}>
        <path d={`M0 ${-132+i*49}l${324+i*16} -162h65l240 -120`} fill="none" stroke="url(#trace)" strokeWidth="2"/>
        <path d={`M0 ${49+i*32}l${320+i*23} 160h75l276 138`} fill="none" stroke="url(#trace)" strokeWidth="2"/>
        {i%2===0&&<circle cx={324+i*16} cy={-294+i*49} r="6" fill={c.ink} stroke="#52bcaa" strokeWidth="2"/>}
        {i%2===1&&<circle cx={320+i*23} cy={209+i*32} r="5" fill={c.mint}/>}
      </g>)}
    </g>)}</g>
    <ellipse rx="360" ry="115" cy="170" fill="url(#aura)"/>
    {[125,40,-45,-130].map(z=><g key={z}>
      <Face z={z} top={z===-130}/>
      {z!==-130&&<>
        {[-1,1].map(sign=><g key={sign} transform={`scale(${sign} 1)`}>
          {seq(7).map(i=><path key={i} d={`M${127+i*15} ${z+84-i*7.5}v-59`} stroke={i%3?'#73e0cf':'#adfff3'} strokeWidth={i%3?1.7:3} opacity={.65}/>)}
        </g>)}
        <ellipse cy={z+20} rx="296" ry="96" fill="url(#aura)"/>
      </>}
    </g>)}
  </g>
  <Mark x={93} y={85} s={1.08}/>
  <Text x={181} y={127} size={29} space={3.5} code color={c.pale}>CLAWKINGAI</Text>
  <Text x={82} y={320} size={153} weight={800} space={-6}>Executor</Text>
  <Text x={82} y={467} size={153} weight={800} space={-6} color={c.mint}>Protocol</Text>
  <path d="M93 533H664" stroke={c.line} strokeWidth="2.5"/>
  <Text x={90} y={610} size={43} weight={580} space={-1.45}>What did your AI actually do?</Text>
</Board>;
