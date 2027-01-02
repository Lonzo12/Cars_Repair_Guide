import {GLOBAL_COUNTS} from './test-vehicle-counts.mjs';
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const a=getAssembly(vid,'body_rear_seat_retainers'),car=getAssembly(vid,'vehicle_systems'),seat=getAssembly(vid,'body_rear_seat_finished'),mounted=getAssembly(vid,'body_rear_seat_finished_mounted'),frames=getAssembly(vid,'body_rear_seat_retainer_frames');
const cases=[[a,16,16],[seat,102,72],[mounted,107,77],[frames,60,60],[getAssembly(vid,'body_rear_seat_retainers_rh'),7,7],[getAssembly(vid,'body_rear_seat_retainers_lh'),9,9]];
for(const [v,n,ov] of cases){assert.equal(validateAssembly(vid,v),n);assert.equal(v.initialVisible.length,ov);assert(assemblyPresentation(v).mirrorX)}
const all=assemblyInstances(a),whole=assemblyInstances(car),parts=filterParts(getVehicle(vid));assert.equal(whole.length,GLOBAL_COUNTS.physical);assert.equal(parts.length,GLOBAL_COUNTS.catalog);
const np=parts.filter(p=>p.id.startsWith('body.structure.rear_seat_retainer_'));assert.equal(np.length,3);assert(np.every(p=>partGroup(p).id==='structure'&&p.geometryCertainty.includes('оценочные')));
for(const [n,ref,count] of [['cover_clip','90467-07049-B7',11],['lower_clip','90467-08198-B3',4],['silencer','71672-46010',1]]){
 const p=np.find(p=>p.id.endsWith(n));assert(p.oemReference.includes(ref));assert.equal(all.filter(i=>i.partId===p.id).length,count);assert.equal(whole.filter(i=>i.partId===p.id).length,count);
}
for(const i of all){const v=whole.find(x=>x.id==='body-rear-seat-retainers/'+i.id);assert(v,i.id);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation);assert(i.id.includes('-rh-')?i.position[0]>0:i.position[0]<0)}
for(const [newer,prior] of [[seat,'body_rear_seat_complete'],[mounted,'body_rear_seat_complete_mounted']]){
 for(const i of assemblyInstances(getAssembly(vid,prior))){const v=assemblyInstances(newer).find(x=>x.id===i.id);assert(v);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);}
}
assert.equal(car.sections.find(s=>s.id==='body-rear-seat-retainers-rh').groupIds.length,2);assert.equal(car.sections.find(s=>s.id==='body-rear-seat-retainers-lh').groupIds.length,3)
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n&&+e.dataset.renderTriangles>0},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-rear-seat-retainer-'+n+'.png'})}};
 const route=async(id,n)=>{await p.goto(root+'/'+assemblyHref(vid,id));await ready(n);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x')};
 await route(seat.id,72);await shot('seat');await p.locator('button[data-vehicle-view="rear"]').click();await shot('seat-rear');await p.locator('button[data-vehicle-view="front"]').click();await shot('seat-front');
 await p.locator('#assembly-show-all').click();await ready(102);
 await route(mounted.id,77);await shot('mounted');
 await route(frames.id,60);await shot('frames');await route(a.id,16);await shot('all');
 for(const n of ['rh','lh']){await route('body_rear_seat_retainers_'+n,n==='rh'?7:9);await shot(n);await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot(n+'-exploded');}
 await route(seat.id,72);await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(72);await p.context().setOffline(false);
 await p.setViewportSize({width:1440,height:1024});
 for(const q of np){await p.goto(root+'/'+partHref(vid,q.id));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await shot(q.id.split('_').slice(-2).join('-'));}
 assert.deepEqual(errors,[]);console.log('REAR_SEAT_RETAINERS_BROWSER_PASS 3 originals, 16 physical pieces, 6 contexts, individually inspectable parts, RHD, mobile/offline');
}finally{await browser.close()}
