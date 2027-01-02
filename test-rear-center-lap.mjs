import {GLOBAL_COUNTS} from './test-vehicle-counts.mjs';
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import fs from 'node:fs';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const a=getAssembly(vid,'body_rear_center_lap'),car=getAssembly(vid,'vehicle_systems'),mounted=getAssembly(vid,'body_rear_center_lap_mounted'),seats=getAssembly(vid,'body_rear_seat_with_all_buckles'),rests=getAssembly(vid,'body_rear_restraints_complete');
const cases=[[a,12,12],[mounted,16,14],[seats,128,98],[rests,56,56]];
for(const [v,n,ov] of cases){assert.equal(validateAssembly(vid,v),n);assert.equal(v.initialVisible.length,ov);assert(assemblyPresentation(v).mirrorX);}
const all=assemblyInstances(a),whole=assemblyInstances(car),parts=filterParts(getVehicle(vid));assert.equal(whole.length,GLOBAL_COUNTS.physical);assert.equal(parts.length,GLOBAL_COUNTS.catalog);
const np=parts.filter(p=>p.id.startsWith('body.structure.rear_center_lap_'));assert.equal(np.length,5);assert(np.every(p=>partGroup(p).id==='structure'&&p.geometryCertainty.includes('оценочно')));
for(const p of np){assert(p.oemReference.includes('73350-46010'));assert.equal(all.filter(i=>i.partId===p.id).length,1);assert.equal(whole.filter(i=>i.partId===p.id).length,1);}
for(const n of ['ribbon','buckle_strap']){const p=np.find(p=>p.id.endsWith('_'+n));const b=fs.readFileSync(p.asset);const j=JSON.parse(b.subarray(20,20+b.readUInt32LE(12)));assert(j.images?.length>0);assert(j.materials.some(m=>m.pbrMetallicRoughness?.baseColorTexture));}
for(const i of all){const v=whole.find(x=>x.id==='body-rear-center-lap/'+i.id);assert(v,i.id);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation);assert(car.initialVisible.includes(v.id));}
const section=car.sections.find(x=>x.id==='body-rear-center-lap');assert.equal(section.groupIds.length,4);assert.equal(section.sharedInstanceIds.length,4);
for(const i of assemblyInstances(mounted).filter(x=>x.id.startsWith('existing-'))){const v=whole.find(x=>x.id===car.physicalAliases['body-rear-center-lap/'+i.id]);assert(v,i.id);assert.equal(i.partId,v.partId);assert.deepEqual(i.position,v.position);assert.deepEqual(i.rotation,v.rotation);}
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n&&+e.dataset.renderTriangles>0},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-rear-center-lap-'+n+'.png'})}};
 const route=async(id,n)=>{await p.goto(root+'/'+assemblyHref(vid,id));await ready(n);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x');};
 await route(a.id,12);await shot('assembly');await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('exploded');
 await route(mounted.id,14);await shot('mounted');await p.locator('#assembly-show-all').click();await ready(16);await shot('all');
 await p.locator('[data-group-check="seat-context"]').uncheck();await ready(12);
 await route(seats.id,98);await shot('seat');await p.locator('#assembly-show-all').click();await ready(128);await shot('seat-all');
 await route(rests.id,56);await shot('restraints');
 await route(mounted.id,14);await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(14);await p.context().setOffline(false);
 await p.setViewportSize({width:1440,height:1024});
 for(const q of np){await p.goto(root+'/'+partHref(vid,q.id));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await shot(q.id.replace('body.structure.rear_center_lap_','part-'));}
 assert.deepEqual(errors,[]);console.log('REAR_CENTER_LAP_BROWSER_PASS 5 originals, 12 physical, four contexts, RHD, mobile/offline');
}finally{await browser.close()}
