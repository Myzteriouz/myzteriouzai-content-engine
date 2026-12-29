// Offline browser frame capture. Requires locally installed three and playwright.
import { chromium } from 'playwright';
import { readFileSync, writeFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import { resolve } from 'node:path';
const [specFile,out] = process.argv.slice(2);
const s=JSON.parse(readFileSync(specFile,'utf8'));
const moduleURL=import.meta.resolve('three');
const colors={cyan:['#081522','#4bd9dc','#263851'],amber:['#1d131d','#ffb65b','#493348'],violet:['#11132a','#b39aff','#39375c']};
const html=resolve(out,'scene.html');
writeFileSync(html,'<!doctype html><html><body style="margin:0"></body></html>');
const browser=await chromium.launch({headless:true,executablePath:process.env.V8_CHROMIUM || undefined,
  args:['--allow-file-access-from-files','--enable-unsafe-swiftshader']});
try{
 const page=await browser.newPage({viewport:{width:s.width,height:s.height},deviceScaleFactor:1});
 await page.route('**/*',route=>route.request().url().startsWith('file:')?route.continue():route.abort());
 await page.goto(pathToFileURL(html).href);
 await page.evaluate(async ({moduleURL,s,pal})=>{
   const T=await import(moduleURL), scene=new T.Scene();scene.background=new T.Color(pal[0]);
   const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});renderer.setSize(s.width,s.height);document.body.append(renderer.domElement);
   const camera=new T.OrthographicCamera(-4.4*s.width/s.height,4.4*s.width/s.height,4.4,-4.4,.1,100);
   camera.position.set(0,3.6,-9);camera.lookAt(0,1.35,0);
   const mat=new T.MeshStandardMaterial({color:pal[2]}), neon=new T.MeshBasicMaterial({color:pal[1]});
   function mesh(geo,material,parent,x,y,z){let m=new T.Mesh(geo,material);parent.add(m);m.position.set(x,y,z);return m;}
   mesh(new T.BoxGeometry(14,.4,14),new T.MeshStandardMaterial({color:pal[0]}),scene,0,-.2,0);
   for(let i=0;i<7;i++)mesh(new T.BoxGeometry(.4,2+i%2,.7),mat,scene,-4+i*1.4,1,3);
   const portal=mesh(new T.TorusGeometry(1,.065,8,40),neon,scene,1.6,1.55,0);
   const actor=new T.Group();scene.add(actor);
   const body=mesh(new T.SphereGeometry(.5,12,8),mat,actor,0,1.05,0);body.scale.set(.58,1,.45);
   const head=mesh(new T.SphereGeometry(.25,12,8),mat,actor,0,1.72,0);
   mesh(new T.BoxGeometry(.32,.055,.06),neon,actor,0,1.72,-.24);
   const legs=[],arms=[];
   for(let j=0;j<2;j++){let sign=2*j-1;legs.push(mesh(new T.BoxGeometry(.17,.65,.18),mat,actor,sign*.13,.4,0)); arms.push(mesh(new T.BoxGeometry(.17,.58,.18),mat,actor,sign*.33,1.08,0));}
   scene.add(new T.AmbientLight(0x91aacc,1.5));let light=new T.DirectionalLight(0xffffff,2);light.position.set(-3,5,-4);scene.add(light);
   window.frame=t=>{let ease=t*t*(3-2*t),gait=Math.sin(t*Math.PI*6)*(1-t),reach=Math.max(0,(t-.42)/.58);
    actor.position.x=-2+2.3*ease;portal.scale.x=.22+.78*ease;
    legs.forEach((o,j)=>o.rotation.x=(2*j-1)*gait*.8);arms.forEach((o,j)=>o.rotation.z=-(2*j-1)*(.2+reach*(j?1.25:.1)));
    renderer.render(scene,camera);};
 },{moduleURL,s,pal:colors[s.palette]});
 const count=Math.ceil(s.duration*s.fps);
 for(let i=0;i<count;i++){
   await page.evaluate(t=>window.frame(t),i/Math.max(1,count-1));
   await page.screenshot({path:resolve(out,'frame-'+String(i).padStart(6,'0')+'.png')});
 }
}finally{await browser.close();}
