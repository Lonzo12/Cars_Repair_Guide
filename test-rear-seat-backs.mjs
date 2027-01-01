import {GLOBAL_COUNTS} from './test-vehicle-counts.mjs';
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const a=getAssembly(vid,'body_rear_seat_backs'),car=getAssembly(vid,'vehicle_systems'),wholeSeat=getAssembly(vid,'body_rear_seat_upholstered'),mounted=getAssembly(vid,'body_rear_seat_upholstered_mounted');
const cases=[[a,16,2],[wholeSeat,32,5],[mounted,37,10],...['rh','lh'].map(s=>[getAssembly(vid,'body_rear_seat_back_'+s),8,1])];
for(const [v,n,ov] of cases){assert.equal(validateAssembly(vid,v),n);assert.equal(v.initialVisible.length,ov);assert(assemblyPresentation(v).mirrorX)}
const all=assemblyInstances(a),whole=assemblyInstances(car),parts=filterParts(getVehicle(vid));
assert.equal(whole.length,GLOBAL_COUNTS.physical);assert.equal(parts.length,GLOBAL_COUNTS.catalog);
const np=parts.filter(p=>p.id.startsWith('body.structure.rear_seat_back_'));assert.equal(np.length,9);assert(np.every(p=>partGroup(p).id==='structure'&&p.geometryCertainty.includes('оценочные')));
for(const [n,ref,count] of [['frame_rh','71017-46010',1],['frame_lh','71018-46020',1],['spring_rh','каркаса',3],['spring_lh','каркаса',3],['receiver','каркаса',4],['pad_rh','71651-46010',1],['pad_lh','71652-46020',1],['cover_rh','71077-46090-B1',1],['cover_lh','71078-46100-B1',1]]){
 const p=np.find(p=>p.id==='body.structure.rear_seat_back_'+n);assert(p.oemReference.includes(ref)||p.oemReference.includes('спинки'));assert.equal(all.filter(i=>i.partId===p.id).length,count);
}
for(const i of all){const v=whole.find(x=>x.id==='body-rear-seat-back/'+i.id);assert(v,i.id);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation);assert(i.id.includes('rh')?i.position[0]>0:i.position[0]<0)}
for(const [newer,prior] of [[wholeSeat,'body_rear_seat_cushion'],[mounted,'body_rear_seat_cushion_mounted']]){
 for(const i of assemblyInstances(getAssembly(vid,prior))){const v=assemblyInstances(newer).find(x=>x.id===i.id);assert(v);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);}
}
for(const side of ['rh','lh'])assert.equal(car.sections.find(s=>s.id==='body-rear-seat-back-'+side).groupIds.length,5);
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n&&+e.dataset.renderTriangles>0},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-rear-seat-back-'+n+'.png'})}};
 const route=async(id,n)=>{await p.goto(root+'/'+assemblyHref(vid,id));await ready(n);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x')};
 await route(wholeSeat.id,5);await shot('seat-complete');await p.locator('button[data-vehicle-view="rear"]').click();await shot('seat-rear');await p.locator('button[data-vehicle-view="front"]').click();await shot('seat-front');
 await p.locator('#assembly-show-all').click();await ready(32);
 await route(mounted.id,10);await shot('seat-mounted');
 await route(a.id,2);await shot('backs');
 await p.locator('#assembly-show-all').click();await ready(16);await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('backs-exploded');
 for(const s of ['rh','lh']){
  await route('body_rear_seat_back_'+s,1);await p.locator('#assembly-show-all').click();await ready(8);
  await p.locator('[data-group-check="'+s+'-cover"]').uncheck();await ready(7);await shot('foam-'+s);
  await p.locator('[data-group-check="'+s+'-pad"]').uncheck();await ready(6);await shot('frame-assembly-'+s);
 }
 await route(wholeSeat.id,5);await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(5);await p.context().setOffline(false);
 await p.setViewportSize({width:1440,height:1024});
 for(const n of ['frame_rh','frame_lh','spring_rh','spring_lh','receiver','pad_rh','pad_lh','cover_rh','cover_lh']){await p.goto(root+'/'+partHref(vid,'body.structure.rear_seat_back_'+n));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await shot(n);}
 assert.deepEqual(errors,[]);
 console.log('REAR_SEAT_BACKS_BROWSER_PASS 9 models, 16 physical pieces, 5 contexts, separate handed backs and full seat, RHD, mobile/offline');
}finally{await browser.close()}
