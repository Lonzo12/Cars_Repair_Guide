import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {GLOBAL_COUNTS} from './test-vehicle-counts.mjs';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const car=getAssembly(vid,'vehicle_systems'),whole=assemblyInstances(car),v=getVehicle(vid),a=getAssembly(vid,'body_lower_instrument_trim'),b=getAssembly(vid,'body_lower_instrument_trim_mounted'),c=getAssembly(vid,'body_lower_instrument_trim_detached');
for(const [s,n,initial] of [[a,7,7],[b,15,12],[c,7,4]]){assert.equal(validateAssembly(vid,s),n);assert.equal(s.initialVisible.length,initial);assert(assemblyPresentation(s).mirrorX)}
const ids=['panel','lighter_bezel','driver_pocket','cup_holder','clip'].map(n=>'body.structure.lower_instrument_trim_'+n),counts=[1,1,1,1,3];
for(const [i,id] of ids.entries()){const p=v.parts.find(p=>p.id===id);assert(p&&partGroup(p).id==='structure');assert.equal(p.oemReference,['55432-46010-B1','55477-26030','55479-44010-B4','55620-46010-B1','90467-10203'][i]);const j=whole.filter(j=>j.partId===id);assert.equal(j.length,counts[i]);assert(j.every(x=>car.initialVisible.includes(x.id)===(i<4)));assert.deepEqual(j.map(q=>q.position),assemblyInstances(a).filter(q=>q.partId===id).map(q=>q.position))}
assert.equal(whole.length,GLOBAL_COUNTS.physical);assert.equal(filterParts(v).length,GLOBAL_COUNTS.catalog);
const sec=car.sections.find(s=>s.id==='body-lower-instrument-trim');assert.equal(sec.sharedInstanceIds.length,8);
for(const i of assemblyInstances(b).filter(i=>i.id.startsWith('existing-'))){const p=whole.find(x=>x.id===car.physicalAliases['body-lower-instrument-trim/'+i.id]);assert(p);assert.equal(p.partId,i.partId);assert.deepEqual(p.position,i.position);assert.deepEqual(p.rotation,i.rotation)}
assert(assemblyInstances(a).find(i=>i.id==='driver-pocket').position[0]>0,'raw RH pocket');
assert(assemblyInstances(c).find(i=>i.id==='cup-holder').position[2]<assemblyInstances(a).find(i=>i.id==='cup-holder').position[2]-.17,'detached inspection only');
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n&&+e.dataset.renderTriangles>0},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/lower-instrument-trim-'+n+'.png'})}};
 const route=async(a,n)=>{await p.goto(root+'/'+assemblyHref(vid,a.id));await ready(n);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x')};
 await route(a,7);await shot('assembly');await p.locator('[data-group-check="fasteners"]').uncheck();await ready(4);await p.locator('[data-group-check="inserts"]').uncheck();await ready(1);await shot('panel-only');await p.locator('#assembly-show-all').click();await ready(7);await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('exploded');
 await route(b,12);await shot('mounted');await p.getByRole('button',{name:'Сзади (как у водителя)',exact:true}).click();await p.waitForSelector('.part-model-canvas[data-vehicle-view="rear"]');await shot('driver-side');await p.locator('#assembly-show-all').click();await ready(15);await shot('mounted-hardware');
 await route(c,4);await shot('detached');await p.locator('#assembly-show-all').click();await ready(7);await shot('detached-hardware');
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(4);await p.context().setOffline(false);
 await p.setViewportSize({width:1440,height:1024});for(const [i,id] of ids.entries()){await p.goto(root+'/'+partHref(vid,id));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await shot(['panel','lighter-bezel','driver-pocket','cup-holder','clip'][i])}
 assert.deepEqual(errors,[]);console.log('LOWER_INSTRUMENT_TRIM_BROWSER_PASS 5 original models, 7 instances, eight aliases, RHD, detached inspection, mobile and offline');
}finally{await browser.close()}
