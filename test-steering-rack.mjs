import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup} from './vehicle-registry.js';
const rack=getAssembly(vid,'steering_rack'),valve=getAssembly(vid,'steering_rack_valve'),car=getAssembly(vid,'vehicle_systems');
for(const [a,n,v,u] of [[rack,91,51,56],[valve,23,8,16],[car,GLOBAL_COUNTS.physical,GLOBAL_COUNTS.overview,GLOBAL_COUNTS.unique]]){assert.equal(validateAssembly(vid,a),n);assert.equal(a.initialVisible.length,v);assert.equal(new Set(assemblyInstances(a).map(i=>i.partId)).size,u)}
const parts=filterParts(getVehicle(vid));assert.equal(parts.length,GLOBAL_COUNTS.catalog);const newParts=parts.filter(p=>p.id.startsWith('engine.steering.rack_'));assert.equal(newParts.length,55);
for(const p of newParts){assert.equal(partGroup(p).id,'steering');assert(p.geometryCertainty.includes('оценочные'))}
const whole=assemblyInstances(car),all=assemblyInstances(rack),org=[0,-.026,-.4];
for(const i of all){const w=whole.find(x=>x.id==='steering-rack/'+i.id);assert(w,i.id);assert.equal(w.partId,i.partId);assert.deepEqual(w.rotation,i.rotation);for(let k=0;k<3;k++)assert(Math.abs(w.position[k]-i.position[k]-org[k])<1e-8)}
for(const i of assemblyInstances(valve)){const o=all.find(x=>x.id===i.id);assert(o);assert.equal(o.partId,i.partId);for(let k=0;k<3;k++)assert(Math.abs(o.position[k]-[.14,.04,-.018][k]-i.position[k])<1e-8)}
for(let n of ['inner-joint-rod','outer-joint-housing','bellows','outer-joint-stud']){let l=all.find(x=>x.id==='lh-'+n),r=all.find(x=>x.id==='rh-'+n);assert.equal(l.partId,r.partId);assert.notDeepEqual(l.position,r.position)}
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const page=await browser.newPage({viewport:{width:1440,height:1024}});page.setDefaultTimeout(240000);const errors=[];page.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>page.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1')await page.screenshot({path:'docs/steering-rack-'+n+'.png'})};
 for(const [a,v,n] of [[rack,51,91],[valve,8,23]]){
  await page.goto(root+'/'+assemblyHref(vid,a.id));await ready(v);if(a===rack){assert.equal(await page.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x');await page.locator('button[data-vehicle-view="rear"]').click()}await shot(a.id+'-overview');
  await page.locator('#assembly-show-all').click();await ready(n);
  await page.locator('#assembly-disassemble').click();await page.waitForSelector('.part-model-canvas[data-explode="1"]');await shot(a.id+'-exploded');
 }
 await page.locator('#assembly-overview').click();await ready(8);await page.setViewportSize({width:390,height:844});assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await page.evaluate(()=>navigator.serviceWorker.ready);await page.waitForFunction(()=>navigator.serviceWorker.controller!==null);await page.context().setOffline(true);await page.reload();await ready(8);await page.context().setOffline(false);
 await page.goto(root+'/'+partHref(vid,'engine.steering.rack_housing'));await page.waitForSelector('.part-model-canvas[data-part-state="ready"]');assert.deepEqual(errors,[]);
 console.log('STEERING_RACK_BROWSER_PASS: 55 separate models, 91 full rack instances, valve close-up, mobile and offline');
}finally{await browser.close()}
