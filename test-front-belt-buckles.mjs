import {GLOBAL_COUNTS} from './test-vehicle-counts.mjs';
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const a=getAssembly(vid,'body_front_belt_buckles'),car=getAssembly(vid,'vehicle_systems'),both=getAssembly(vid,'body_front_belts_complete'),mounted=getAssembly(vid,'body_front_belt_buckles_mounted'),seats=getAssembly(vid,'body_front_seats_with_buckles');
const cases=[[a,14,14],[both,62,62],[mounted,22,22],[seats,188,80],...['rh','lh'].flatMap(s=>[[getAssembly(vid,'body_front_belt_buckle_'+s),7,7],[getAssembly(vid,'body_front_belt_buckle_mounted_'+s),11,11],[getAssembly(vid,'body_front_seat_with_buckle_'+s),94,40],[getAssembly(vid,'body_front_belt_complete_'+s),31,31]])];
for(const [v,n,ov] of cases){assert.equal(validateAssembly(vid,v),n);assert.equal(v.initialVisible.length,ov);assert(assemblyPresentation(v).mirrorX)}
const all=assemblyInstances(a),whole=assemblyInstances(car),parts=filterParts(getVehicle(vid));assert.equal(whole.length,GLOBAL_COUNTS.physical);assert.equal(parts.length,GLOBAL_COUNTS.catalog);
const np=parts.filter(p=>p.id.startsWith('body.structure.front_belt_buckle_'));assert.equal(np.length,8);assert(np.every(p=>partGroup(p).id==='structure'&&p.geometryCertainty.includes('оценочно')));
for(const [n,ref,count] of [['core_rh','73230-46020-C0',1],['core_lh','73240-46010-C0',1],['sleeve_rh','73230-46020-C0',1],['sleeve_lh','73240-46010-C0',1],['eye','73230-46020-C0',2],['housing','73230-46020-C0',2],['bezel','73230-46020-C0',2],['button','73230-46020-C0',2]]){
 const p=np.find(p=>p.id==='body.structure.front_belt_buckle_'+n);assert(p.oemReference.includes(ref));assert.equal(all.filter(i=>i.partId===p.id).length,count);assert.equal(whole.filter(i=>i.partId===p.id).length,count);
}
const bolt='body.structure.front_belt_webbing_lower_bolt';
assert.equal(parts.filter(p=>p.oemReference==='90901-19040').length,1);assert.equal(all.filter(i=>i.partId===bolt).length,2);assert.equal(whole.filter(i=>i.partId===bolt).length,4);
for(const i of all){const v=whole.find(x=>x.id==='body-front-belt-buckles/'+i.id);assert(v,i.id);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation);assert(i.id.includes('-rh-')?i.position[0]>0:i.position[0]<0);assert(car.initialVisible.includes(v.id))}
for(const s of ['rh','lh']){
 const m=getAssembly(vid,'body_front_belt_buckle_mounted_'+s),section=car.sections.find(x=>x.id==='body-front-belt-buckles-'+s);
 assert.equal(section.groupIds.length,4);assert.equal(section.sharedInstanceIds.length,4);
 for(const i of assemblyInstances(m).filter(x=>x.id.startsWith('existing-'))){const v=whole.find(x=>x.id===car.physicalAliases['body-front-belt-buckles/'+i.id]);assert(v,i.id);assert.equal(i.partId,v.partId);assert.deepEqual(i.position,v.position);assert.deepEqual(i.rotation,v.rotation)}
}
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n&&+e.dataset.renderTriangles>0},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-front-belt-buckle-'+n+'.png'})}};
 const route=async(id,n)=>{await p.goto(root+'/'+assemblyHref(vid,id));await ready(n);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x')};
 await route(a.id,14);await shot('pair');await route(both.id,62);await shot('complete-pair');await route(seats.id,80);await shot('seats');
 for(const s of ['rh','lh']){
  await route('body_front_belt_buckle_'+s,7);await shot(s);await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot(s+'-exploded');
  await route('body_front_belt_buckle_mounted_'+s,11);await shot(s+'-mounted');await p.locator('[data-group-check="'+s+'-context"]').uncheck();await ready(7);
  await route('body_front_seat_with_buckle_'+s,40);await shot(s+'-seat');await p.locator('#assembly-show-all').click();await ready(94);
  await route('body_front_belt_complete_'+s,31);await shot(s+'-belt');
 }
 await route('body_front_belt_buckle_mounted_rh',11);await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(11);await p.context().setOffline(false);
 await p.setViewportSize({width:1440,height:1024});
 for(const q of np){await p.goto(root+'/'+partHref(vid,q.id));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await shot(q.id.replace('body.structure.front_belt_buckle_','part-'));}
 assert.deepEqual(errors,[]);console.log('FRONT_BELT_BUCKLE_BROWSER_PASS 8 original models, reused bolt, 14 physical instances, 12 contexts, RHD, mobile/offline');
}finally{await browser.close()}
