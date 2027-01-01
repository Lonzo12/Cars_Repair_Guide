import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const car=getAssembly(vid,'vehicle_systems'),a=getAssembly(vid,'body_slide_protection'),r=getAssembly(vid,'body_slide_protection_rh'),l=getAssembly(vid,'body_slide_protection_lh');
for(const [x,n,v,u] of [[a,26,18,19],[r,13,9,10],[l,13,9,10],[car,GLOBAL_COUNTS.physical,GLOBAL_COUNTS.overview,GLOBAL_COUNTS.unique]]){
 assert.equal(validateAssembly(vid,x),n);assert.equal(x.initialVisible.length,v);assert.equal(new Set(assemblyInstances(x).map(i=>i.partId)).size,u);assert(assemblyPresentation(x).mirrorX);
}
const parts=filterParts(getVehicle(vid));assert.equal(parts.length,GLOBAL_COUNTS.catalog);const np=parts.filter(p=>p.id.startsWith('body.structure.slide_protect_'));assert.equal(np.length,11);for(const p of np){assert.equal(partGroup(p).id,'structure');assert(p.geometryCertainty.includes('оценочные'))}
assert.equal(parts.find(p=>p.id==='body.structure.slide_protect_lower_seal_rh').oemReference,'67871-46010');assert.equal(parts.find(p=>p.id==='body.structure.slide_protect_lower_seal_lh').oemReference,'67872-46010');
for(const side of ['rh','lh']){assert(!parts.find(p=>p.id==='body.structure.slide_glazing_door_seal_'+side).oemReference.includes('67871'));assert(parts.find(p=>p.id==='body.structure.slide_glazing_door_seal_'+side).geometryCertainty.includes('670673-G'))}
const whole=assemblyInstances(car),all=assemblyInstances(a),ids=new Map(whole.map(i=>[i.id,i]));
for(const x of [a,r,l])for(const i of assemblyInstances(x)){const key='body-slide-protect/'+i.id,v=ids.get(car.physicalAliases[key]||key);assert(v,i.id);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation)}
assert.equal(all.filter(i=>i.id.startsWith('existing-')).length,8);
assert.equal(whole.filter(i=>i.partId==='body.structure.slide_protect_clip').length,8);
for(const side of ['rh','lh'])for(const k of ['cover','bead','lower_seal','panel_protector','secondary_seal'])assert.equal(whole.filter(i=>i.partId==='body.structure.slide_protect_'+k+'_'+side).length,1);
for(const side of ['rh','lh'])assert.equal(car.sections.find(i=>i.id==='body-slide-protect-'+side).sharedInstanceIds.length,4)
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-slide-protection-'+n+'.png'})}};
 for(const [x,n,total,novel,name] of [[a,18,26,18,'pair'],[r,9,13,9,'rh'],[l,9,13,9,'lh']]){
  await p.goto(root+'/'+assemblyHref(vid,x.id));await ready(n);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x');await shot(name+'-overview');
  await p.locator('#assembly-show-all').click();await ready(total);await shot(name+'-installed');
  for(const g of x.groups.filter(g=>g.id.endsWith('-context')))await p.locator('[data-group-check="'+g.id+'"]').uncheck();await ready(novel);await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot(name+'-exploded');await p.locator('#assembly-overview').click();await ready(n);
  if(name!=='pair'){await p.locator('[data-isolate-group="'+name+'-barrier"]').click();await ready(2);await shot(name+'-barrier');await p.locator('#assembly-overview').click();await ready(n);await p.locator('[data-isolate-group="'+name+'-lower"]').click();await ready(7);await shot(name+'-lower');await p.locator('#assembly-overview').click();await ready(n)}
 }
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(9);await p.context().setOffline(false);
 await p.goto(root+'/'+partHref(vid,'body.structure.slide_protect_cover_rh'));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');assert.deepEqual(errors,[]);
 console.log(`BODY_SLIDE_PROTECT_BROWSER_PASS: ${GLOBAL_COUNTS.catalog} catalogue models; 11 new; 18 physical and 8 canonical contexts; corrected distinct lower weatherstrip identification; handed assembly, explode, mobile/offline`);
}finally{await browser.close()}
