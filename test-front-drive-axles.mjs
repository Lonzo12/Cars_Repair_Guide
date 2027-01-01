import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts} from './vehicle-registry.js';
const counts={front_drive_axle_lh:83,front_drive_axle_rh:85,front_drive_axles:168};
for(const [id,n] of Object.entries(counts))assert.equal(validateAssembly(vid,getAssembly(vid,id)),n);
assert.equal(filterParts(getVehicle(vid)).length,GLOBAL_COUNTS.catalog);
const lh=getAssembly(vid,'front_drive_axle_lh'),rh=getAssembly(vid,'front_drive_axle_rh'),pair=getAssembly(vid,'front_drive_axles'),car=getAssembly(vid,'vehicle_systems');
assert.equal(lh.initialVisible.length,12);assert.equal(rh.initialVisible.length,14);assert.equal(pair.initialVisible.length,26);
const all=assemblyInstances(pair),whole=assemblyInstances(car);
assert.equal(new Set(all.map(i=>i.partId)).size,25);assert.equal(whole.length,GLOBAL_COUNTS.physical);
const near=(a,b)=>a.every((x,k)=>Math.abs(x-b[k])<1e-7);
for(const i of all){
 const id='axles/'+i.id,canon=car.physicalAliases[id];const j=whole.find(x=>x.id===(canon||id));assert(j);assert.equal(j.partId,i.partId);assert(near(j.position,i.position));assert(near(j.rotation,i.rotation));
}
for(const a of [lh,rh]){
 const all=assemblyInstances(a);assert.equal(all.filter(x=>x.partId==='engine.transmission.front_axle_tripod_needle').length,48);
 assert.equal(all.filter(x=>x.partId==='engine.transmission.front_axle_outer_ball').length,6);
 assert.equal(all.filter(x=>x.partId==='engine.transmission.front_axle_dynamic_damper').length,a.id.endsWith('rh')?1:0);
}
const ref=whole.filter(i=>i.partId==='engine.transmission.a244l_case_axle_seal');assert.equal(ref.length,2);assert.equal(Object.keys(car.physicalAliases).filter(x=>x.startsWith('axles/')).length,2);
// Wheel axle center estimates consistent with the older EXZ10 vehicle datum.
for(const i of all.filter(i=>i.id.endsWith('/outer-housing'))){
 const isL=i.id.startsWith('lh/');assert(Math.abs(i.position[0]-(isL?-.7585:.5485))<.005);
 assert(Math.abs(i.position[1]+.066)<.002);assert(Math.abs(i.position[2]+.195)<.002)
}
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(240000);const errs=[];p.on('pageerror',e=>errs.push(e.message));
 const host=p.locator('.part-model-canvas'), ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1')await p.screenshot({path:'docs/'+n+'.png'})};
 for(const [a,n] of [[lh,83],[rh,85]]){
  await p.goto(root+'/'+assemblyHref(vid,a.id));await ready(a.initialVisible.length);await shot(a.id+'-overview');
  await p.locator('#assembly-show-all').click();await ready(n);
  await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot(a.id+'-exploded');
  await p.locator('[data-isolate-group="tripod"]').click();await ready(62);await shot(a.id+'-tripod');
  await p.locator('[data-isolate-group="outer"]').click();await ready(10);await shot(a.id+'-outer');
  const needle=p.locator('[data-isolate="outer-ball-1"]');const detail=p.locator('details.assembly-group').filter({has:needle});if(!await detail.evaluate(e=>e.open))await detail.locator(':scope > summary').click();await needle.click();await ready(1);
 }
 await p.goto(root+'/'+partHref(vid,'engine.transmission.front_axle_outer_cage'));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');assert((await host.locator('canvas').screenshot()).length>1800);await shot('front-axle-cage-individual');
 await p.goto(root+'/'+assemblyHref(vid,pair.id));await ready(26);await shot('front-axles-pair-overview');
 await p.locator('#assembly-show-all').click();await ready(168);await p.locator('button[data-explode-mode="parts"]').click();await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('front-axles-pair-exploded');
 await p.locator('[data-isolate-section="lh"]').click();await ready(83);await p.locator('[data-isolate-section="rh"]').click();await ready(85);
 await p.locator('#assembly-overview').click();await ready(26);await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('front-axles-pair-mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(26);await p.context().setOffline(false);
 assert.deepEqual(errs,[]);console.log('FRONT_AXLES_BROWSER_PASS: 24 new assets, 168 physical pair, actual sections, individual cage, mobile/offline, vehicle placement & shared seals');
}finally{await browser.close()}
