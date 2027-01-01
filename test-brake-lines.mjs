import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts} from './vehicle-registry.js';
const a=getAssembly(vid,'brake_pipe_network'),bay=getAssembly(vid,'engine_bay'),car=getAssembly(vid,'vehicle_systems');
for(const [x,n,v,u] of [[a,67,59,27],[bay,1422,655,566],[car,GLOBAL_COUNTS.physical,GLOBAL_COUNTS.overview,GLOBAL_COUNTS.unique]]){assert.equal(validateAssembly(vid,x),n);assert.equal(x.initialVisible.length,v);assert.equal(new Set(assemblyInstances(x).map(i=>i.partId)).size,u)}
assert.equal(filterParts(getVehicle(vid)).length,GLOBAL_COUNTS.catalog);
const whole=assemblyInstances(car),b=assemblyInstances(bay),all=assemblyInstances(a);
for(const i of all){
 const c=whole.find(x=>x.id==='brakelines/'+i.id),f=b.find(x=>x.id==='brakelines-bay/'+i.id);
 if(a.initialVisible.includes(i.id)){assert(c,i.id);assert.equal(c.partId,i.partId);assert.deepEqual(c.position,i.position);assert.deepEqual(c.rotation,i.rotation);if(f){assert.deepEqual(f.position,i.position);assert.equal(f.partId,i.partId)}}else{assert(!c&&!f,i.id)}
}
for(const [n,c] of [['rear_hose',2],['banjo_bolt',2],['banjo_washer',4],['pressure_valve_bolt',2],['flare_nut',24],['clip_double',4]])assert.equal(all.filter(i=>i.partId==='engine.brakes.lines_'+n).length,c);
assert.equal(whole.filter(i=>i.partId==='engine.brakes.lines_front_tube_3').length,0);
assert.equal(whole.filter(i=>i.partId==='engine.brakes.lines_front_tube_8').length,0);
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(240000);const errs=[];p.on('pageerror',e=>errs.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1')await p.screenshot({path:'docs/'+n+'.png'})};
 await p.goto(root+'/'+assemblyHref(vid,a.id));await ready(59);await shot('brake-lines-overview');
 await p.locator('#assembly-show-all').click();await ready(67);await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('brake-lines-exploded');
 for(const [id,n,name] of [['front',18,'brake-lines-front'],['front-flex',14,'brake-lines-front-hoses'],['p-valve',3,'brake-pressure-valve'],['rear',12,'brake-lines-rear'],['detached',6,'brake-lines-unplaced']]){
  await p.locator('[data-isolate-group="'+id+'"]').click();await ready(n);await shot(name);
 }
 await p.locator('#assembly-overview').click();await ready(59);
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(59);await p.context().setOffline(false);
 await p.goto(root+'/'+partHref(vid,'engine.brakes.lines_rear_tube_1'));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');
 assert.deepEqual(errs,[]);console.log('BRAKE_LINES_BROWSER_PASS: 67 instances/27 models, 59 installed illustrative, 2 provisional tubes separate, mobile/offline');
}finally{await browser.close()}
