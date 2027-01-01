import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts} from './vehicle-registry.js';
const rear=getAssembly(vid,'rear_axle_beam'),car=getAssembly(vid,'vehicle_systems');
assert.equal(validateAssembly(vid,rear),15);assert.equal(validateAssembly(vid,car),GLOBAL_COUNTS.physical);
assert.equal(filterParts(getVehicle(vid)).length,GLOBAL_COUNTS.catalog);
const all=assemblyInstances(rear);assert.equal(new Set(all.map(x=>x.partId)).size,11);
for(const [n,c] of [['axle',1],['pivot_bushing',2],['pivot_seat',2],['pivot_bolt',2],['panhard_rod',1],['panhard_bush_body',1],['panhard_bush_beam',1],['panhard_bolt',1],['panhard_washer',1],['panhard_spring_washer',1],['panhard_nut',2]])assert.equal(all.filter(i=>i.partId==='engine.suspension.rear_beam_'+n).length,c);
// Rear module uses one physical instance per item in the common view.
const origin=[-.10345,-.0683,-2.7196],whole=assemblyInstances(car);
for(const i of all){const j=whole.find(x=>x.id==='rear_axle_beam/'+i.id);assert(j);assert.equal(j.partId,i.partId);assert(j.position.every((x,k)=>Math.abs(x-i.position[k]-origin[k])<1e-8));assert.deepEqual(j.rotation,i.rotation)}
assert.equal(whole.filter(i=>i.id.startsWith('rear_axle_beam/')).length,15);assert.equal(rear.initialVisible.length,15);
assert(Math.abs(Math.abs(origin[2]+.1996)-2.52)<1e-9);
const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await b.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(240000);const errs=[];p.on('pageerror',e=>errs.push(e.message));
 const host=p.locator('.part-model-canvas'),ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1')await p.screenshot({path:'docs/'+n+'.png'})};
 await p.goto(root+'/'+assemblyHref(vid,rear.id));await ready(15);await shot('rear-axle-beam-overview');await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('rear-axle-beam-exploded');
 await p.locator('[data-isolate-group="beam"]').click();await ready(7);await shot('rear-axle-beam-pivots');await p.locator('[data-isolate-group="lateral"]').click();await ready(8);await shot('rear-axle-beam-lateral');
 for(const n of ['axle','pivot_bushing','panhard_rod']){
  await p.goto(root+'/'+partHref(vid,'engine.suspension.rear_beam_'+n));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');assert((await host.locator('canvas').screenshot()).length>1000);await shot('rear-beam-'+n)
 }
 await p.goto(root+'/'+assemblyHref(vid,rear.id));await ready(15);await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('rear-axle-beam-mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(15);await p.context().setOffline(false);
 assert.deepEqual(errs,[]);console.log('REAR_BEAM_BROWSER_PASS: 11 models, 15 instances, separate axle, bushes and lateral rod, exploded, mobile/offline');
}finally{await b.close()}
