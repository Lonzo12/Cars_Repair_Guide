import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts} from './vehicle-registry.js';
const one=getAssembly(vid,'rear_hub'),pair=getAssembly(vid,'rear_wheel_ends'),car=getAssembly(vid,'vehicle_systems');
assert.equal(validateAssembly(vid,one),48);assert.equal(validateAssembly(vid,pair),97);assert.equal(validateAssembly(vid,car),GLOBAL_COUNTS.physical);
assert.equal(filterParts(getVehicle(vid)).length,GLOBAL_COUNTS.catalog);assert.equal(one.initialVisible.length,7);assert.equal(pair.initialVisible.length,15);
const all=assemblyInstances(pair),whole=assemblyInstances(car);assert.equal(new Set(all.map(i=>i.partId)).size,18);
assert.equal(car.physicalAliases['rearhubs/axle'],'rear_axle_beam/axle');
const origin=[-.10345,-.0683,-2.7196];
for(const i of all){const j=whole.find(x=>x.id===(car.physicalAliases['rearhubs/'+i.id]||'rearhubs/'+i.id));assert(j);assert.equal(j.partId,i.partId);assert(j.position.every((x,k)=>Math.abs(x-i.position[k]-origin[k])<1e-8));assert.deepEqual(j.rotation,i.rotation)}
for(const [n,c] of [['drum',1],['wheel_stud',4],['inner_roller',16],['outer_roller',14],['oil_seal',1],['abs_rotor',1],['claw_washer',1],['locknut',1],['lock_cap',1],['cotter_pin',1],['grease_cap',1]])assert.equal(assemblyInstances(one).filter(i=>i.partId==='engine.suspension.rear_hub_'+n).length,c);
assert.equal(whole.filter(i=>i.partId==='engine.suspension.rear_beam_axle').length,1);
assert.equal(whole.filter(i=>i.partId==='engine.suspension.rear_hub_drum').length,2);
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(240000);const errs=[];p.on('pageerror',e=>errs.push(e.message));
 const host=p.locator('.part-model-canvas'),ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1')await p.screenshot({path:'docs/'+n+'.png'})};
 await p.goto(root+'/'+assemblyHref(vid,one.id));await ready(7);await shot('rear-hub-overview');
 await p.locator('#assembly-show-all').click();await ready(48);await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('rear-hub-exploded');
 await p.locator('[data-isolate-group="inner-bearing"]').click();await ready(20);await shot('rear-hub-inner-bearing');await p.locator('[data-isolate-group="outer-bearing"]').click();await ready(17);await shot('rear-hub-outer-bearing');await p.locator('[data-isolate-group="lock"]').click();await ready(5);await shot('rear-hub-lock');
 for(const n of ['drum','inner_roller','abs_rotor']){await p.goto(root+'/'+partHref(vid,'engine.suspension.rear_hub_'+n));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');assert((await host.locator('canvas').screenshot()).length>1000);await shot('rear-hub-part-'+n)}
 await p.goto(root+'/'+assemblyHref(vid,pair.id));await ready(15);await shot('rear-wheel-ends-overview');
 await p.locator('#assembly-show-all').click();await ready(97);await p.locator('button[data-explode-mode="parts"]').click();await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('rear-wheel-ends-exploded');
 await p.locator('[data-isolate-section="lh"]').click();await ready(48);await p.locator('[data-isolate-section="rh"]').click();await ready(48);
 await p.locator('#assembly-overview').click();await ready(15);await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('rear-wheel-ends-mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(15);await p.context().setOffline(false);
 assert.deepEqual(errs,[]);console.log('REAR_HUB_BROWSER_PASS: 17 models, per-side 48 and pair 97, disassembled opposed bearings and lock hardware, mobile/offline');
}finally{await browser.close()}
