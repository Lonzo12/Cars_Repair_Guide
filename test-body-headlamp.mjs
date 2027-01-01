import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const car=getAssembly(vid,'vehicle_systems'),lamp=getAssembly(vid,'body_front_headlamps');
const rh=getAssembly(vid,'body_headlamp_rh'),lh=getAssembly(vid,'body_headlamp_lh');
for(const [a,n,u] of [[lamp,42,23],[rh,21,17],[lh,21,17],[car,GLOBAL_COUNTS.physical,GLOBAL_COUNTS.unique]]){
 assert.equal(validateAssembly(vid,a),n);assert.equal(a.initialVisible.length,a===car?GLOBAL_COUNTS.overview:n);assert.equal(new Set(assemblyInstances(a).map(i=>i.partId)).size,u);assert(assemblyPresentation(a).mirrorX);
}
const parts=filterParts(getVehicle(vid));assert.equal(parts.length,GLOBAL_COUNTS.catalog);
const lp=parts.filter(p=>p.id.startsWith('electric.headlamp.'));assert.equal(lp.length,21);
for(const p of lp){assert.equal(partGroup(p).id,'electrical')}
const whole=assemblyInstances(car),all=assemblyInstances(lamp);
for(const i of all){let id='body-lamp/'+i.id;let v=whole.find(x=>x.id===(car.physicalAliases[id]||id));assert(v,i.id);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation)}
assert.equal(all.filter(i=>i.id.startsWith('existing-')).length,2);
assert.equal(whole.filter(i=>i.partId==='electric.headlamp.h4').length,2);
assert.equal(whole.filter(i=>i.partId==='electric.headlamp.case_lh').length,1);
for(const a of [rh,lh])for(const i of assemblyInstances(a)){const p=all.find(x=>x.id===i.id);assert(p);assert.equal(p.partId,i.partId);assert.deepEqual(p.position,i.position)}
assert(assemblyInstances(rh).filter(i=>!i.id.startsWith('existing-')).every(i=>i.position[0]>.3));assert(assemblyInstances(lh).filter(i=>!i.id.startsWith('existing-')).every(i=>i.position[0]<-.3));
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-headlamp-'+n+'.png'})}};
 for(const [a,n,name] of [[lamp,42,'pair'],[rh,21,'right'],[lh,21,'left']]){
  await p.goto(root+'/'+assemblyHref(vid,a.id));await ready(n);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x');await shot(name+'-overview');
  await p.locator('button[data-vehicle-view="rear"]').click();await shot(name+'-rear');
  await p.locator('button[data-vehicle-view="front"]').click();
  await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot(name+'-exploded');
  await p.locator('#assembly-overview').click();await ready(n);
 }
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(21);await p.context().setOffline(false);
 await p.goto(root+'/'+partHref(vid,'electric.headlamp.turn_bulb'));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');assert.deepEqual(errors,[]);
 console.log('BODY_HEADLAMP_BROWSER_PASS: 13 new models, 42 combined instances, both handed lamps, 2 shared seals, mobile/offline');
}finally{await browser.close()}
