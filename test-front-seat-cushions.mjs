import {GLOBAL_COUNTS} from './test-vehicle-counts.mjs';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const a=getAssembly(vid,'body_front_seat_cushions'),car=getAssembly(vid,'vehicle_systems'),mount=getAssembly(vid,'body_front_seat_cushions_mounted'),old=getAssembly(vid,'body_front_seat_track_mounts');
const expected=[[a,30],[mount,119]];
for(const side of ['rh','lh'])expected.push([getAssembly(vid,'body_front_seat_cushion_'+side),15],[getAssembly(vid,'body_front_seat_cushion_frame_'+side),13]);
for(const [x,n] of expected){assert.equal(validateAssembly(vid,x),n);assert(assemblyPresentation(x).mirrorX);}
assert.equal(mount.initialVisible.length,47);
const all=assemblyInstances(a),whole=assemblyInstances(car);
assert.equal(whole.length,GLOBAL_COUNTS.physical);
const parts=filterParts(getVehicle(vid));assert.equal(parts.length,GLOBAL_COUNTS.catalog);
const np=parts.filter(p=>p.id.startsWith('body.structure.front_seat_cushion_'));assert.equal(np.length,9);
assert(np.every(p=>partGroup(p).id==='structure'&&p.geometryCertainty.includes('оценочные')));
for(const [n,ref] of [['frame_rh','71011-10230'],['frame_lh','71011-10220'],['pad_rh','71511-46010'],['pad_lh','71512-46010'],['cover_rh','71071-46080-B0'],['cover_lh','71072-46080-B0']]){
 const p=np.find(p=>p.id.endsWith(n));assert.equal(p.oemReference,ref);
 if(n.startsWith('cover_')){
  const b=fs.readFileSync(p.asset),j=JSON.parse(b.subarray(20,20+b.readUInt32LE(12)));
  assert.equal(j.images.length,1);assert.equal(j.textures.length,1);assert.equal(j.materials.length,4);
 }
}
for(const i of all){
 const v=whole.find(x=>x.id==='body-seat-cushions/'+i.id);assert(v,i.id);
 assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation);
 assert(i.id.includes('rh')? i.position[0]>0 : i.position[0]<0, i.id);
}
for(const [x,n] of expected.slice(2)) for(const i of assemblyInstances(x)){
 const v=all.find(q=>q.id===i.id);assert(v,i.id);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);
}
for(const i of assemblyInstances(mount).filter(x=>x.groupId.startsWith('original-track-'))){
 const v=assemblyInstances(old).find(x=>x.id===i.id);assert(v);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);
}
for(const [key,n] of [['frame_rh',1],['frame_lh',1],['pad_rh',1],['pad_lh',1],['cover_rh',1],['cover_lh',1],['spring',8],['frame_bolt',8],['frame_nut',8]])
 assert.equal(all.filter(i=>i.partId==='body.structure.front_seat_cushion_'+key).length,n,key);
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-seat-cushion-'+n+'.png'})}};
 const route=async (id,n)=>{await p.goto(root+'/'+assemblyHref(vid,id));await ready(n);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x')};
 await route(mount.id,47);await shot('mounted');
 await p.locator('#assembly-show-all').click();await ready(119);
 await route(a.id,30);await shot('pair');
 await route('body_front_seat_cushion_rh',15);await shot('rh');
 await p.locator('[data-group-check="rh-cover"]').uncheck();await ready(14);await shot('foam-in-frame');
 await p.locator('[data-group-check="rh-pad"]').uncheck();await ready(13);await shot('frame-in-assembly');
 await p.locator('#assembly-show-all').click();await ready(15);await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('rh-exploded');
 await route('body_front_seat_cushion_lh',15);await shot('lh');
 await route('body_front_seat_cushion_frame_rh',13);await shot('frame-rh');
 await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('frame-rh-exploded');
 await route('body_front_seat_cushion_rh',15);await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(15);await p.context().setOffline(false);
 await p.setViewportSize({width:1440,height:1024});
 for(const n of ['frame_rh','pad_rh','cover_rh','spring','frame_bolt','frame_nut']){
  await p.goto(root+'/'+partHref(vid,'body.structure.front_seat_cushion_'+n));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await shot(n);
 }
 // Rotate the cover to examine the open underneath; the full independent
 // model really is a shell, not a solid textured foam duplicate.
 await p.goto(root+'/'+partHref(vid,'body.structure.front_seat_cushion_cover_rh'));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');
 const rect=await p.locator('.part-model-canvas').boundingBox();await p.mouse.move(rect.x+rect.width*.5,rect.y+rect.height*.51);await p.mouse.down();await p.mouse.move(rect.x+rect.width*.5,rect.y+rect.height*.18,{steps:18});await p.mouse.up();await p.waitForTimeout(350);await shot('cover-rotated');
 assert.deepEqual(errors,[]);
 console.log('FRONT_SEAT_CUSHION_BROWSER_PASS 9 models, 30 physical pieces, 6 contexts, exact OEM and old rail reuse, fabric texture, mobile/offline, RHD and independent views');
}finally{await browser.close()}
