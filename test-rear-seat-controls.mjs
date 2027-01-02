import {GLOBAL_COUNTS} from './test-vehicle-counts.mjs';
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const a=getAssembly(vid,'body_rear_seat_controls'),car=getAssembly(vid,'vehicle_systems'),seat=getAssembly(vid,'body_rear_seat_complete'),mounted=getAssembly(vid,'body_rear_seat_complete_mounted'),frames=getAssembly(vid,'body_rear_seat_controls_frames');
const names=['rh_inner','rh_outer','lh_outer'];
const cases=[[a,14,14],[seat,86,57],[mounted,91,62],[frames,44,44],...names.map((n,i)=>[getAssembly(vid,'body_rear_seat_control_'+n),i===0?3:5,i===0?3:5])];
for(const [v,n,ov] of cases){assert.equal(validateAssembly(vid,v),n);assert.equal(v.initialVisible.length,ov);assert(assemblyPresentation(v).mirrorX)}
const all=assemblyInstances(a),whole=assemblyInstances(car),parts=filterParts(getVehicle(vid));assert.equal(whole.length,GLOBAL_COUNTS.physical);assert.equal(parts.length,GLOBAL_COUNTS.catalog);
const np=parts.filter(p=>p.id.startsWith('body.structure.rear_seat_control_'));assert.equal(np.length,8);assert(np.every(p=>partGroup(p).id==='structure'&&p.geometryCertainty.includes('оценочные')));
for(const [n,ref,count] of [['lever','72507-28011-B5',2],['shaft','72507-28011-B5',2],['nut','90179-06299',2],['screw','90167-40044',4],['rh_outer_cover','71833-46010-B5',1],['lh_outer_cover','71834-46010-B3',1],['rh_inner_cover','72551-46010-B3',1],['pipe_rh','72345-46010',1]]){
 const p=np.find(p=>p.id.endsWith(n));assert(p.oemReference.includes(ref));assert.equal(all.filter(i=>i.partId===p.id).length,count);assert.equal(whole.filter(i=>i.partId===p.id).length,count);
}
for(const i of all){const v=whole.find(x=>x.id==='body-rear-seat-controls/'+i.id);assert(v,i.id);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation);assert(i.id.includes('-rh-')||i.id.endsWith('-rh')?i.position[0]>0:i.position[0]<0)}
for(const [newer,prior] of [[seat,'body_rear_seat_with_adjusters'],[mounted,'body_rear_seat_with_adjusters_mounted']]){
 for(const i of assemblyInstances(getAssembly(vid,prior))){const v=assemblyInstances(newer).find(x=>x.id===i.id);assert(v);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);}
}
assert.equal(car.sections.find(s=>s.id==='body-rear-seat-controls-rh').groupIds.length,6);assert.equal(car.sections.find(s=>s.id==='body-rear-seat-controls-lh').groupIds.length,3)
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n&&+e.dataset.renderTriangles>0},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-rear-seat-control-'+n+'.png'})}};
 const route=async(id,n)=>{await p.goto(root+'/'+assemblyHref(vid,id));await ready(n);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x')};
 await route(seat.id,57);await shot('seat-complete');await p.locator('button[data-vehicle-view="rear"]').click();await shot('seat-rear');await p.locator('button[data-vehicle-view="front"]').click();await shot('seat-front');
 await p.locator('#assembly-show-all').click();await ready(86);await route(mounted.id,62);await shot('seat-mounted');
 await route(frames.id,44);await shot('frames');await route(a.id,14);await shot('controls');
 for(const n of names){await route('body_rear_seat_control_'+n,n==='rh_inner'?3:5);await shot(n);await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot(n+'-exploded');}
 await route(seat.id,57);await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(57);await p.context().setOffline(false);
 await p.setViewportSize({width:1440,height:1024});
 for(const q of np){await p.goto(root+'/'+partHref(vid,q.id));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');}
 assert.deepEqual(errors,[]);console.log('REAR_SEAT_CONTROLS_BROWSER_PASS 8 originals, 14 physical pieces, 7 contexts, individually inspectable parts, RHD, mobile/offline');
}finally{await browser.close()}
