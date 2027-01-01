import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,getPart} from './vehicle-registry.js';
const counts={a244l_parking_linkage:25,a244l_throttle_cable:7,a244l_atf_cooling:29};
for(const [id,n] of Object.entries(counts))assert.equal(validateAssembly(vid,getAssembly(vid,id)),n);
assert.equal(filterParts(getVehicle(vid)).length,GLOBAL_COUNTS.catalog);
const cool=assemblyInstances(getAssembly(vid,'a244l_atf_cooling'));
const rad=assemblyInstances(getAssembly(vid,'radiator_module')).filter(x=>x.partId.startsWith('engine.cooling.radiator_at_'));
const shared=cool.filter(x=>x.id.startsWith('radiator/'));assert.equal(rad.length,9);assert.equal(shared.length,9);
const near=(a,b)=>a.every((v,k)=>Math.abs(v-b[k])<1e-7);
for(const x of rad){assert(shared.some(y=>y.partId===x.partId&&near(y.position,x.position.map((z,k)=>z+[.2045,.125,.390][k]))));}
const names=Object.keys(counts).flatMap(id=>assemblyInstances(getAssembly(vid,id))).map(x=>x.partId);
assert.equal(new Set(names.filter(n=>n.startsWith('engine.transmission.'))).size,41);
for(const n of names)assert(getPart(vid,n));
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errs=[];p.on('pageerror',e=>errs.push(e.message));const host=p.locator('.part-model-canvas');
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.partState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1')await p.screenshot({path:'docs/'+n+'.png'})};
 for(const [id,n] of Object.entries(counts)){
  await p.goto(root+'/'+assemblyHref(vid,id));await ready(n);console.log('ready',id,n);await shot(id+'-assembled');
  const a=await host.locator('canvas').screenshot();await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');assert(!a.equals(await host.locator('canvas').screenshot()));await shot(id+'-exploded');
 }
 const g=getAssembly(vid,'a244l_atf_cooling').groups.find(x=>x.id==='inlet');await p.locator('[data-isolate-group="inlet"]').click();await ready(g.instances.length);await shot('a244l-atf-inlet-isolated');
 const button=p.locator('[data-isolate="inlet-tube"]');const detail=p.locator('details.assembly-group').filter({has:button});if(!await detail.evaluate(e=>e.open))await detail.locator(':scope > summary').click();await button.click();await ready(1);
 await p.goto(root+'/'+partHref(vid,'engine.transmission.a244l_link_pawl'));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');assert((await host.locator('canvas').screenshot()).length>1800);
 await p.goto(root+'/'+assemblyHref(vid,'a244l_parking_linkage'));await ready(25);await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('a244l-parking-mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(25);await p.context().setOffline(false);assert.deepEqual(errs,[]);
 console.log('A244L_LINKAGE_BROWSER_PASS: all 41 assets, 3 assemblies, radiator shared datum, exploded, individual part, mobile/offline');
}finally{await browser.close()}
