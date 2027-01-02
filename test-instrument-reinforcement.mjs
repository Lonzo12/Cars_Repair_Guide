import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {GLOBAL_COUNTS} from './test-vehicle-counts.mjs';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const car=getAssembly(vid,'vehicle_systems'),whole=assemblyInstances(car),v=getVehicle(vid),a=getAssembly(vid,'body_instrument_reinforcement'),b=getAssembly(vid,'body_instrument_reinforcement_mounted');
for(const [s,n,initial] of [[a,19,19],[b,26,23]]){assert.equal(validateAssembly(vid,s),n);assert.equal(s.initialVisible.length,initial);assert(assemblyPresentation(s).mirrorX)}
const ids=['beam','brace_one','brace_two','finish_bracket','nut','clip_nut'].map(n=>'body.structure.instrument_reinforcement_'+n),counts=[1,1,1,1,6,1];
for(const [i,id] of ids.entries()){const p=v.parts.find(p=>p.id===id);assert(p&&partGroup(p).id==='structure');assert.equal(p.oemReference,['55330-46010','55306-46010','55307-46010','55381-46010','90179-08040','90183-05094'][i]);const j=whole.filter(j=>j.partId===id);assert.equal(j.length,counts[i]);assert(j.every(x=>car.initialVisible.includes(x.id)===(i<4)));assert.deepEqual(j.map(q=>q.position),assemblyInstances(a).filter(q=>q.partId===id).map(q=>q.position))}
const bolt='body.structure.fascia_beam_bolt';assert.equal(v.parts.filter(p=>p.oemReference==='90105-08120').length,1);assert.equal(assemblyInstances(a).filter(i=>i.partId===bolt).length,8);assert.equal(whole.filter(i=>i.partId===bolt&&i.id.startsWith('body-instrument-reinforcement/')).length,8);
assert.equal(whole.length,GLOBAL_COUNTS.physical);assert.equal(filterParts(v).length,GLOBAL_COUNTS.catalog);
const sec=car.sections.find(s=>s.id==='body-instrument-reinforcement');assert.equal(sec.sharedInstanceIds.length,7);
for(const i of assemblyInstances(b).filter(i=>i.id.startsWith('existing-'))){const p=whole.find(x=>x.id===car.physicalAliases['body-instrument-reinforcement/'+i.id]);assert(p);assert.equal(p.partId,i.partId);assert.deepEqual(p.position,i.position);assert.deepEqual(p.rotation,i.rotation)}
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n&&+e.dataset.renderTriangles>0},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/instrument-reinforcement-'+n+'.png'})}};
 const route=async(a,n)=>{await p.goto(root+'/'+assemblyHref(vid,a.id));await ready(n);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x')};
 await route(a,19);await shot('assembly');await p.locator('[data-group-check="fasteners"]').uncheck();await ready(4);await shot('frame');await p.locator('[data-group-check="braces"]').uncheck();await ready(1);await shot('beam-only');await p.locator('#assembly-show-all').click();await ready(19);await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('exploded');
 await route(b,23);await shot('mounted');await p.getByRole('button',{name:'Сзади (как у водителя)',exact:true}).click();await p.waitForSelector('.part-model-canvas[data-vehicle-view="rear"]');await shot('driver-side');await p.locator('#assembly-show-all').click();await ready(26);await shot('with-dashboard');await p.locator('[data-group-check="dash"]').uncheck();await ready(24);
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(23);await p.context().setOffline(false);
 await p.setViewportSize({width:1440,height:1024});for(const [i,id] of ids.entries()){await p.goto(root+'/'+partHref(vid,id));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await shot(['beam','brace-one','brace-two','finish-bracket','nut','clip-nut'][i])}
 assert.deepEqual(errors,[]);console.log('INSTRUMENT_REINFORCEMENT_BROWSER_PASS 6 new models, 19 instances, 8 reused OEM bolts, seven aliases, RHD mobile and offline');
}finally{await browser.close()}
