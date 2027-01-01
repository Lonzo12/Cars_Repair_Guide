import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const car=getAssembly(vid,'vehicle_systems'),a=getAssembly(vid,'body_slide_rails'),r=getAssembly(vid,'body_slide_rail_rh'),l=getAssembly(vid,'body_slide_rail_lh');
for(const [x,n,v,u] of [[a,48,40,36],[r,24,20,19],[l,24,20,19],[car,GLOBAL_COUNTS.physical,GLOBAL_COUNTS.overview,GLOBAL_COUNTS.unique]]){
 assert.equal(validateAssembly(vid,x),n);assert.equal(x.initialVisible.length,v);assert.equal(new Set(assemblyInstances(x).map(i=>i.partId)).size,u);assert(assemblyPresentation(x).mirrorX);
}
const parts=filterParts(getVehicle(vid));assert.equal(parts.length,GLOBAL_COUNTS.catalog);
const np=parts.filter(p=>p.id.startsWith('body.structure.slide_rail_'));assert.equal(np.length,28);
for(const p of np){assert.equal(partGroup(p).id,'structure');assert(p.geometryCertainty.includes('оценочные'))}
const whole=assemblyInstances(car),all=assemblyInstances(a);
for(const i of all){const key='body-slide-rails/'+i.id,v=whole.find(x=>x.id===(car.physicalAliases[key]||key));assert(v,i.id);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation)}
assert.equal(all.filter(i=>i.id.startsWith('existing-')).length,8);
assert.equal(whole.filter(i=>i.partId==='body.structure.slide_rail_channel_rh').length,1);
assert.equal(whole.filter(i=>i.partId==='body.structure.slide_rail_load_wheel_lh').length,1);
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-slide-rails-'+n+'.png'})}};
 for(const [x,n,total,name] of [[a,40,48,'pair'],[r,20,24,'rh'],[l,20,24,'lh']]){
  await p.goto(root+'/'+assemblyHref(vid,x.id));await ready(n);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x');await shot(name+'-overview');
  await p.locator('#assembly-show-all').click();await ready(total);await shot(name+'-installed');
  const contexts=x.groups.filter(g=>g.id.endsWith('-context'));for(const g of contexts)await p.locator('[data-group-check="'+g.id+'"]').uncheck();await ready(total-contexts.reduce((n,g)=>n+g.instances.length,0));await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot(name+'-exploded');
  await p.locator('#assembly-overview').click();await ready(n);
 }
 for(const side of ['rh','lh']){
  const c=getAssembly(vid,'body_slide_carrier_'+side);assert.equal(validateAssembly(vid,c),10);await p.goto(root+'/'+assemblyHref(vid,c.id));await ready(10);await shot(side+'-carrier');await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot(side+'-carrier-exploded');
 }
 await p.goto(root+'/'+assemblyHref(vid,l.id));await ready(20);
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(20);await p.context().setOffline(false);
 await p.goto(root+'/'+partHref(vid,'body.structure.slide_rail_load_hub_rh'));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');assert.deepEqual(errors,[]);
 console.log(`BODY_SLIDE_RAIL_BROWSER_PASS: ${GLOBAL_COUNTS.catalog} catalog models, 28 new models; 40 physical instances, 8 canonical body contexts; open centre rails, carriers, rollers, mounts and protectors, local assemblies, explode, mobile and offline`);
}finally{await browser.close()}
