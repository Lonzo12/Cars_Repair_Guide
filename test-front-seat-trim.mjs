import {GLOBAL_COUNTS} from './test-vehicle-counts.mjs';
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const a=getAssembly(vid,'body_front_seat_trims'),car=getAssembly(vid,'vehicle_systems'),mount=getAssembly(vid,'body_front_seats_trimmed');
const expected=[[a,16],[mount,179]];
for(const s of ['rh','lh'])expected.push([getAssembly(vid,'body_front_seat_trim_'+s),8],[getAssembly(vid,'body_front_seat_trimmed_'+s),87]);
for(const [x,n] of expected){assert.equal(validateAssembly(vid,x),n);assert(assemblyPresentation(x).mirrorX);}
assert.equal(mount.initialVisible.length,89);
const all=assemblyInstances(a),whole=assemblyInstances(car),parts=filterParts(getVehicle(vid));
assert.equal(whole.length,GLOBAL_COUNTS.physical);assert.equal(parts.length,GLOBAL_COUNTS.catalog);
const np=parts.filter(p=>p.id.startsWith('body.structure.front_seat_trim_'));assert.equal(np.length,8);
assert(np.every(p=>partGroup(p).id==='structure'&&p.geometryCertainty.includes('оценочные')));
for(const [n,ref,count] of [['outer_rh','71811-20300',1],['outer_lh','71812-20270',1],['inner_rh','71861-46020',1],['inner_lh','71862-46020',1],['clip','90467-07161-B2',8],['recline_rh','72525-16010',1],['recline_lh','72526-16010',1],['slide_handle','72201-46010',2]]){
 const p=np.find(p=>p.id==='body.structure.front_seat_trim_'+n);assert(p.oemReference.startsWith(ref));assert.equal(all.filter(i=>i.partId===p.id).length,count);
}
for(const i of all){const v=whole.find(x=>x.id==='body-seat-trim/'+i.id);assert(v,i.id);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation);assert(i.id.includes('rh')?i.position[0]>0:i.position[0]<0);}
for(const [id,prev] of [['body_front_seats_trimmed','body_front_seats_complete'],...['rh','lh'].map(s=>['body_front_seat_trimmed_'+s,'body_front_seat_complete_'+s])]){
 const v=getAssembly(vid,id),base=assemblyInstances(getAssembly(vid,prev));
 for(const i of base){const q=assemblyInstances(v).find(x=>x.id===i.id);assert(q);assert.equal(q.partId,i.partId);assert.deepEqual(q.position,i.position);}
}
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-seat-trim-'+n+'.png'})}};
 const route=async (id,n)=>{await p.goto(root+'/'+assemblyHref(vid,id));await ready(n);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x')};
 await route(mount.id,89);await shot('mounted-pair');await p.locator('#assembly-show-all').click();await ready(179);
 await route('body_front_seat_trimmed_rh',33);await shot('right-seat');await p.locator('button[data-vehicle-view="rear"]').click();await shot('right-seat-rear');
 await p.locator('#assembly-show-all').click();await ready(87);
 await route('body_front_seat_trimmed_lh',33);await shot('left-seat');
 for(const side of ['rh','lh']){
  await route('body_front_seat_trim_'+side,8);await shot(side);
  await p.locator('[data-group-check="'+side+'-shields"]').uncheck();await ready(6);await shot(side+'-without-shields');
  await p.locator('#assembly-show-all').click();await ready(8);await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot(side+'-exploded');
 }
 await route('body_front_seat_trims',16);await shot('pair');
 await route('body_front_seat_trimmed_rh',33);await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(33);await p.context().setOffline(false);
 await p.setViewportSize({width:1440,height:1024});
 for(const n of ['outer_rh','outer_lh','inner_rh','inner_lh','clip','recline_rh','recline_lh','slide_handle']){await p.goto(root+'/'+partHref(vid,'body.structure.front_seat_trim_'+n));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await shot(n);}
 assert.deepEqual(errors,[]);
 console.log('FRONT_SEAT_TRIM_BROWSER_PASS 8 models, 16 physical pieces, 6 contexts, true apertures, RHD, mobile/offline');
}finally{await browser.close()}
