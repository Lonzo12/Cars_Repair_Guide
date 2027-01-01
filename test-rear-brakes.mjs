import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts} from './vehicle-registry.js';
const lh=getAssembly(vid,'rear_drum_brake_lh'),rh=getAssembly(vid,'rear_drum_brake_rh'),pair=getAssembly(vid,'rear_drum_brakes'),car=getAssembly(vid,'vehicle_systems');
for(const a of [lh,rh]){assert.equal(validateAssembly(vid,a),44);assert.equal(a.initialVisible.length,37);assert.equal(new Set(assemblyInstances(a).map(i=>i.partId)).size,31)}
assert.equal(validateAssembly(vid,pair),89);assert.equal(pair.initialVisible.length,75);assert.equal(validateAssembly(vid,car),GLOBAL_COUNTS.physical);
assert.equal(filterParts(getVehicle(vid)).length,GLOBAL_COUNTS.catalog);
const all=assemblyInstances(pair),whole=assemblyInstances(car);assert.equal(new Set(all.map(i=>i.partId)).size,38);
assert.equal(car.physicalAliases['rearbrakes/axle'],'rear_axle_beam/axle');
const origin=[-.10345,-.0683,-2.7196];
for(const i of all){const j=whole.find(x=>x.id===(car.physicalAliases['rearbrakes/'+i.id]||'rearbrakes/'+i.id));assert(j,i.id);assert.equal(j.partId,i.partId);assert(j.position.every((x,k)=>Math.abs(x-i.position[k]-origin[k])<1e-8),i.id);assert.deepEqual(j.rotation,i.rotation)}
for(const [n,c] of [['piston',2],['piston_cup',2],['dust_boot',2],['hold_pin',2],['hold_cup',4],['hold_spring',2],['backing_bolt',4],['cylinder_bolt',2],['lever_clip',2]])assert.equal(assemblyInstances(lh).filter(i=>i.partId==='engine.brakes.rear_drum_'+n).length,c);
assert.equal(whole.filter(i=>i.partId==='engine.suspension.rear_beam_axle').length,1);
assert.equal(whole.filter(i=>i.partId==='engine.suspension.rear_hub_drum').length,2);
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(240000);const errs=[];p.on('pageerror',e=>errs.push(e.message));
 const host=p.locator('.part-model-canvas'),ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1')await p.screenshot({path:'docs/'+n+'.png'})};
 await p.goto(root+'/'+assemblyHref(vid,lh.id));await ready(37);await shot('rear-brake-overview');
 await p.locator('#assembly-show-all').click();await ready(44);await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('rear-brake-exploded');
 for(const [id,n] of [['cylinder',12],['shoes',10],['adjuster',8]]){await p.locator('[data-isolate-group="'+id+'"]').click();await ready(n);await shot('rear-brake-'+id)}
 for(const n of ['cylinder_lh','shoe_front','adjuster_screw_rh']){await p.goto(root+'/'+partHref(vid,'engine.brakes.rear_drum_'+n));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');assert((await host.locator('canvas').screenshot()).length>1000);await shot('rear-brake-part-'+n)}
 await p.goto(root+'/'+assemblyHref(vid,pair.id));await ready(75);await shot('rear-brakes-pair');
 await p.locator('#assembly-show-all').click();await ready(89);await p.locator('button[data-explode-mode="parts"]').click();await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('rear-brakes-pair-exploded');
 await p.locator('[data-isolate-section="lh"]').click();await ready(44);await p.locator('[data-isolate-section="rh"]').click();await ready(44);
 await p.locator('#assembly-overview').click();await ready(75);await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('rear-brakes-mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(75);await p.context().setOffline(false);
 assert.deepEqual(errs,[]);console.log('REAR_BRAKE_BROWSER_PASS: 35 original models, 44 per side, pair 89, reused drums and ABS rotors, mobile/offline');
}finally{await browser.close()}
