import {GLOBAL_COUNTS} from './test-vehicle-counts.mjs';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const a=getAssembly(vid,'body_front_seat_backs'),car=getAssembly(vid,'vehicle_systems'),mount=getAssembly(vid,'body_front_seats_mounted'),old=getAssembly(vid,'body_front_seat_cushions_mounted');
const expected=[[a,32],[mount,151]];
for(const side of ['rh','lh'])expected.push([getAssembly(vid,'body_front_seat_back_'+side),16],[getAssembly(vid,'body_front_seat_back_frame_'+side),14],[getAssembly(vid,'body_front_seat_'+side),73]);
for(const [x,n] of expected){assert.equal(validateAssembly(vid,x),n);assert(assemblyPresentation(x).mirrorX);}
assert.equal(mount.initialVisible.length,63);
const all=assemblyInstances(a),whole=assemblyInstances(car);
assert.equal(whole.length,GLOBAL_COUNTS.physical);
const parts=filterParts(getVehicle(vid));assert.equal(parts.length,GLOBAL_COUNTS.catalog);
const np=parts.filter(p=>p.id.startsWith('body.structure.front_seat_back_'));assert.equal(np.length,7);
assert(np.every(p=>partGroup(p).id==='structure'&&p.geometryCertainty.includes('оценочные')));
for(const [n,ref] of [['frame','71013-46010'],['pad','71551-46010'],['cover','71073-46120-B1']]){
 const p=np.find(p=>p.id==='body.structure.front_seat_back_'+n);assert.equal(p.oemReference,ref);
 const instances=all.filter(i=>i.partId===p.id);assert.equal(instances.length,2);
 assert(instances.some(i=>i.id.includes('rh'))&&instances.some(i=>i.id.includes('lh')));
 if(n==='cover'){const b=fs.readFileSync(p.asset),j=JSON.parse(b.subarray(20,20+b.readUInt32LE(12)));assert.equal(j.images.length,1);assert.equal(j.textures.length,1);assert.equal(j.materials.length,4);}
}
for(const i of all){
 const v=whole.find(x=>x.id==='body-seat-backs/'+i.id);assert(v,i.id);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation);
 assert(i.id.includes('rh')? i.position[0]>0:i.position[0]<0,i.id);
}
for(const i of assemblyInstances(mount).filter(x=>x.groupId.startsWith('prior-seat-'))){
 const v=assemblyInstances(old).find(x=>x.id===i.id);assert(v);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);
}
for(const side of ['rh','lh']){
 const v=getAssembly(vid,'body_front_seat_'+side);assert.equal(v.initialVisible.length,20);
 const base=[...assemblyInstances(getAssembly(vid,'body_front_seat_cushion_'+side)),...assemblyInstances(getAssembly(vid,'body_front_seat_tracks_'+side)),...all.filter(i=>i.id.includes(side))];
 for(const i of assemblyInstances(v)){const q=base.find(b=>b.id===i.id);assert(q,i.id);assert.equal(i.partId,q.partId);assert.deepEqual(i.position,q.position);}
}
assert.equal(all.filter(i=>i.partId==='body.structure.front_seat_cushion_frame_bolt').length,4);
assert.equal(all.filter(i=>i.partId==='body.structure.front_seat_cushion_frame_nut').length,4);
assert.equal(all.filter(i=>i.partId==='body.structure.front_seat_back_receiver').length,4);
assert.equal(all.filter(i=>i.partId==='body.structure.front_seat_back_spring').length,6);
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-seat-back-'+n+'.png'})}};
 const route=async (id,n)=>{await p.goto(root+'/'+assemblyHref(vid,id));await ready(n);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x')};
 await route(mount.id,63);await shot('mounted-pair');await p.locator('#assembly-show-all').click();await ready(151);
 await route('body_front_seat_rh',20);await shot('right-seat');await p.locator('button[data-vehicle-view="rear"]').click();await shot('right-seat-rear');
 await p.locator('#assembly-show-all').click();await ready(73);await shot('right-seat-all');
 await route('body_front_seat_lh',20);await shot('left-seat');
 await route('body_front_seat_back_rh',16);await shot('backrest-rh');
 await p.locator('[data-group-check="rh-cover"]').uncheck();await ready(15);await shot('foam-in-frame');
 await p.locator('[data-group-check="rh-pad"]').uncheck();await ready(14);await shot('frame-in-assembly');
 await p.locator('#assembly-show-all').click();await ready(16);await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('backrest-exploded');
 await route('body_front_seat_back_frame_rh',14);await shot('frame-rh');await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('frame-rh-exploded');
 await route('body_front_seat_lh',20);await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(20);await p.context().setOffline(false);
 await p.setViewportSize({width:1440,height:1024});
 for(const n of ['frame','pad','cover','receiver','spring','hinge_bracket','hinge_pin']){
  await p.goto(root+'/'+partHref(vid,'body.structure.front_seat_back_'+n));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await shot(n);
 }
 assert.deepEqual(errors,[]);
 console.log('FRONT_SEAT_BACK_BROWSER_PASS 7 shared models, 32 physical pieces, 8 contexts, real reused OEM cover/frame, mounting aliases, mobile/offline and RHD');
}finally{await browser.close()}
