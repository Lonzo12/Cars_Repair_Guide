import {GLOBAL_COUNTS} from './test-vehicle-counts.mjs';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const a=getAssembly(vid,'body_rear_belt_webbing'),car=getAssembly(vid,'vehicle_systems'),both=getAssembly(vid,'body_rear_belts_outer'),mounted=getAssembly(vid,'body_rear_belts_outer_mounted');
const cases=[[a,18,18],[both,30,30],[mounted,38,24],...['rh','lh'].flatMap(s=>[[getAssembly(vid,'body_rear_belt_webbing_'+s),9,9],[getAssembly(vid,'body_rear_belt_outer_'+s),15,15],[getAssembly(vid,'body_rear_belt_outer_mounted_'+s),19,12]])];
for(const [v,n,ov] of cases){assert.equal(validateAssembly(vid,v),n);assert.equal(v.initialVisible.length,ov);assert(assemblyPresentation(v).mirrorX)}
const all=assemblyInstances(a),whole=assemblyInstances(car),parts=filterParts(getVehicle(vid));assert.equal(whole.length,GLOBAL_COUNTS.physical);assert.equal(parts.length,GLOBAL_COUNTS.catalog);
const np=parts.filter(p=>p.id.startsWith('body.structure.rear_belt_webbing_'));assert.equal(np.length,11);assert(np.every(p=>partGroup(p).id==='structure'&&p.geometryCertainty.includes('оценочные')));
for(const [n,ref,count] of [['ribbon_rh','73360-46020-C0',1],['ribbon_lh','73370-46020-C0',1],['guide','73360-46020-C0',2],['guide_surround','73360-46020-C0',2],['guide_support_rh','Условный элемент',1],['guide_support_lh','Условный элемент',1],['guide_bolt','Условный крепёж',2],['tongue','73360-46020-C0',2],['tongue_surround','73360-46020-C0',2],['lower_anchor','73360-46020-C0',2],['lower_bolt','Условный крепёж',2]]){
 const p=np.find(p=>p.id==='body.structure.rear_belt_webbing_'+n);assert(p.oemReference.includes(ref));assert.equal(all.filter(i=>i.partId===p.id).length,count);assert.equal(whole.filter(i=>i.partId===p.id).length,n==="lower_bolt"?6:count);
}
for(const i of all){const v=whole.find(x=>x.id==='body-rear-belt-webbing/'+i.id);assert(v,i.id);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation);assert(i.id.includes('-rh-')?i.position[0]>0:i.position[0]<0);assert.equal(car.initialVisible.includes(v.id),!i.id.includes("guide-support"))}
for(const s of ['rh','lh']){
 const m=getAssembly(vid,'body_rear_belt_outer_mounted_'+s),section=car.sections.find(x=>x.id==='body-rear-belt-webbing-'+s);
 assert.equal(section.groupIds.length,4);assert.equal(section.sharedInstanceIds.length,10);
 for(const i of assemblyInstances(m).filter(x=>!x.id.startsWith('rear-belt-webbing-'))){const v=whole.find(x=>x.id===car.physicalAliases['body-rear-belt-webbing/'+i.id]);assert(v,i.id);assert.equal(i.partId,v.partId);assert.deepEqual(i.position,v.position);assert.deepEqual(i.rotation,v.rotation)}
 const ribbon=np.find(p=>p.id.endsWith('_ribbon_'+s)),buf=fs.readFileSync(ribbon.asset),j=JSON.parse(buf.subarray(20,20+buf.readUInt32LE(12)));
 assert(j.images?.length>0);assert(j.materials.some(m=>m.pbrMetallicRoughness?.baseColorTexture));assert(j.meshes.some(m=>m.primitives.some(p=>p.attributes.TEXCOORD_0!==undefined)));
}
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n&&+e.dataset.renderTriangles>0},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-rear-belt-webbing-'+n+'.png'})}};
 const route=async(id,n)=>{await p.goto(root+'/'+assemblyHref(vid,id));await ready(n);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x')};
 await route(a.id,18);await shot('pair');await route(both.id,30);await shot('outer-pair');await route(mounted.id,24);await shot('mounted-pair');await p.locator('#assembly-show-all').click();await ready(38);
 for(const s of ['rh','lh']){
  await route('body_rear_belt_webbing_'+s,9);await shot(s);await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot(s+'-exploded');
  await route('body_rear_belt_outer_'+s,15);await shot(s+'-complete');
  await route('body_rear_belt_outer_mounted_'+s,12);await shot(s+'-mounted');await p.locator('#assembly-show-all').click();await ready(19);await shot(s+'-all');
  await p.locator('[data-group-check="'+s+'-context"]').uncheck();await ready(15);
 }
 await route('body_rear_belt_outer_mounted_rh',12);await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(12);await p.context().setOffline(false);
 await p.setViewportSize({width:1440,height:1024});
 for(const q of np){await p.goto(root+'/'+partHref(vid,q.id));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await shot(q.id.replace('body.structure.rear_belt_webbing_','part-'));}
 assert.deepEqual(errors,[]);console.log('REAR_BELT_WEBBING_BROWSER_PASS 11 originals, 18 physical pieces, 9 contexts, complete outer belts with canonical prior parts, RHD, mobile/offline');
}finally{await browser.close()}
