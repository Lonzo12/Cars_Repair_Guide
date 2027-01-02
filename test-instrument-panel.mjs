import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {GLOBAL_COUNTS} from './test-vehicle-counts.mjs';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const car=getAssembly(vid,'vehicle_systems'),whole=assemblyInstances(car),v=getVehicle(vid),a=getAssembly(vid,'body_instrument_panel'),b=getAssembly(vid,'body_instrument_panel_mounted');
assert.equal(validateAssembly(vid,a),3);assert.equal(validateAssembly(vid,b),11);assert.equal(b.initialVisible.length,7);assert(assemblyPresentation(a).mirrorX&&assemblyPresentation(b).mirrorX);
const ids=['body.structure.instrument_panel_main','body.structure.instrument_panel_meter_bezel','body.structure.instrument_panel_radio_bezel'];
for(const [i,id] of ids.entries()){const p=v.parts.find(p=>p.id===id);assert(p&&partGroup(p).id==='structure');assert.equal(p.oemReference,['55301-46010-B1','55411-46011','55412-46010'][i]);const j=whole.filter(j=>j.partId===id);assert.equal(j.length,1);assert(car.initialVisible.includes(j[0].id));assert.deepEqual(j[0].position,assemblyInstances(a).find(j=>j.partId===id).position)}
assert.equal(whole.length,GLOBAL_COUNTS.physical);assert.equal(filterParts(v).length,GLOBAL_COUNTS.catalog);
const sec=car.sections.find(s=>s.id==='body-instrument-panel');assert.equal(sec.sharedInstanceIds.length,8);
for(const i of assemblyInstances(b).filter(i=>i.id.startsWith('existing-'))){const p=whole.find(x=>x.id===car.physicalAliases['body-instrument-panel/'+i.id]);assert(p);assert.equal(p.partId,i.partId);assert.deepEqual(p.position,i.position);assert.deepEqual(p.rotation,i.rotation)}
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n&&+e.dataset.renderTriangles>0},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/instrument-panel-'+n+'.png'})}};
 const route=async(a,n)=>{await p.goto(root+'/'+assemblyHref(vid,a.id));await ready(n);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x')};
 await route(a,3);await shot('assembly');await p.locator('[data-group-check="bezels"]').uncheck();await ready(1);await shot('bare-shell');await p.locator('#assembly-show-all').click();await ready(3);await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('exploded');
 await route(b,7);await shot('right-hand-drive');await p.locator('#assembly-show-all').click();await ready(11);await shot('full-context');
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(7);await p.context().setOffline(false);
 await p.setViewportSize({width:1440,height:1024});for(const [i,id] of ids.entries()){await p.goto(root+'/'+partHref(vid,id));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await shot(['main','meter-bezel','radio-bezel'][i])}
 assert.deepEqual(errors,[]);console.log('INSTRUMENT_PANEL_BROWSER_PASS 3 original parts, eight canonical aliases, RHD, mobile and offline');
}finally{await browser.close()}
