import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts} from './vehicle-registry.js';
const bay=getAssembly(vid,'engine_bay'),all=assemblyInstances(bay);
assert.equal(validateAssembly(vid,bay),1422);assert.equal(new Set(all.map(i=>i.partId)).size,566);
assert.equal(bay.initialVisible.length,655);assert.equal(bay.sections.length,28);assert.equal(Object.keys(bay.physicalAliases).length,18);assert.equal(filterParts(getVehicle(vid)).length,GLOBAL_COUNTS.catalog);
const sectionCounts={oxygen_sensor_interface:[8,11,1],pcv_intake_interface:[8,10,2],intake_air_temperature_interface:[4,5,1]};
const aliases={'oxygen_sensor_interface/shared-manifold':'exhaust_manifold/casting','pcv_intake_interface/shared-cover':'engine_core/cylinderhead/engine.oil.head_cover','pcv_intake_interface/shared-intake':'intake_manifold/casting','intake_air_temperature_interface/shared-cap':'air_cleaner/cap'};
for(const [id,canonical] of Object.entries(aliases)){assert.equal(bay.physicalAliases[id],canonical);assert(!all.find(i=>i.id===id));assert(all.find(i=>i.id===canonical))}
for(const [id,[initial,count,shared]] of Object.entries(sectionCounts)){const a=getAssembly(vid,id);assert.equal(validateAssembly(vid,a),count);assert.equal(a.initialVisible.length,initial);assert.equal(bay.sections.find(s=>s.id===id).sharedInstanceIds.length,shared)}
const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await b.newPage({viewport:{width:1360,height:1000}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1')await p.screenshot({path:'docs/'+n+'.png'})};
 const route=async(id,n)=>{await p.goto(root+'/'+assemblyHref(vid,id));await ready(n);console.log('ready',id,n)};
 for(const [id,[initial,count]] of Object.entries(sectionCounts)){
  await route(id,initial);await shot('sensor-fit-'+id+'-overview');
  await p.locator('#assembly-show-all').click();await ready(count);
  await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('sensor-fit-'+id+'-exploded');
 }
 await route('engine_bay',655);await shot('sensor-fit-bay-overview');
 for(const [id,[initial,count,shared]] of Object.entries(sectionCounts)){
  const sec=p.locator('.assembly-section').filter({has:p.locator('[data-isolate-section="'+id+'"]')});
  await sec.locator('[data-isolate-section="'+id+'"]').click();await ready(count);await shot('sensor-fit-bay-'+id);
  assert.equal(await sec.locator('.assembly-shared-row').count(),shared);
  await sec.locator('.assembly-shared-row').first().locator('button').click();await ready(1);
 }
 await p.locator('#assembly-show-all').click();await ready(1422);console.log('all bay 1422 loaded');
 await p.locator('#assembly-overview').click();await ready(655);
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('sensor-fit-bay-mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await route('engine_bay',655);await p.context().setOffline(false);assert.deepEqual(errors,[]);
 console.log('SENSOR_FIT_BROWSER_PASS: three interface routes, physical aliases, full 1422 bay, mobile/offline');
}finally{await b.close()}
