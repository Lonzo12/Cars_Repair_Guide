import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts} from './vehicle-registry.js';
const counts={a244l_underdrive:205,a244l_governor:21};for(const [id,n] of Object.entries(counts))assert.equal(validateAssembly(vid,getAssembly(vid,id)),n);
assert.equal(filterParts(getVehicle(vid)).length,GLOBAL_COUNTS.catalog);
const under=assemblyInstances(getAssembly(vid,'a244l_underdrive')),gov=assemblyInstances(getAssembly(vid,'a244l_governor'));
assert.equal(new Set(under.map(x=>x.partId)).size,54);assert.equal(new Set(gov.map(x=>x.partId)).size,15);
for(const [name,n] of [['ud_planet_pinion',3],['ud_planet_needle',30],['ud_clutch_disc_one',4],['ud_clutch_disc_two',4],['ud_bearing_one_roller',16],['ud_bearing_two_roller',14],['ud_oneway_sprag',16]])assert.equal(under.filter(x=>x.partId==='engine.transmission.a244l_'+name).length,n);
assert.equal(under.find(x=>x.id==='shaft').position[1],.014);assert.equal(under.find(x=>x.id==='shaft').position[2],-.082);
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
 await p.locator('[data-isolate-group="governor-body"]').click();await ready(11);await shot('a244l-governor-body-group');
 await p.goto(root+'/'+assemblyHref(vid,'a244l_underdrive'));await ready(205);await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');
 await p.locator('[data-isolate-group="planet"]').click();await ready(51);await shot('a244l-underdrive-planet-group');
 await p.locator('[data-isolate="gear-1"]').click();await ready(1);
 await p.goto(root+'/'+partHref(vid,'engine.transmission.a244l_gov_weight'));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');assert((await host.locator('canvas').screenshot()).length>1800);
 await p.goto(root+'/'+assemblyHref(vid,'a244l_underdrive'));await ready(205);await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('a244l-underdrive-mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(205);await p.context().setOffline(false);assert.deepEqual(errs,[]);
 console.log('A244L_UNDERDRIVE_BROWSER_PASS: 69 assets, secondary axis, separate governor, assembly/explode/isolate/individual/mobile/offline');
}finally{await b.close()}
