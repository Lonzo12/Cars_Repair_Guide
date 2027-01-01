import {GLOBAL_COUNTS} from './test-vehicle-counts.mjs';
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const a=getAssembly(vid,'body_front_seat_tracks'),car=getAssembly(vid,'vehicle_systems'),mount=getAssembly(vid,'body_front_seat_track_mounts');
const expected=[[a,84],[mount,89]];
for(const side of ['rh','lh']){
 expected.push([getAssembly(vid,'body_front_seat_tracks_'+side),42]);
 for(const k of ['outer','inner'])expected.push([getAssembly(vid,'body_front_seat_track_'+side+'_'+k),21]);
}
for(const [x,n] of expected){assert.equal(validateAssembly(vid,x),n);assert(assemblyPresentation(x).mirrorX);}
assert.equal(mount.initialVisible.length,41);
const all=assemblyInstances(a),whole=assemblyInstances(car);
assert.equal(whole.length,GLOBAL_COUNTS.physical);
const parts=filterParts(getVehicle(vid));assert.equal(parts.length,GLOBAL_COUNTS.catalog);
const np=parts.filter(p=>p.id.startsWith('body.structure.front_seat_track_'));assert.equal(np.length,11);
assert(np.every(p=>partGroup(p).id==='structure'&&p.geometryCertainty.includes('оценочные')));
assert.equal(np.find(p=>p.id.endsWith('upper_cover')).oemReference,'72125-16020');
assert.equal(np.find(p=>p.id.endsWith('protector')).oemReference,'72129-16020');
for(const i of all){
 const v=whole.find(x=>x.id==='body-seat-tracks/'+i.id);assert(v,i.id);
 assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation);
 assert(i.id.includes('rh')? i.position[0]>0 : i.position[0]<0, i.id);
}
for(const [x,n] of expected.slice(2)){
 for(const i of assemblyInstances(x)){
  const v=all.find(q=>q.id===i.id);assert(v,i.id);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);
 }
}
for(const i of assemblyInstances(mount).filter(x=>x.groupId==='original-floor')){
 const v=whole.find(x=>x.id==='body-floor/'+i.id);
 assert(v);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);
}
for(const [key,n] of [['lower_',4],['upper',4],['roller',32],['cage',16],['bolt',8],['nut',8],['protector',8],['upper_cover',4]]){
 assert.equal(all.filter(i=>key.endsWith('_')?i.partId.startsWith('body.structure.front_seat_track_'+key):i.partId==='body.structure.front_seat_track_'+key).length,n,key);
}
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-seat-track-'+n+'.png'})}};
 const route=async (id,n)=>{await p.goto(root+'/'+assemblyHref(vid,id));await ready(n);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x')};
 await route(mount.id,41);await shot('mounted');
 await p.locator('#assembly-show-all').click();await ready(89);await shot('mounted-all');
 await route('body_front_seat_tracks_rh',42);await shot('rh');
 await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('rh-exploded');
 await route('body_front_seat_tracks_lh',42);await shot('lh');
 await route('body_front_seat_track_rh_outer',21);await shot('outer');
 await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('outer-exploded');
 await p.locator('#assembly-overview').click();await ready(21);await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(21);await p.context().setOffline(false);
 await p.setViewportSize({width:1440,height:1024});
 for(const n of ['lower_rh_outer','upper','roller','cage','upper_cover','protector','bolt','nut']){
  await p.goto(root+'/'+partHref(vid,'body.structure.front_seat_track_'+n));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await shot(n);
 }
 assert.deepEqual(errors,[]);
 console.log('FRONT_SEAT_TRACK_BROWSER_PASS 11 original models, 84 physical parts, eight contexts, four rails and all eight mount locations, RHD, individual inspection, mobile/offline');
}finally{await browser.close()}
