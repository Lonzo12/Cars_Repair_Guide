import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {GLOBAL_COUNTS} from './test-vehicle-counts.mjs';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
import {washerScenes} from './service-scenes.js';
const car=getAssembly(vid,'vehicle_systems'),a=getAssembly(vid,'body_washer_supply');
for(const [x,n,vis,u] of [[a,27,20,24],[car,GLOBAL_COUNTS.physical,GLOBAL_COUNTS.overview,GLOBAL_COUNTS.unique]]){
 assert.equal(validateAssembly(vid,x),n);assert.equal(x.initialVisible.length,vis);assert.equal(new Set(assemblyInstances(x).map(i=>i.partId)).size,u);assert(assemblyPresentation(x).mirrorX);
}
const parts=filterParts(getVehicle(vid));assert.equal(parts.length,GLOBAL_COUNTS.catalog);
const np=parts.filter(p=>p.id.startsWith('body.washer.supply_')||['body.washer.pump_dual','body.washer.tank_mount_bolt'].includes(p.id));assert.equal(np.length,11);for(const p of np){assert.equal(partGroup(p).id,'washer');assert(p.geometryCertainty.includes('оценочные'))}
const whole=assemblyInstances(car),ids=new Map(whole.map(i=>[i.id,i]));
for(const i of assemblyInstances(a)){const key='body-washer-supply/'+i.id,w=ids.get(car.physicalAliases[key]||key);assert(w,i.id);assert.equal(w.partId,i.partId);assert.deepEqual(w.position,i.position);assert.deepEqual(w.rotation,i.rotation)}
assert.equal(whole.filter(i=>i.partId==='body.washer.reservoir').length,1);
assert.equal(whole.filter(i=>i.partId==='body.washer.pump_dual').length,1);
assert.equal(whole.filter(i=>i.partId==='body.washer.pump_front').length,0);
assert.equal(whole.filter(i=>i.partId==='body.washer.nozzle').length,2);
assert.equal(whole.filter(i=>i.partId==='body.washer.tank_mount_bolt').length,3);
assert(ids.get('body-washer-supply/reservoir').position[0]<-.7);
assert(ids.get('body-washer-supply/front-nozzle-lh').position[0]<ids.get('body-washer-supply/front-nozzle-rh').position[0]);
assert.equal(car.sections.find(s=>s.id==='body-washer-supply').sharedInstanceIds.length,7);
for(const s of washerScenes.slice(0,2)){assert(s.ids.includes('body.washer.pump_dual'));assert(!s.ids.includes('body.washer.pump_front'))}
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-washer-supply-'+n+'.png'})}};
 await p.goto(root+'/'+assemblyHref(vid,a.id));await ready(20);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x');await shot('overview');
 await p.locator('#assembly-show-all').click();await ready(27);await shot('installed');
 await p.locator('button[data-vehicle-view="top"]').click();await shot('installed-top');
 await p.locator('[data-group-check="body-context"]').uncheck();await ready(20);
 await p.locator('#assembly-overview').click();await ready(20);
 await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('exploded');
 await p.locator('#assembly-overview').click();await ready(20);
 await p.locator('[data-isolate-group="tank"]').click();await ready(4);await shot('tank');
 await p.locator('#assembly-overview').click();await ready(20);
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(20);await p.context().setOffline(false);
 await p.setViewportSize({width:1440,height:1024});
 for(const k of ['pump_dual','tank_mount_bolt','reservoir','cap','supply_front_feed','supply_rear_feed','supply_clip_1','nozzle']){
  await p.goto(root+'/'+partHref(vid,'body.washer.'+k));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await shot(k)
 }
 await p.goto(root+'/#washer');await p.waitForSelector('a[href="'+assemblyHref(vid,a.id)+'"]');await shot('guide-link');
 assert.deepEqual(errors,[]);
 console.log('BODY_WASHER_SUPPLY_BROWSER_PASS: '+GLOBAL_COUNTS.catalog+' catalogue models; one canonical tank and dual pump, two hood nozzles, 3 bolts, front hoses and rear feed; guide linkage, mobile/offline, no duplication');
}finally{await browser.close()}
