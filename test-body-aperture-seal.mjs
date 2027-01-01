import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const car=getAssembly(vid,'vehicle_systems'),a=getAssembly(vid,'body_aperture_seals'),r=getAssembly(vid,'body_aperture_seals_rh'),l=getAssembly(vid,'body_aperture_seals_lh');
for(const [x,n,v,u] of [[a,16,6,16],[r,8,3,8],[l,8,3,8],[car,GLOBAL_COUNTS.physical,GLOBAL_COUNTS.overview,GLOBAL_COUNTS.unique]]){
 assert.equal(validateAssembly(vid,x),n);assert.equal(x.initialVisible.length,v);assert.equal(new Set(assemblyInstances(x).map(i=>i.partId)).size,u);assert(assemblyPresentation(x).mirrorX);
}
const parts=filterParts(getVehicle(vid));assert.equal(parts.length,GLOBAL_COUNTS.catalog);const np=parts.filter(p=>p.id.startsWith('body.structure.aperture_seal_'));assert.equal(np.length,6);for(const p of np){assert.equal(partGroup(p).id,'structure');assert(p.geometryCertainty.includes('оценочные'))}
for(const [key,rh,lh] of [['front','62311','62312'],['rear','62331','62332'],['roof','62381','62382']])for(const [side,ref] of [['rh',rh],['lh',lh]]){
 const p=parts.find(p=>p.id==='body.structure.aperture_seal_'+key+'_'+side);assert.equal(p.oemReference,ref+'-46010');
}
const whole=assemblyInstances(car),all=assemblyInstances(a),ids=new Map(whole.map(i=>[i.id,i]));
for(const x of [a,r,l])for(const i of assemblyInstances(x)){const key='body-aperture-seal/'+i.id,v=ids.get(car.physicalAliases[key]||key);assert(v,i.id);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation)}
assert.equal(all.filter(i=>i.id.startsWith('existing-')).length,10);
for(const side of ['rh','lh']){assert.equal(car.sections.find(i=>i.id==='body-aperture-seal-'+side).sharedInstanceIds.length,5);for(const k of ['front','rear','roof'])assert.equal(whole.filter(i=>i.partId==='body.structure.aperture_seal_'+k+'_'+side).length,1)}
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-aperture-seal-'+n+'.png'})}};
 for(const [x,n,total,name] of [[a,6,16,'pair'],[r,3,8,'rh'],[l,3,8,'lh']]){
  await p.goto(root+'/'+assemblyHref(vid,x.id));await ready(n);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x');await shot(name+'-overview');
  await p.locator('#assembly-show-all').click();await ready(total);await shot(name+'-installed');
  for(const g of x.groups.filter(g=>g.id.endsWith('-context')))await p.locator('[data-group-check="'+g.id+'"]').uncheck();await ready(n);await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot(name+'-exploded');await p.locator('#assembly-overview').click();await ready(n);
 }
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(3);await p.context().setOffline(false);
 await p.goto(root+'/'+partHref(vid,'body.structure.aperture_seal_front_rh'));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');assert.deepEqual(errors,[]);
 console.log(`BODY_APERTURE_SEAL_BROWSER_PASS: ${GLOBAL_COUNTS.catalog} catalogue models; 6 new body mounted seals, 10 canonical contexts, distinct door-mounted weatherstrips; handed layout, explode, mobile/offline`);
}finally{await browser.close()}
