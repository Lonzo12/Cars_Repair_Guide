import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts} from './vehicle-registry.js';
const counts={a244l_drive_plate:16,a244l_torque_converter:119,a244l_front_oil_pump:25,a244l_converter_interface:160};
for(const [id,n] of Object.entries(counts))assert.equal(validateAssembly(vid,getAssembly(vid,id)),n)
assert.equal(filterParts(getVehicle(vid)).length,GLOBAL_COUNTS.catalog);
const all=assemblyInstances(getAssembly(vid,'a244l_converter_interface'));
assert.equal(new Set(all.map(x=>x.partId)).size,40);
for(const [sub,prefix] of [['a244l_drive_plate','drive/'],['a244l_torque_converter','converter/'],['a244l_front_oil_pump','pump/']]){
 const original=assemblyInstances(getAssembly(vid,sub));
 for(const i of original){
  const j=all.find(x=>x.id===prefix+i.id);assert(j);assert.equal(j.partId,i.partId);assert.deepEqual(j.position,i.position);assert.deepEqual(j.rotation,i.rotation);
 }
}
for(const [name,n] of [['impeller_vane',30],['turbine_vane',26],['stator_vane',16],['stator_oneway_sprag',12],['converter_pad',6],['drive_crank_bolt',6]]){
 assert.equal(all.filter(x=>x.partId==='engine.transmission.a244l_'+name).length,n);
}
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errs=[];p.on('pageerror',e=>errs.push(e.message));
 const host=p.locator('.part-model-canvas');
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.partState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1')await p.screenshot({path:'docs/'+n+'.png'})};
 for(const [id,n] of Object.entries(counts)){
  await p.goto(root+'/'+assemblyHref(vid,id));await ready(n);console.log('ready',id,n);
  await shot(id+'-assembled');
  const a=await host.locator('canvas').screenshot();
  await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');assert(!a.equals(await host.locator('canvas').screenshot()));await shot(id+'-exploded');
 }
 await p.locator('[data-isolate-group="converter-impeller"]').click();await ready(32);await shot('a244l-impeller-group');
 await p.locator('[data-isolate="converter/impeller-vane-01"]').click();await ready(1);
 await p.goto(root+'/'+partHref(vid,'engine.transmission.a244l_impeller_vane'));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');assert((await host.locator('canvas').screenshot()).length>2000);
 await p.goto(root+'/'+assemblyHref(vid,'a244l_converter_interface'));await ready(160);await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('a244l-interface-mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(160);await p.context().setOffline(false);assert.deepEqual(errs,[]);
 console.log('A244L_CONVERTER_BROWSER_PASS: 40 distinct assets, physical instance identity, explode, isolate, single part, mobile, offline');
}finally{await browser.close()}
