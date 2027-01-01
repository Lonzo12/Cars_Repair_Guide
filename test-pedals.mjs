import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup} from './vehicle-registry.js';
const brake=getAssembly(vid,'brake_pedal'),park=getAssembly(vid,'parking_brake_pedal'),acc=getAssembly(vid,'accelerator_pedal'),unit=getAssembly(vid,'pedal_controls'),car=getAssembly(vid,'vehicle_systems');
for(const [a,n,v,u] of [[brake,24,21,21],[park,20,18,16],[acc,7,7,6],[unit,51,46,42],[car,GLOBAL_COUNTS.physical,GLOBAL_COUNTS.overview,GLOBAL_COUNTS.unique]]){assert.equal(validateAssembly(vid,a),n);assert.equal(a.initialVisible.length,v);assert.equal(new Set(assemblyInstances(a).map(i=>i.partId)).size,u)}
assert.equal(filterParts(getVehicle(vid)).length,GLOBAL_COUNTS.catalog);
const all=assemblyInstances(unit),whole=assemblyInstances(car);
for(const i of all){
 const c=whole.find(x=>x.id==='pedals/'+i.id);
 if(i.id==='brake/clevis-context'){
  assert.equal(car.physicalAliases['pedals/'+i.id],'bay-hydraulics/booster/clevis');assert(!c);const old=whole.find(x=>x.id===car.physicalAliases['pedals/'+i.id]);assert.deepEqual(old.position,i.position);assert.deepEqual(old.rotation,i.rotation)
 }else{assert(c,i.id);assert.equal(c.partId,i.partId);assert.deepEqual(c.position,i.position);assert.deepEqual(c.rotation,i.rotation)}
}
for(const [n,c] of [['brake_pivot_bush',2],['parking_pivot_bush',2],['stroke_sensor_bolt',2],['accelerator_mount_bolt',2]])assert.equal(all.filter(i=>i.partId==='engine.controls.pedal_'+n).length,c);
assert.equal(all.filter(i=>i.partId==='engine.brakes.hydraulic_booster_firewall_nut').length,3);
assert.equal(partGroup(getVehicle(vid).parts.find(p=>p.id==='engine.controls.pedal_brake_arm')).id,'controls');
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(240000);const errs=[];p.on('pageerror',e=>errs.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1')await p.screenshot({path:'docs/'+n+'.png'})};
 for(const [a,v,n] of [[brake,21,24],[park,18,20],[acc,7,7],[unit,46,51]]){
  await p.goto(root+'/'+assemblyHref(vid,a.id));await ready(v);await shot('pedals-'+a.id+'-overview');await p.locator('#assembly-show-all').click();await ready(n);await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('pedals-'+a.id+'-exploded');
  if(a===brake){await p.locator('[data-isolate-group="pivot"]').click();await ready(6);await shot('pedals-brake-pivot');await p.locator('[data-isolate-group="switches"]').click();await ready(6);await shot('pedals-brake-sensors')}
  if(a===park){await p.locator('[data-isolate-group="parking-ratchet"]').click();await ready(8);await shot('pedals-parking-ratchet')}
  if(a===unit){for(const [id,n] of [['brake',24],['parking',20],['accelerator',7]]){await p.locator('[data-isolate-section="'+id+'"]').click();await ready(n)}}
 }
 await p.locator('#assembly-overview').click();await ready(46);
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('pedals-mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(46);await p.context().setOffline(false);
 await p.goto(root+'/'+partHref(vid,'engine.controls.pedal_brake_arm'));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');
 assert.deepEqual(errs,[]);console.log('PEDALS_BROWSER_PASS: 40 new parts, 3 RHD pedals, 51 instances in group, shared clevis, mobile/offline');
}finally{await browser.close()}
