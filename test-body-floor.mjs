import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const car=getAssembly(vid,'vehicle_systems'),floor=getAssembly(vid,'body_floor_structure');
for(const [a,n,v,u] of [[floor,69,63,61],[car,GLOBAL_COUNTS.physical,GLOBAL_COUNTS.overview,GLOBAL_COUNTS.unique]]){assert.equal(validateAssembly(vid,a),n);assert.equal(a.initialVisible.length,v);assert.equal(new Set(assemblyInstances(a).map(i=>i.partId)).size,u)}
const parts=filterParts(getVehicle(vid));assert.equal(parts.length,GLOBAL_COUNTS.catalog);const newParts=parts.filter(p=>p.id.startsWith('body.structure.floor_'));assert.equal(newParts.length,54);
for(const p of newParts){assert.equal(partGroup(p).id,'structure');assert(p.geometryCertainty.includes('оценочные'))}
const whole=assemblyInstances(car),all=assemblyInstances(floor);
for(const i of all){let id='body-floor/'+i.id;let v=whole.find(x=>x.id===(car.physicalAliases[id]||id));assert(v,i.id);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation)}
assert(assemblyPresentation(floor).mirrorX);
const well=getAssembly(vid,'body_floor_spare_well');assert.equal(validateAssembly(vid,well),8);assert.equal(well.initialVisible.length,7);assert(assemblyPresentation(well).mirrorX);
assert.equal(all.filter(i=>i.id.startsWith('spare-wheel/')).length,5);
assert.equal(whole.filter(i=>i.partId.endsWith('spare_tyre_t115_70d14')).length,1);
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(240000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-floor-'+n+'.png'})}};
 await p.goto(root+'/'+assemblyHref(vid,floor.id));await ready(63);
 assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x');
 await shot('overview');
 await p.locator('#assembly-show-all').click();await ready(69);
 await shot('with-spare');
 await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('exploded');
 await p.locator('#assembly-overview').click();await ready(63);
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(63);await p.context().setOffline(false);
 await p.goto(root+'/'+assemblyHref(vid,well.id));await ready(7);await shot('spare-well');
 await p.goto(root+'/'+partHref(vid,'body.structure.floor_rear_pan'));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');assert.deepEqual(errors,[]);
 console.log('BODY_FLOOR_BROWSER_PASS: 54 new parts, 69 instances including original spare and service hatch, mobile, offline');
}finally{await browser.close()}
