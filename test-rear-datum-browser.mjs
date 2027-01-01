import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,getAssembly,assemblyInstances,validateAssembly} from './vehicle-registry.js';
const under=getAssembly(vid,'underbody_fuel_exhaust'),car=getAssembly(vid,'vehicle_systems'),rear=getAssembly(vid,'rear_axle_beam');
assert.equal(validateAssembly(vid,under),272);assert.equal(under.initialVisible.length,203);assert.equal(validateAssembly(vid,car),GLOBAL_COUNTS.physical);
let all=assemblyInstances(car),u=assemblyInstances(under);
for(const i of assemblyInstances(rear)){let j=all.find(x=>x.id==='rear_axle_beam/'+i.id),k=u.find(x=>x.id===j?.id);assert(j&&k);assert.equal(j.partId,k.partId);assert.deepEqual(j.position,k.position)}
const cap=all.find(x=>x.id==='fuel_tank/cap');assert(Math.abs(cap.position[2]+2.58)<.001,'previous fuel flap position changed');
const tank=all.find(x=>x.id==='fuel_tank/upper-shell');assert.deepEqual(tank.position,[-.225,-.081,-2.335]);
const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await b.newPage({viewport:{width:1440,height:1040}});p.setDefaultTimeout(240000);const errs=[];p.on('pageerror',e=>errs.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1')await p.screenshot({path:'docs/'+n+'.png'})};
 await p.goto(root+'/'+assemblyHref(vid,under.id));await ready(203);await shot('rear-datum-underbody-overview');
 await p.locator('#assembly-show-all').click();await ready(272);await shot('rear-datum-underbody-all');
 for(const [s,n] of [['fuel_tank',118],['rear_axle_beam',15],['exhaust_system',55]]){await p.locator('[data-isolate-section="'+s+'"]').click();await ready(n);await shot('rear-datum-'+s)}
 await p.locator('#assembly-overview').click();await ready(203);
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(203);await p.context().setOffline(false);
 assert.deepEqual(errs,[]);console.log('REAR_DATUM_BROWSER_PASS: fuel flap unchanged, tank repositioned, rear axle shared between underbody and overall vehicle, isolated views, mobile/offline');
}finally{await b.close()}
