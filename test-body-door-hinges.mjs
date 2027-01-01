import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const car=getAssembly(vid,'vehicle_systems'),a=getAssembly(vid,'body_front_door_hinges'),r=getAssembly(vid,'body_front_door_hinges_rh'),l=getAssembly(vid,'body_front_door_hinges_lh');
const units=[];for(const side of ['rh','lh'])for(const lev of ['lower','upper','check'])units.push(getAssembly(vid,'body_front_door_'+lev+'_'+side));
for(const [x,n,v,u] of [[a,80,76,32],[r,40,38,21],[l,40,38,21],...units.map(x=>x.id.includes('_check_')?[x,18,18,12]:[x,10,10,7]),[car,GLOBAL_COUNTS.physical,GLOBAL_COUNTS.overview,GLOBAL_COUNTS.unique]]){
 assert.equal(validateAssembly(vid,x),n);assert.equal(x.initialVisible.length,v);assert.equal(new Set(assemblyInstances(x).map(i=>i.partId)).size,u);assert(assemblyPresentation(x).mirrorX);
}
const parts=filterParts(getVehicle(vid));assert.equal(parts.length,GLOBAL_COUNTS.catalog);
const np=parts.filter(p=>p.id.startsWith('body.structure.door_hinge_'));assert.equal(np.length,28);
for(const p of np){assert.equal(partGroup(p).id,'structure');assert(p.geometryCertainty.includes('оценочные'))}
const whole=assemblyInstances(car),all=assemblyInstances(a);
for(const i of all){const key='body-door-hinge/'+i.id,v=whole.find(x=>x.id===(car.physicalAliases[key]||key));assert(v,i.id);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation)}
assert.equal(all.filter(i=>i.id.startsWith('existing-')).length,4);
for(const side of ['rh','lh']){
 const lower=all.find(i=>i.id==='pin-lower-'+side),upper=all.find(i=>i.id==='pin-upper-'+side);
 assert.equal(lower.position[0],upper.position[0]);assert(Math.abs((upper.position[2]-lower.position[2])/(upper.position[1]-lower.position[1])-.5)<1e-8);
 assert(side==='rh'?lower.position[0]>0:lower.position[0]<0)
}
for(const x of units)for(const i of assemblyInstances(x)){const p=all.find(j=>j.id===i.id);assert(p);assert.deepEqual(p.position,i.position);assert.equal(p.partId,i.partId)}
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-door-hinges-'+n+'.png'})}};
 for(const [x,n,total,name] of [[r,38,40,'rh-assembly'],[l,38,40,'lh-assembly'],[units[1],10,10,'rh-upper'],[units[2],18,18,'rh-check'],[units[4],10,10,'lh-upper'],[units[5],18,18,'lh-check']]){
  await p.goto(root+'/'+assemblyHref(vid,x.id));await ready(n);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x');await shot(name+'-overview');
  await p.locator('#assembly-show-all').click();await ready(total);
  await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot(name+'-exploded');
  await p.locator('#assembly-overview').click();await ready(n);
 }
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(18);await p.context().setOffline(false);
 await p.goto(root+'/'+partHref(vid,'body.structure.door_hinge_check_link_rh'));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');assert.deepEqual(errors,[]);
 console.log('BODY_DOOR_HINGES_BROWSER_PASS: 28 separate models; 76 instances, four canonical mounts, coaxial pairs, local assemblies, explode, mobile and offline');
}finally{await browser.close()}
