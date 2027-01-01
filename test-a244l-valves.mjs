import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts} from './vehicle-registry.js';
const counts={a244l_valve_spools:76,a244l_valve_tubes:18,a244l_transmission_solenoid:15,a244l_valve_body:182};
for(const [id,n] of Object.entries(counts))assert.equal(validateAssembly(vid,getAssembly(vid,id)),n);
assert.equal(filterParts(getVehicle(vid)).length,GLOBAL_COUNTS.catalog);
const all=assemblyInstances(getAssembly(vid,'a244l_valve_body'));assert.equal(new Set(all.map(x=>x.partId)).size,147);
for(const [id,pr] of [['a244l_valve_body_core','core/'],['a244l_valve_spools','valves/'],['a244l_valve_tubes','tubes/'],['a244l_transmission_solenoid','electrical/']]){
 for(const i of assemblyInstances(getAssembly(vid,id))){const j=all.find(x=>x.id===pr+i.id);assert(j);assert.equal(j.partId,i.partId);assert.deepEqual(j.position,i.position);assert.deepEqual(j.rotation,i.rotation)}
}
assert.equal(all.filter(x=>x.partId==='engine.transmission.a244l_valve_check_ball').length,6);
assert.equal(all.filter(x=>x.partId==='engine.transmission.a244l_valve_solenoid_shell').length,1);
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errs=[];p.on('pageerror',e=>errs.push(e.message));const host=p.locator('.part-model-canvas');
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.partState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1')await p.screenshot({path:'docs/'+n+'.png'})};
 for(const [id,n] of Object.entries(counts)){
  await p.goto(root+'/'+assemblyHref(vid,id));if(id==='a244l_valve_body'){await ready(174);await shot('a244l-valve-body-overview');await p.locator('#assembly-show-all').click();await ready(n);await p.locator('[data-explode-mode="parts"]').click();}else await ready(n);console.log('ready',id,n);await shot(id+'-assembled');
  const a=await host.locator('canvas').screenshot();await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');assert(!a.equals(await host.locator('canvas').screenshot()));await shot(id+'-exploded');
 }
 const assembly=getAssembly(vid,'a244l_valve_body');
 for(const [id,name] of [['valves-upper-primary','upper-spools'],['tubes-apply-tubes','apply-tubes'],['electrical-solenoid','solenoid-group']]){
  const group=assembly.groups.find(x=>x.id===id);assert(group);const button=p.locator(`[data-isolate-group="${id}"]`);const section=p.locator('details.assembly-section').filter({has:button});if(!await section.evaluate(e=>e.open))await section.locator(':scope > summary').click();await button.click();await ready(group.instances.length);await shot('a244l-vb-'+name);
 }
 const coil=p.locator('[data-isolate="electrical/solenoid-coil"]');const detail=p.locator('details.assembly-group').filter({has:coil});if(!await detail.evaluate(e=>e.open))await detail.locator(':scope > summary').click();await coil.click();await ready(1);
 await p.goto(root+'/'+partHref(vid,'engine.transmission.a244l_valve_primary_regulator'));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');assert((await host.locator('canvas').screenshot()).length>1800);
 await p.goto(root+'/'+assemblyHref(vid,'a244l_valve_body'));await ready(174);await p.locator('#assembly-show-all').click();await ready(182);await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('a244l-vb-combined-mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(174);await p.locator('#assembly-show-all').click();await ready(182);await p.context().setOffline(false);assert.deepEqual(errs,[]);
 console.log('A244L_VALVE_BROWSER_PASS: 147 assets, 182 instances, isolated spools/tubes/solenoid, mobile/offline');
}finally{await browser.close()}
