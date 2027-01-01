import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts} from './vehicle-registry.js';
const counts={front_brake_lh:35,front_brake_rh:35,front_disc_brakes:70};
for(const [id,n] of Object.entries(counts))assert.equal(validateAssembly(vid,getAssembly(vid,id)),n);
assert.equal(filterParts(getVehicle(vid)).length,GLOBAL_COUNTS.catalog);
const lh=getAssembly(vid,'front_brake_lh'),rh=getAssembly(vid,'front_brake_rh'),pair=getAssembly(vid,'front_disc_brakes'),car=getAssembly(vid,'vehicle_systems');
assert.equal(lh.initialVisible.length,29);assert.equal(rh.initialVisible.length,29);assert.equal(pair.initialVisible.length,58);
const all=assemblyInstances(pair),whole=assemblyInstances(car);
assert.equal(new Set(all.map(x=>x.partId)).size,27);assert.equal(whole.length,GLOBAL_COUNTS.physical);
const near=(a,b)=>a.every((x,k)=>Math.abs(x-b[k])<1e-7);
for(const i of all){const id='frontbrakes/'+i.id,target=car.physicalAliases[id];const j=whole.find(x=>x.id===(target||id));assert(j);assert.equal(j.partId,i.partId);assert(near(j.position,i.position));assert(near(j.rotation,i.rotation))}
for(const a of [lh,rh]){
 const ii=assemblyInstances(a);assert.equal(ii.filter(x=>x.partId==='engine.brakes.front_brake_pad').length,2);
 assert.equal(ii.filter(x=>x.partId==='engine.brakes.front_brake_slide_dust_boot').length,4);
 assert.equal(ii.filter(x=>x.partId.includes('front_brake_shim_')).length,4);
}
assert.equal(whole.filter(i=>i.partId==='engine.brakes.front_hub_vented_disc').length,2);
assert.equal(whole.filter(i=>i.partId.startsWith('engine.suspension.front_hub_knuckle_')&&i.partId.endsWith('_lh')).length,1);
assert.equal(Object.keys(car.physicalAliases).filter(x=>x.startsWith('frontbrakes/')).length,4);
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(240000);const errs=[];p.on('pageerror',e=>errs.push(e.message));
 const host=p.locator('.part-model-canvas'),ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1')await p.screenshot({path:'docs/'+n+'.png'})};
 for(const a of [lh,rh]){
  await p.goto(root+'/'+assemblyHref(vid,a.id));await ready(29);await shot(a.id+'-overview');
  await p.locator('#assembly-show-all').click();await ready(35);
  await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot(a.id+'-exploded');
  await p.locator('[data-isolate-group="body"]').click();await ready(7);await shot(a.id+'-cylinder');
  await p.locator('[data-isolate-group="pads"]').click();await ready(11);await shot(a.id+'-pads');
  await p.locator('[data-isolate-group="slides"]').click();await ready(8);
 }
 await p.goto(root+'/'+partHref(vid,'engine.brakes.front_brake_piston'));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');assert((await host.locator('canvas').screenshot()).length>1800);assert((await p.locator('.part-dims').innerText()).includes('51 мм'));await shot('front-brake-piston-individual');
 await p.goto(root+'/'+assemblyHref(vid,pair.id));await ready(58);await shot('front-disc-brakes-overview');
 await p.locator('#assembly-show-all').click();await ready(70);await p.locator('button[data-explode-mode="parts"]').click();await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('front-disc-brakes-exploded');
 await p.locator('[data-isolate-section="lh"]').click();await ready(35);await p.locator('[data-isolate-section="rh"]').click();await ready(35);
 await p.locator('#assembly-overview').click();await ready(58);await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('front-disc-brakes-mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(58);await p.context().setOffline(false);
 assert.deepEqual(errs,[]);console.log('FRONT_BRAKES_BROWSER_PASS: 24 new meshes, 70 pair, cylinder/pads/slides, exact vehicle aliases, mobile/offline');
}finally{await browser.close()}
