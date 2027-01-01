import {GLOBAL_COUNTS} from './test-vehicle-counts.mjs';
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const a=getAssembly(vid,'body_standard_tools'),b=getAssembly(vid,'body_standard_chock_open'),c=getAssembly(vid,'body_standard_tool_pouch'),car=getAssembly(vid,'vehicle_systems');
for(const [x,n] of [[a,14],[b,5]]){assert.equal(validateAssembly(vid,x),n);assert.equal(x.initialVisible.length,n);assert(assemblyPresentation(x).mirrorX)}
assert.equal(validateAssembly(vid,c),9);assert.equal(c.initialVisible.length,8);assert(assemblyPresentation(c).mirrorX);assert.equal(validateAssembly(vid,car),GLOBAL_COUNTS.physical);
const parts=filterParts(getVehicle(vid));assert.equal(parts.length,GLOBAL_COUNTS.catalog);
const np=parts.filter(p=>p.id.startsWith('body.structure.standard_tools_'));assert.equal(np.length,13);
for(const p of np){assert.equal(partGroup(p).id,'structure');assert(p.geometryCertainty.includes('оценочные'))}
for(const [n,ref] of [['bag','09120-16030'],['wheel_wrench','09150-40010'],['spanner_8_10','99914-10810'],['spanner_12_14','99914-11214']])assert.equal(np.find(p=>p.id.endsWith('_'+n)).oemReference,ref)
const whole=assemblyInstances(car),all=assemblyInstances(a);
for(const i of all){const key='body-standard-tools/'+i.id,v=whole.find(x=>x.id===key);assert(v,i.id);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation);assert(!car.initialVisible.includes(key))}
for(const i of assemblyInstances(b)){const before=all.find(x=>x.id===i.id);assert.equal(i.partId,before.partId);assert.deepEqual(i.position,before.position)}
assert.equal(whole.filter(i=>i.partId==='body.structure.standard_tools_chock_pin').length,2);
assert.notDeepEqual(assemblyInstances(b).find(i=>i.id==='chock-face').rotation,all.find(i=>i.id==='chock-face').rotation)
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-standard-tools-'+n+'.png'})}};
 await p.goto(root+'/'+assemblyHref(vid,a.id));await ready(14);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x');await shot('stowed');
 await p.locator('[data-group-check="bag"]').uncheck();await ready(13);await shot('contents');
 await p.locator('[data-isolate-group="pliers"]').click();await ready(3);await shot('pliers');
 await p.locator('#assembly-show-all').click();await ready(14);await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('exploded');
 await p.goto(root+'/'+assemblyHref(vid,c.id));await ready(8);await shot('pouch-contents');await p.locator('#assembly-show-all').click();await ready(9);await shot('pouch-stowed');
 await p.goto(root+'/'+assemblyHref(vid,b.id));await ready(5);await shot('chock-open');await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('chock-exploded');
 await p.locator('#assembly-overview').click();await ready(5);
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(5);await p.context().setOffline(false);
 await p.setViewportSize({width:1440,height:1024});for(const n of ['bag','wheel_wrench','spanner_8_10','spanner_12_14','pliers_upper','screwdriver_handle','screwdriver_bit','chock_face']){await p.goto(root+'/'+partHref(vid,'body.structure.standard_tools_'+n));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await shot(n)}assert.deepEqual(errors,[]);
 console.log('STANDARD_TOOLS_BROWSER_PASS 13 original models, 14 physical instances, no duplicate open chock, genuine separate tool and pouch views, mobile/offline');
}finally{await browser.close()}
