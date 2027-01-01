import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const car=getAssembly(vid,'vehicle_systems'),a=getAssembly(vid,'body_headlining');
for(const [x,n,v,u] of [[a,41,25,26],[car,GLOBAL_COUNTS.physical,GLOBAL_COUNTS.overview,GLOBAL_COUNTS.unique]]){
 assert.equal(validateAssembly(vid,x),n);assert.equal(x.initialVisible.length,v);assert.equal(new Set(assemblyInstances(x).map(i=>i.partId)).size,u);assert(assemblyPresentation(x).mirrorX);
}
const parts=filterParts(getVehicle(vid));assert.equal(parts.length,GLOBAL_COUNTS.catalog);const np=parts.filter(p=>p.id.startsWith('body.structure.headlining_'));assert.equal(np.length,10);for(const p of np){assert.equal(partGroup(p).id,'structure');assert(p.geometryCertainty.includes('оценочные'))}
const whole=assemblyInstances(car),all=assemblyInstances(a),ids=new Map(whole.map(i=>[i.id,i]));
for(const i of all){const key='body-headlining/'+i.id,v=ids.get(car.physicalAliases[key]||key);assert(v,i.id);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation)}
assert.equal(all.filter(i=>i.id.startsWith('existing-')).length,16);assert.equal(car.sections.find(i=>i.id==='body-headlining').sharedInstanceIds.length,16);
for(const [key,n] of [['clip',5],['screw',10],['silencer_two',3],['shell',1]])assert.equal(whole.filter(i=>i.partId==='body.structure.headlining_'+key).length,n);
assert.equal(parts.find(p=>p.id==='body.structure.headlining_shell').oemReference,'63310-46010-B2');
assert.equal(parts.find(p=>p.id==='body.structure.headlining_clip').oemReference,'90467-05129-B3');
assert.equal(parts.find(p=>p.id==='body.structure.headlining_screw').oemReference,'93560-15012');
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-headlining-'+n+'.png'})}};
 await p.goto(root+'/'+assemblyHref(vid,a.id));await ready(25);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x');await shot('overview');
 await p.locator('#assembly-show-all').click();await ready(41);await shot('installed');
 await p.locator('[data-group-check="roof-context"]').uncheck();await ready(25);await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('exploded');await p.locator('#assembly-overview').click();await ready(25);
 await p.locator('[data-isolate-group="shell"]').click();await ready(1);await shot('shell');await p.locator('button[data-vehicle-view="top"]').click();await shot('shell-top');await p.locator('#assembly-overview').click();await ready(25);
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(25);await p.context().setOffline(false);
 await p.goto(root+'/'+partHref(vid,'body.structure.headlining_spacer_front_rh'));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await p.setViewportSize({width:1440,height:1024});await shot('spacer');assert.deepEqual(errors,[]);
 console.log(`BODY_HEADLINING_BROWSER_PASS: ${GLOBAL_COUNTS.catalog} catalogue models; 10 new models, 25 physical instances, 16 canonical reused context parts; RHD, explode, mobile/offline`);
}finally{await browser.close()}
