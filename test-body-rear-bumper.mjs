import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {GLOBAL_COUNTS} from './test-vehicle-counts.mjs';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const car=getAssembly(vid,'vehicle_systems'),a=getAssembly(vid,'body_rear_bumper'),reflectors=getAssembly(vid,'body_rear_reflectors'),whole=assemblyInstances(car),ids=new Map(whole.map(i=>[i.id,i]));
for(const [x,n,vis,u] of [[a,52,6,37],[car,GLOBAL_COUNTS.physical,GLOBAL_COUNTS.overview,GLOBAL_COUNTS.unique],[reflectors,7,4,6]]){
 assert.equal(validateAssembly(vid,x),n);assert.equal(x.initialVisible.length,vis);assert.equal(new Set(assemblyInstances(x).map(i=>i.partId)).size,u);assert(assemblyPresentation(x).mirrorX)
}
const parts=filterParts(getVehicle(vid));assert.equal(parts.length,GLOBAL_COUNTS.catalog);
const np=parts.filter(p=>p.id.startsWith('body.structure.rear_bumper_'));assert.equal(np.length,22);
for(const p of np){assert(['electrical','structure'].includes(partGroup(p).id));assert(p.geometryCertainty.includes('оценочные'))}
for(const i of assemblyInstances(a)){const key='body-rear-bumper/'+i.id,w=ids.get(car.physicalAliases[key]||key);assert(w,i.id);assert.equal(w.partId,i.partId);assert.deepEqual(w.position,i.position);assert.deepEqual(w.rotation,i.rotation)}
assert.equal(car.sections.find(s=>s.id==='body-rear-bumper').sharedInstanceIds.length,16);
for(const k of ['upper_cover','lower_cover'])assert.equal(whole.filter(i=>i.partId==='body.structure.rear_bumper_'+k).length,1)
for(const k of ['moulding_bolt','moulding_washer','moulding_nut'])assert.equal(whole.filter(i=>i.partId==='body.structure.rear_bumper_'+k).length,4)
for(const k of ['body_bolt','cover_bolt','reflector_screw','location_guide','retainer'])assert.equal(whole.filter(i=>i.partId==='body.structure.rear_bumper_'+k).length,2)
const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await b.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-rear-bumper-'+n+'.png'})}};
 await p.goto(root+'/'+assemblyHref(vid,a.id));await ready(6);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x');await shot('overview');
 await p.locator('button[data-vehicle-view="rear"]').click();await shot('rear');
 await p.locator('#assembly-show-all').click();await ready(52);await shot('installed-rear');
 await p.locator('button[data-vehicle-view="top"]').click();await shot('installed-top');
 await p.locator('#assembly-overview').click();await ready(6);
 await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('exploded');
 await p.locator('#assembly-overview').click();await ready(6);
 await p.locator('[data-isolate-group="supports"]').click();await ready(12);await shot('supports');
 await p.locator('[data-isolate-group="hardware"]').click();await ready(18);await shot('hardware');
 await p.goto(root+'/'+assemblyHref(vid,reflectors.id));await ready(4);await shot('reflectors');
 await p.locator('#assembly-show-all').click();await ready(7);await shot('reflector-installed');
 await p.locator('#assembly-overview').click();await ready(4);
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(4);await p.context().setOffline(false);
 await p.setViewportSize({width:1440,height:1024});
 for(const k of ['upper_cover','lower_cover','reflector_lens_rh','reflector_case_rh','bracket_rh','side_support_rh','location_guide','moulding_bolt','moulding_nut','cover_bolt']){
  await p.goto(root+'/'+partHref(vid,'body.structure.rear_bumper_'+k));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await shot(k)
 }
 assert.deepEqual(errors,[]);
 console.log('BODY_REAR_BUMPER_BROWSER_PASS: '+GLOBAL_COUNTS.catalog+' catalogue models; two covers, two red reflectors, reusable fasteners and canonical context; RHD, mobile/offline');
}finally{await b.close()}
