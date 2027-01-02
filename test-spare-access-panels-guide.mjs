import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {spareAccessScenes,spareAccessPanelScenes,serviceParts} from './service-scenes.js';
import {guides} from './guides.js';
import {corePartPaths} from './model-assets.js';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,getAssembly,partAssetPath} from './vehicle-registry.js';

const id='spare-access-panels', scenes=spareAccessPanelScenes;
const counts=[14,13,11,9,8,5,16,14];
const names=['carpet','boards','trays','carrier','wheel','inspection','tools','reassemble'];
const newParts=['rear_floor_carpet_board_rh','rear_floor_carpet_board_lh','rear_floor_carpet_pile','rear_floor_box_tray_rh','rear_floor_box_tray_lh'].map(x=>'body.structure.'+x);
const type1Only=['body.structure.spare_deck_cover','body.structure.spare_deck_cover_clamp'];
assert.equal(guides.find(g=>g[0]===id)[6].length,8);
assert.equal(scenes.length,8);
for(const [i,s] of scenes.entries()){
 assert.equal(Object.values(s.instances).flat().length,counts[i]);
 assert(getAssembly(vid,s.assemblyId));
 for(const key of s.ids){assert(serviceParts[key]);assert(corePartPaths.has(partAssetPath(vid,key)));assert(!type1Only.includes(key))}
 assert.equal(Boolean(s.motion),i!==5&&i!==6);
}
for(const key of newParts){assert(scenes[0].ids.includes(key));assert(scenes[7].ids.includes(key));assert(!spareAccessScenes.some(s=>s.ids.includes(key)))}
assert(!scenes[1].ids.includes(newParts[2]));
assert(!scenes[2].ids.includes(newParts[0])&&!scenes[2].ids.includes(newParts[1]));
assert(!scenes[3].ids.includes(newParts[3])&&!scenes[3].ids.includes(newParts[4]));
assert(scenes[3].ids.includes('body.structure.floor_spare_clamp_screw'));
assert(!scenes[4].ids.includes('body.structure.floor_spare_clamp_screw'));
for(const key of ['body.structure.standard_jack_crank','body.structure.standard_tools_wheel_wrench'])assert(scenes[6].ids.includes(key));
// Every moved component returns to its canonical pose on the final stage.
const final=scenes[7],start=scenes[0];
for(const key of final.ids){
 let j=0;
 for(const instance of final.instances[key]){
  const action=final.motion.items[final.instances[key].length>1?key+'#'+(j+1):key];
  const p=instance.position.slice();
  for(const seg of action?.segments||[])for(let k=0;k<3;k++)p[k]+=seg.offset?.[k]||0;
  for(let k=0;k<3;k++)assert(Math.abs(p[k]-start.instances[key][j].position[k])<1e-8);
  j++;
 }
}
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
try{
 const p=await browser.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(180000);
 const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const root=process.env.TEST_URL||'http://127.0.0.1:4173';
 const ready=async(i)=>p.waitForFunction(({ids,n})=>{const e=document.querySelector('.scene');return e?.dataset.stageState==='ready'&&e.dataset.stageParts===ids.join(',')&&+e.dataset.stageInstances===n},{ids:scenes[i].ids,n:counts[i]});
 const shot=async n=>{if(process.env.DOCS==='1')await p.locator('.viewer').screenshot({path:'docs/parts-stage-spare-panels-'+n+'.png'})};
 const slide=async v=>{await p.locator('#stage-progress').fill(String(v));await p.waitForSelector('.scene[data-stage-motion="'+v/100+'"]');return p.locator('.scene canvas').screenshot()};
 await p.goto(root+'/#spare-access');
 await p.waitForSelector('.scene[data-stage-state="ready"]');
 await p.locator('.variant-link').click();
 await ready(0);assert.equal(await p.locator('.variant-link').getAttribute('href'),'#spare-access');
 // Verify new assets are available immediately after precache, not merely
 // warmed by prior online navigation. Run all eight stages offline.
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);
 await p.context().setOffline(true);await p.reload();await ready(0);
 for(let i=0;i<8;i++){
  await ready(i);assert.equal(await p.locator('.stage-assembly-link').getAttribute('href'),assemblyHref(vid,scenes[i].assemblyId));
  await shot(names[i]);
  if(scenes[i].motion){
   const a=await slide(0);const b=await slide(100);assert(!a.equals(b));await shot(names[i]+'-motion');
   const c=await slide(0);assert(a.equals(c),names[i]+' reversible');
   if(i===1){await p.locator('.stage-play').click();await p.waitForSelector('.scene[data-stage-motion="1"]');}
  }
  if(i===2){
   await p.locator('[data-part="'+newParts[4]+'"]').click();
   await p.waitForFunction(key=>{let e=document.querySelector('.scene');return e?.dataset.stageState==='ready'&&e.dataset.stageParts===key&&e.dataset.stageInstances==='1'},newParts[4]);
   await p.locator('[data-part="all"]').click();await ready(i);
  }
  if(i<7)await p.locator('#next').click();
 }
 await p.reload();await ready(7);
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('mobile');
 await p.locator('.variant-link').click();await p.waitForSelector('.title [data-id="spare-access"]');
 await p.locator('.variant-link').click();await ready(7);
 await p.locator('#next').click();assert.equal(await p.locator('#step h2').textContent(),'Работа завершена');
 await p.context().setOffline(false);assert.deepEqual(errors,[]);
 console.log('SPARE_ACCESS_PANELS_PASS 8 type-2 stages, 6 reversible motions, 5 newly precached assets, individual model, alternate guide links, independent saved progress, mobile and full offline navigation');
}finally{await browser.close()}
