import assert from 'node:assert/strict';import {chromium} from 'playwright';
import {rearWiperScenes,getStepScene,serviceParts} from './service-scenes.js';
import {guides} from './guides.js';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,getAssembly,assemblyInstances} from './vehicle-registry.js';
const g=guides.find(x=>x[0]==='rear-wiper'),a=getAssembly(vid,'body_back_wiper_arm');
assert.equal(g[6].length,4);assert.equal(rearWiperScenes.length,4);
assert.equal(Object.values(rearWiperScenes[0].instances).flat().length,23);
for(const i of assemblyInstances(a))assert(rearWiperScenes[0].instances[i.partId].some(p=>p.position.every((x,j)=>Math.abs(x-i.position[j])<1e-9)),i.id);
for(const s of rearWiperScenes)for(const id of s.ids)assert(serviceParts[id]);
const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await b.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForFunction(({ids,n})=>{const e=document.querySelector('.scene');return e?.dataset.stageState==='ready'&&e.dataset.stageParts===ids.join(',')&&+e.dataset.stageInstances===n},{ids:rearWiperScenes[n===23?0:n===22?1:2].ids,n});
 const shot=async n=>{if(process.env.DOCS==='1')await p.locator('.viewer').screenshot({path:'docs/body-back-blade-guide-'+n+'.png'})};
 const slide=async v=>{await p.locator('#stage-progress').fill(String(v));await p.waitForSelector('.scene[data-stage-motion="'+v/100+'"]');return p.locator('.scene canvas').screenshot();};
 await p.goto(root+'/#rear-wiper');await ready(23);
 assert.equal(await p.locator('.stage-assembly-link').getAttribute('href'),assemblyHref(vid,a.id));await shot('parked');
 await p.locator('#next').click();await ready(22);await shot('raised');
 await p.locator('#next').click();await ready(13);
 const start=await slide(0);await shot('locked');const slid=await slide(56);assert(!start.equals(slid));const end=await slide(100);assert(!start.equals(end));await shot('removed');
 await p.locator('#next').click();await ready(13);const insertStart=await slide(0);const fixed=await slide(100);assert(!insertStart.equals(fixed));await shot('installed');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(13);await p.context().setOffline(false);
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('mobile');
 assert.deepEqual(errors,[]);console.log('REAR_WIPER_GUIDE_PASS: 4 actual 3D catalogue scenes, shared physical poses, illustrative removal/install slider, assembly link, mobile and offline');
}finally{await b.close()}
