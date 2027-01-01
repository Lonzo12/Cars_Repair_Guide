import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts} from './vehicle-registry.js';
const counts={a244l_forward_clutch:51,a244l_direct_clutch:46,a244l_second_brake:77,a244l_clutch_train:174};
for(const [id,n] of Object.entries(counts))assert.equal(validateAssembly(vid,getAssembly(vid,id)),n);
assert.equal(filterParts(getVehicle(vid)).length,GLOBAL_COUNTS.catalog);
const all=assemblyInstances(getAssembly(vid,'a244l_clutch_train'));assert.equal(new Set(all.map(x=>x.partId)).size,64);
for(const [id,prefix] of [['a244l_forward_clutch','forward/'],['a244l_direct_clutch','direct/'],['a244l_second_brake','second/']]){
 for(const i of assemblyInstances(getAssembly(vid,id))){const j=all.find(x=>x.id===prefix+i.id);assert(j);assert.equal(i.partId,j.partId);assert.deepEqual(i.position,j.position);assert.deepEqual(i.rotation,j.rotation)}
}
for(const [name,n] of [['forward_friction',4],['direct_friction',4],['second_friction',3],['forward_return_spring',12],['direct_return_spring',14],['second_return_spring',16],['input_needle_roller',18],['sun_needle_roller',18],['second_oneway_sprag',16]])assert.equal(all.filter(x=>x.partId==='engine.transmission.a244l_clutch_'+name).length,n);
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errs=[];p.on('pageerror',e=>errs.push(e.message));
 const host=p.locator('.part-model-canvas');
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.partState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1')await p.screenshot({path:'docs/'+n+'.png'})};
 for(const [id,n] of Object.entries(counts)){
  await p.goto(root+'/'+assemblyHref(vid,id));await ready(n);console.log('ready',id,n);
  await shot(id+'-assembled');const a=await host.locator('canvas').screenshot();await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');assert(!a.equals(await host.locator('canvas').screenshot()));await shot(id+'-exploded');
 }
 await p.locator('[data-isolate-group="forward-forward-pack"]').click();await ready(10);await shot('a244l-forward-pack-group');
 await p.locator('[data-isolate-group="forward-forward-piston"]').click();await ready(17);await shot('a244l-forward-piston-group');
 await p.locator('[data-isolate-group="direct-servo"]').click();await ready(10);await shot('a244l-direct-servo-group');
 await p.locator('[data-isolate="direct/band-servo-piston"]').click();await ready(1);
 await p.goto(root+'/'+partHref(vid,'engine.transmission.a244l_clutch_forward_friction'));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');assert((await host.locator('canvas').screenshot()).length>2000);
 await p.goto(root+'/'+assemblyHref(vid,'a244l_clutch_train'));await ready(174);await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('a244l-clutch-train-mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(174);await p.context().setOffline(false);assert.deepEqual(errs,[]);
 console.log('A244L_CLUTCH_BROWSER_PASS: 64 assets, instance identity, assembly/explode/isolate/individual/mobile/offline');
}finally{await browser.close()}
