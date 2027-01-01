import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const car=getAssembly(vid,'vehicle_systems'),a=getAssembly(vid,'body_slide_inside_handles'),r=getAssembly(vid,'body_slide_inside_rh'),l=getAssembly(vid,'body_slide_inside_lh');
for(const [x,n,v,u] of [[a,20,18,13],[r,10,9,10],[l,10,9,10],[car,GLOBAL_COUNTS.physical,GLOBAL_COUNTS.overview,GLOBAL_COUNTS.unique]]){
 assert.equal(validateAssembly(vid,x),n);assert.equal(x.initialVisible.length,v);assert.equal(new Set(assemblyInstances(x).map(i=>i.partId)).size,u);assert(assemblyPresentation(x).mirrorX);
}
const parts=filterParts(getVehicle(vid));assert.equal(parts.length,GLOBAL_COUNTS.catalog);const np=parts.filter(p=>p.id.startsWith('body.structure.slide_inside_'));assert.equal(np.length,11);for(const p of np){assert.equal(partGroup(p).id,'structure');assert(p.geometryCertainty.includes('оценочные'))}
const whole=assemblyInstances(car),all=assemblyInstances(a);
for(const x of [a,r,l])for(const i of assemblyInstances(x)){const key='body-slide-inside/'+i.id,v=whole.find(x=>x.id===(car.physicalAliases[key]||key));assert(v,i.id);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation)}
assert.equal(all.filter(i=>i.id.startsWith('existing-')).length,2);
for(const side of ['rh','lh'])for(const key of ['lever','mount'])assert.equal(whole.filter(i=>i.partId==='body.structure.slide_inside_'+key+'_'+side).length,1);
for(const key of ['escutcheon','anti_rattle','trim_spacer','bushing','spindle','back_washer','end_cap'])assert.equal(whole.filter(i=>i.partId==='body.structure.slide_inside_'+key).length,2);
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-slide-inside-'+n+'.png'})}};
 for(const [x,n,total,name] of [[a,18,20,'pair'],[r,9,10,'rh'],[l,9,10,'lh']]){
  await p.goto(root+'/'+assemblyHref(vid,x.id));await ready(n);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x');await shot(name+'-overview');
  await p.locator('#assembly-show-all').click();await ready(total);await shot(name+'-installed');
  for(const g of x.groups.filter(g=>g.id.endsWith('-context')))await p.locator('[data-group-check="'+g.id+'"]').uncheck();await ready(n);await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot(name+'-exploded');await p.locator('#assembly-overview').click();await ready(n);
  if(name!=='pair'){await p.locator('[data-isolate-group="'+name+'-trim"]').click();await ready(3);await shot(name+'-trim');await p.locator('#assembly-overview').click();await ready(n);}
 }
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(9);await p.context().setOffline(false);
 await p.goto(root+'/'+partHref(vid,'body.structure.slide_inside_lever_rh'));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await p.setViewportSize({width:1440,height:1024});await shot('lever-underside');assert.deepEqual(errors,[]);
 console.log(`BODY_SLIDE_INSIDE_BROWSER_PASS: ${GLOBAL_COUNTS.catalog} catalogue models, 11 new; 18 physical instances, 2 canonical door contexts; both handed assemblies, explode, mobile/offline`);
}finally{await browser.close()}
