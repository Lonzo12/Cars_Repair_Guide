import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {GLOBAL_COUNTS} from './test-vehicle-counts.mjs';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const car=getAssembly(vid,'vehicle_systems'),whole=assemblyInstances(car),v=getVehicle(vid),a=getAssembly(vid,'body_hvac_distributor'),b=getAssembly(vid,'body_hvac_distributor_mounted');
for(const [s,n,initial] of [[a,2,2],[b,10,9]]){assert.equal(validateAssembly(vid,s),n);assert.equal(s.initialVisible.length,initial);assert(assemblyPresentation(s).mirrorX)}
const names=['distributor','rear_fork'],refs=['87220-16051','87215-46010'],ids=names.map(n=>'body.structure.hvac_distributor_'+n);
const newphysical=whole.filter(i=>i.id.startsWith('body-hvac-distributor/'));assert.equal(newphysical.length,2);
for(const [i,id] of ids.entries()){const p=v.parts.find(p=>p.id===id);assert(p&&partGroup(p).id==='structure');assert.equal(p.oemReference,refs[i]);const j=newphysical.filter(j=>j.partId===id);assert.equal(j.length,1);assert(j.every(x=>car.initialVisible.includes(x.id)));assert.deepEqual(j.map(q=>q.position),assemblyInstances(a).filter(q=>q.partId===id).map(q=>q.position))}
assert.equal(whole.length,GLOBAL_COUNTS.physical);assert.equal(filterParts(v).length,GLOBAL_COUNTS.catalog);
const sec=car.sections.find(s=>s.id==='body-hvac-distributor');assert.equal(sec.sharedInstanceIds.length,8);
for(const i of assemblyInstances(b).filter(i=>i.id.startsWith('existing-'))){const p=whole.find(x=>x.id===car.physicalAliases['body-hvac-distributor/'+i.id]);assert(p);assert.equal(p.partId,i.partId);assert.deepEqual(p.position,i.position);assert.deepEqual(p.rotation,i.rotation)}
assert(assemblyInstances(a).find(i=>i.id==='rear-fork').position[1]<assemblyInstances(a).find(i=>i.id==='distributor').position[1]);
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n&&+e.dataset.renderTriangles>0},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/hvac-distributor-'+n+'.png'})}};
 const route=async(a,n)=>{await p.goto(root+'/'+assemblyHref(vid,a.id));await ready(n);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x')};
 const view=async(name,key)=>{await p.getByRole('button',{name,exact:true}).click();await p.waitForSelector('.part-model-canvas[data-vehicle-view="'+key+'"]')};
 await route(a,2);await shot('assembly');await p.locator('[data-group-check="rear"]').uncheck();await ready(1);await shot('isolated');
 await view('Сверху','top');await shot('upper-mouth');await view('Спереди','front');await shot('heater-mouth');await view('Сзади (как у водителя)','rear');await shot('front-duct-mouths');
 await p.locator('#assembly-show-all').click();await ready(2);await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('exploded');
 await route(b,9);await shot('mounted-clear');await view('Сзади (как у водителя)','rear');await shot('mounted-driver');await view('Сверху','top');await shot('mounted-top');await p.locator('#assembly-show-all').click();await ready(10);await shot('mounted-all');await p.locator('#assembly-overview').click();await ready(9);
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('mobile');await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(9);await p.context().setOffline(false);
 await p.setViewportSize({width:1440,height:1024});for(const [i,id] of ids.entries()){await p.goto(root+'/'+partHref(vid,id));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await shot(names[i].replaceAll('_','-'))}
 assert.deepEqual(errors,[]);console.log('HVAC_DISTRIBUTOR_BROWSER_PASS 2 original connected shells, 8 aliases, RHD, isolated/exploded, mounted, mobile and offline');
}finally{await browser.close()}
