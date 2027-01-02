import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {GLOBAL_COUNTS} from './test-vehicle-counts.mjs';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const car=getAssembly(vid,'vehicle_systems'),whole=assemblyInstances(car),v=getVehicle(vid);
const alt=getAssembly(vid,'body_standard_spare_deck'),ref=getAssembly(vid,'body_standard_spare_deck_reference'),clip=getAssembly(vid,'body_front_carpet_clip_mounted');
for(const [a,n,ov] of [[alt,3,2],[ref,6,5],[clip,6,2]]){assert.equal(validateAssembly(vid,a),n);assert.equal(a.initialVisible.length,ov);assert(assemblyPresentation(a).mirrorX)}
assert.equal(whole.length,GLOBAL_COUNTS.physical);assert.equal(filterParts(v).length,GLOBAL_COUNTS.catalog);
const ids=['body.structure.rear_floor_silencer_pad_rh','body.structure.rear_floor_silencer_pad_lh','body.structure.rear_floor_silencer_standard_cover','body.structure.front_carpet_retaining_clip'];
for(const [j,id] of ids.entries()){
 const p=v.parts.find(p=>p.id===id);assert(p&&partGroup(p).id==='structure');
 assert.equal(p.oemReference,['58676-46010','58676-46020','64770-46020','90467-06016-C0'][j]);
 if(j<3){assert(!whole.some(i=>i.partId===id));assert(p.variant.includes('альтернативный'))}
}
assert(assemblyInstances(ref).every(i=>!i.id.includes('spare-deck')&&!i.id.includes('standard-jack')&&!i.id.includes('standard-tools')));
const instance=whole.find(i=>i.partId===ids[3]);assert(instance);assert.equal(whole.filter(i=>i.partId===ids[3]).length,1);assert(!car.initialVisible.includes(instance.id));
assert.deepEqual(instance.position,assemblyInstances(clip).find(i=>i.partId===ids[3]).position);
const sec=car.sections.find(s=>s.id==='body-front-carpet-clip');assert.equal(sec.sharedInstanceIds.length,5);
for(const i of assemblyInstances(clip).filter(i=>i.id.startsWith('existing-'))){const p=whole.find(x=>x.id===car.physicalAliases['body-front-carpet-clip/'+i.id]);assert(p);assert.equal(p.partId,i.partId);assert.deepEqual(p.position,i.position);assert.deepEqual(p.rotation,i.rotation)}
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n&&+e.dataset.renderTriangles>0},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/rear-floor-silencer-'+n+'.png'})}};
 const route=async(a,n)=>{await p.goto(root+'/'+assemblyHref(vid,a.id));await ready(n);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x')};
 await route(alt,2);await shot('pads');await p.locator('#assembly-show-all').click();await ready(3);await shot('alternative-covered');await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('exploded');
 await route(ref,5);await shot('floor-context');await p.locator('#assembly-show-all').click();await ready(6);await shot('covered-context');
 await route(clip,2);await shot('clip-mounted');await p.locator('[data-group-check="carpet"]').uncheck();await ready(1);await shot('clip-isolated');
 await p.locator('#assembly-show-all').click();await ready(6);await shot('clip-layers');
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(2);await p.context().setOffline(false);
 await p.setViewportSize({width:1440,height:1024});for(const [i,id] of ids.entries()){await p.goto(root+'/'+partHref(vid,id));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await shot(['rh','lh','standard-cover','clip'][i])}
 assert.deepEqual(errors,[]);console.log('REAR_FLOOR_SILENCER_BROWSER_PASS 3 alternative standard-spare parts not in canonical car, separately mounted carpet clip, 5 shared aliases, RHD, mobile and offline');
}finally{await browser.close()}
