import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const car=getAssembly(vid,'vehicle_systems'),a=getAssembly(vid,'body_inner_mirror');
for(const [x,n,vis,u] of [[a,17,14,16],[car,GLOBAL_COUNTS.physical,GLOBAL_COUNTS.overview,GLOBAL_COUNTS.unique]]){
 assert.equal(validateAssembly(vid,x),n);assert.equal(x.initialVisible.length,vis);assert.equal(new Set(assemblyInstances(x).map(i=>i.partId)).size,u);assert(assemblyPresentation(x).mirrorX);
}
const parts=filterParts(getVehicle(vid));assert.equal(parts.length,GLOBAL_COUNTS.catalog);const np=parts.filter(p=>p.id.startsWith('body.structure.inner_mirror_'));assert.equal(np.length,13);for(const p of np){assert.equal(partGroup(p).id,'structure');assert(p.geometryCertainty.includes('оценочные'))}
const whole=assemblyInstances(car),ids=new Map(whole.map(i=>[i.id,i]));
for(const i of assemblyInstances(a)){const key='body-inner-mirror/'+i.id,w=ids.get(car.physicalAliases[key]||key);assert(w,i.id);assert.equal(w.partId,i.partId);assert.deepEqual(w.position,i.position);assert.deepEqual(w.rotation,i.rotation)}
assert.equal(car.sections.find(s=>s.id==='body-inner-mirror').sharedInstanceIds.length,3);
assert.equal(whole.filter(i=>i.partId==='body.structure.inner_mirror_mount_screw').length,2);
assert.equal(parts.find(p=>p.id==='body.structure.inner_mirror_spring_plate').oemReference,'74372-30030');
assert.equal(parts.find(p=>p.id==='body.structure.inner_mirror_stay_cover').oemReference,'87834-16010-B1');
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-inner-mirror-'+n+'.png'})}};
 await p.goto(root+'/'+assemblyHref(vid,a.id));await ready(14);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x');await shot('overview');
 await p.locator('#assembly-show-all').click();await ready(17);await shot('installed');
 await p.locator('[data-group-check="roof-context"]').uncheck();await ready(14);
 await p.locator('button[data-vehicle-view="front"]').click();await shot('back');
 await p.locator('#assembly-overview').click();await ready(14);
 await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('exploded');await p.locator('#assembly-overview').click();await ready(14);
 await p.locator('[data-isolate-group="mount"]').click();await ready(5);await shot('mount-detail');
 await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('mount-exploded');await p.locator('#assembly-overview').click();await ready(14);
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(14);await p.context().setOffline(false);
 await p.setViewportSize({width:1440,height:1024});
 for(const k of ['housing','glass','spring_plate','stay','stay_cover','ball_socket','day_night_lever']){
  await p.goto(root+'/'+partHref(vid,'body.structure.inner_mirror_'+k));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await shot(k)
 }
 assert.deepEqual(errors,[]);
 console.log(`BODY_INNER_MIRROR_BROWSER_PASS: ${GLOBAL_COUNTS.catalog} catalogue models; 13 new models, 14 physical instances; mirror, ball socket, lever and mount, canonical context, explode, mobile/offline`);
}finally{await browser.close()}
