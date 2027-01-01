import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const car=getAssembly(vid,'vehicle_systems'),roof=getAssembly(vid,'body_roof_frame');
for(const [a,n,v,u] of [[roof,26,26,17],[car,GLOBAL_COUNTS.physical,GLOBAL_COUNTS.overview,GLOBAL_COUNTS.unique]]){assert.equal(validateAssembly(vid,a),n);assert.equal(a.initialVisible.length,v);assert.equal(new Set(assemblyInstances(a).map(i=>i.partId)).size,u)}
const parts=filterParts(getVehicle(vid));assert.equal(parts.length,GLOBAL_COUNTS.catalog);const roofIds=new Set(assemblyInstances(roof).filter(i=>!i.id.startsWith('existing-')).map(i=>i.partId));const newParts=parts.filter(p=>roofIds.has(p.id)&&p.id.startsWith('body.structure.roof_'));assert.equal(newParts.length,11);
for(const p of newParts){assert.equal(partGroup(p).id,'structure');assert(p.geometryCertainty.includes('оценочные'))}
const whole=assemblyInstances(car),all=assemblyInstances(roof);
for(const i of all){let id='body-roof/'+i.id;let v=whole.find(x=>x.id===(car.physicalAliases[id]||id));assert(v,i.id);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation)}
assert(assemblyPresentation(roof).mirrorX);assert.equal(all.filter(i=>i.id.startsWith('existing-')).length,6);
assert.equal(whole.filter(i=>i.partId==='body.structure.cowl_windshield').length,1);
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-roof-'+n+'.png'})}};
 await p.goto(root+'/'+assemblyHref(vid,roof.id));await ready(26);
 assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x');await shot('overview');
 await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('exploded');
 await p.locator('#assembly-overview').click();await ready(26);
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(26);await p.context().setOffline(false);
 await p.goto(root+'/'+partHref(vid,'body.structure.roof_panel'));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');assert.deepEqual(errors,[]);
 console.log('BODY_ROOF_BROWSER_PASS: 11 new models, 26 local instances, 6 canonical existing parts, RHD, mobile/offline');
}finally{await browser.close()}
