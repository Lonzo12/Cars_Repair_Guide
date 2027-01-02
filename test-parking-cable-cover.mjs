import {GLOBAL_COUNTS} from './test-vehicle-counts.mjs';
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const a=getAssembly(vid,'body_parking_cable_cover'),car=getAssembly(vid,'vehicle_systems'),mounted=getAssembly(vid,'body_parking_cable_cover_mounted');
for(const [v,n,ov] of [[a,3,3],[mounted,10,8]]){assert.equal(validateAssembly(vid,v),n);assert.equal(v.initialVisible.length,ov);assert(assemblyPresentation(v).mirrorX);}
const all=assemblyInstances(a),whole=assemblyInstances(car),parts=filterParts(getVehicle(vid));assert.equal(whole.length,GLOBAL_COUNTS.physical);assert.equal(parts.length,GLOBAL_COUNTS.catalog);
const np=parts.filter(p=>p.id.startsWith('body.structure.parking_cable_cover_'));assert.equal(np.length,3);assert(np.every(p=>partGroup(p).id==='structure'&&p.geometryCertainty.includes('58269-46010-B2')));
for(const p of np){assert.equal(all.filter(i=>i.partId===p.id).length,1);assert.equal(whole.filter(i=>i.partId===p.id).length,1);}
for(const i of all){const v=whole.find(x=>x.id==='body-parking-cable-cover/'+i.id);assert(v,i.id);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation);assert(car.initialVisible.includes(v.id));}
const section=car.sections.find(x=>x.id==='body-parking-cable-cover');assert.equal(section.groupIds.length,2);assert.equal(section.sharedInstanceIds.length,7);
for(const i of assemblyInstances(mounted).filter(x=>x.id.startsWith('existing-'))){const v=whole.find(x=>x.id===car.physicalAliases['body-parking-cable-cover/'+i.id]);assert(v,i.id);assert.equal(i.partId,v.partId);assert.deepEqual(i.position,v.position);assert.deepEqual(i.rotation,v.rotation);}
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n&&+e.dataset.renderTriangles>0},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-parking-cable-cover-'+n+'.png'})}};
 const route=async(id,n)=>{await p.goto(root+'/'+assemblyHref(vid,id));await ready(n);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x');};
 await route(a.id,3);await shot('assembly');await p.locator('[data-group-check="hardware"]').uncheck();await ready(1);await shot('openings');await p.locator('[data-group-check="hardware"]').check();await ready(3);await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('exploded');
 await route(mounted.id,8);await shot('mounted');await p.locator('#assembly-show-all').click();await ready(10);await shot('all');
 for(const [g,n] of [['floor-context',7],['carpet-context',5],['cable-context',3]]){await p.locator('[data-group-check="'+g+'"]').uncheck();await ready(n);}
 await p.locator('#assembly-overview').click();await ready(8);await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(8);await p.context().setOffline(false);
 await p.setViewportSize({width:1440,height:1024});for(const q of np){await p.goto(root+'/'+partHref(vid,q.id));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await shot(q.id.replace('body.structure.parking_cable_cover_','part-'));}
 assert.deepEqual(errors,[]);console.log('PARKING_CABLE_COVER_BROWSER_PASS 3 originals 7 canonical aliases, RHD context, mobile/offline');
}finally{await browser.close()}
