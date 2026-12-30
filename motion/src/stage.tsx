import {useLayoutEffect, useRef, useState} from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig, delayRender, continueRender, cancelRender} from 'remotion';
import * as T from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {clamp,ease} from './art';

export type Stage = {world:T.Scene; camera:T.PerspectiveCamera; lens:{focus:number;blur:number}};
export type Builder = (s:Stage)=>(t:number)=>void;
export const V = (x:number,y:number,z:number) => new T.Vector3(x,y,z);
export const metal = (color:string,roughness=.4,metalness=.65) =>
  new T.MeshStandardMaterial({color,metalness,roughness});
export const basic = (color:string) => new T.MeshBasicMaterial({color});
export function add(parent:T.Object3D,geo:T.BufferGeometry,mat:T.Material,x:number,y:number,z:number){
  const obj=new T.Mesh(geo,mat);
  obj.position.set(x,y,z);
  parent.add(obj);
  return obj;
}
export function box(parent:T.Object3D,mat:T.Material,x:number,y:number,z:number,w:number,h:number,d:number,r=0){
  return add(parent,r?new RoundedBoxGeometry(w,h,d,3,r):new T.BoxGeometry(w,h,d),mat,x,y,z);
}
export function cyl(parent:T.Object3D,mat:T.Material,x:number,y:number,z:number,r:number,h:number,axis:'x'|'y'|'z'='y'){
  const obj=add(parent,new T.CylinderGeometry(r,r,h,40),mat,x,y,z);
  if(axis==='z')obj.rotation.x=Math.PI/2;
  if(axis==='x')obj.rotation.z=Math.PI/2;
  return obj;
}
export function canvas(w:number,h:number){
  const el=document.createElement('canvas'); el.width=w;el.height=h;
  const ctx=el.getContext('2d')!;
  const map=new T.CanvasTexture(el);
  map.colorSpace=T.SRGBColorSpace;
  map.anisotropy=4;
  return {ctx,map};
}
export function shadow(parent:T.Object3D,x:number,y:number,z:number,w:number,d:number,strength=.85){
  const {ctx,map}=canvas(128,128);
  const g=ctx.createRadialGradient(64,64,0,64,64,64);
  g.addColorStop(0,'rgba(0,0,0,1)');g.addColorStop(.44,'rgba(0,0,0,.80)');g.addColorStop(1,'rgba(0,0,0,0)');
  ctx.fillStyle=g;ctx.fillRect(0,0,128,128);
  add(parent,new T.PlaneGeometry(w,d),new T.MeshBasicMaterial({map,transparent:true,opacity:strength,depthWrite:false}),x,y,z).rotation.x=-Math.PI/2;
}
export function cable(parent:T.Object3D,points:T.Vector3[],radius:number,mat:T.Material){
  return add(parent,new T.TubeGeometry(new T.CatmullRomCurve3(points),56,radius,10),mat,0,0,0);
}
export function aim(s:Stage,eye:T.Vector3,target:T.Vector3,focus=target,blur=14){
  s.camera.position.copy(eye);
  s.camera.lookAt(target);
  s.lens.focus=focus.clone().sub(eye).dot(target.clone().sub(eye).normalize());
  s.lens.blur=blur;
}
export function print(parent:T.Object3D,text:string,width:number,x:number,y:number,z:number,ink='#bfd9d6'){
  const {ctx,map}=canvas(1024,96);
  ctx.fillStyle=ink;ctx.font='500 68px "IBM Plex Mono"';ctx.textBaseline='middle';
  ctx.fillText(text,0,48,1010);
  return add(parent,new T.PlaneGeometry(width,width*96/1024),new T.MeshBasicMaterial({map,transparent:true,depthWrite:false}),x,y,z);
}

function createScene(el:HTMLCanvasElement,build:Builder) {
  const renderer = new T.WebGLRenderer({canvas:el,antialias:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});
  renderer.setSize(1920,1080,false);
  const world=new T.Scene();
  const camera=new T.PerspectiveCamera(34,16/9,.06,110);
  const lens={focus:8,blur:20};
  const pmrem=new T.PMREMGenerator(renderer);
  const room=new RoomEnvironment();
  const env=pmrem.fromScene(room,.06);
  room.dispose();pmrem.dispose();
  world.environment=env.texture;world.environmentIntensity=.6;
  world.background=new T.Color('#0b1317');
  const timeStep=build({world,camera,lens});
  const depth=new T.DepthTexture(1920,1080);
  const target=new T.WebGLRenderTarget(1920,1080,{depthTexture:depth,samples:2});
  const grade=new T.Scene();
  const quadCamera=new T.OrthographicCamera(-1,1,1,-1,0,1);
  // Thin-lens approximation from the rendered depth. The focus plane moves with the camera.
  const shader=new T.ShaderMaterial({
    uniforms:{frame:{value:target.texture},depth:{value:depth},focus:{value:0},aperture:{value:0}},
    vertexShader:'varying vec2 coord; void main(){coord=uv;gl_Position=vec4(position.xy,0.,1.);}',
    fragmentShader:`
      varying vec2 coord;
      uniform sampler2D frame,depth;
      uniform float focus,aperture;
      vec2 pixel=vec2(1./1920.,1./1080.);
      float hash(vec2 p){return fract(52.982*fract(dot(p,vec2(.06711056,.00583715))));}
      void main(){
        float z=texture2D(depth,coord).x;
        float dist=.06*110./(110.-z*(110.-.06));
        float radius=min(10.,aperture*abs(1.-focus/dist));
        vec3 rgb=texture2D(frame,coord).rgb;
        if(radius>.6){
          vec2 d=vec2(.997,.077);
          for(int i=0;i<16;++i){
            d=mat2(-.73737,.67549,-.67549,-.73737)*d;
            rgb+=texture2D(frame,coord+d*sqrt((float(i)+.5)/16.)*pixel*radius).rgb;
          }
          rgb/=17.;
        }
        vec2 uv=coord-.5;
        rgb*=1.06-.63*dot(uv,uv);
        rgb=pow(max(vec3(0.),rgb),vec3(1.035,1.018,1.01));
        gl_FragColor=vec4(rgb,1.);
        #include <colorspace_fragment>
        gl_FragColor.rgb+=(hash(gl_FragCoord.xy)-.5)*.019;
      }`
  });
  add(grade,new T.PlaneGeometry(2,2),shader,0,0,0);
  return {
    draw(t:number){
      timeStep(t);
      shader.uniforms.focus.value=lens.focus;shader.uniforms.aperture.value=lens.blur;
      renderer.setRenderTarget(target);renderer.render(world,camera);
      renderer.setRenderTarget(null);renderer.render(grade,quadCamera);
    },
    dispose(){
      for(const scene of [world,grade])scene.traverse(obj=>{
        if(obj instanceof T.Mesh){obj.geometry.dispose();
          for(const mat of [obj.material].flat()){mat.map?.dispose();mat.dispose();}
        }
      });
      env.dispose();target.dispose();renderer.dispose();
    }
  };
}

export type Cue=[number,string];
export function Film({build,lines,end}:{build:Builder;lines:Cue[];end:number}){
  const {fps}=useVideoConfig();
  const t=useCurrentFrame()/fps;
  const ref=useRef<HTMLCanvasElement>(null);
  const scene=useRef<ReturnType<typeof createScene>|null>(null);
  const [ready,setReady]=useState(false);
  useLayoutEffect(()=>{
    let active=true;

    Promise.all([document.fonts.load('500 48px "IBM Plex Mono"'),document.fonts.load('700 48px "Manrope Variable"')])
      .then(()=>{
        if(!active)return;
        scene.current=createScene(ref.current!,build);setReady(true);
      }).catch(cancelRender);
    return ()=>{active=false;scene.current?.dispose();scene.current=null;};
  },[build]);
  const [handle]=useState(()=>delayRender('First exposure'));
  useLayoutEffect(()=>{
    if(!ready)return;
    scene.current?.draw(t);
    continueRender(handle);
  },[ready,t,handle]);
  const i=Math.max(0,lines.filter(([s])=>t>=s).length-1);
  const opacity=Math.min(i===0?1:clamp((t-lines[i][0])/.2),clamp(((lines[i+1]?.[0]??end)-t)/.18));
  return <AbsoluteFill style={{background:'#080e12'}}>
    <canvas ref={ref} width={1920} height={1080} style={{width:'100%',height:'100%'}}/>
    <AbsoluteFill style={{background:'linear-gradient(0deg,rgba(1,5,9,.94),rgba(1,5,9,.64) 12%,transparent 31%)'}}/>
    <div style={{position:'absolute',left:70,right:70,bottom:62,textAlign:'center',fontFamily:'"Manrope Variable"',
      fontSize:58,fontWeight:700,color:'#fffdf2',lineHeight:1.2,letterSpacing:-1.3,opacity,
      textShadow:'0 2px 12px #000'}}>{lines[i][1]}</div>
    <AbsoluteFill style={{background:'#030809',opacity:ease(t,end-.5,end)}}/>
  </AbsoluteFill>;
}
