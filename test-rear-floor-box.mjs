import {GLOBAL_COUNTS} from './test-vehicle-counts.mjs';
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const a=getAssembly(vid,'body_rear_floor_box'),car=getAssembly(vid,'vehicle_systems'),mounted=getAssembly(vid,'body_rear_floor_box_mounted');
for(const [v,n,ov] of [[a,2,2],[mounted,47,44]]){assert.equal(validateAssembly(vid,v),n);assert.equal(v.initialVisible.length,ov);assert(assemblyPresentation(v).mirrorX);}
const all=assemblyInstances(a),whole=assemblyInstances(car),parts=filterParts(getVehicle(vid));assert.equal(whole.length,GLOBAL_COUNTS.physical);assert.equal(parts.length,GLOBAL_COUNTS.catalog);
const np=parts.filter(p=>p.id.startsWith('body.structure.rear_floor_box_'));assert.equal(np.length,2);assert(np.every(p=>partGroup(p).id==='structure'&&p.geometryCertainty.includes('59317-46010')));
for(const p of np){assert.equal(all.filter(i=>i.partId===p.id).length,1);assert.equal(whole.filter(i=>i.partId===p.id).length,1);}
for(const i of all){const v=whole.find(x=>x.id==='body-rear-floor-box/'+i.id);assert(v,i.id);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation);assert.equal(car.initialVisible.includes(v.id),false);}
const section=car.sections.find(x=>x.id==='body-rear-floor-box');assert.equal(section.groupIds.length,2);assert.equal(section.sharedInstanceIds.length,45);
for(const i of assemblyInstances(mounted).filter(x=>x.id.startsWith('existing-'))){const v=whole.find(x=>x.id===car.physicalAliases['body-rear-floor-box/'+i.id]);assert(v,i.id);assert.equal(i.partId,v.partId);assert.deepEqual(i.position,v.position);assert.deepEqual(i.rotation,v.rotation);}
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n&&+e.dataset.renderTriangles>0},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-rear-floor-box-'+n+'.png'})}};
 const route=async(id,n)=>{await p.goto(root+'/'+assemblyHref(vid,id));await ready(n);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x');};
 await route(a.id,2);await shot('assembly');await p.locator('[data-group-check="rh"]').uncheck();await ready(1);await shot('left');await p.locator('[data-group-check="rh"]').check();await ready(2);await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('exploded');
 await route(mounted.id,44);await shot('mounted');await p.locator('#assembly-show-all').click();await ready(47);await shot('covered');
 for(const [g,n] of [['cover-context',44],['tools-context',15],['floor-context',7],['sides-context',4],['spare-context',2]]){await p.locator('[data-group-check="'+g+'"]').uncheck();await ready(n);if(g==='tools-context')await shot('empty-mounted');}
 await p.locator('#assembly-overview').click();await ready(44);await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(44);await p.context().setOffline(false);
 await p.setViewportSize({width:1440,height:1024});for(const q of np){await p.goto(root+'/'+partHref(vid,q.id));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await shot(q.id.replace('body.structure.rear_floor_box_','part-'));}
 assert.deepEqual(errors,[]);console.log('REAR_FLOOR_BOX_BROWSER_PASS 2 originals 45 canonical aliases, RHD context, mobile/offline');
}finally{await browser.close()}
