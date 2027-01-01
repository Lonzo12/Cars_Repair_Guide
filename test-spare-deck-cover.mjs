import {GLOBAL_COUNTS} from './test-vehicle-counts.mjs';
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const a=getAssembly(vid,'body_spare_deck_cover'),car=getAssembly(vid,'vehicle_systems');
assert.equal(validateAssembly(vid,a),15);assert.equal(a.initialVisible.length,15);
assert.equal(assemblyPresentation(a).mirrorX,true);assert.equal(validateAssembly(vid,car),GLOBAL_COUNTS.physical);
const parts=filterParts(getVehicle(vid));assert.equal(parts.length,GLOBAL_COUNTS.catalog);
const np=parts.filter(p=>p.id.startsWith('body.structure.spare_deck_'));assert.equal(np.length,3);
for(const p of np){assert.equal(partGroup(p).id,'structure');assert(p.geometryCertainty.includes('оценочные'))}
assert.equal(np.find(p=>p.id.endsWith('_cover')).oemReference,'64770-46011');
assert.equal(np.find(p=>p.id.endsWith('_protector')).oemReference,'64778-16030');
assert.equal(np.find(p=>p.id.endsWith('_cover_clamp')).oemReference,'64777-32030');
assert.equal(parts.find(p=>p.id==='body.structure.floor_spare_clamp_screw').oemReference,'51900-18010');
const whole=assemblyInstances(car),all=assemblyInstances(a);
for(const i of all){const key='body-spare-deck/'+i.id,v=whole.find(x=>x.id===(car.physicalAliases[key]||key));assert(v,i.id);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation)}
assert.equal(all.filter(i=>i.id.startsWith('existing-')).length,9);
// At full separation the cover must rise above the pre-existing rim and clamp.
assert(all.find(i=>i.id==='cover').explode[1] > Math.max(...all.filter(i=>!['cover','cover_clamp'].includes(i.id)).map(i=>i.explode[1]))+.15);
assert.equal(whole.filter(i=>i.partId==='body.structure.spare_deck_protector').length,4);
assert.equal(whole.filter(i=>i.partId==='body.structure.spare_deck_cover').length,1);
assert.equal(whole.filter(i=>i.partId==='body.structure.spare_deck_cover_clamp').length,1);
assert.equal(whole.filter(i=>i.partId==='body.structure.floor_spare_clamp_screw').length,1);
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-spare-deck-'+n+'.png'})}};
 await p.goto(root+'/'+assemblyHref(vid,a.id));await ready(15);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x');await shot('installed');
 await p.locator('[data-group-check="retainer"]').uncheck();await ready(14);await p.locator('[data-group-check="cover"]').uncheck();await ready(13);await shot('open');
 await p.locator('[data-group-check="wheel-context"]').uncheck();await p.locator('[data-group-check="clamp-context"]').uncheck();await ready(6);await shot('pads-in-well');
 await p.locator('#assembly-show-all').click();await ready(15);await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('exploded');
 await p.locator('#assembly-overview').click();await ready(15);
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(15);await p.context().setOffline(false);
 await p.setViewportSize({width:1440,height:1024});for(const n of ['cover','protector','cover_clamp']){await p.goto(root+'/'+partHref(vid,'body.structure.spare_deck_'+n));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await shot(n)}assert.deepEqual(errors,[]);
 console.log('SPARE_DECK_BROWSER_PASS 3 original models, 6 physical instances, 9 exact canonical aliases; cover isolation, spare well, four pads, explode, mobile and offline');
}finally{await browser.close()}
