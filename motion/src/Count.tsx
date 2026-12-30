import * as T from 'three';
import {Film, type Builder, type Cue, canvas, aim, V, add, metal, basic, box, cyl, shadow, cable, print} from './stage';
import {keyboard} from './keyboard';
import {clamp, ease, seq} from './art';
import tl from '../count.json';
import {session, reports} from '../build/records.json';

function walnut(){
  const {ctx,map}=canvas(2048,1024);
  ctx.fillStyle='#714937';ctx.fillRect(0,0,2048,1024);
  for(const i of seq(3400)){
    const y=1024*((i*.6180339)%1);
    ctx.beginPath();ctx.moveTo(0,y);
    for(let j=1;j<=40;j++){
      const x=j*52;
      ctx.lineTo(x,y+Math.sin(y*.04+x*.003)*6+Math.sin(.14*y+.013*x)*1.4);
    }
    ctx.lineWidth=.25+i%5*.28;
    ctx.strokeStyle=i%3?'rgba(43,15,8,.2)':'rgba(235,179,138,.23)';ctx.stroke();
  }
  map.wrapS=map.wrapT=T.RepeatWrapping;map.repeat.set(1,1.8);
  return new T.MeshStandardMaterial({map,roughness:.45,bumpMap:map,bumpScale:.007});
}

function terminal(){
  const {ctx,map}=canvas(1920,1080);
  const [first,second]=session.trials;
  const white='#f5f5e8', mint='#72facb', dim='#a2bfc1', orange='#ff9974';
  const write=(text:string,y:number,size=55,fill=white,x=85)=>{
    ctx.font='500 '+size+'px "IBM Plex Mono"';
    ctx.fillStyle=fill;ctx.fillText(text,x,y);
  };
  function draw(t:number){
    ctx.fillStyle='#06151a';ctx.fillRect(0,0,1920,1080);
    const grad=ctx.createRadialGradient(800,430,100,800,430,1270);
    grad.addColorStop(0,'#103038');grad.addColorStop(1,'#051216');
    ctx.fillStyle=grad;ctx.fillRect(0,0,1920,1080);
    write('EXECUTOR PROTOCOL',96,43,mint);
    write('XP-213   /   LOCAL REPLAY',96,37,dim,1270);
    ctx.fillStyle='#3b5b5b';ctx.fillRect(85,140,1750,3);
    const secondUp=t>=tl.compare;
    const trial=secondUp?second:first;
    const start=secondUp?tl.typeSecond:tl.typeFirst, end=secondUp?tl.secondReady:tl.firstReady;
    const verdict=secondUp?tl.accepted:tl.blocked;
    const result=reports[secondUp?1:0].Result;
    const tone=secondUp?mint:orange;
    write(session.letters,300,103,white);
    write('key.txt = '+session.expected,294,67,mint,1315);
    write(trial.model+'     /     Result: '+result,430,68,white);
    ctx.fillStyle='#3b5b5b';ctx.fillRect(85,486,1750,2);
    const typed=trial.command.slice(0,Math.floor(clamp((t-start)/(end-start))*trial.command.length));
    write('$ '+typed,590,58,mint);
    if(t<verdict && (t>start||t%.9<.55)){
      ctx.fillStyle=mint;ctx.fillRect(88+(typed.length+2)*34.8,534,25,61);
    }
    if(t>=verdict){
      const lines=(trial.stdout||trial.stderr).trimEnd().split('\n');
      lines.forEach((v,i)=>{if(t>=verdict+i*.09)write(v,676+i*66,54,i===1||trial.code?tone:white)});
    }
    if(t>verdict+(secondUp?1.16:.45)){
      ctx.fillStyle=secondUp?'#143d35':'#431f1e';ctx.fillRect(0,920,1920,160);
      write('EXIT '+trial.code+'    /    '+trial.bytes+' BYTES OUT',1015,52,tone);
      write(trial.code?'WITHHELD':'RELEASED',1015,63,tone,1520);
    }
    ctx.fillStyle='rgba(1,7,12,.12)';
    for(let i=0;i<1080;i+=4)ctx.fillRect(0,i,1920,1);
    map.needsUpdate=true;
  }
  return {map,draw};
}

const build:Builder=(s)=>{
  const {world}=s;
  world.environmentIntensity=.46;
  const shell=metal('#56666b',.32,.75), dark=metal('#161d21',.41,.46), rubber=metal('#0a0f14',.65,0);
  const nickel=metal('#919c9e',.28,.94);
  const keyLight=new T.DirectionalLight('#ffd4a1',2.5);
  keyLight.position.set(-7,6,4);world.add(keyLight);
  const fill=new T.DirectionalLight('#9acbe5',1.3);fill.position.set(5,3,-2);world.add(fill);
  const desk=add(world,new T.PlaneGeometry(36,22),walnut(),0,-.009,0);
  desk.rotation.x=-Math.PI/2;
  box(world,metal('#132127',.93,.02),0,.009,3,9.7,.045,3.75,.021);
  shadow(world,0,.034,2.95,9,3.9);
  const keys=new T.Group();keys.position.set(-.16,.04,2.94);world.add(keys);
  const press=keyboard(keys);
  cable(world,[V(-2,.16,1.94),V(-2,.13,1.57),V(-1.4,.1,1.12),V(-1,.08,-2)],.055,rubber);
  // The display and case are real geometry. The phosphor texture only prints captured CLI output.
  shadow(world,0,.006,-.2,11,3.9,.92);
  box(world,dark,0,.09,-.42,4.3,.18,2.02,.08);
  box(world,shell,0,.44,-.42,1.9,.8,1.06,.06);
  box(world,shell,0,3.15,-.45,8.64,5.19,1.24,.22);
  box(world,dark,0,3.17,.166,8.45,5.04,.13,.06);
  box(world,rubber,0,3.28,.224,8.15,4.62,.084,.04);
  const monitor=terminal();
  const screen=add(world,new T.PlaneGeometry(7.92,4.455),new T.MeshBasicMaterial({map:monitor.map}),0,3.28,.272);
  const shine=canvas(1024,512);
  const reflection=shine.ctx.createLinearGradient(0,0,550,510);
  reflection.addColorStop(0,'rgba(248,253,245,.15)');reflection.addColorStop(.31,'rgba(216,244,250,.02)');
  reflection.addColorStop(.32,'rgba(243,246,239,.04)');reflection.addColorStop(.65,'rgba(205,233,243,0)');
  shine.ctx.fillStyle=reflection;shine.ctx.fillRect(0,0,1024,512);
  add(world,screen.geometry,new T.MeshBasicMaterial({map:shine.map,transparent:true,depthWrite:false}),0,3.28,.276);
  print(world,'E X E C U T O R     /    0 1',2.18,-2.81,.855,.247);
  for(let i=0;i<31;i++)box(world,rubber,-.72+i*.068,.847,.246,.03,.127,.02,.009);
  for(let i=0;i<4;i++){
    cyl(world,nickel,2.6+i*.32,.855,.253,.09,.05,'z');
    cyl(world,rubber,2.6+i*.32,.855,.282,.07,.018,'z');
  }
  const status=basic('#60fad1');
  cyl(world,status,3.9,.86,.27,.047,.05,'z');
  for(const side of [-1,1]){
    for(let i=0;i<17;i++) box(world,rubber,4.321*side,1.21+i*.178,-.52,.009,.05,.72);
    for(const y of [1,5.41])cyl(world,nickel,4.138*side,y,.234,.037,.022,'z');
  }
  const glow=new T.PointLight('#5feecf',4.5,6,2);
  glow.position.set(-.5,2.35,1.2);world.add(glow);
  // A studio window, acoustic slats, and out-of-focus books provide real parallax.
  box(world,metal('#344750',.8,.02),0,5,-5,36,14,.3);
  for(let i=0;i<64;i++)box(world,metal(i%2?'#523b2e':'#674735',.48,.05),-14+.43*i,4.8,-4.77,.26,12,.16);
  box(world,basic('#fff4db'),-9,5,-4.59,7.2,10,.15);
  for(let i=0;i<20;i++)box(world,shell,-9,i*.52,-4.38,7.3,.055,.3).rotation.x=-.24;
  const light=new T.PointLight('#ffc075',30,12);light.position.set(-6,3,-1);world.add(light);
  for(const side of [-1,1]){
    const x=side*5.64;
    const cabinet=metal('#222526',.58,.15);
    shadow(world,x,.002,-.3,4.7,3.1);
    box(world,cabinet,x,1.79,-.69,2.02,3.56,1.85,.11);
    for(const [y,r] of [[1.25,.82],[2.78,.4]]){
      cyl(world,rubber,x,y,.25,r,.1,'z');cyl(world,shell,x,y,.31,r*.87,.035,'z');
      cyl(world,dark,x,y,.333,r*.81,.02,'z');
      add(world,new T.TorusGeometry(r*.71,r*.084,10,54),rubber,x,y,.36);
      const cone=add(world,new T.SphereGeometry(r*.42,32,24),cabinet,x,y,.365);cone.scale.z=.49;
    }
  }
  const cup=metal('#8f6943',.34,.37);
  cyl(world,cup,5.38,.58,2.32,.55,1.16);
  cyl(world,rubber,5.38,1.162,2.32,.49,.01);
  add(world,new T.TorusGeometry(.33,.08,12,40),cup,5.97,.68,2.32);
  shadow(world,5.38,.002,2.32,2,2);
  return t=>{
    monitor.draw(t);press(t);
    const error=t>=tl.blocked&&t<tl.compare;
    status.color.set(error?'#ff7441':'#56f9bd');
    glow.color.set(error?'#f59961':'#50edc6');
    const rise=ease(t,0,2.75);
    if(t<tl.input){
      const eye=V(-4.3,1.43,5.13).lerp(V(-3.5,3.85,10.7),rise);
      const target=V(-.93,.47,2.78).lerp(V(0,2.67,.1),rise);
      aim(s,eye,target,V(-.93,.47,2.78).lerp(V(0,3.28,.27),ease(t,.25,2.4)),16-11*rise);
    }else if(t>=tl.typeFirst+.65 && t<tl.blocked-.08){
      const p=ease(t,tl.typeFirst+.55,tl.submitFirst);
      aim(s,V(.2+p*1.2,1.64,4.2),V(1.1+p*1.03,.39,3.02),V(2.13,.39,2.94),8);
    }else if(t<tl.compare){
      const p=ease(t,tl.input,6.3),q=ease(t,6.55,8.5);
      aim(s,V(-2.22+2.4*p+.86*q,3.88-.72*p-.42*q,9.88-1.36*p-.33*q),
        V(-.08,3.93-.47*p-1.14*q,.27),V(0,3.28,.27),4);
    }else{
      const p=ease(t,tl.compare,14.5),q=ease(t,14.05,16.4),leave=ease(t,17.3,20);
      aim(s,V(2.65-2.9*p-1.45*leave,4.55-1.4*p-.58*q+leave*1.7,10.48-1.46*p-.32*q+leave*3),
        V(0,3.84-1.64*q+.35*leave,.27),V(0,3.28,.27),4);
    }
  };
};

const lines:Cue[]=[
 [0,'Two models. One counting task.'],
 [tl.input,'The host counts 13 letters. The first model reports 14.'],
 [tl.submitFirst,'The checker holds back the entire reply.'],
 [tl.compare,'The second model reports 13.'],
 [tl.submitSecond,'The checker compares it with the same answer key.'],
 [tl.hold,'The count matches. All four lines go through.']
];
export const Count=()=><Film build={build} lines={lines} end={tl.duration}/>;
