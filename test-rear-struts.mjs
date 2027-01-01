import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts} from './vehicle-registry.js';
const one=getAssembly(vid,'rear_strut'),pair=getAssembly(vid,'rear_struts'),car=getAssembly(vid,'vehicle_systems');
assert.equal(validateAssembly(vid,one),31);assert.equal(validateAssembly(vid,pair),63);assert.equal(validateAssembly(vid,car),GLOBAL_COUNTS.physical);
assert.equal(filterParts(getVehicle(vid)).length,GLOBAL_COUNTS.catalog);
assert.equal(one.initialVisible.length,15);assert.equal(pair.initialVisible.length,31);
const all=assemblyInstances(pair),whole=assemblyInstances(car);assert.equal(new Set(all.map(i=>i.partId)).size,27);
assert.equal(car.physicalAliases['rearstruts/axle'],'rear_axle_beam/axle');
assert.deepEqual(all.find(i=>i.id==='lh/shell').position,[-.59,0,-.067]);
assert.deepEqual(all.find(i=>i.id==='rh/shell').position,[.59,0,-.067]);
assert.deepEqual(all.find(i=>i.id==='lh/eye-bushing').position,[-.59,0,-.067]);
// Lower mounting bolt and eye share the same through-bore axis.
assert.equal(all.find(i=>i.id==='lh/lower-bolt').rotation[2],-1.570796327);
const origin=[-.10345,-.0683,-2.7196];
for(const i of all){
 const j=whole.find(x=>x.id===(car.physicalAliases['rearstruts/'+i.id]||'rearstruts/'+i.id));assert(j);assert.equal(j.partId,i.partId);assert(j.position.every((x,k)=>Math.abs(x-i.position[k]-origin[k])<1e-8));assert.deepEqual(j.rotation,i.rotation)
}
assert.equal(whole.filter(i=>i.partId==='engine.suspension.rear_beam_axle').length,1);
assert.equal(whole.filter(i=>i.partId==='engine.suspension.rear_strut_mount_nut').length,4);
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(240000);const errs=[];p.on('pageerror',e=>errs.push(e.message));
 const host=p.locator('.part-model-canvas'),ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1')await p.screenshot({path:'docs/'+n+'.png'})};
 await p.goto(root+'/'+assemblyHref(vid,one.id));await ready(15);await shot('rear-strut-overview');
 await p.locator('#assembly-show-all').click();await ready(31);await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('rear-strut-exploded');
 await p.locator('[data-isolate-group="internal"]').click();await ready(13);await shot('rear-strut-internal');
 await p.locator('[data-isolate-group="support"]').click();await ready(8);await shot('rear-strut-support');
 await p.goto(root+'/'+partHref(vid,'engine.suspension.rear_strut_coil_spring'));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');assert((await host.locator('canvas').screenshot()).length>1000);await shot('rear-strut-individual-spring');
 await p.goto(root+'/'+assemblyHref(vid,pair.id));await ready(31);await shot('rear-struts-pair-overview');
 await p.locator('#assembly-show-all').click();await ready(63);await p.locator('button[data-explode-mode="parts"]').click();await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('rear-struts-pair-exploded');
 await p.locator('[data-isolate-section="lh"]').click();await ready(31);await p.locator('[data-isolate-section="rh"]').click();await ready(31);
 await p.locator('#assembly-overview').click();await ready(31);await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('rear-struts-pair-mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(31);await p.context().setOffline(false);
 assert.deepEqual(errs,[]);console.log('REAR_STRUT_BROWSER_PASS: 26 models, per-side 31, pair 63, individual, internals, shared axle, mobile/offline');
}finally{await browser.close()}
