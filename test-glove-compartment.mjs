import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {GLOBAL_COUNTS} from './test-vehicle-counts.mjs';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const car=getAssembly(vid,'vehicle_systems'),whole=assemblyInstances(car),v=getVehicle(vid),a=getAssembly(vid,'body_glove_compartment'),b=getAssembly(vid,'body_glove_compartment_mounted'),c=getAssembly(vid,'body_glove_compartment_detached');
for(const [s,n,initial] of [[a,7,7],[b,10,4],[c,10,4]]){assert.equal(validateAssembly(vid,s),n);assert.equal(s.initialVisible.length,initial);assert(assemblyPresentation(s).mirrorX)}
const ids=['door','hinge_shaft','link_pin','lock_bracket','cushion'].map(n=>'body.structure.glove_compartment_'+n),counts=[1,2,1,1,2];
for(const [i,id] of ids.entries()){const p=v.parts.find(p=>p.id===id);assert(p&&partGroup(p).id==='structure');assert.equal(p.oemReference,['55550-46010-B1','55574-10010','55562-10010','55378-46010','90541-05080'][i]);const j=whole.filter(j=>j.partId===id);assert.equal(j.length,counts[i]);assert(j.every(x=>car.initialVisible.includes(x.id)===(i===0)));assert.deepEqual(j.map(q=>q.position),assemblyInstances(a).filter(q=>q.partId===id).map(q=>q.position))}
assert.equal(whole.length,GLOBAL_COUNTS.physical);assert.equal(filterParts(v).length,GLOBAL_COUNTS.catalog);
const sec=car.sections.find(s=>s.id==='body-glove-compartment');assert.equal(sec.sharedInstanceIds.length,3);
for(const i of assemblyInstances(b).filter(i=>i.id.startsWith('existing-'))){const p=whole.find(x=>x.id===car.physicalAliases['body-glove-compartment/'+i.id]);assert(p);assert.equal(p.partId,i.partId);assert.deepEqual(p.position,i.position);assert.deepEqual(p.rotation,i.rotation)}
assert(assemblyInstances(a).find(i=>i.id==='door').position[0]<0,'raw LH glovebox');
assert.notDeepEqual(assemblyInstances(c).find(i=>i.id==='door').position,assemblyInstances(b).find(i=>i.id==='door').position);
assert(assemblyInstances(c).find(i=>i.id==='door').position[2]<assemblyInstances(b).find(i=>i.id==='door').position[2]-.20,'detached rearwards');
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n&&+e.dataset.renderTriangles>0},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/glove-compartment-'+n+'.png'})}};
 const route=async(a,n)=>{await p.goto(root+'/'+assemblyHref(vid,a.id));await ready(n);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x')};
 await route(a,7);await shot('bin-assembly');await p.locator('[data-group-check="latch"]').uncheck();await ready(5);await p.locator('[data-group-check="hinges"]').uncheck();await ready(1);await shot('bin-isolated');await p.getByRole('button',{name:'Сзади (как у водителя)',exact:true}).click();await p.waitForSelector('.part-model-canvas[data-vehicle-view="rear"]');await shot('front-skin');await p.locator('#assembly-show-all').click();await ready(7);await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('exploded');
 await route(b,4);await shot('mounted');await p.locator('#assembly-show-all').click();await ready(10);await shot('mounted-hardware');
 await route(c,4);await shot('detached');await p.locator('#assembly-show-all').click();await ready(10);await shot('detached-hardware');
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(4);await p.context().setOffline(false);
 await p.setViewportSize({width:1440,height:1024});for(const [i,id] of ids.entries()){await p.goto(root+'/'+partHref(vid,id));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await shot(['door','hinge-shaft','link-pin','lock-bracket','cushion'][i])}
 assert.deepEqual(errors,[]);console.log('GLOVE_COMPARTMENT_BROWSER_PASS 5 original models, 7 instances, 3 aliases, detached inspection, RHD, mobile and offline');
}finally{await browser.close()}
