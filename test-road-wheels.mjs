import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const car=getAssembly(vid,'vehicle_systems'),four=getAssembly(vid,'road_wheels');
const expected=[['road_wheel_steel',11,5,8],['road_wheel_six',11,9,8],['road_wheel_mesh',11,9,8],['road_wheel_spare',10,4,7],['road_wheels',44,20,8],['vehicle_systems',GLOBAL_COUNTS.physical,GLOBAL_COUNTS.overview,GLOBAL_COUNTS.unique]];
for(const [id,n,v,u] of expected){let a=getAssembly(vid,id);assert.equal(validateAssembly(vid,a),n);assert.equal(a.initialVisible.length,v);assert.equal(new Set(assemblyInstances(a).map(i=>i.partId)).size,u)}
const parts=filterParts(getVehicle(vid));assert.equal(parts.length,GLOBAL_COUNTS.catalog);
const newParts=parts.filter(p=>p.id.startsWith('engine.suspension.road_wheel_'));assert.equal(newParts.length,13);
for(const p of newParts){assert.equal(partGroup(p).id,'suspension');assert(p.geometryCertainty.includes('оценочные'))}
const whole=assemblyInstances(car),all=assemblyInstances(four);
for(const i of all){const v=whole.find(x=>x.id==='road-wheels/'+i.id);assert(v,i.id);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation)}
assert(assemblyPresentation(four).mirrorX);
assert.equal(all.filter(i=>i.partId.endsWith('tyre_175_65r14')).length,4);
assert.equal(all.filter(i=>i.partId.endsWith('lug_nut')).length,16);
assert(!all.some(i=>i.partId.includes('spare')||i.partId.includes('alloy')));
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(240000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/road-wheel-'+n+'.png'})}};
 for(const [id,n,v] of expected.slice(0,5)){
  await p.goto(root+'/'+assemblyHref(vid,id));await ready(v);
  await shot(id+'-overview');await p.locator('#assembly-show-all').click();await ready(n);
  await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot(id+'-exploded');
 }
 await p.locator('#assembly-overview').click();await ready(20);await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(20);await p.context().setOffline(false);
 await p.goto(root+'/'+partHref(vid,'engine.suspension.road_wheel_tyre_175_65r14'));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');assert.deepEqual(errors,[]);
 console.log('ROAD_WHEELS_BROWSER_PASS: 13 new assets, separate steel/alloy/spare, four installed wheels, mobile and offline');
}finally{await browser.close()}
