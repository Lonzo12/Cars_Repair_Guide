import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {GLOBAL_COUNTS} from './test-vehicle-counts.mjs';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
import {washerScenes} from './service-scenes.js';
const car=getAssembly(vid,'vehicle_systems'),a=getAssembly(vid,'body_washer_rear_line');
for(const [x,n,vis,u] of [[a,47,36,33],[car,GLOBAL_COUNTS.physical,GLOBAL_COUNTS.overview,GLOBAL_COUNTS.unique]]){
 assert.equal(validateAssembly(vid,x),n);assert.equal(x.initialVisible.length,vis);assert.equal(new Set(assemblyInstances(x).map(i=>i.partId)).size,u);assert(assemblyPresentation(x).mirrorX);
}
const parts=filterParts(getVehicle(vid));assert.equal(parts.length,GLOBAL_COUNTS.catalog);
const np=parts.filter(p=>p.id.startsWith('body.washer.rear_line_'));assert.equal(np.length,9);
for(const p of np){assert.equal(partGroup(p).id,'washer');assert(p.geometryCertainty.includes('оценочные'))}
const whole=assemblyInstances(car),ids=new Map(whole.map(i=>[i.id,i]));
for(const i of assemblyInstances(a)){const key='body-washer-rear-line/'+i.id,w=ids.get(car.physicalAliases[key]||key);assert(w,i.id);assert.equal(w.partId,i.partId);assert.deepEqual(w.position,i.position);assert.deepEqual(w.rotation,i.rotation)}
assert.equal(car.sections.find(s=>s.id==='body-washer-rear-line').sharedInstanceIds.length,24);
assert.equal(whole.filter(i=>i.partId==='body.washer.reservoir').length,1);
assert.equal(whole.filter(i=>i.partId==='body.washer.pump_dual').length,1);
assert.equal(whole.filter(i=>i.partId==='body.washer.pump_front').length,0);
assert.equal(whole.filter(i=>i.partId==='body.structure.back_washer_nozzle').length,1);
assert.equal(whole.filter(i=>i.partId==='body.washer.rear_line_straight_joint').length,6);
assert.equal(whole.filter(i=>i.partId==='body.washer.rear_line_route_clip').length,10);
assert.equal(whole.filter(i=>i.partId==='body.washer.rear_line_firewall_grommet').length,1);
assert.equal(washerScenes.length,6);
const route=assemblyInstances(a).filter(i=>i.groupId!=='body-context'&&i.groupId!=='clips');
assert.equal(route.length,26);
for(const i of route){assert(washerScenes[4].instances[i.partId].some(p=>JSON.stringify(p.position)===JSON.stringify(i.position)&&JSON.stringify(p.rotation)===JSON.stringify(i.rotation)))}
assert.equal(Object.values(washerScenes[5].instances).flat().length,5);
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-washer-rear-line-'+n+'.png'})}};
 await p.goto(root+'/'+assemblyHref(vid,a.id));await ready(36);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x');await shot('overview');
 await p.locator('button[data-vehicle-view="top"]').click();await shot('top');
 await p.locator('#assembly-show-all').click();await ready(47);await shot('installed-top');
 await p.locator('button[data-vehicle-view="rear"]').click();await shot('installed-rear');
 await p.locator('#assembly-overview').click();await ready(36);
 await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('exploded');
 await p.locator('#assembly-overview').click();await ready(36);
 await p.locator('[data-isolate-group="hoses"]').click();await ready(6);await shot('hoses');
 await p.locator('[data-isolate-group="clips"]').click();await ready(10);
 await p.locator('#assembly-overview').click();await ready(36);
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(36);await p.context().setOffline(false);
 await p.setViewportSize({width:1440,height:1024});
 for(const k of ['firewall_grommet','firewall_feed','front_sill','rear_sill','left_quarter','rear_cross','hinge_loop','straight_joint','route_clip']){
  await p.goto(root+'/'+partHref(vid,'body.washer.rear_line_'+k));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await shot(k)
 }
 assert.deepEqual(errors,[]);
 console.log('BODY_WASHER_REAR_LINE_BROWSER_PASS: '+GLOBAL_COUNTS.catalog+' catalogue models; six connected hoses, six joints, one grommet, ten repeated clips, canonical pump and door; RHD, mobile/offline');
}finally{await browser.close()}
