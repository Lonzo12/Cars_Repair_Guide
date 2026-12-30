import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,getAssembly,validateAssembly,filterParts,getVehicle} from './vehicle-registry.js';
const expected={fuel_long_lines:56,underbody_fuel_exhaust:257,vehicle_systems:3213};
for(const [id,n] of Object.entries(expected))assert.equal(validateAssembly(vid,getAssembly(vid,id)),n);
assert.equal(filterParts(getVehicle(vid)).length,1307);
const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await b.newPage({viewport:{width:1360,height:1000}});p.setDefaultTimeout(240000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async (n,h=true)=>p.waitForFunction(({n,h})=>{const e=document.querySelector('.part-model-canvas');return e?.dataset[h?'selectionState':'partState']==='ready'&&+e.dataset.visibleInstances===n},{n,h});
 const shot=async n=>{if(process.env.DOCS==='1')await p.screenshot({path:'docs/'+n+'.png'})};
 const route=async(id,n,h=true)=>{await p.goto(root+'/'+assemblyHref(vid,id));await ready(n,h);console.log('ready',id,n)};
 await route('fuel_long_lines',56,false);await shot('vehicle-fuel-lines-overview');
 await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('vehicle-fuel-lines-exploded');
 await p.locator('[data-isolate="main-tube"]').click();await ready(1,false);
 await route('underbody_fuel_exhaust',188);await shot('vehicle-underbody-overview');
 await p.locator('#assembly-show-all').click();await ready(257);await shot('vehicle-underbody-all');
 for(const [id,n] of [['exhaust_system',55],['fuel_tank',118],['fuel_long_lines',56],['evap_purge_system',28]]){
  await p.locator('[data-isolate-section="'+id+'"]').click();await ready(n);
 }
 await route('vehicle_systems',1017);await shot('vehicle-system-overview');
 const sec=p.locator('.assembly-section').filter({has:p.locator('[data-isolate-section="exhaust_system"]')});
 await sec.locator('[data-isolate-section="exhaust_system"]').click();await ready(55);assert.equal(await sec.locator('.assembly-shared-row').count(),10);
 await sec.locator('.assembly-shared-row').first().locator('button').click();await ready(1);
 await p.locator('[data-isolate-section="fuel_tank"]').click();await ready(118);await shot('vehicle-system-tank-isolate');
 await p.locator('[data-isolate-section="fuel_long_lines"]').click();await ready(56);
 await p.locator('[data-isolate-section="at-case"]').click();await ready(74);
 const valve=getAssembly(vid,'a244l_transaxle').groups.filter(g=>g.id.startsWith('valvebody__')).reduce((n,g)=>n+g.instances.length,0);
 await p.locator('[data-isolate-section="at-valvebody"]').click();await ready(valve);await shot('vehicle-system-valvebody-isolate');
 await p.locator('[data-isolate-section="atcool-system"]').click();await ready(29);
 await p.locator('[data-isolate-section="axles-lh"]').click();await ready(83);
 await p.locator('[data-isolate-section="axles-rh"]').click();await ready(85);
 await p.locator('[data-isolate-section="wheelends-lh"]').click();await ready(53);
 await p.locator('[data-isolate-section="wheelends-rh"]').click();await ready(53);
 await p.locator('[data-isolate-section="frontbrakes-lh"]').click();await ready(35);
 await p.locator('[data-isolate-section="frontbrakes-rh"]').click();await ready(35);
 await p.locator('[data-isolate-section="frontstruts-lh"]').click();await ready(59);
 await p.locator('[data-isolate-section="frontstruts-rh"]').click();await ready(59);
 await p.locator('#assembly-show-all').click();await ready(3213);console.log('all vehicle systems 3213 loaded');
 await p.locator('#assembly-overview').click();await ready(1017);
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('vehicle-system-mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await route('vehicle_systems',1017);await p.context().setOffline(false);
 await p.goto(root+'/#engine');await p.waitForSelector('.motor-system-link');assert.equal(await p.locator('.motor-system-link').getAttribute('href'),assemblyHref(vid,'vehicle_systems'));assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('vehicle-system-engine-link-mobile');
 await p.locator('.motor-system-link').click();await ready(1017);
 assert.deepEqual(errors,[]);
 console.log('VEHICLE_SYSTEMS_BROWSER_PASS: long lines, underbody, shared vehicle systems 3213, 1017 overview, 10 canonical exhaust aliases, mobile/offline and new original engine link');
}finally{await b.close()}
