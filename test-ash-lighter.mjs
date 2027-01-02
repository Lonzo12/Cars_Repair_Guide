import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {GLOBAL_COUNTS} from './test-vehicle-counts.mjs';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const car=getAssembly(vid,'vehicle_systems'),whole=assemblyInstances(car),v=getVehicle(vid),a=getAssembly(vid,'body_ash_lighter'),b=getAssembly(vid,'body_ash_lighter_mounted'),c=getAssembly(vid,'body_ash_lighter_detached');
for(const [s,n,initial] of [[a,12,12],[b,17,12],[c,15,10]]){assert.equal(validateAssembly(vid,s),n);assert.equal(s.initialVisible.length,initial);assert(assemblyPresentation(s).mirrorX)}
const names=['door','receiver','tray','receiver_screw','door_screw','socket','lens','cover','element'];
const ids=names.map(n=>'body.structure.ash_lighter_'+n),counts=[1,1,1,3,2,1,1,1,1];
for(const [i,id] of ids.entries()){const p=v.parts.find(p=>p.id===id);assert(p&&partGroup(p).id==='structure');assert.equal(p.oemReference,['74112-44010-B4','74110-46010-B1','74102-44010-B4','93567-55016','90164-30007','85500-12240','85533-26010','85513-12020','85520-28010'][i]);const j=whole.filter(j=>j.id.startsWith('body-ash-lighter/')&&j.partId===id);assert.equal(j.length,counts[i]);assert(j.every(x=>car.initialVisible.includes(x.id)===(i!==3&&i!==4)));assert.deepEqual(j.map(q=>q.position),assemblyInstances(a).filter(q=>q.partId===id).map(q=>q.position))}
assert.equal(whole.length,GLOBAL_COUNTS.physical);assert.equal(filterParts(v).length,GLOBAL_COUNTS.catalog);
const sec=car.sections.find(s=>s.id==='body-ash-lighter');assert.equal(sec.sharedInstanceIds.length,5);
for(const i of assemblyInstances(b).filter(i=>i.id.startsWith('existing-'))){const p=whole.find(x=>x.id===car.physicalAliases['body-ash-lighter/'+i.id]);assert(p);assert.equal(p.partId,i.partId);assert.deepEqual(p.position,i.position);assert.deepEqual(p.rotation,i.rotation)}
for(const key of ['tray','door','door-screw-1','door-screw-2'])assert(assemblyInstances(c).find(i=>i.id===key).position[2]<assemblyInstances(a).find(i=>i.id===key).position[2]-.16);
assert(assemblyInstances(c).find(i=>i.id==='element').position[2]<assemblyInstances(a).find(i=>i.id==='element').position[2]-.06);
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n&&+e.dataset.renderTriangles>0},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/ash-lighter-'+n+'.png'})}};
 const route=async(a,n)=>{await p.goto(root+'/'+assemblyHref(vid,a.id));await ready(n);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x')};
 await route(a,12);await shot('assembly');await p.locator('[data-group-check="fasteners"]').uncheck();await ready(7);await p.locator('[data-group-check="lighter"]').uncheck();await ready(3);await shot('ashtray-only');await p.locator('#assembly-show-all').click();await ready(12);await p.locator('[data-group-check="ashtray"]').uncheck();await p.locator('[data-group-check="fasteners"]').uncheck();await ready(4);await shot('lighter-only');await p.locator('#assembly-show-all').click();await ready(12);await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('exploded');
 await route(b,12);await shot('mounted');await p.getByRole('button',{name:'Сзади (как у водителя)',exact:true}).click();await p.waitForSelector('.part-model-canvas[data-vehicle-view="rear"]');await shot('driver-side');await p.locator('#assembly-show-all').click();await ready(17);await shot('mounted-hardware');
 await route(c,10);await shot('detached');await p.locator('#assembly-show-all').click();await ready(15);await shot('detached-hardware');
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(10);await p.context().setOffline(false);
 await p.setViewportSize({width:1440,height:1024});for(const [i,id] of ids.entries()){await p.goto(root+'/'+partHref(vid,id));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await shot(names[i].replaceAll('_','-'))}
 assert.deepEqual(errors,[]);console.log('ASH_LIGHTER_BROWSER_PASS 9 original models, 12 instances, 5 aliases, RHD, detached inspection, mobile and offline');
}finally{await browser.close()}
