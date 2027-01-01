import {GLOBAL_COUNTS} from './test-vehicle-counts.mjs';
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const a=getAssembly(vid,'body_rear_headrests'),car=getAssembly(vid,'vehicle_systems'),wholeSeat=getAssembly(vid,'body_rear_seat_with_headrests'),mounted=getAssembly(vid,'body_rear_seat_with_headrests_mounted');
const cases=[[a,12,12],[wholeSeat,44,15],[mounted,49,20],...['rh','lh'].flatMap(s=>[[getAssembly(vid,'body_rear_headrest_'+s),6,6],[getAssembly(vid,'body_rear_headrest_support_'+s),4,4]])];
for(const [v,n,ov] of cases){assert.equal(validateAssembly(vid,v),n);assert.equal(v.initialVisible.length,ov);assert(assemblyPresentation(v).mirrorX)}
const all=assemblyInstances(a),whole=assemblyInstances(car),parts=filterParts(getVehicle(vid));
assert.equal(whole.length,GLOBAL_COUNTS.physical);assert.equal(parts.length,GLOBAL_COUNTS.catalog);
const np=parts.filter(p=>p.id.startsWith('body.structure.rear_headrest_'));assert.equal(np.length,3);assert(np.every(p=>partGroup(p).id==='structure'&&p.geometryCertainty.includes('оценочные')&&p.oemReference.startsWith('71940-46010-B2')));
for(const [prefix,n,ref] of [['rear','stay','71940-46010-B2'],['rear','pad','71940-46010-B2'],['rear','cover','71940-46010-B2'],['front','guide_lock','71930-46010-B1'],['front','guide_plain','71931-12040-P6'],['front','button','71930-46010-B1']]){
 const p=parts.find(p=>p.id==='body.structure.'+prefix+'_headrest_'+n);assert(p.oemReference.startsWith(ref));assert.equal(all.filter(i=>i.partId===p.id).length,2);
 if(prefix==='front')assert.equal(whole.filter(i=>i.partId===p.id).length,4);
}
for(const i of all){const v=whole.find(x=>x.id==='body-rear-headrests/'+i.id);assert(v,i.id);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation);assert(i.id.endsWith('rh')?i.position[0]>0:i.position[0]<0)}
for(const [newer,prior] of [[wholeSeat,'body_rear_seat_upholstered'],[mounted,'body_rear_seat_upholstered_mounted']]){
 for(const i of assemblyInstances(getAssembly(vid,prior))){const v=assemblyInstances(newer).find(x=>x.id===i.id);assert(v);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);}
}
for(const side of ['rh','lh'])assert.equal(car.sections.find(s=>s.id==='body-rear-headrests-'+side).groupIds.length,5);
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n&&+e.dataset.renderTriangles>0},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-rear-headrest-'+n+'.png'})}};
 const route=async(id,n)=>{await p.goto(root+'/'+assemblyHref(vid,id));await ready(n);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x')};
 await route(wholeSeat.id,15);await shot('seat-complete');await p.locator('button[data-vehicle-view="rear"]').click();await shot('seat-rear');await p.locator('button[data-vehicle-view="front"]').click();await shot('seat-front');
 await p.locator('#assembly-show-all').click();await ready(44);
 await route(mounted.id,20);await shot('seat-mounted');
 await route(a.id,12);await shot('pair');await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('pair-exploded');
 for(const s of ['rh','lh']){
  await route('body_rear_headrest_'+s,6);await p.locator('[data-group-check="'+s+'-cover"]').uncheck();await ready(5);await shot('foam-'+s);
  await p.locator('[data-group-check="'+s+'-pad"]').uncheck();await ready(4);await shot('support-'+s);
  await route('body_rear_headrest_support_'+s,4);
 }
 await route(wholeSeat.id,15);await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(15);await p.context().setOffline(false);
 await p.setViewportSize({width:1440,height:1024});
 for(const n of ['stay','pad','cover']){await p.goto(root+'/'+partHref(vid,'body.structure.rear_headrest_'+n));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await shot(n);}
 for(const n of ['guide_lock','guide_plain','button']){await p.goto(root+'/'+partHref(vid,'body.structure.front_headrest_'+n));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await shot(n);}
 assert.deepEqual(errors,[]);
 console.log('REAR_HEADRESTS_BROWSER_PASS 3 new and 3 reused original models, 12 physical pieces, 7 contexts, full rear seats, RHD, mobile/offline');
}finally{await browser.close()}
