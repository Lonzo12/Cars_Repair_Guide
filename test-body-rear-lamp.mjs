import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {GLOBAL_COUNTS} from './test-vehicle-counts.mjs';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const car=getAssembly(vid,'vehicle_systems'),a=getAssembly(vid,'body_rear_lamps'),whole=assemblyInstances(car),ids=new Map(whole.map(i=>[i.id,i]));
for(const [x,n,vis,u] of [[a,46,26,43],[car,GLOBAL_COUNTS.physical,GLOBAL_COUNTS.overview,GLOBAL_COUNTS.unique],[getAssembly(vid,'body_rear_lamp_rh'),22,13,22],[getAssembly(vid,'body_rear_lamp_lh'),22,13,22]]){
 assert.equal(validateAssembly(vid,x),n);assert.equal(x.initialVisible.length,vis);assert.equal(new Set(assemblyInstances(x).map(i=>i.partId)).size,u);assert(assemblyPresentation(x).mirrorX)
}
const parts=filterParts(getVehicle(vid));assert.equal(parts.length,GLOBAL_COUNTS.catalog);
const np=parts.filter(p=>p.id.startsWith('body.structure.rear_lamp_'));assert.equal(np.length,37);
for(const p of np){assert.equal(partGroup(p).id,'electrical');assert(p.geometryCertainty.includes('оценочные'))}
for(const i of assemblyInstances(a)){const key='body-rear-lamp/'+i.id,w=ids.get(car.physicalAliases[key]||key);assert(w,i.id);assert.equal(w.partId,i.partId);assert.deepEqual(w.position,i.position);assert.deepEqual(w.rotation,i.rotation)}
for(const side of ['rh','lh']){
 const s=car.sections.find(s=>s.id==='body-rear-lamp-'+side);assert.equal(s.sharedInstanceIds.length,4);
 for(const label of ['stop','turn','reverse'])assert(ids.has('body-rear-lamp/'+label+'-lens-'+side))
}
for(const t of ['stop','turn','reverse'])assert.equal(whole.filter(i=>i.partId==='body.structure.rear_lamp_'+t+'_bulb').length,2);
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-rear-lamp-'+n+'.png'})}};
 await p.goto(root+'/'+assemblyHref(vid,a.id));await ready(26);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x');
 await p.locator('button[data-vehicle-view="rear"]').click();await shot('overview');
 await p.locator('#assembly-show-all').click();await ready(46);await shot('installed');
 await p.locator('#assembly-overview').click();await ready(26);
 await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('exploded');
 for(const s of ['rh','lh']){
  await p.goto(root+'/'+assemblyHref(vid,'body_rear_lamp_'+s));await ready(13);await shot(s);
  await p.locator('#assembly-show-all').click();await ready(22);await shot(s+'-with-quarter');
  await p.locator('#assembly-overview').click();await ready(13);
  await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot(s+'-exploded');
 }
 await p.locator('#assembly-overview').click();await ready(13);await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(13);await p.context().setOffline(false);
 await p.setViewportSize({width:1440,height:1024});
 for(const k of ['case_rh','bezel_rh','stop_lens_rh','turn_reflector_rh','stop_bulb','turn_bulb','reverse_socket_rh','support_rh','nut_1_rh']){
  await p.goto(root+'/'+partHref(vid,'body.structure.rear_lamp_'+k));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await shot(k)
 }
 assert.deepEqual(errors,[]);
 console.log('BODY_REAR_LAMP_BROWSER_PASS: '+GLOBAL_COUNTS.catalog+' catalogue models; both facelift rear lamps with three genuine apertures, T20 bulbs, separate reflectors and supports; canonical contexts, RHD, mobile/offline');
}finally{await browser.close()}
