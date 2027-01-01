import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts} from './vehicle-registry.js';
const master=getAssembly(vid,'brake_master_cylinder'),booster=getAssembly(vid,'brake_vacuum_booster'),unit=getAssembly(vid,'brake_hydraulic_unit'),bay=getAssembly(vid,'engine_bay'),car=getAssembly(vid,'vehicle_systems');
for(const [a,n,v,u] of [[master,26,13,21],[booster,25,17,21],[unit,51,30,42],[bay,1422,655,566],[car,GLOBAL_COUNTS.physical,GLOBAL_COUNTS.overview,GLOBAL_COUNTS.unique]]){assert.equal(validateAssembly(vid,a),n);assert.equal(a.initialVisible.length,v);assert.equal(new Set(assemblyInstances(a).map(i=>i.partId)).size,u)}
assert.equal(filterParts(getVehicle(vid)).length,GLOBAL_COUNTS.catalog);
const all=assemblyInstances(unit),whole=assemblyInstances(car),fork=assemblyInstances(bay);
for(const i of all){
 const c=whole.find(x=>x.id==='bay-hydraulics/'+i.id),b=fork.find(x=>x.id==='hydraulics/'+i.id);
 assert(c&&b,i.id);assert.equal(c.partId,i.partId);assert.equal(b.partId,i.partId);assert.deepEqual(c.position,b.position);assert.deepEqual(c.rotation,b.rotation);
 const expected=[.430-i.position[2],.380+i.position[1],-.530+i.position[0]];assert(c.position.every((x,k)=>Math.abs(x-expected[k])<1e-8),i.id);
}
for(const [n,c] of [['piston_cup',2],['piston_secondary_seal',2],['spring_seat',2],['reservoir_grommet',2],['master_mount_nut',2],['booster_firewall_nut',4],['booster_hose_clip_a',2]])assert.equal(all.filter(i=>i.partId==='engine.brakes.hydraulic_'+n).length,c);
assert.equal(whole.filter(i=>i.partId==='engine.air.manifold_intake_casting').length,1);
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(240000);const errs=[];p.on('pageerror',e=>errs.push(e.message));
 const host=p.locator('.part-model-canvas'),ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1')await p.screenshot({path:'docs/'+n+'.png'})};
 for(const [a,vis,n,s] of [[master,13,26,'brake-master'],[booster,17,25,'brake-booster'],[unit,30,51,'brake-hydraulics']]){
  await p.goto(root+'/'+assemblyHref(vid,a.id));await ready(vis);await shot(s+'-overview');
  await p.locator('#assembly-show-all').click();await ready(n);await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot(s+'-exploded');
  if(a===master){await p.locator('[data-isolate-group="primary"]').click();await ready(6);await shot('brake-master-primary');await p.locator('[data-isolate-group="reservoir"]').click();await ready(7)}
  if(a===booster){await p.locator('[data-isolate-group="diaphragm"]').click();await ready(3);await shot('brake-booster-diaphragm');await p.locator('[data-isolate-group="control"]').click();await ready(7);await shot('brake-booster-control')}
  if(a===unit){for(const [id,c] of [['master',26],['booster',25]]){await p.locator('[data-isolate-section="'+id+'"]').click();await ready(c)}}
 }
 for(const n of ['master_body','reservoir','booster_front_shell','booster_diaphragm']){await p.goto(root+'/'+partHref(vid,'engine.brakes.hydraulic_'+n));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');assert((await host.locator('canvas').screenshot()).length>1000)}
 await p.goto(root+'/'+assemblyHref(vid,bay.id));await ready(655);await p.locator('[data-isolate-section="hydraulics-master"]').click();await ready(26);await p.locator('[data-isolate-section="hydraulics-booster"]').click();await ready(25);
 await p.goto(root+'/'+assemblyHref(vid,unit.id));await ready(30);await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('brake-hydraulics-mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(30);await p.context().setOffline(false);
 assert.deepEqual(errs,[]);console.log(`BRAKE_HYDRAULICS_BROWSER_PASS: 42 distinct models, 51 unit, disassembly, 1422 engine bay, ${GLOBAL_COUNTS.physical} full car, mobile/offline`);
}finally{await browser.close()}
