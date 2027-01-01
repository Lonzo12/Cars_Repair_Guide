import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts} from './vehicle-registry.js';
const counts={a244l_atf_strainer:7,a244l_accumulators:22,a244l_valve_body_core:73};
for(const [id,n] of Object.entries(counts))assert.equal(validateAssembly(vid,getAssembly(vid,id)),n);
assert.equal(filterParts(getVehicle(vid)).length,GLOBAL_COUNTS.catalog);
const all=assemblyInstances(getAssembly(vid,'a244l_valve_body_core'));assert.equal(new Set(all.map(x=>x.partId)).size,46);
for(const [id,pr] of [['a244l_atf_strainer','filter/'],['a244l_accumulators','acc/']])for(const i of assemblyInstances(getAssembly(vid,id))){const j=all.find(x=>x.id===pr+i.id);assert(j);assert.equal(j.partId,i.partId);assert.deepEqual(j.position,i.position)}
assert.equal(all.filter(x=>x.partId==='engine.transmission.a244l_vb_strainer_bolt').length,3);
const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await b.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errs=[];p.on('pageerror',e=>errs.push(e.message));const host=p.locator('.part-model-canvas');
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.partState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1')await p.screenshot({path:'docs/'+n+'.png'})};
 for(const [id,n] of Object.entries(counts)){
  await p.goto(root+'/'+assemblyHref(vid,id));await ready(n);console.log('ready',id,n);await shot(id+'-assembled');
  const a=await host.locator('canvas').screenshot();await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');assert(!a.equals(await host.locator('canvas').screenshot()));await shot(id+'-exploded');
 }
 await p.locator('[data-isolate-group="body-castings"]').click();await ready(2);await shot('a244l-vb-castings-group');
 await p.locator('[data-isolate-group="filter-filter"]').click();await ready(7);await shot('a244l-vb-filter-group');
 await p.locator('[data-isolate="filter/mesh"]').click();await ready(1);
 await p.goto(root+'/'+partHref(vid,'engine.transmission.a244l_vb_strainer_mesh'));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');assert((await host.locator('canvas').screenshot()).length>1800);
 await p.goto(root+'/'+assemblyHref(vid,'a244l_valve_body_core'));await ready(73);await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('a244l-vb-core-mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(73);await p.context().setOffline(false);assert.deepEqual(errs,[]);
 console.log('A244L_VALVE_CORE_BROWSER_PASS: 46 physical assets; castings/filter/accumulators, isolation, individual, mobile, offline');
}finally{await b.close()}
