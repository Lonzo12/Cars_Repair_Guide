import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const car=getAssembly(vid,'vehicle_systems'),a=getAssembly(vid,'body_slide_latches'),r=getAssembly(vid,'body_slide_latch_rh'),l=getAssembly(vid,'body_slide_latch_lh');
const ends=['front','rear'].flatMap(end=>['rh','lh'].map(side=>getAssembly(vid,'body_slide_latch_'+end+'_'+side)));
for(const [x,n,v,u] of [[a,72,64,42],[r,36,32,24],[l,36,32,24],...ends.map(x=>[x,19,16,15]),[car,GLOBAL_COUNTS.physical,GLOBAL_COUNTS.overview,GLOBAL_COUNTS.unique]]){
 assert.equal(validateAssembly(vid,x),n);assert.equal(x.initialVisible.length,v);assert.equal(new Set(assemblyInstances(x).map(i=>i.partId)).size,u);assert(assemblyPresentation(x).mirrorX);
}
const parts=filterParts(getVehicle(vid));assert.equal(parts.length,GLOBAL_COUNTS.catalog);const np=parts.filter(p=>p.id.startsWith('body.structure.slide_latch_'));assert.equal(np.length,34);for(const p of np){assert.equal(partGroup(p).id,'structure');assert(p.geometryCertainty.includes('оценочные'))}
const whole=assemblyInstances(car),all=assemblyInstances(a);
for(const x of [a,r,l,...ends])for(const i of assemblyInstances(x)){const key='body-slide-latch/'+i.id,v=whole.find(x=>x.id===(car.physicalAliases[key]||key));assert(v,i.id);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation)}
assert.equal(all.filter(i=>i.id.startsWith('existing-')).length,8);
for(const side of ['rh','lh'])for(const end of ['front','rear'])for(const key of ['housing','return','face','gasket','striker_support','striker_shim','striker_plate'])assert.equal(whole.filter(i=>i.partId==='body.structure.slide_latch_'+key+'_'+end+'_'+side).length,1);
for(const [key,n] of [['face_screw',8],['face_washer',8],['striker_screw',8],['striker_washer',8],['front_loop',2],['rear_loop',2]])assert.equal(whole.filter(i=>i.partId==='body.structure.slide_latch_'+key).length,n)
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-slide-latch-'+n+'.png'})}};
 for(const [x,n,total,name] of [[a,64,72,'pair'],[r,32,36,'rh'],[l,32,36,'lh'],...ends.map(x=>[x,16,19,x.id.replace('body_slide_latch_','').replace('_','-')])]){
  await p.goto(root+'/'+assemblyHref(vid,x.id));await ready(n);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x');await shot(name+'-overview');
  await p.locator('#assembly-show-all').click();await ready(total);await shot(name+'-installed');
  for(const g of x.groups.filter(g=>g.id.endsWith('-context')))await p.locator('[data-group-check="'+g.id+'"]').uncheck();await ready(n);await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot(name+'-exploded');await p.locator('#assembly-overview').click();await ready(n);
  if(total===19){const [end,side]=name.split('-');await p.locator('[data-isolate-group="'+side+'-'+end+'"]').click();await ready(8);await shot(name+'-housing');await p.locator('#assembly-overview').click();await ready(n);}
 }
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(16);await p.context().setOffline(false);
 await p.goto(root+'/'+partHref(vid,'body.structure.slide_latch_housing_front_rh'));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');assert.deepEqual(errors,[]);
 console.log(`BODY_SLIDE_LATCH_BROWSER_PASS: ${GLOBAL_COUNTS.catalog} catalog models, 34 new; 64 physical instances and 8 canonical door contexts; all four closure modules, both handed views, exploded, mobile/offline`);
}finally{await browser.close()}
