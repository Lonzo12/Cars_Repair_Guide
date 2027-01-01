import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const car=getAssembly(vid,'vehicle_systems'),a=getAssembly(vid,'body_slide_regulator'),r=getAssembly(vid,'body_slide_regulator_rh'),l=getAssembly(vid,'body_slide_regulator_lh');
for(const [x,n,v,u] of [[a,214,116,103],[r,107,58,68],[l,107,58,68],[car,GLOBAL_COUNTS.physical,GLOBAL_COUNTS.overview,GLOBAL_COUNTS.unique]]){
 assert.equal(validateAssembly(vid,x),n);assert.equal(x.initialVisible.length,v);assert.equal(new Set(assemblyInstances(x).map(i=>i.partId)).size,u);assert(assemblyPresentation(x).mirrorX);
}
const parts=filterParts(getVehicle(vid));assert.equal(parts.length,GLOBAL_COUNTS.catalog);
const np=parts.filter(p=>p.id.startsWith('body.structure.slide_regulator_'));assert.equal(np.length,89);
for(const p of np){assert.equal(partGroup(p).id,'structure');assert(p.geometryCertainty.includes('оценочные'))}
const whole=assemblyInstances(car),all=assemblyInstances(a);
for(const i of all){const key='body-slide-reg/'+i.id,v=whole.find(x=>x.id===(car.physicalAliases[key]||key));assert(v,i.id);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation)}
assert.equal(all.filter(i=>i.id.startsWith('existing-')).length,16);
assert.equal(whole.filter(i=>i.partId==='body.structure.slide_regulator_guide_rh').length,1);
assert.equal(whole.filter(i=>i.partId==='body.structure.slide_regulator_guide_lh').length,1);
for(const side of ['rh','lh'])for(const key of ['drum_shell','drum_spool','drum_cover','cable_upper','cable_lower','sheath_upper','sheath_lower','motor_can'])assert.equal(whole.filter(i=>i.partId==='body.structure.slide_regulator_'+key+'_'+side).length,1);
assert.equal(whole.filter(i=>i.partId==='body.structure.slide_regulator_cable_pulley').length,4);
for(const [key,n] of [['armature_core',2],['armature_winding',16],['stator_magnet',4],['commutator_segment',16],['carbon_brush',4],['worm',2],['reduction_wheel',2]])assert.equal(whole.filter(i=>i.partId==='body.structure.slide_regulator_'+key).length,n);
assert.equal(all.filter(i=>i.id.startsWith('armature-winding-')&&a.initialVisible.includes(i.id)).length,0);
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-slide-regulator-'+n+'.png'})}};
 for(const [x,n,total,name] of [[a,116,214,'pair'],[r,58,107,'rh'],[l,58,107,'lh']]){
  await p.goto(root+'/'+assemblyHref(vid,x.id));await ready(n);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x');await shot(name+'-overview');
  await p.locator('#assembly-show-all').click();await ready(total);await shot(name+'-installed');
  const contexts=x.groups.filter(g=>g.id.endsWith('-context'));for(const g of contexts)await p.locator('[data-group-check="'+g.id+'"]').uncheck();await ready(total-contexts.reduce((n,g)=>n+g.instances.length,0));await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot(name+'-exploded');
  await p.locator('#assembly-overview').click();await ready(n);
  if(name!=='pair'){await p.locator('[data-isolate-group="'+name+'-cable"]').click();await ready(15);await shot(name+'-cable');await p.locator('[data-isolate-group="'+name+'-internals"]').click();await ready(44);await shot(name+'-internals');await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot(name+'-internals-exploded');await p.locator('#assembly-overview').click();await ready(n);}
 }
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(58);await p.context().setOffline(false);
 await p.goto(root+'/'+partHref(vid,'body.structure.slide_regulator_guide_rh'));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');assert.deepEqual(errors,[]);
 console.log(`BODY_SLIDE_REGULATOR_BROWSER_PASS: ${GLOBAL_COUNTS.catalog} catalog models, 89 models including 22 new; 198 physical instances and 16 canonical door contexts; single bowed rails, distinct carriages, cable drum, sheaves, hollow sheaths, cables, hardware and angled hollow motor can and separately selectable internals; local assemblies, explode, mobile and offline`);
}finally{await browser.close()}
