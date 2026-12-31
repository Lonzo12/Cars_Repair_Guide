import assert from 'node:assert/strict';
import {chromium} from 'playwright';
// Vite dev server: test the production viewer with a representative selection
// of instances from the actual full-car registry, not alternate transforms.
const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
try{
 const p=await b.newPage({viewport:{width:1100,height:780}});p.setDefaultTimeout(120000);
 await p.goto(process.env.TEST_URL||'http://127.0.0.1:5188');
 const required=['wheelends/lh/knuckle','wheelends/rh/knuckle','pedals/brake/arm','pedals/accelerator/rod','steering-rack/pinion','steering-column/wheel-frame'];
 const n=await p.evaluate(async(ids)=>{
  const {getAssembly,assemblyInstances,assemblyPresentation,DEFAULT_VEHICLE_ID:v}=await import('/vehicle-registry.js');
  const {modelUrl}=await import('/model-assets.js');
  const {partViewer}=await import('/part-viewer.js');
  const a=getAssembly(v,'vehicle_systems'),q=assemblyPresentation(a);
  const picked=assemblyInstances(a).filter(i=>ids.includes(i.id)||i.id.startsWith('pedals/')||['steering-rack/housing','steering-rack/valve-housing','steering-rack/lh-outer-joint-housing','steering-rack/rh-outer-joint-housing','steering-rack/lh-inner-joint-rod','steering-rack/rh-inner-joint-rod'].includes(i.id));
  if(!ids.every(id=>picked.some(i=>i.id===id)))throw Error('missing probe instance');
  document.body.innerHTML='<div style="position:relative;width:100%;height:100vh;background:#ffe1bc"><div class="part-model-canvas" style="position:absolute;inset:60px 0 0;height:calc(100% - 60px)"></div><div class="part-view-controls"><button></button><button></button><button></button></div><div class="part-view-status"></div><h2 style="text-align:center;margin:10px">Проверка правого борта Toyota Raum — вид сзади</h2></div>';
  const host=document.querySelector('.part-model-canvas');
  window.diagnose=partViewer(host,null,{label:'Проверка ориентации',mirrorX:q.mirrorX,direction:q.views.rear,vehicleViews:q.views,initialVisible:picked.map(i=>i.id),instances:picked.map(i=>({...i,url:modelUrl(v,i.partId)}))});
  return picked.length;
 },required);
 const e=p.locator('.part-model-canvas');
 await p.waitForFunction(n=>{let d=document.querySelector('.part-model-canvas')?.dataset;return d?.selectionState==='ready'&&+d.visibleInstances===n},n);
 const d=await e.evaluate(e=>({l:+e.dataset.leftHubX,r:+e.dataset.rightHubX,b:+e.dataset.driverPedalX,g:+e.dataset.driverAcceleratorX,s:+e.dataset.driverRackX,w:+e.dataset.driverWheelX,f:e.dataset.vehicleFrame}));
 assert.equal(d.f,'rh-negative-x');assert(d.l>0&&d.r<0&&d.b<0&&d.g<d.b&&d.s<0&&d.w<0,JSON.stringify(d));
 await p.evaluate(()=>window.diagnose.setVehicleView('front'));assert.equal(await e.getAttribute('data-vehicle-view'),'front');
 await p.evaluate(()=>window.diagnose.setVehicleView('rear'));assert.equal(await e.getAttribute('data-vehicle-view'),'rear');
 if(process.env.DOCS==='1')await p.screenshot({path:'docs/vehicle-rhd-orientation-check.png'});
 console.log('VEHICLE_RHD_ORIENTATION_PASS',n,d);
}finally{await b.close()}
