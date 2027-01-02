import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {GLOBAL_COUNTS} from './test-vehicle-counts.mjs';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const car=getAssembly(vid,'vehicle_systems'),whole=assemblyInstances(car),v=getVehicle(vid),a=getAssembly(vid,'body_front_air_ducts'),b=getAssembly(vid,'body_front_air_ducts_mounted');
for(const [s,n,initial] of [[a,12,12],[b,17,8]]){assert.equal(validateAssembly(vid,s),n);assert.equal(s.initialVisible.length,initial);assert(assemblyPresentation(s).mirrorX)}
const names=['center','rh_adaptor','rh_branch','lh_branch','clip_body','clip_pin'],refs=['55835-46010','55843-46010','55844-46010','55845-46010','90467-07041-C0',null],ids=names.map(n=>'body.structure.front_air_duct_'+n);
const newphysical=whole.filter(i=>i.id.startsWith('body-front-air-ducts/'));assert.equal(newphysical.length,12);
for(const [i,id] of ids.entries()){const p=v.parts.find(p=>p.id===id);assert(p&&partGroup(p).id==='structure');assert.equal(p.oemReference,refs[i]);const j=newphysical.filter(j=>j.partId===id);assert.equal(j.length,1);assert(j.every(x=>car.initialVisible.includes(x.id)===(i<4)));assert.deepEqual(j.map(q=>q.position),assemblyInstances(a).filter(q=>q.partId===id).map(q=>q.position))}
assert.equal(newphysical.filter(x=>x.partId==='body.structure.ash_lighter_receiver_screw').length,2);assert.equal(newphysical.filter(x=>x.partId==='body.structure.dash_vent_mount_screw').length,4);
assert.equal(whole.length,GLOBAL_COUNTS.physical);assert.equal(filterParts(v).length,GLOBAL_COUNTS.catalog);
const sec=car.sections.find(s=>s.id==='body-front-air-ducts');assert.equal(sec.sharedInstanceIds.length,5);
for(const i of assemblyInstances(b).filter(i=>i.id.startsWith('existing-'))){const p=whole.find(x=>x.id===car.physicalAliases['body-front-air-ducts/'+i.id]);assert(p);assert.equal(p.partId,i.partId);assert.deepEqual(p.position,i.position);assert.deepEqual(p.rotation,i.rotation)}
assert(assemblyInstances(a).find(i=>i.id==='rh-adaptor').position[0]>0);assert(assemblyInstances(a).find(i=>i.id==='lh-branch').position[0]<0);
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n&&+e.dataset.renderTriangles>0},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/front-air-duct-'+n+'.png'})}};
 const route=async(a,n)=>{await p.goto(root+'/'+assemblyHref(vid,a.id));await ready(n);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x')};
 await route(a,12);await shot('assembly');await p.locator('[data-group-check="hardware"]').uncheck();await ready(4);await shot('ducts');
 await p.locator('[data-group-check="left"]').uncheck();await p.locator('[data-group-check="right"]').uncheck();await ready(1);
 await p.getByRole('button',{name:'Сзади (как у водителя)',exact:true}).click();await p.waitForSelector('.part-model-canvas[data-vehicle-view="rear"]');await shot('center-outlets');
 await p.getByRole('button',{name:'Спереди',exact:true}).click();await p.waitForSelector('.part-model-canvas[data-vehicle-view="front"]');await shot('center-inlet');
 await p.locator('#assembly-show-all').click();await ready(12);await p.locator('[data-group-check="hardware"]').uncheck();await ready(4);
 await p.locator('[data-group-check="left"]').uncheck();await p.locator('[data-group-check="center"]').uncheck();await ready(2);await shot('right-joint');await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('right-exploded');
 await p.locator('#assembly-assemble').click();await p.waitForSelector('.part-model-canvas[data-explode="0"]');await p.locator('#assembly-show-all').click();await ready(12);await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('exploded');
 await route(b,8);await shot('mounted-clear');await p.getByRole('button',{name:'Сзади (как у водителя)',exact:true}).click();await p.waitForSelector('.part-model-canvas[data-vehicle-view="rear"]');await shot('driver-side');await p.getByRole('button',{name:'Сверху',exact:true}).click();await p.waitForSelector('.part-model-canvas[data-vehicle-view="top"]');await shot('mounted-top');await p.locator('#assembly-show-all').click();await ready(17);await shot('mounted-all');
 await p.locator("#assembly-overview").click();await ready(8);await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('mobile');await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(8);await p.context().setOffline(false);
 await p.setViewportSize({width:1440,height:1024});for(const [i,id] of ids.entries()){await p.goto(root+'/'+partHref(vid,id));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await shot(names[i].replaceAll('_','-'))}
 assert.deepEqual(errors,[]);console.log('FRONT_AIR_DUCT_BROWSER_PASS 6 original models, 12 instances, 6 reused screws, 5 aliases, RHD, independent joints, mobile and offline');
}finally{await browser.close()}
