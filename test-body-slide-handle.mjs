import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const car=getAssembly(vid,'vehicle_systems'),a=getAssembly(vid,'body_slide_handles'),r=getAssembly(vid,'body_slide_handle_rh'),l=getAssembly(vid,'body_slide_handle_lh');
for(const [x,n,v,u] of [[a,36,34,20],[r,18,17,13],[l,18,17,13],[car,GLOBAL_COUNTS.physical,GLOBAL_COUNTS.overview,GLOBAL_COUNTS.unique]]){
 assert.equal(validateAssembly(vid,x),n);assert.equal(x.initialVisible.length,v);assert.equal(new Set(assemblyInstances(x).map(i=>i.partId)).size,u);assert(assemblyPresentation(x).mirrorX);
}
const parts=filterParts(getVehicle(vid));assert.equal(parts.length,GLOBAL_COUNTS.catalog);const np=parts.filter(p=>p.id.startsWith('body.structure.slide_handle_'));assert.equal(np.length,18);for(const p of np){assert.equal(partGroup(p).id,'structure');assert(p.geometryCertainty.includes('оценочные'))}
const whole=assemblyInstances(car),all=assemblyInstances(a);
for(const i of all){const key='body-slide-handle/'+i.id,v=whole.find(x=>x.id===(car.physicalAliases[key]||key));assert(v,i.id);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation)}
assert.equal(all.filter(i=>i.id.startsWith('existing-')).length,2);
for(const side of ['rh','lh'])for(const key of ['bezel','paddle','gasket','finger_bowl','support','hinge_fork'])assert.equal(whole.filter(i=>i.partId==='body.structure.slide_handle_'+key+'_'+side).length,1);
for(const [key,n] of [['mount_screw',4],['mount_washer',4],['hinge_pin',2],['long_hinge_pin',2],['return_spring',2],['hinge_spacer',8]])assert.equal(whole.filter(i=>i.partId==='body.structure.slide_handle_'+key).length,n)
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-slide-handle-'+n+'.png'})}};
 for(const [x,n,total,name] of [[a,34,36,'pair'],[r,17,18,'rh'],[l,17,18,'lh']]){
  await p.goto(root+'/'+assemblyHref(vid,x.id));await ready(n);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x');await shot(name+'-overview');
  await p.locator('#assembly-show-all').click();await ready(total);await shot(name+'-installed');
  for(const g of x.groups.filter(g=>g.id.endsWith('-context')))await p.locator('[data-group-check="'+g.id+'"]').uncheck();await ready(n);await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot(name+'-exploded');await p.locator('#assembly-overview').click();await ready(n);
  if(name!=='pair'){await p.locator('[data-isolate-group="'+name+'-outer"]').click();await ready(4);await shot(name+'-outer');await p.locator('#assembly-overview').click();await ready(n);}
 }
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(17);await p.context().setOffline(false);
 await p.goto(root+'/'+partHref(vid,'body.structure.slide_handle_finger_bowl_rh'));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');assert.deepEqual(errors,[]);
 console.log(`BODY_SLIDE_HANDLE_BROWSER_PASS: ${GLOBAL_COUNTS.catalog} catalog models, 18 new models; 34 physical instances and 2 canonical door contexts; pair and both sides, exploded, mobile and offline`);
}finally{await browser.close()}
