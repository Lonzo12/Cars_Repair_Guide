import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {GLOBAL_COUNTS} from './test-vehicle-counts.mjs';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const car=getAssembly(vid,'vehicle_systems'),a=getAssembly(vid,'body_back_garnish'),lights=getAssembly(vid,'body_license_lamps'),whole=assemblyInstances(car),ids=new Map(whole.map(i=>[i.id,i]));
for(const [x,n,vis,u] of [[a,31,11,21],[car,GLOBAL_COUNTS.physical,GLOBAL_COUNTS.overview,GLOBAL_COUNTS.unique],[lights,18,8,9]]){
 assert.equal(validateAssembly(vid,x),n);assert.equal(x.initialVisible.length,vis);assert.equal(new Set(assemblyInstances(x).map(i=>i.partId)).size,u);assert(assemblyPresentation(x).mirrorX)
}
const parts=filterParts(getVehicle(vid));assert.equal(parts.length,GLOBAL_COUNTS.catalog);
const np=parts.filter(p=>p.id.startsWith('body.structure.back_garnish_'));assert.equal(np.length,15);
for(const p of np){assert(['electrical','structure'].includes(partGroup(p).id));assert(p.geometryCertainty.includes('оценочные'))}
for(const i of assemblyInstances(a)){const key='body-back-garnish/'+i.id,w=ids.get(car.physicalAliases[key]||key);assert(w,i.id);assert.equal(w.partId,i.partId);assert.deepEqual(w.position,i.position);assert.deepEqual(w.rotation,i.rotation)}
assert.equal(car.sections.find(s=>s.id==='body-back-garnish').sharedInstanceIds.length,5);
const bulb='electric.headlamp.position_bulb';
assert.equal(whole.filter(i=>i.partId===bulb).length,4,'two front and two rear instances reuse one T10 model');
assert.equal(assemblyInstances(lights).filter(i=>i.partId===bulb).length,2);
for(const k of ['lamp_housing','lamp_reflector','lamp_lens','lamp_socket','lamp_lead'])assert.equal(whole.filter(i=>i.partId==='body.structure.back_garnish_'+k).length,2);
assert.equal(whole.filter(i=>i.partId==='body.structure.back_garnish_lamp_terminal').length,4);
assert.equal(whole.filter(i=>i.partId==='body.structure.back_garnish_garnish_bolt').length,1);
assert.equal(whole.filter(i=>i.partId==='body.structure.back_garnish_garnish_clip').length,2);
assert.equal(whole.filter(i=>i.partId==='body.structure.back_garnish_garnish_nut').length,1);
const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await b.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-back-garnish-'+n+'.png'})}};
 await p.goto(root+'/'+assemblyHref(vid,a.id));await ready(11);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x');await shot('overview');
 await p.locator('button[data-vehicle-view="rear"]').click();await shot('rear');
 await p.locator('#assembly-show-all').click();await ready(31);await shot('installed');
 await p.locator('button[data-vehicle-view="top"]').click();await shot('installed-top');
 await p.locator('#assembly-overview').click();await ready(11);
 await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('exploded');
 await p.locator('#assembly-overview').click();await ready(11);
 await p.locator('[data-isolate-group="hardware"]').click();await ready(5);await shot('hardware');
 await p.goto(root+'/'+assemblyHref(vid,lights.id));await ready(8);await shot('lights');
 await p.locator('#assembly-show-all').click();await ready(18);await shot('lights-all');
 await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('lights-exploded');
 await p.locator('#assembly-overview').click();await ready(8);
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(8);await p.context().setOffline(false);
 await p.setViewportSize({width:1440,height:1024});
 for(const k of ['garnish','garnish_bolt','garnish_clip','garnish_ring','plate_cushion_rh','lamp_housing','lamp_reflector','lamp_lens','lamp_socket','lamp_lead','lamp_gasket_rh']){
  await p.goto(root+'/'+partHref(vid,'body.structure.back_garnish_'+k));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await shot(k)
 }
 assert.deepEqual(errors,[]);
 console.log('BODY_BACK_GARNISH_BROWSER_PASS: '+GLOBAL_COUNTS.catalog+' catalogue models; two real T10 instances shared with front position lamps, two license lights, garnish, clips, cushions; RHD, mobile/offline');
}finally{await b.close()}
