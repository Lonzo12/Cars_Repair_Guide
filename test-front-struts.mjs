import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts} from './vehicle-registry.js';
const counts={front_strut_lh:59,front_strut_rh:59,front_struts:118};
for(const [id,n] of Object.entries(counts))assert.equal(validateAssembly(vid,getAssembly(vid,id)),n);
assert.equal(filterParts(getVehicle(vid)).length,GLOBAL_COUNTS.catalog);
const lh=getAssembly(vid,'front_strut_lh'),rh=getAssembly(vid,'front_strut_rh'),pair=getAssembly(vid,'front_struts'),car=getAssembly(vid,'vehicle_systems');
assert.equal(lh.initialVisible.length,25);assert.equal(rh.initialVisible.length,25);assert.equal(pair.initialVisible.length,50);
const all=assemblyInstances(pair),whole=assemblyInstances(car);
assert.equal(new Set(all.map(x=>x.partId)).size,36);assert.equal(whole.length,GLOBAL_COUNTS.physical);
const near=(a,b)=>a.every((x,k)=>Math.abs(x-b[k])<1e-7);
for(const i of all){const id='frontstruts/'+i.id,target=car.physicalAliases[id];const j=whole.find(x=>x.id===(target||id));assert(j);assert.equal(j.partId,i.partId);assert(near(j.position,i.position));assert(near(j.rotation,i.rotation))}
for(const a of [lh,rh]){
 const ii=assemblyInstances(a);assert.equal(ii.filter(x=>x.partId==='engine.suspension.front_strut_top_bearing_ball').length,16);
 assert.equal(ii.filter(x=>x.partId==='engine.suspension.front_strut_mount_stud').length,3);
 assert.equal(ii.filter(x=>x.partId==='engine.suspension.front_strut_coil_spring').length,1);
}
assert.equal(Object.keys(car.physicalAliases).filter(x=>x.startsWith('frontstruts/')).length,14);
assert.equal(whole.filter(x=>x.partId==='engine.suspension.front_hub_knuckle_strut_bolt').length,4);
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(240000);const errs=[];p.on('pageerror',e=>errs.push(e.message));
 const host=p.locator('.part-model-canvas'),ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1')await p.screenshot({path:'docs/'+n+'.png'})};
 for(const a of [lh,rh]){
  await p.goto(root+'/'+assemblyHref(vid,a.id));await ready(25);await shot(a.id+'-overview');
  await p.locator('#assembly-show-all').click();await ready(59);
  await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot(a.id+'-exploded');
  await p.locator('[data-isolate-group="valves"]').click();await ready(13);await shot(a.id+'-valves');
  await p.locator('[data-isolate-group="mount"]').click();await ready(30);await shot(a.id+'-mount');
 }
 await p.goto(root+'/'+partHref(vid,'engine.suspension.front_strut_coil_spring'));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');assert((await host.locator('canvas').screenshot()).length>1800);await shot('front-strut-spring-individual');
 await p.goto(root+'/'+assemblyHref(vid,pair.id));await ready(50);await shot('front-struts-pair-overview');
 await p.locator('#assembly-show-all').click();await ready(118);await p.locator('button[data-explode-mode="parts"]').click();await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('front-struts-pair-exploded');
 await p.locator('[data-isolate-section="lh"]').click();await ready(59);await p.locator('[data-isolate-section="rh"]').click();await ready(59);
 await p.locator('#assembly-overview').click();await ready(50);await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('front-struts-pair-mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(50);await p.context().setOffline(false);
 assert.deepEqual(errs,[]);console.log('FRONT_STRUTS_BROWSER_PASS: 31 new assets, 118 instances, valves and mount, aliases, mobile/offline');
}finally{await browser.close()}
