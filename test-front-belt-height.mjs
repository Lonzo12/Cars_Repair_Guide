import {GLOBAL_COUNTS} from './test-vehicle-counts.mjs';
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,partGroup,assemblyPresentation} from './vehicle-registry.js';
const a=getAssembly(vid,'body_front_belt_height'),car=getAssembly(vid,'vehicle_systems'),mounted=getAssembly(vid,'body_front_belt_height_mounted');
const cases=[[a,18,18],[mounted,22,10],...['rh','lh'].flatMap(s=>[[getAssembly(vid,'body_front_belt_height_'+s),9,9],[getAssembly(vid,'body_front_belt_height_mounted_'+s),11,5]])];
for(const [v,n,ov] of cases){assert.equal(validateAssembly(vid,v),n);assert.equal(v.initialVisible.length,ov);assert(assemblyPresentation(v).mirrorX)}
const all=assemblyInstances(a),whole=assemblyInstances(car),parts=filterParts(getVehicle(vid));assert.equal(whole.length,GLOBAL_COUNTS.physical);assert.equal(parts.length,GLOBAL_COUNTS.catalog);
const np=parts.filter(p=>p.id.startsWith('body.structure.front_belt_height_'));assert.equal(np.length,8);assert(np.every(p=>partGroup(p).id==='structure'&&p.geometryCertainty.includes('оценочные')));
for(const [n,ref,count] of [['rail','73200-12050-B6',2],['carrier','73200-12050-B6',2],['sleeve','73200-12050-B6',2],['slider','73200-12050-B6',2],['cover','73135-12030-B9',2],['cap','73178-33010-B4',2],['rail_bolt','90105-10162',4],['anchor_bolt','90109-11027',2]]){
 const p=np.find(p=>p.id==='body.structure.front_belt_height_'+n);assert(p.oemReference.includes(ref));assert.equal(all.filter(i=>i.partId===p.id).length,count);assert.equal(whole.filter(i=>i.partId===p.id).length,count);
}
for(const i of all){const v=whole.find(x=>x.id==='body-front-belt-height/'+i.id);assert(v,i.id);assert.equal(v.partId,i.partId);assert.deepEqual(v.position,i.position);assert.deepEqual(v.rotation,i.rotation);assert(i.id.includes('-rh-')?i.position[0]>0:i.position[0]<0)}
for(const s of ['rh','lh']){
 const m=getAssembly(vid,'body_front_belt_height_mounted_'+s),section=car.sections.find(x=>x.id==='body-front-belt-height-'+s);
 assert.equal(section.groupIds.length,4);assert.equal(section.sharedInstanceIds.length,2);
 for(const i of assemblyInstances(m).filter(x=>x.id.startsWith('existing-'))){const v=whole.find(x=>x.id===car.physicalAliases['body-front-belt-height/'+i.id]);assert(v,i.id);assert.equal(i.partId,v.partId);assert.deepEqual(i.position,v.position)}
}
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n&&+e.dataset.renderTriangles>0},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-front-belt-height-'+n+'.png'})}};
 const route=async(id,n)=>{await p.goto(root+'/'+assemblyHref(vid,id));await ready(n);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x')};
 await route(a.id,18);await shot('pair');await route(mounted.id,10);await shot('mounted-pair');await p.locator('#assembly-show-all').click();await ready(22);
 for(const s of ['rh','lh']){
  await route('body_front_belt_height_'+s,9);await shot(s);await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot(s+'-exploded');
  await route('body_front_belt_height_mounted_'+s,5);await shot(s+'-mounted');
  await p.locator('#assembly-show-all').click();await ready(11);await shot(s+'-mounted-all');
  await p.locator('[data-group-check="'+s+'-context"]').uncheck();await ready(9);
 }
 await route('body_front_belt_height_mounted_rh',5);await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(5);await p.context().setOffline(false);
 await p.setViewportSize({width:1440,height:1024});
 for(const q of np){await p.goto(root+'/'+partHref(vid,q.id));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await shot(q.id.replace('body.structure.front_belt_height_','part-'));}
 assert.deepEqual(errors,[]);console.log('FRONT_BELT_HEIGHT_BROWSER_PASS 8 originals, 18 physical pieces, 6 contexts, real mounted pillars, RHD, mobile/offline');
}finally{await browser.close()}
