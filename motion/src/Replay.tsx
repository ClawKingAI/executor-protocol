import * as T from 'three';
import {Film, type Builder, type Cue, canvas, aim, V, add, metal, basic, box, cyl, shadow, cable, print} from './stage';
import {clamp,ease,mix,seq} from './art';
import tl from '../replay.json';
import {batches} from '../build/records.json';

// Six groups of 7 x 32 lamps. Each position keeps its source record for both sweeps.
const records = batches.flatMap((batch,run)=>batch.map((result,i)=>({
  x:(run*7+Math.floor(i/32)-20.5)*.22, z:(i%32-15.5)*.22,
  stops:result==='interrupted'||result==='withheld',miss:result==='miss'
})));
const mint='#6affc0', white='#fff3cd', ice='#8fddff', amber='#ffa359';
const black='#070d12';

function panel(world:T.Scene){
  const {ctx,map}=canvas(2048,448);
  const body=new T.Group();
  world.add(body);
  body.position.set(0,1.07,-4.28);
  body.rotation.x=-.55;
  box(body,metal('#34434a',.25,.81),0,0,-.14,9.18,1.96,.56,.14);
  box(body,metal('#13191d',.35,.52),0,0,.12,8.12,1.82,.12,.055);
  add(body,new T.PlaneGeometry(7.9,1.728),new T.MeshBasicMaterial({map}),0,0,.19);
  const chrome=metal('#b1a9a3',.24,.91), rubber=metal(black,.55,.04);
  for(const sign of [-1,1]){
    for(const y of [-.72,.72]){
      cyl(body,chrome,4.32*sign,y,.15,.089,.046,'z');
      box(body,rubber,4.32*sign,y,.174,.11,.022,.01).rotation.z=sign*.61;
    }
    for(const i of seq(10))box(body,rubber,4.32*sign,(i-4.5)*.1,.141,.255,.046,.034,.012);
  }
  const label=(text:string,x:number,y:number,size:number,ink:string)=>{
    ctx.fillStyle=ink;
    ctx.font='500 '+size+'px "IBM Plex Mono"';ctx.fillText(text,x,y);
  };
  return (t:number,count:number)=>{
    const done=t>=tl.secondResult, checked=t>=tl.firstResult;
    const ink=done?mint:checked?ice:white;
    const title=done?'EXACT MATCHES':checked?'REPORTS LEFT':'SAVED REPLIES';
    const tag=done?'02    ANSWER KEY':t>=tl.gateTwo?'02    COMPARING':checked?'01    CHECKED':
      t>=tl.gateOne?'01    CHECKING':'00    LOADED';
    const grad=ctx.createLinearGradient(0,0,1880,410);
    grad.addColorStop(0,'#143038');grad.addColorStop(.61,'#06191f');grad.addColorStop(1,'#112a2a');
    ctx.fillStyle=grad;ctx.fillRect(0,0,2048,448);
    label('EXECUTOR PROTOCOL',80,96,51,'#a1b7b6');
    label(title,80,236,101,ink);label(tag,80,364,59,ink);
    ctx.fillStyle='#365156';ctx.fillRect(975,50,4,344);
    ctx.textAlign='right';
    label(count.toLocaleString('en-US'),1965,331,282,ink);ctx.textAlign='left';
    ctx.fillStyle='rgba(0,8,12,.18)';
    for(let y=1;y<448;y+=4)ctx.fillRect(0,y,2048,1);
    map.needsUpdate=true;
  };
}

function lamps(world:T.Scene){
  const place=new T.Matrix4();
  function batch(top:number,bottom:number,height:number,mat:T.Material){
    const m=new T.InstancedMesh(new T.CylinderGeometry(top,bottom,height,20),mat,records.length);
    m.frustumCulled=false;world.add(m);return m;
  }
  const seat=batch(.108,.109,.038,metal('#283438',.32,.79));
  const well=batch(.096,.093,.01,metal('#080d0f',.6,.23));
  const stem=batch(.08,.086,.194,metal('#8d8580',.25,.89));
  const lens=batch(.066,.08,.042,basic('#ffffff'));
  const dot=batch(.034,.034,.002,basic('#ffffff'));
  records.forEach(({x,z},i)=>{
    seat.setMatrixAt(i,place.makeTranslation(x,.021,z));
    well.setMatrixAt(i,place.makeTranslation(x,.042,z));
  });
  const colors=[black,white,ice,mint,amber].map(c=>new T.Color(c));
  const tint=new T.Color(), core=new T.Color();
  return (t:number,rail:number)=>{
    let count=records.length;
    const final=t>=tl.forward;
    records.forEach(({x,z,stops,miss},i)=>{
      const progress=final?rail-x:x-rail;
      const lit=ease(t,.02+(x+4.51)*.18+Math.abs(z)*.085, .43+(x+4.51)*.18+Math.abs(z)*.085);
      const scanned=clamp(-progress/.29);
      const dropped=stops&&final?1:(final?miss:stops)?scanned:0;
      if(dropped>=1)count--;
      const up=lit*(1-dropped*dropped*(3-2*dropped));
      const y=.04+.195*up;
      stem.setMatrixAt(i,place.makeTranslation(x,y-.117,z));
      lens.setMatrixAt(i,place.makeTranslation(x,y,z));
      dot.setMatrixAt(i,place.makeTranslation(x,y+.022,z));
      tint.copy(colors[final?2:1]).lerp(colors[(final?miss:stops)?4:final?3:2],scanned);
      core.copy(tint).lerp(colors[1],.42).multiplyScalar(up);
      lens.setColorAt(i,tint.multiplyScalar(up*.83));
      dot.setColorAt(i,core);
    });
    for(const part of [stem,lens,dot]){part.instanceMatrix.needsUpdate=true;if(part.instanceColor)part.instanceColor.needsUpdate=true;}
    return count;
  };
}

const build:Builder=s=>{
  const {world}=s;
  const graphite=metal('#283438',.4,.71), brass=metal('#bf8540',.32,.73);
  const chrome=metal('#b8b6ad',.25,.94), rubber=metal('#111417',.63,.16), ink=metal('#0c1417',.32,.4);
  const key=new T.DirectionalLight('#ffdbad',2.2);key.position.set(-4,8,5);world.add(key);
  const back=new T.DirectionalLight('#a3ddff',2.6);back.position.set(4,2,-4);world.add(back);
  const strip=new T.PointLight('#00ffd2',32,9);strip.position.set(-4.8,1.2,-4.25);world.add(strip);
  const warm=new T.PointLight('#ff9633',34,8);warm.position.set(6.5,1,1);world.add(warm);
  box(world,metal('#102128',.65,.4),0,-1.46,0,60,.65,60);
  shadow(world,0,-1.13,0,20,16,.98);
  for(const side of [-1,1]){
    for(const i of seq(4)){
      const a=side*(3.64+i*.4);
      cable(world,[V(a,-.5,-4.67),V(a,-.44,-5.7-i*.07),V(a*1.7,-.8,-5.7-i*.48),
        V(a*2,-1,-4-i),V(a*2.2,-1.02,2-i)],.119,i===0?brass:rubber);
    }
  }
  box(world,graphite,0,-.65,-.28,11.95,1,9.57,.3);
  box(world,ink,0,-.24,-.28,11.88,.4,9.43,.17);
  box(world,rubber,0,-.046,0,9.56,.09,7.16,.04);
  const drawPanel=panel(world), update=lamps(world);
  for(const side of [-1,1]){
    const z=side*3.89;
    box(world,graphite,0,.042,z,11.7,.16,.64,.052);
    cyl(world,chrome,0,.235,z,.078,10.61,'x');
    cyl(world,brass,0,.19,z+side*.168,.032,10.59,'x');
    for(const i of seq(85))box(world,i%7===0?basic(white):chrome,(i-42)*.11,.127,z-side*.21,.015,.016,i%7===0?.159:.07);
    const x=side*5.36;
    box(world,graphite,x,.02,0,1.08,.35,7.16,.14);
    box(world,ink,x,.19,0,.93,.05,6.86,.022);
    box(world,brass,x-side*.381,.226,0,.04,.016,6.74);
    for(const i of seq(31))box(world,graphite,x+side*.09,.238,(i-15)*.16,.46,.06,.086,.024);
    for(const end of [-1,1]){
      box(world,graphite,x,.25,z*end,.92,.53,.71,.09);
      cyl(world,chrome,x,.529,z*end,.15,.042);
      box(world,rubber,x,.552,z*end,.21,.006,.04).rotation.y=side*.6;
      cyl(world,brass,x,.242,3.06*end,.241,.061);
      cyl(world,ink,x,.287,3.06*end,.173,.052);
    }
  }
  const rail=new T.Group();world.add(rail);
  box(rail,graphite,0,.606,0,.32,.245,8.02,.043);
  box(rail,brass,0,.735,0,.144,.021,7.44,.009);
  const beam=basic(amber);
  for(const side of [-1,1]){
    box(rail,beam,side*.15,.483,0,.042,.07,7.11);
    box(rail,ink,side*.16,.606,0,.012,.043,7.1);
    box(rail,graphite,0,.447,side*3.887,.67,.61,.59,.085);
    box(rail,brass,0,.759,side*3.887,.55,.067,.48,.029);
    for(const a of [-.18,.18])cyl(rail,chrome,a,.796,side*3.887,.049,.03);
    cyl(rail,ink,0,.448,side*4.183,.157,.056,'z');
    cyl(rail,beam,0,.448,side*4.22,.079,.021,'z');
  }
  print(rail,'X P   /   0 2',1.25,0,.75,0,black).rotation.set(-Math.PI/2,0,Math.PI/2);
  const lights=seq(6).map(i=>{
    const l=new T.PointLight(amber,.55,1.45);l.position.set(0,.39,(i-2.5)*1.19);rail.add(l);return l;
  });
  return t=>{
    const advance=ease(t,tl.gateOne,tl.firstResult), reverse=ease(t,tl.gateTwo,tl.secondResult);
    const x=rail.position.x=4.88*(2*advance-1-2*reverse);
    beam.color.set(t<tl.forward?amber:mint);
    for(const l of lights)l.color.copy(beam.color);
    drawPanel(t,update(t,x));
    if(t<tl.gateOne){
      const p=ease(t,0,tl.gateOne);
      const target=V(-3.5,.17,.8).lerp(V(-.45,.42,-1.06),p);
      aim(s,V(-2.02,1.13,3.28).lerp(V(-4.6,7.2,10.76),p),target,target,mix(19,7,p));
    }else if(t<tl.firstResult){
      const p=ease(t,tl.gateOne,tl.firstResult);
      aim(s,V(x*.62+2.25,4.97+p*1.6,4.54),V(x*.72,.24,.51),V(x,.35,.39),9);
    }else if(t<tl.gateTwo){
      const p=ease(t,tl.firstResult,tl.gateTwo);
      aim(s,V(-2.5+3.3*p,4.9-.7*p,4.98-.92*p),V(0,.51,-3.96),V(0,1.1,-4.11),14);
    }else if(t<tl.secondResult){
      const p=ease(t,tl.gateTwo,tl.secondResult);
      aim(s,V(x*.65-2.28,2.12+2.34*p,4.1),V(x*.8,.24,1.47-p),V(x,.32,1.37-p),13);
    }else{
      const p=ease(t,tl.secondResult,18.42);
      const target=V(.55,.2,.98).lerp(V(0,.11,-.99),p);
      aim(s,V(2.12,1.29,3.38).lerp(V(.3,9.3,10.89),p),target,target,mix(15,6,p));
    }
  };
};
const lines:Cue[]=[
  [0,'Each light represents one of 1,344 recorded replies.'],
  [tl.gateOne,'The first check looks for a complete, valid report.'],
  [tl.firstResult,'549 stop early or fail the checks. That leaves 795.'],
  [tl.gateTwo,'Now compare each Result with the answer key.'],
  [tl.secondResult,'471 differ, sometimes by just a few extra words.'],
  [tl.outcome,'324 replies match the key exactly.']
];
export const Replay=()=><Film build={build} lines={lines} end={tl.duration}/>;
