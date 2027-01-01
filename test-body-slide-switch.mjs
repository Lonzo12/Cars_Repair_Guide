import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const car=getAssembly(vid,'vehicle_systems'),a=getAssembly(vid,'body_slide_switches'),r=getAssembly(vid,'body_slide_switch_rh'),l=getAssembly(vid,'body_slide_switch_lh');
for(const [x,n,v,u] of [[a,54,18,18],[r,27,9,16],[l,27,9,16],[car,GLOBAL_COUNTS.physical,GLOBAL_COUNTS.overview,GLOBAL_COUNTS.unique]]){
 assert.equal(validateAssembly(vid,x),n);assert.equal(x.initialVisible.length,v);assert.equal(new Set(assemblyInstances(x).map(i=>i.partId)).size,u);assert(assemblyPresentation(x).mirrorX);
}
const parts=filterParts(getVehicle(vid));assert.equal(parts.length,GLOBAL_COUNTS.catalog);const np=parts.filter(p=>p.id.startsWith('body.structure.slide_switch_'));assert.equal(np.length,14);for(const p of np){assert.equal(partGroup(p).id,'structure');assert(p.geometryCertainty.includes('оценочные'));assert(p.geometryCertainty.includes('без заводской распиновки'))}
const whole=assemblyInstances(car),all=assemblyInstances(a),ids=new Map(whole.map(i=>[i.id,i]));
for(const x of [a,r,l])for(const i of assemblyInstances(x)){const key='body-slide-switch/'+i.id,v=ids.get(car.physicalAliases[key]||key);assert(v,i.id);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation)}
assert.equal(all.filter(i=>i.id.startsWith('existing-')).length,4);
for(const [key,n] of [['bezel',2],['rocker',2],['spring_clip',4],['plunger',4],['return_spring',4],['fixed_contact',8],['terminal',10]])assert.equal(whole.filter(i=>i.partId==='body.structure.slide_switch_'+key).length,n)
for(const side of ['rh','lh']) {
 const t=getAssembly(vid,'body_slide_trim_'+side);
 for(const key of ['bezel','rocker','case','carrier']){
  const i=assemblyInstances(t).find(i=>i.id==='existing-switch-'+key+'-'+side);assert(i);assert(t.initialVisible.includes(i.id));
  const v=ids.get(car.physicalAliases['body-slide-trim/'+i.id]);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation);
 }
 const sec=car.sections.find(i=>i.id==='body-slide-switch-'+side);assert.equal(sec.sharedInstanceIds.length,2);
}
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-slide-switch-'+n+'.png'})}};
 for(const [x,n,total,novel,name] of [[a,18,54,50,'pair'],[r,9,27,25,'rh'],[l,9,27,25,'lh']]){
  await p.goto(root+'/'+assemblyHref(vid,x.id));await ready(n);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x');await shot(name+'-overview');
  await p.locator('#assembly-show-all').click();await ready(total);await shot(name+'-installed');
  for(const g of x.groups.filter(g=>g.id.endsWith('-context')))await p.locator('[data-group-check="'+g.id+'"]').uncheck();await ready(novel);await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot(name+'-exploded');await p.locator('#assembly-overview').click();await ready(n);
  if(name!=='pair'){await p.locator('[data-isolate-group="'+name+'-outer"]').click();await ready(3);await shot(name+'-outer');await p.locator('#assembly-overview').click();await ready(n);}
 }
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(9);await p.context().setOffline(false);
 await p.goto(root+'/'+partHref(vid,'body.structure.slide_switch_rocker'));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');assert.deepEqual(errors,[]);
 console.log(`BODY_SLIDE_SWITCH_BROWSER_PASS: ${GLOBAL_COUNTS.catalog} catalogue models; 14 new; 50 physical and 4 canonical contexts; handed assembly and explode, retrofitted trim aliases, mobile/offline`);
}finally{await browser.close()}
