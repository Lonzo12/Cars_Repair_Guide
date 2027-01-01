import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {spareAccessScenes,serviceParts} from './service-scenes.js';
import {guides} from './guides.js';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref} from './vehicle-registry.js';
assert.equal(guides.find(x=>x[0]==='spare-access')[6].length,8);assert.equal(spareAccessScenes.length,8);
const counts=[44,3,14,13,12,5,28,15],links=counts.map((_,i)=>i===6?'body_standard_tools':'body_spare_deck_cover'),names=['access','cover-clamp','cover','carrier','wheel','inspection','tools','reassemble'];
for(const [k,s] of spareAccessScenes.entries()){
 assert.equal(Object.values(s.instances).flat().length,counts[k]);for(const id of s.ids)assert(serviceParts[id]);
 if(k!==5&&k!==6)assert(s.motion&&Object.keys(s.motion.items).length>0);
}
assert(spareAccessScenes[1].ids.includes('body.structure.spare_deck_cover_clamp'));
assert(spareAccessScenes[3].ids.includes('body.structure.floor_spare_clamp_screw'));
assert(!spareAccessScenes[4].ids.includes('body.structure.floor_spare_clamp_screw'));
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const root=process.env.TEST_URL||'http://127.0.0.1:4173';
 const ready=async i=>p.waitForFunction(({ids,n})=>{const e=document.querySelector('.scene');return e?.dataset.stageState==='ready'&&e.dataset.stageParts===ids.join(',')&&+e.dataset.stageInstances===n},{ids:spareAccessScenes[i].ids,n:counts[i]});
 const shot=async n=>{if(process.env.DOCS==='1')await p.locator('.viewer').screenshot({path:'docs/parts-stage-spare-access-'+n+'.png'})};
 const slide=async v=>{await p.locator('#stage-progress').fill(String(v));await p.waitForSelector('.scene[data-stage-motion="'+v/100+'"]');return p.locator('.scene canvas').screenshot();};
 await p.goto(root+'/#spare-access');
 for(let i=0;i<8;i++){
  await ready(i);assert.equal(await p.locator('.stage-assembly-link').getAttribute('href'),assemblyHref(vid,links[i]));await shot(names[i]);
  if(i!==5&&i!==6){const start=await slide(0),end=await slide(100);assert(!start.equals(end));await shot(names[i]+'-motion')}
  if(i<7)await p.locator('#next').click();
 }
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(7);await p.context().setOffline(false);
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('mobile');assert.deepEqual(errors,[]);
 console.log('SPARE_ACCESS_GUIDE_PASS 8 interactive stages, 6 motions, canonical 3D parts, stage links, mobile and offline; no lifting procedure');
}finally{await browser.close()}
