import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {GLOBAL_COUNTS} from './test-vehicle-counts.mjs';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,partHref,getAssembly,assemblyInstances,validateAssembly,getVehicle,filterParts,assemblyPresentation} from './vehicle-registry.js';
const car=getAssembly(vid,'vehicle_systems'),a=getAssembly(vid,'body_back_trim'),whole=assemblyInstances(car),ids=new Map(whole.map(i=>[i.id,i]));
for(const [x,n,vis,u] of [[a,34,5,20],[car,GLOBAL_COUNTS.physical,GLOBAL_COUNTS.overview,GLOBAL_COUNTS.unique]]){
 assert.equal(validateAssembly(vid,x),n);assert.equal(x.initialVisible.length,vis);assert.equal(new Set(assemblyInstances(x).map(i=>i.partId)).size,u);assert(assemblyPresentation(x).mirrorX)
}
const parts=filterParts(getVehicle(vid));assert.equal(parts.length,GLOBAL_COUNTS.catalog);
const np=parts.filter(p=>p.id.startsWith('body.structure.back_trim_'));assert.equal(np.length,11);
for(const p of np)assert(p.geometryCertainty.includes('оценочные'));
for(const i of assemblyInstances(a)){const key='body-back-trim/'+i.id,w=ids.get(car.physicalAliases[key]||key);assert(w,i.id);assert.equal(w.partId,i.partId);assert.deepEqual(w.position,i.position);assert.deepEqual(w.rotation,i.rotation)}
assert.equal(car.sections.find(s=>s.id==='body-back-trim').sharedInstanceIds.length,8);
const groups=Object.fromEntries(a.groups.map(g=>[g.id,g.instances]));
assert.equal(groups.clips.length,19);assert.equal(groups.screen.length,2);assert.equal(groups.window.length,4);assert.equal(groups.trim.length,1);
assert.equal(groups.clips.filter(i=>!i.partId.startsWith('body.structure.back_trim_')).length,6);
const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try {
 const p=await b.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1'){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'docs/body-back-trim-'+n+'.png'})}};
 await p.goto(root+'/'+assemblyHref(vid,a.id));await ready(5);assert.equal(await p.locator('.part-model-canvas').getAttribute('data-vehicle-frame'),'rh-negative-x');await shot('overview');
 await p.locator('button[data-vehicle-view="front"]').click();await shot('front');
 await p.locator('#assembly-show-all').click();await ready(34);await shot('installed');
 await p.locator('#assembly-overview').click();await ready(5);
 await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('exploded');
 await p.locator('#assembly-overview').click();await ready(5);
 await p.locator('[data-isolate-group="clips"]').click();await ready(19);await shot('clips');
 await p.locator('[data-isolate-group="screen"]').click();await ready(2);await shot('screen');
 await p.locator('#assembly-overview').click();await ready(5);
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(5);await p.context().setOffline(false);
 await p.setViewportSize({width:1440,height:1024});
 for(const k of ['lower_board','window_lower_cover','window_side_rh','window_upper','service_cover','service_adhesive','board_clip_no1','upper_clip','side_clip']){
   await p.goto(root+'/'+partHref(vid,'body.structure.back_trim_'+k));await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');await shot(k)
 }
 assert.deepEqual(errors,[]);console.log('BODY_BACK_TRIM_BROWSER_PASS',GLOBAL_COUNTS.catalog);
}finally{await b.close()}
