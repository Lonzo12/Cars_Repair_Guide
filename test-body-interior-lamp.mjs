import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const car=getAssembly(vid,'vehicle_systems'),a=getAssembly(vid,'body_interior_lamps'),m=getAssembly(vid,'body_map_lamp'),r=getAssembly(vid,'body_room_lamp');
for(const [x,n,v,u] of [[a,28,25,26],[m,16,14,14],[r,13,11,13],[car,GLOBAL_COUNTS.physical,GLOBAL_COUNTS.overview,GLOBAL_COUNTS.unique]]){
 assert.equal(validateAssembly(vid,x),n);assert.equal(x.initialVisible.length,v);assert.equal(new Set(assemblyInstances(x).map(i=>i.partId)).size,u);assert(assemblyPresentation(x).mirrorX);
}
const parts=filterParts(getVehicle(vid));assert.equal(parts.length,GLOBAL_COUNTS.catalog);const np=parts.filter(p=>p.id.startsWith('body.structure.interior_lamp_'));assert.equal(np.length,23);for(const p of np){assert.equal(partGroup(p).id,'structure');assert(p.geometryCertainty.includes('оценочные'))}
const whole=assemblyInstances(car),ids=new Map(whole.map(i=>[i.id,i]));
for(const x of [a,m,r])for(const i of assemblyInstances(x)){const key='body-interior-lamp/'+i.id,v=ids.get(car.physicalAliases[key]||key);assert(v,i.id);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation)}
for(const [kind,ref,bulb,lens,sec] of [['map','81260-46010-B2','90981-14004','81261-46010',16],['room','81240-46010-B2','90981-14011','81241-46010',13]]){
 assert(parts.find(p=>p.id==='body.structure.interior_lamp_'+kind+'_housing').oemReference.startsWith(ref))
 assert.equal(parts.find(p=>p.id==='body.structure.interior_lamp_'+kind+'_bulb').oemReference,bulb)
 assert.equal(parts.find(p=>p.id==='body.structure.interior_lamp_'+kind+'_lens').oemReference,lens)
 assert.equal(car.sections.find(i=>i.id==='body-interior-lamp-'+kind).sharedInstanceIds.length,2)
}
for(const [key,n] of [['map_screw',2],['map_access_cover',2],['room_screw',1]])assert.equal(whole.filter(i=>i.partId==='body.structure.interior_lamp_'+key).length,n)
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-interior-lamp-'+n+'.png'})}};
 for(const [x,n,total,name] of [[a,25,28,'pair'],[m,14,16,'map'],[r,11,13,'room']]){
  await p.goto(root+'/'+assemblyHref(vid,x.id));await ready(n);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x');await shot(name+'-overview');
  await p.locator('#assembly-show-all').click();await ready(total);await shot(name+'-installed');
  for(const g of x.groups.filter(g=>g.id.endsWith('-context')))await p.locator('[data-group-check="'+g.id+'"]').uncheck();await ready(n);
  await p.locator('button[data-vehicle-view="top"]').click();await shot(name+'-back');await p.reload();await ready(n);
  await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot(name+'-exploded');await p.locator('#assembly-overview').click();await ready(n);
 }
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(11);await p.context().setOffline(false);
 await p.setViewportSize({width:1440,height:1024});
 for(const k of ['map_lens','map_housing','room_bulb','room_lens']){
  await p.goto(root+'/'+partHref(vid,'body.structure.interior_lamp_'+k));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await shot(k)
 }
 assert.deepEqual(errors,[]);
 console.log(`BODY_INTERIOR_LAMP_BROWSER_PASS: ${GLOBAL_COUNTS.catalog} catalogue models; 23 new models, 25 physical instances; original map/room lamp, canonical context, explode, mobile/offline`);
}finally{await browser.close()}
