import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts} from './vehicle-registry.js';
const member=getAssembly(vid,'front_steering_support'),covers=getAssembly(vid,'front_engine_undercovers'),car=getAssembly(vid,'vehicle_systems');
assert.equal(validateAssembly(vid,member),5);assert.equal(validateAssembly(vid,covers),11);assert.equal(validateAssembly(vid,car),GLOBAL_COUNTS.physical);
assert.equal(filterParts(getVehicle(vid)).length,GLOBAL_COUNTS.catalog);
const all=assemblyInstances(car);
const partCount=(a,key)=>assemblyInstances(a).filter(i=>i.partId==='engine.suspension.front_support_'+key).length;
for(const [n,c] of [['steering_member',1],['brace',2],['member_bolt',2]])assert.equal(partCount(member,n),c);
for(const [n,c] of [['undercover_lh',1],['undercover_rh',1],['cover_bolt',4],['cover_nut',4],['cover_clip',1]])assert.equal(partCount(covers,n),c);
for(const a of [member,covers])for(const i of assemblyInstances(a)){const j=all.find(x=>x.id===a.id+'/'+i.id);assert(j);assert.equal(j.partId,i.partId);assert.deepEqual(j.position,i.position);assert.deepEqual(j.rotation,i.rotation);assert.equal(car.initialVisible.includes(j.id),a===member)}
const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await b.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(240000);const errs=[];p.on('pageerror',e=>errs.push(e.message));
 const host=p.locator('.part-model-canvas'),ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1')await p.screenshot({path:'docs/'+n+'.png'})};
 for(const [a,count,groups] of [[member,5,[['member',3],['braces',2]]],[covers,11,[['lh',5],['rh',5],['clip',1]]]]){
  await p.goto(root+'/'+assemblyHref(vid,a.id));await ready(count);await shot(a.id+'-overview');
  await p.locator('#assembly-show-all').click();await ready(count);
  await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot(a.id+'-exploded');
  for(const [g,n] of groups){await p.locator('[data-isolate-group="'+g+'"]').click();await ready(n)}
  await p.locator('#assembly-overview').click();await ready(count);
 }
 for(const n of ['steering_member','undercover_lh','cover_clip']){
  await p.goto(root+'/'+partHref(vid,'engine.suspension.front_support_'+n));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');assert((await host.locator('canvas').screenshot()).length>1000);await shot('front-support-'+n)
 }
 await p.goto(root+'/'+assemblyHref(vid,covers.id));await ready(11);
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('front-engine-undercover-mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(11);await p.context().setOffline(false);
 assert.deepEqual(errs,[]);console.log('FRONT_STEERING_SUPPORT_BROWSER_PASS: 8 physical models, 16 copies, catalogue, isolated details, exploded, mobile/offline');
}finally{await b.close()}
