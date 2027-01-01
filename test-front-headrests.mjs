import {GLOBAL_COUNTS} from './test-vehicle-counts.mjs';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const a=getAssembly(vid,'body_front_headrests'),car=getAssembly(vid,'vehicle_systems'),mount=getAssembly(vid,'body_front_seats_complete'),old=getAssembly(vid,'body_front_seats_mounted');
const expected=[[a,12],[mount,163]];
for(const side of ['rh','lh'])expected.push([getAssembly(vid,'body_front_headrest_'+side),6],[getAssembly(vid,'body_front_headrest_support_'+side),4],[getAssembly(vid,'body_front_seat_complete_'+side),79]);
for(const [x,n] of expected){assert.equal(validateAssembly(vid,x),n);assert(assemblyPresentation(x).mirrorX);}
assert.equal(mount.initialVisible.length,73);
const all=assemblyInstances(a),whole=assemblyInstances(car);assert.equal(whole.length,GLOBAL_COUNTS.physical);
const parts=filterParts(getVehicle(vid));assert.equal(parts.length,GLOBAL_COUNTS.catalog);
const np=parts.filter(p=>p.id.startsWith('body.structure.front_headrest_'));assert.equal(np.length,6);
assert(np.every(p=>partGroup(p).id==='structure'&&p.geometryCertainty.includes('оценочные')));
for(const [n,ref] of [['guide_lock','71930-46010-B1'],['guide_plain','71931-12040-P6']]){
 const p=np.find(p=>p.id==='body.structure.front_headrest_'+n);assert.equal(p.oemReference,ref);
}
for(const p of np){
 const vv=all.filter(i=>i.partId===p.id);assert.equal(vv.length,2);assert(vv.some(i=>i.id.includes('rh'))&&vv.some(i=>i.id.includes('lh')));
 if(p.id.endsWith('_cover')){const b=fs.readFileSync(p.asset),j=JSON.parse(b.subarray(20,20+b.readUInt32LE(12)));assert.equal(j.images.length,1);assert.equal(j.textures.length,1);assert(j.materials.length>=3);}
}
for(const i of all){
 const v=whole.find(x=>x.id==='body-headrests/'+i.id);assert(v,i.id);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation);
 assert(i.id.includes('rh')?i.position[0]>0:i.position[0]<0,i.id);
}
for(const i of assemblyInstances(mount).filter(x=>x.groupId.startsWith('old-seat-'))){
 const v=assemblyInstances(old).find(x=>x.id===i.id);assert(v);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);
}
for(const side of ['rh','lh']){
 const v=getAssembly(vid,'body_front_seat_complete_'+side);assert.equal(v.initialVisible.length,25);
 const base=[...assemblyInstances(getAssembly(vid,'body_front_seat_'+side)),...all.filter(i=>i.id.includes(side))];
 for(const i of assemblyInstances(v)){const q=base.find(b=>b.id===i.id);assert(q,i.id);assert.equal(i.partId,q.partId);assert.deepEqual(i.position,q.position);}
}
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-headrest-'+n+'.png'})}};
 const route=async (id,n)=>{await p.goto(root+'/'+assemblyHref(vid,id));await ready(n);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x')};
 await route(mount.id,73);await shot('mounted-pair');await p.locator('#assembly-show-all').click();await ready(163);
 await route('body_front_seat_complete_rh',25);await shot('right-seat');await p.locator('button[data-vehicle-view="rear"]').click();await shot('right-seat-rear');
 await p.locator('#assembly-show-all').click();await ready(79);
 await route('body_front_seat_complete_lh',25);await shot('left-seat');
 await route('body_front_headrest_rh',6);await shot('headrest-rh');
 await p.locator('[data-group-check="rh-cover"]').uncheck();await ready(5);await shot('foam');
 await p.locator('[data-group-check="rh-pad"]').uncheck();await ready(4);await shot('stay-in-guides');
 await p.locator('#assembly-show-all').click();await ready(6);await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('headrest-exploded');
 await route('body_front_headrest_support_lh',4);await shot('supports');
 await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('supports-exploded');
 await route('body_front_seat_complete_rh',25);await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(25);await p.context().setOffline(false);
 await p.setViewportSize({width:1440,height:1024});
 for(const n of ['guide_lock','guide_plain','button','stay','pad','cover']){
  await p.goto(root+'/'+partHref(vid,'body.structure.front_headrest_'+n));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await shot(n);
 }
 assert.deepEqual(errors,[]);
 console.log('FRONT_HEADREST_BROWSER_PASS 6 shared models, 12 physical pieces, 8 contexts, exact OEM guides, complete seat context, mobile/offline and RHD');
}finally{await browser.close()}
