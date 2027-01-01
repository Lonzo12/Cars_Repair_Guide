import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const car=getAssembly(vid,'vehicle_systems'),a=getAssembly(vid,'body_sun_visors_and_grips'),v=getAssembly(vid,'body_sun_visors'),h=getAssembly(vid,'body_assist_grips');
for(const [x,n,vis,u] of [[a,42,37,25],[v,25,22,20],[h,18,15,6],[car,GLOBAL_COUNTS.physical,GLOBAL_COUNTS.overview,GLOBAL_COUNTS.unique]]){
 assert.equal(validateAssembly(vid,x),n);assert.equal(x.initialVisible.length,vis);assert.equal(new Set(assemblyInstances(x).map(i=>i.partId)).size,u);assert(assemblyPresentation(x).mirrorX);
}
const parts=filterParts(getVehicle(vid));assert.equal(parts.length,GLOBAL_COUNTS.catalog);const np=parts.filter(p=>p.id.startsWith('body.structure.sun_visor_'));assert.equal(np.length,20);for(const p of np){assert.equal(partGroup(p).id,'structure');assert(p.geometryCertainty.includes('оценочные'))}
const whole=assemblyInstances(car),ids=new Map(whole.map(i=>[i.id,i]));
for(const x of [a,v,h])for(const i of assemblyInstances(x)){const key='body-sun-visor/'+i.id,w=ids.get(car.physicalAliases[key]||key);assert(w,i.id);assert.equal(w.partId,i.partId);assert.deepEqual(w.position,i.position);assert.deepEqual(w.rotation,i.rotation)}
for(const [key,n] of [['grip',3],['grip_cover',6],['grip_screw',6],['visor_screw',6]])assert.equal(whole.filter(i=>i.partId==='body.structure.sun_visor_'+key).length,n);
assert(!ids.has('body-sun-visor/grip-front-rh'));assert(ids.has('body-sun-visor/grip-front-lh'));assert(ids.get('body-sun-visor/visor-rh-panel').position[0]>ids.get('body-sun-visor/visor-lh-panel').position[0]);
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-sun-visor-'+n+'.png'})}};
 for(const [x,n,total,name] of [[a,37,42,'pair'],[v,22,25,'visors'],[h,15,18,'grips']]){
  await p.goto(root+'/'+assemblyHref(vid,x.id));await ready(n);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x');await shot(name+'-overview');
  await p.locator('#assembly-show-all').click();await ready(total);await shot(name+'-installed');
  for(const g of x.groups.filter(g=>g.id.endsWith('-context')))await p.locator('[data-group-check="'+g.id+'"]').uncheck();await ready(n);
  await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot(name+'-exploded');await p.locator('#assembly-overview').click();await ready(n);
  if(name==='visors'||name==='grips'){
   const key=name==='visors'?'visors-rh':'grips-front-lh',count=name==='visors'?11:5;
   await p.locator('[data-isolate-group="'+key+'"]').click();await ready(count);await shot(name+'-detail');
   await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot(name+'-detail-exploded');
   await p.locator('#assembly-overview').click();await ready(n);
  }
 }
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(15);await p.context().setOffline(false);
 await p.setViewportSize({width:1440,height:1024});
 for(const k of ['visor_rh_panel','visor_lh_mirror_frame','visor_lh_mirror_cover','grip','visor_rh_holder']){
  await p.goto(root+'/'+partHref(vid,'body.structure.sun_visor_'+k));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await shot(k)
 }
 assert.deepEqual(errors,[]);
 console.log(`BODY_SUN_VISOR_BROWSER_PASS: ${GLOBAL_COUNTS.catalog} catalogue models; 20 new models, 37 physical instances; both visors, three passenger grips, canonical context, explode, mobile/offline`);
}finally{await browser.close()}
