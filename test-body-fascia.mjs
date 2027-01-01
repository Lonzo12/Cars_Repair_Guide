import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const car=getAssembly(vid,'vehicle_systems'),fascia=getAssembly(vid,'body_front_fascia');
const grille=getAssembly(vid,'body_front_grille'),bumper=getAssembly(vid,'body_front_bumper'),reinforcement=getAssembly(vid,'body_front_bumper_reinforcement');
for(const [a,n,v,u] of [[fascia,51,44,31],[grille,13,13,9],[bumper,38,31,22],[reinforcement,24,24,14],[car,GLOBAL_COUNTS.physical,GLOBAL_COUNTS.overview,GLOBAL_COUNTS.unique]]){
 assert.equal(validateAssembly(vid,a),n);assert.equal(a.initialVisible.length,v);assert.equal(new Set(assemblyInstances(a).map(i=>i.partId)).size,u);assert(assemblyPresentation(a).mirrorX);
}
const parts=filterParts(getVehicle(vid));assert.equal(parts.length,GLOBAL_COUNTS.catalog);
const np=parts.filter(p=>p.id.startsWith('body.structure.fascia_'));assert.equal(np.length,24);
for(const p of np){assert.equal(partGroup(p).id,'structure');assert(p.geometryCertainty.includes('оценочные'))}
const whole=assemblyInstances(car),all=assemblyInstances(fascia);
for(const i of all){let id='body-fascia/'+i.id;let v=whole.find(x=>x.id===(car.physicalAliases[id]||id));assert(v,i.id);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation)}
assert.equal(all.filter(i=>i.id.startsWith('existing-')).length,7);
for(const a of [grille,bumper,reinforcement])for(const i of assemblyInstances(a)){const p=all.find(x=>x.id===i.id);assert(p);assert.equal(p.partId,i.partId);assert.deepEqual(p.position,i.position)}
assert.equal(whole.filter(i=>i.partId==='body.structure.fascia_grille').length,1);
assert.equal(whole.filter(i=>i.partId==='body.structure.fascia_arm_bolt').length,8);
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-fascia-'+n+'.png'})}};
 for(const [a,n,allN,name] of [[fascia,44,51,'whole'],[grille,13,13,'grille'],[bumper,31,38,'bumper'],[reinforcement,24,24,'reinforcement']]){
  await p.goto(root+'/'+assemblyHref(vid,a.id));await ready(n);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x');await shot(name+'-overview');
  await p.locator('button[data-vehicle-view="rear"]').click();await shot(name+'-rear');
  await p.locator('button[data-vehicle-view="front"]').click();await p.locator('#assembly-show-all').click();await ready(allN);
  await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot(name+'-exploded');
  await p.locator('#assembly-overview').click();await ready(n);
 }
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(24);await p.context().setOffline(false);
 await p.goto(root+'/'+partHref(vid,'body.structure.fascia_lower_cover'));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');assert.deepEqual(errors,[]);
 console.log('BODY_FASCIA_BROWSER_PASS: 24 new models, 51 combined instances, 7 canonical contexts, 3 local assemblies, mobile/offline');
}finally{await browser.close()}
