import {GLOBAL_COUNTS} from './test-vehicle-counts.mjs';
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const a=getAssembly(vid,'body_rear_seat_cushion'),car=getAssembly(vid,'vehicle_systems'),mounted=getAssembly(vid,'body_rear_seat_cushion_mounted'),frame=getAssembly(vid,'body_rear_seat_cushion_frame');
for(const [v,n,ov] of [[a,16,3],[mounted,21,8],[frame,14,14]]){assert.equal(validateAssembly(vid,v),n);assert.equal(v.initialVisible.length,ov);assert(assemblyPresentation(v).mirrorX)}
const all=assemblyInstances(a),whole=assemblyInstances(car),parts=filterParts(getVehicle(vid));
assert.equal(whole.length,GLOBAL_COUNTS.physical);assert.equal(parts.length,GLOBAL_COUNTS.catalog);
const np=parts.filter(p=>p.id.startsWith('body.structure.rear_seat_cushion_'));assert.equal(np.length,6);
assert(np.every(p=>partGroup(p).id==='structure'&&p.geometryCertainty.includes('оценочные')));
for(const [n,ref,count] of [['frame','71460-46140-B0',1],['spring','71460-46140-B0',9],['frame_loop','71460-46140-B0',2],['lock_hook','72693-20040',2],['pad','71503-46011',1],['cover','71075-46140-B0',1]]){
 const p=np.find(p=>p.id==='body.structure.rear_seat_cushion_'+n);assert(p.oemReference.includes(ref));assert.equal(all.filter(i=>i.partId===p.id).length,count);
}
for(const i of all){const v=whole.find(x=>x.id==='body-rear-seat-cushion/'+i.id);assert(v,i.id);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation)}
for(const i of assemblyInstances(mounted).filter(i=>i.id.startsWith('body-floor/'))){
 const v=whole.find(x=>x.id===i.id);assert(v);assert.deepEqual(v.position,i.position);assert.equal(v.partId,i.partId);
}
assert.equal(all.filter(i=>i.id.includes('lock-hook')).length,2);assert.equal(car.sections.find(s=>s.id==='body-rear-seat-cushion').groupIds.length,6);
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n&&+e.dataset.renderTriangles>0},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-rear-seat-cushion-'+n+'.png'})}};
 const route=async(id,n)=>{await p.goto(root+'/'+assemblyHref(vid,id));await ready(n);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x')};
 await route(a.id,3);await shot('complete');await p.locator('[data-group-check="cover"]').uncheck();await ready(2);
 await p.locator('[data-group-check="pad"]').check();await ready(3);await shot('foam');
 await p.locator('#assembly-show-all').click();await ready(16);
 await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('exploded');
 await route(frame.id,14);await shot('frame-assembly');await p.locator('button[data-vehicle-view="top"]').click();await shot('frame-top');
 await route(mounted.id,8);await shot('mounted');await p.locator('#assembly-show-all').click();await ready(21);
 await p.locator('[data-group-check="cover"]').uncheck();await ready(20);await p.locator('[data-group-check="pad"]').uncheck();await ready(19);await shot('mount-detail');
 await route(a.id,3);await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(3);await p.context().setOffline(false);
 await p.setViewportSize({width:1440,height:1024});
 for(const n of ['frame','spring','frame_loop','lock_hook','pad','cover']){await p.goto(root+'/'+partHref(vid,'body.structure.rear_seat_cushion_'+n));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await shot(n);}
 assert.deepEqual(errors,[]);
 console.log('REAR_SEAT_CUSHION_BROWSER_PASS 6 models, 16 physical pieces, 3 contexts, RHD, mobile/offline');
}finally{await browser.close()}
