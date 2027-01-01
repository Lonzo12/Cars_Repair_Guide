import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const column=getAssembly(vid,'steering_column'),upper=getAssembly(vid,'steering_column_upper'),wheel=getAssembly(vid,'steering_wheel'),car=getAssembly(vid,'vehicle_systems');
for(const [a,n,v,u] of [[column,88,73,48],[upper,43,34,30],[wheel,6,2,5],[car,GLOBAL_COUNTS.physical,GLOBAL_COUNTS.overview,GLOBAL_COUNTS.unique]]){assert.equal(validateAssembly(vid,a),n);assert.equal(a.initialVisible.length,v);assert.equal(new Set(assemblyInstances(a).map(i=>i.partId)).size,u)}
const parts=filterParts(getVehicle(vid));assert.equal(parts.length,GLOBAL_COUNTS.catalog);const newParts=parts.filter(p=>p.id.startsWith('engine.steering.column_'));assert.equal(newParts.length,46);
for(const p of newParts){assert.equal(partGroup(p).id,'steering');assert(p.geometryCertainty.includes('оценочные'))}
const whole=assemblyInstances(car),all=assemblyInstances(column);
for(const i of all){const v=whole.find(x=>x.id==='steering-column/'+i.id);assert(v,i.id);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation)}
for(const a of [upper,wheel])for(const i of assemblyInstances(a)){let r=all.find(x=>x.id===i.id);assert(r);assert.equal(r.partId,i.partId)}
assert(assemblyPresentation(column).mirrorX);assert(all.find(x=>x.id==='wheel-frame').position[0]>0);
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(240000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/steering-column-'+n+'.png'})}};
 for(const [a,v,n] of [[column,73,88],[upper,34,43],[wheel,2,6]]){
  await p.goto(root+'/'+assemblyHref(vid,a.id));await ready(v);
  if(a===column){assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x')}
  await shot(a.id+'-overview');await p.locator('#assembly-show-all').click();await ready(n);
  await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot(a.id+'-exploded');
 }
 await p.locator('#assembly-overview').click();await ready(2);await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(2);await p.context().setOffline(false);
 await p.goto(root+'/'+partHref(vid,'engine.steering.column_wheel_frame'));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');assert.deepEqual(errors,[]);
 console.log('STEERING_COLUMN_BROWSER_PASS: 46 separate models, 88 column instances, 43 upper parts, three-spoke wheel, mobile and offline');
}finally{await browser.close()}
