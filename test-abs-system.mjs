import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts} from './vehicle-registry.js';
const mod=getAssembly(vid,'abs_modulator'),l=getAssembly(vid,'front_abs_lh'),r=getAssembly(vid,'front_abs_rh'),pair=getAssembly(vid,'front_abs_wheel_sensors'),bay=getAssembly(vid,'engine_bay'),car=getAssembly(vid,'vehicle_systems');
for(const [a,n,v,u] of [[mod,76,26,33],[l,7,7,6],[r,7,7,6],[pair,14,14,8],[bay,1422,655,566],[car,GLOBAL_COUNTS.physical,GLOBAL_COUNTS.overview,GLOBAL_COUNTS.unique]]){assert.equal(validateAssembly(vid,a),n);assert.equal(a.initialVisible.length,v);assert.equal(new Set(assemblyInstances(a).map(i=>i.partId)).size,u)}
assert.equal(filterParts(getVehicle(vid)).length,GLOBAL_COUNTS.catalog);
const m=assemblyInstances(mod),whole=assemblyInstances(car),fork=assemblyInstances(bay);
for(const i of m){
 const c=whole.find(x=>x.id==='bay-abs-modulator/'+i.id),b=fork.find(x=>x.id==='abs-modulator/'+i.id);
 assert(c&&b,i.id);assert.equal(c.partId,i.partId);assert.equal(b.partId,i.partId);assert.deepEqual(c.position,b.position);assert.deepEqual(c.rotation,b.rotation);
 const expected=i.position.map((x,k)=>x+[.530,.230,.160][k]);assert(c.position.every((x,k)=>Math.abs(x-expected[k])<1e-8),i.id);
}
for(const [n,c] of [['valve_sleeve',6],['valve_coil',6],['valve_armature',6],['valve_spring',6],['valve_seal',6],['mount_cushion',3],['mount_spacer',3],['motor_magnet',2],['pump_piston',2]])assert.equal(m.filter(i=>i.partId==='engine.brakes.abs_'+n).length,c);
assert.equal(m.filter(i=>i.partId==='engine.brakes.rear_drum_bleeder_cap').length,1);
assert.equal(whole.filter(i=>i.partId==='engine.brakes.abs_front_reluctor').length,2);
for(const s of ['lh','rh']){
 for(const [i,target] of [['outer-housing','axles/'+s+'/outer-housing'],['knuckle','wheelends/'+s+'/knuckle']]){
  assert.equal(car.physicalAliases['frontabs/'+s+'/'+i],target);
  const p=assemblyInstances(pair).find(x=>x.id===s+'/'+i),c=whole.find(x=>x.id===target);
  assert(p&&c);assert.deepEqual(c.position,p.position);assert.deepEqual(c.rotation,p.rotation);assert.equal(c.partId,p.partId);
 }
}
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(240000);const errs=[];p.on('pageerror',e=>errs.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1')await p.screenshot({path:'docs/'+n+'.png'})};
 await p.goto(root+'/'+assemblyHref(vid,mod.id));await ready(26);await shot('abs-modulator-overview');
 await p.locator('#assembly-show-all').click();await ready(76);await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('abs-modulator-exploded');
 for(const [id,n,name] of [['six-solenoids',30,'abs-six-valves'],['motor-internals',13,'abs-motor-internals'],['pump-internals',7,'abs-pump-internals'],['mounting',13,'abs-mounting']]){
  await p.locator('[data-isolate-group="'+id+'"]').click();await ready(n);await shot(name);
 }
 for(const a of [l,r]){await p.goto(root+'/'+assemblyHref(vid,a.id));await ready(7);await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('abs-sensor-'+a.id);}
 await p.goto(root+'/'+assemblyHref(vid,pair.id));await ready(14);await shot('abs-front-sensor-pair');
 await p.locator('[data-isolate-section="lh"]').click();await ready(7);await p.locator('[data-isolate-section="rh"]').click();await ready(7);
 await p.locator('#assembly-overview').click();await ready(14);
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(14);await p.context().setOffline(false);
 await p.goto(root+'/'+partHref(vid,'engine.brakes.abs_front_reluctor'));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');
 assert.deepEqual(errs,[]);console.log('ABS_SYSTEM_BROWSER_PASS: 76-instance modulator, six representative valves, 14-instance front sensor pair, shared CV/knuckle, mobile/offline');
}finally{await browser.close()}
