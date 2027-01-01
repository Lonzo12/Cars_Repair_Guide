import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts} from './vehicle-registry.js';
const counts={a244l_case:74,a244l_differential:106,a244l_transaxle_partial:340};
for(const [id,n] of Object.entries(counts))assert.equal(validateAssembly(vid,getAssembly(vid,id)),n);
assert.equal(filterParts(getVehicle(vid)).length,GLOBAL_COUNTS.catalog);
const all=assemblyInstances(getAssembly(vid,'a244l_transaxle_partial'));
assert.equal(new Set(all.map(x=>x.partId)).size,90);
for(const [id,prefix] of [['a244l_case','case/'],['a244l_differential','differential/'],['a244l_converter_interface','converter/']]){
 for(const i of assemblyInstances(getAssembly(vid,id))){const j=all.find(x=>x.id===prefix+i.id);assert(j);assert.equal(i.partId,j.partId);assert.deepEqual(i.position,j.position);assert.deepEqual(i.rotation,j.rotation)}
}
for(const [id,n] of [['case_pan_bolt',18],['diff_side_gear',2],['diff_spider_gear',2],['diff_bearing_roller',36],['diff_pinion_bearing_roller',30]])assert.equal(all.filter(x=>x.partId==='engine.transmission.a244l_'+id).length,n)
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
  const a=await host.locator('canvas').screenshot();await p.locator('#assembly-disassemble').click();
  await p.waitForSelector('.part-model-canvas[data-explode="1"]');assert(!a.equals(await host.locator('canvas').screenshot()));await shot(id+'-exploded');
 }
 await p.locator('[data-isolate-group="case-pan"]').click();await ready(23);await shot('a244l-sump-group');
 await p.locator('[data-isolate-group="differential-bevel-gears"]').click();await ready(10);await shot('a244l-spider-group');
 await p.locator('[data-isolate="differential/spider-gear-1"]').click();await ready(1);
 await p.goto(root+'/'+partHref(vid,'engine.transmission.a244l_diff_bearing_roller'));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');assert((await host.locator('canvas').screenshot()).length>1500);
 await p.goto(root+'/'+assemblyHref(vid,'a244l_transaxle_partial'));await ready(340);await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('a244l-partial-mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(340);await p.context().setOffline(false);assert.deepEqual(errs,[]);
 console.log('A244L_CASE_BROWSER_PASS: 90 assets, instance identity, assembly/explode/isolate/individual/mobile/offline');
}finally{await browser.close()}
