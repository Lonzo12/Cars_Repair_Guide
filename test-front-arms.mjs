import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts} from './vehicle-registry.js';
const counts={front_lower_arm_lh:24,front_lower_arm_rh:24,front_stabilizer:31,front_lower_suspension:79};
for(const [id,n] of Object.entries(counts))assert.equal(validateAssembly(vid,getAssembly(vid,id)),n);
assert.equal(filterParts(getVehicle(vid)).length,GLOBAL_COUNTS.catalog);
const lh=getAssembly(vid,'front_lower_arm_lh'),rh=getAssembly(vid,'front_lower_arm_rh'),stab=getAssembly(vid,'front_stabilizer'),pair=getAssembly(vid,'front_lower_suspension'),car=getAssembly(vid,'vehicle_systems');
assert.equal(lh.initialVisible.length,23);assert.equal(rh.initialVisible.length,23);assert.equal(pair.initialVisible.length,77);
const all=assemblyInstances(pair),whole=assemblyInstances(car);
assert.equal(new Set(all.map(x=>x.partId)).size,32);assert.equal(whole.length,GLOBAL_COUNTS.physical);
const near=(a,b)=>a.every((x,k)=>Math.abs(x-b[k])<1e-7);
for(const i of all){const id='frontarms/'+i.id,target=car.physicalAliases[id];const j=whole.find(x=>x.id===(target||id));assert(j);assert.equal(j.partId,i.partId);assert(near(j.position,i.position));assert(near(j.rotation,i.rotation))}
for(const a of [lh,rh]){
 const ii=assemblyInstances(a);for(const [name,n] of [['ball_mount_stud',2],['ball_mount_nut',2],['ball_mount_bolt',1],['ball_stud',1],['ball_cotter',1],['bushing_front',1],['bushing_rear',1]])assert.equal(ii.filter(x=>x.partId==='engine.suspension.front_arm_'+name).length,n,name);
}
for(const [name,n] of [['stabilizer_bar',1],['stabilizer_bush',2],['stabilizer_bracket',2],['stabilizer_link_bolt',2],['stabilizer_link_cushion',8],['stabilizer_link_retainer',8],['stabilizer_link_nut',4]])assert.equal(assemblyInstances(stab).filter(x=>x.partId==='engine.suspension.front_arm_'+name).length,n,name);
assert.equal(Object.keys(car.physicalAliases).filter(x=>x.startsWith('frontarms/')).length,2);
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(240000);const errs=[];p.on('pageerror',e=>errs.push(e.message));
 const host=p.locator('.part-model-canvas'),ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1')await p.screenshot({path:'docs/'+n+'.png'})};
 for(const a of [lh,rh]){
  await p.goto(root+'/'+assemblyHref(vid,a.id));await ready(23);await shot(a.id+'-overview');
  await p.locator('#assembly-show-all').click();await ready(24);
  await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot(a.id+'-exploded');
  await p.locator('[data-isolate-group="ball-joint"]').click();await ready(12);await shot(a.id+'-ball-joint');
 }
 await p.goto(root+'/'+partHref(vid,'engine.suspension.front_arm_arm_lh'));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');assert((await host.locator('canvas').screenshot()).length>1800);await shot('front-arm-individual');
 await p.goto(root+'/'+assemblyHref(vid,stab.id));await ready(31);await shot('front-stabilizer-overview');
 await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('front-stabilizer-exploded');
 await p.goto(root+'/'+assemblyHref(vid,pair.id));await ready(77);await shot('front-lower-suspension-overview');
 await p.locator('#assembly-show-all').click();await ready(79);await p.locator('button[data-explode-mode="parts"]').click();await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('front-lower-suspension-exploded');
 await p.locator('[data-isolate-section="lh"]').click();await ready(24);
 await p.locator('[data-isolate-section="rh"]').click();await ready(24);
 await p.locator('[data-isolate-section="stabilizer"]').click();await ready(31);
 await p.locator('#assembly-overview').click();await ready(77);await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('front-lower-suspension-mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(77);await p.context().setOffline(false);
 assert.deepEqual(errs,[]);console.log('FRONT_LOWER_ARMS_BROWSER_PASS: 30 new assets, 79 instances, individual arms, ball joint, stabilizer, aliases, mobile/offline');
}finally{await browser.close()}
