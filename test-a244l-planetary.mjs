import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts} from './vehicle-registry.js';
const counts={a244l_planetary_rows:199,a244l_reverse_brake:34,a244l_counter_gears:60,a244l_mechanical_train:466};
for(const [id,n] of Object.entries(counts))assert.equal(validateAssembly(vid,getAssembly(vid,id)),n);
assert.equal(filterParts(getVehicle(vid)).length,GLOBAL_COUNTS.catalog);
const all=assemblyInstances(getAssembly(vid,'a244l_mechanical_train'));assert.equal(new Set(all.map(x=>x.partId)).size,125);
const sun='engine.transmission.a244l_clutch_sun_gear';
assert.equal(all.filter(x=>x.partId===sun).length,1);
assert.equal(all.filter(x=>x.partId==='engine.transmission.a244l_clutch_second_flange').length,2);
for(const [id,prefix] of [['a244l_clutch_train','clutches/'],['a244l_planetary_rows','planetary/'],['a244l_reverse_brake','reverse/'],['a244l_counter_gears','counter/']]){
 for(const i of assemblyInstances(getAssembly(vid,id))){
  const j= i.id==='shared-sun-gear'?all.find(x=>x.partId===sun):all.find(x=>x.id===prefix+i.id);
  assert(j);assert.equal(i.partId,j.partId);assert.deepEqual(i.position,j.position);assert.deepEqual(i.rotation,j.rotation)
 }
}
for(const [name,n] of [['front_gear',3],['rear_gear',3],['front_needle_roller',36],['rear_needle_roller',36],['reverse_friction',5],['reverse_return_spring',18],['counter_ball',14],['counter_roller',16]])assert.equal(all.filter(x=>x.partId==='engine.transmission.a244l_planet_'+name).length,n);
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errs=[];p.on('pageerror',e=>errs.push(e.message));
 const host=p.locator('.part-model-canvas');const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.partState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1')await p.screenshot({path:'docs/'+n+'.png'})};
 for(const [id,n] of Object.entries(counts)){
  await p.goto(root+'/'+assemblyHref(vid,id));await ready(n);console.log('ready',id,n);await shot(id+'-assembled');
  const a=await host.locator('canvas').screenshot();await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');assert(!a.equals(await host.locator('canvas').screenshot()));await shot(id+'-exploded');
 }
 await p.locator('[data-isolate-group="planetary-front-carrier"]').click();await ready(53);await shot('a244l-front-planet-carrier-group');
 await p.locator('[data-isolate-group="counter-ball-bearing"]').click();await ready(18);await shot('a244l-counter-ball-group');
 await p.locator('[data-isolate="planetary/front-gear-1"]').click();await ready(1);
 await p.goto(root+'/'+partHref(vid,'engine.transmission.a244l_planet_front_needle_roller'));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');assert((await host.locator('canvas').screenshot()).length>1500);
 await p.goto(root+'/'+assemblyHref(vid,'a244l_mechanical_train'));await ready(466);await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('a244l-mechanical-train-mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(466);await p.context().setOffline(false);assert.deepEqual(errs,[]);
 console.log('A244L_PLANETARY_BROWSER_PASS: 125 assets, shared sun identity, repeated flange, isolation, mobile and offline');
}finally{await browser.close()}
