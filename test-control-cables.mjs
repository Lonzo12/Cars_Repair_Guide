import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup} from './vehicle-registry.js';
const parking=getAssembly(vid,'parking_brake_cables'),acc=getAssembly(vid,'accelerator_cable'),linkage=getAssembly(vid,'parking_brake_cable_linkage'),car=getAssembly(vid,'vehicle_systems');
for(const [a,n,v,u] of [[parking,33,30,20],[acc,4,3,4],[linkage,12,12,10],[car,GLOBAL_COUNTS.physical,GLOBAL_COUNTS.overview,GLOBAL_COUNTS.unique]]){assert.equal(validateAssembly(vid,a),n);assert.equal(a.initialVisible.length,v);assert.equal(new Set(assemblyInstances(a).map(i=>i.partId)).size,u)}
const parts=filterParts(getVehicle(vid));assert.equal(parts.length,GLOBAL_COUNTS.catalog);const newParts=parts.filter(p=>p.id.startsWith('engine.controls.cable_'));assert.equal(newParts.length,22);
for(const p of newParts)assert.equal(partGroup(p).id,'controls');
for(const n of ['parking_one','parking_two','parking_three','accelerator']){
 for(const suffix of ['sheath','core']){const p=newParts.find(x=>x.id==='engine.controls.cable_'+n+'_'+suffix);assert(p);assert(p.geometryCertainty.includes('оценочные'));assert(p.oemReference.includes('состав'))}
}
const whole=assemblyInstances(car),all=assemblyInstances(parking);
for(const [a,prefix] of [[parking,'parking'],[acc,'accelerator']])for(const i of assemblyInstances(a)){
 const v=whole.find(x=>x.id.startsWith('control-cables/'+prefix+'/')&&x.sourceInstanceId===i.id);assert(v,i.id);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation);
}
for(const i of assemblyInstances(linkage)){let o=all.find(x=>x.id===i.id);assert(o);assert.equal(o.partId,i.partId);for(let k=0;k<3;k++)assert(Math.abs((o.position[k]-[.2,.035,-1.88][k])-i.position[k])<1e-8)}
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const page=await browser.newPage({viewport:{width:1440,height:1024}});page.setDefaultTimeout(240000);const errors=[];page.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>page.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1')await page.screenshot({path:'docs/control-cables-'+n+'.png'})};
 for(const [a,v,n] of [[parking,30,33],[acc,3,4],[linkage,12,12]]){
  await page.goto(root+'/'+assemblyHref(vid,a.id));await ready(v);await shot(a.id+'-overview');
  await page.locator('#assembly-show-all').click();await ready(n);
  await page.locator('#assembly-disassemble').click();await page.waitForSelector('.part-model-canvas[data-explode="1"]');await shot(a.id+'-exploded');
 }
 await page.locator('#assembly-overview').click();await ready(12);await page.setViewportSize({width:390,height:844});assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await page.evaluate(()=>navigator.serviceWorker.ready);await page.waitForFunction(()=>navigator.serviceWorker.controller!==null);await page.context().setOffline(true);await page.reload();await ready(12);await page.context().setOffline(false);
 await page.goto(root+'/'+partHref(vid,'engine.controls.cable_parking_two_sheath'));await page.waitForSelector('.part-model-canvas[data-part-state="ready"]');assert.deepEqual(errors,[]);
 console.log('CONTROL_CABLES_BROWSER_PASS: 22 separate models, four Bowden cables, linkage close-up, 37 full cable instances, mobile and offline');
}finally{await browser.close()}
