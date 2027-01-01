import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {plateLightScenes,serviceParts} from './service-scenes.js';
import {guides} from './guides.js';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref} from './vehicle-registry.js';
assert.equal(guides.find(x=>x[0]==='plate-light')[6].length,6);assert.equal(plateLightScenes.length,6);
const counts=[18,6,10,9,5,14], links=['body_back_trim','body_back_garnish','body_back_garnish','body_license_lamps','body_license_lamps','body_back_garnish'], names=['trim','nut','garnish','lamp','bulb','final'];
for(const s of plateLightScenes)for(const id of s.ids)assert(serviceParts[id]);
const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
try {
 const p=await b.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const root=process.env.TEST_URL||'http://127.0.0.1:4173';
 const ready=async i=>p.waitForFunction(({ids,n})=>{const e=document.querySelector('.scene');return e?.dataset.stageState==='ready'&&e.dataset.stageParts===ids.join(',')&&+e.dataset.stageInstances===n},{ids:plateLightScenes[i].ids,n:counts[i]});
 const shot=async n=>{if(process.env.DOCS==='1')await p.locator('.viewer').screenshot({path:'docs/parts-stage-plate-light-'+n+'.png'})};
 const slide=async v=>{await p.locator('#stage-progress').fill(String(v));await p.waitForSelector('.scene[data-stage-motion="'+v/100+'"]');return p.locator('.scene canvas').screenshot();};
 await p.goto(root+'/#plate-light');
 for(let i=0;i<6;i++){
  await ready(i);assert.equal(await p.locator('.stage-assembly-link').getAttribute('href'),assemblyHref(vid,links[i]));await shot(names[i]);
  if(i<5){const start=await slide(0),end=await slide(100);assert(!start.equals(end));await shot(names[i]+'-motion');await p.locator('#next').click()}
 }
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(5);await p.context().setOffline(false);
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('mobile');
 assert.deepEqual(errors,[]);console.log('PLATE_LIGHT_GUIDE_PASS',counts.join(','));
}finally{await b.close()}
