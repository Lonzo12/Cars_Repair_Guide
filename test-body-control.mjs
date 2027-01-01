import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const car=getAssembly(vid,'vehicle_systems'),control=getAssembly(vid,'body_hood_control');
const prop=getAssembly(vid,'body_hood_prop'),cable=getAssembly(vid,'body_hood_control_cable'),handle=getAssembly(vid,'body_hood_pull_handle');
for(const [a,n,v,u] of [[control,21,18,19],[prop,5,4,5],[cable,8,8,8],[handle,7,7,6],[car,GLOBAL_COUNTS.physical,GLOBAL_COUNTS.overview,GLOBAL_COUNTS.unique]]){
 assert.equal(validateAssembly(vid,a),n); assert.equal(a.initialVisible.length,v); assert.equal(new Set(assemblyInstances(a).map(i=>i.partId)).size,u);assert(assemblyPresentation(a).mirrorX)
}
const parts=filterParts(getVehicle(vid));assert.equal(parts.length,GLOBAL_COUNTS.catalog);const newParts=parts.filter(p=>p.id.startsWith('body.structure.control_'));assert.equal(newParts.length,15);
for(const p of newParts){assert.equal(partGroup(p).id,'structure');assert(p.geometryCertainty.includes('оценочные'))}
const whole=assemblyInstances(car),all=assemblyInstances(control);
for(const i of all){let id='body-control/'+i.id;let v=whole.find(x=>x.id===(car.physicalAliases[id]||id));assert(v,i.id);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation)}
assert.equal(all.filter(i=>i.id.startsWith('existing-')).length,4);
assert(assemblyInstances(handle).every(i=>i.position[0]>.55),'driver handle must be RH after the common mirror');
assert(assemblyInstances(prop).filter(i=>!i.id.startsWith('existing-')).every(i=>i.position[0]<-.5),'hood prop opposite to driver side');
for(const a of [prop,cable,handle])for(const i of assemblyInstances(a)){const p=all.find(x=>x.id===i.id);assert(p);assert.equal(p.partId,i.partId);assert.deepEqual(p.position,i.position)}
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-control-'+n+'.png'})}};
 for(const [a,n,allN,name] of [[control,18,21,'whole'],[prop,4,5,'prop'],[cable,8,8,'cable'],[handle,7,7,'handle']]){
  await p.goto(root+'/'+assemblyHref(vid,a.id));await ready(n);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x');await shot(name+'-overview');
  await p.locator('#assembly-show-all').click();await ready(allN);
  await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot(name+'-exploded');
  await p.locator('#assembly-overview').click();await ready(n);
 }
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(7);await p.context().setOffline(false);
 await p.goto(root+'/'+partHref(vid,'body.structure.control_cable_jacket'));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');assert.deepEqual(errors,[]);
 console.log('BODY_CONTROL_BROWSER_PASS: 15 new models, 21 combined instances and three independent mechanism views, 4 canonical existing parts, RH handle, mobile/offline');
}finally{await browser.close()}
