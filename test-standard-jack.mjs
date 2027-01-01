import {GLOBAL_COUNTS} from './test-vehicle-counts.mjs';
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const a=getAssembly(vid,'body_standard_jack'),car=getAssembly(vid,'vehicle_systems');
assert.equal(validateAssembly(vid,a),15);assert.equal(a.initialVisible.length,15);
assert.equal(assemblyPresentation(a).mirrorX,true);assert.equal(validateAssembly(vid,car),GLOBAL_COUNTS.physical);
const parts=filterParts(getVehicle(vid));assert.equal(parts.length,GLOBAL_COUNTS.catalog);
const np=parts.filter(p=>p.id.startsWith('body.structure.standard_jack_'));assert.equal(np.length,13);
for(const p of np){assert.equal(partGroup(p).id,'structure');assert(p.geometryCertainty.includes('оценочные'));assert(p.geometryCertainty.includes('условное'))}
assert.equal(np.find(p=>p.id.endsWith('_crank')).oemReference,'09113-52010');
const whole=assemblyInstances(car),all=assemblyInstances(a);
for(const i of all){const key='body-standard-jack/'+i.id,v=whole.find(x=>x.id===key);assert(v,i.id);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation);assert(!car.initialVisible.includes(key))}
for(const n of ['base_pin','saddle_pin'])assert.equal(whole.filter(i=>i.partId==='body.structure.standard_jack_'+n).length,2);
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-standard-jack-'+n+'.png'})}};
 await p.goto(root+'/'+assemblyHref(vid,a.id));await ready(15);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x');await shot('folded');
 await p.locator('[data-group-check="handle"]').uncheck();await ready(14);await shot('jack-only');
 await p.locator('[data-isolate-group="arms"]').click();await ready(4);await shot('arms');
 await p.locator('[data-isolate-group="screw"]').click();await ready(2);await shot('screw');
 await p.locator('#assembly-show-all').click();await ready(15);await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('exploded');
 await p.locator('#assembly-overview').click();await ready(15);
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(15);await p.context().setOffline(false);
 await p.setViewportSize({width:1440,height:1024});for(const n of ['upper_left','trunnion_right','base','saddle','lead_screw','crank']){await p.goto(root+'/'+partHref(vid,'body.structure.standard_jack_'+n));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await shot(n)}assert.deepEqual(errors,[]);
 console.log('STANDARD_JACK_BROWSER_PASS 13 original models, 15 physical instances, four reusable pivot pins, folded and exploded, mobile/offline');
}finally{await browser.close()}
