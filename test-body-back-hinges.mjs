import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const car=getAssembly(vid,'vehicle_systems'),a=getAssembly(vid,'body_back_hinges');
for(const [x,n,vis,u] of [[a,44,39,25],[car,GLOBAL_COUNTS.physical,GLOBAL_COUNTS.overview,GLOBAL_COUNTS.unique]]){
 assert.equal(validateAssembly(vid,x),n);assert.equal(x.initialVisible.length,vis);assert.equal(new Set(assemblyInstances(x).map(i=>i.partId)).size,u);assert(assemblyPresentation(x).mirrorX);
}
const parts=filterParts(getVehicle(vid));assert.equal(parts.length,GLOBAL_COUNTS.catalog);const np=parts.filter(p=>p.id.startsWith('body.structure.back_hinges_'));assert.equal(np.length,20);for(const p of np){assert.equal(partGroup(p).id,'structure');assert(p.geometryCertainty.includes('оценочные'))}
const whole=assemblyInstances(car),ids=new Map(whole.map(i=>[i.id,i]));
for(const i of assemblyInstances(a)){const key='body-back-hinges/'+i.id,w=ids.get(car.physicalAliases[key]||key);assert(w,i.id);assert.equal(w.partId,i.partId);assert.deepEqual(w.position,i.position);assert.deepEqual(w.rotation,i.rotation)}
assert.equal(car.sections.find(s=>s.id==='body-back-hinges').sharedInstanceIds.length,5);
assert(ids.get('body-back-hinges/pin-upper').position[0]>0&&ids.get('body-back-hinges/pin-lower').position[0]>0);
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-back-hinges-'+n+'.png'})}};
 await p.goto(root+'/'+assemblyHref(vid,a.id));await ready(39);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x');await shot('overview');
 await p.locator('#assembly-show-all').click();await ready(44);await shot('installed');
 await p.locator('[data-group-check="body-context"]').uncheck();await ready(39);
 await p.locator('button[data-vehicle-view="front"]').click();await shot('inside');
 await p.locator('#assembly-overview').click();await ready(39);
 await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('exploded');
 await p.locator('#assembly-overview').click();await ready(39);
 await p.locator('[data-isolate-group="upper"]').click();await ready(15);await shot('upper');
 await p.locator('#assembly-overview').click();await ready(39);
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(39);await p.context().setOffline(false);
 await p.setViewportSize({width:1440,height:1024});
 for(const k of ['door_leaf_upper','body_leaf_upper','pin','fork_bush','check_housing','check_link']){
  await p.goto(root+'/'+partHref(vid,'body.structure.back_hinges_'+k));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await shot(k)
 }
 assert.deepEqual(errors,[]);
 console.log(`BODY_BACK_HINGES_BROWSER_PASS: ${GLOBAL_COUNTS.catalog} catalogue models; 20 new models, 39 instances; two RH coaxial hinges, three/two bolts, check, sleeves and shims, canonical context, explode, mobile/offline`);
}finally{await browser.close()}
