import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {airScenes} from './service-scenes.js';
const ids=airScenes[0].ids.filter(id=>id.startsWith('engine.electrical.sensor_air_temp_'));
assert.equal(ids.length,4);
for(const id of ids){
 assert.deepEqual(airScenes[1].motion.items[id],airScenes[1].motion.items['engine.air.cap']);
 assert.deepEqual(airScenes[3].motion.items[id],airScenes[3].motion.items['engine.air.cap']);
 assert.equal(Math.round((airScenes[2].transforms[id].position[1]-airScenes[0].transforms[id].position[1])*1000),165);
}
const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
try{
 const p=await b.newPage({viewport:{width:1360,height:1000}});p.setDefaultTimeout(180000);
 const root=process.env.TEST_URL||'http://127.0.0.1:4173';
 const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=async n=>p.waitForSelector('.scene[data-stage-state="ready"][data-stage-instances="'+n+'"]');
 const shot=async name=>{if(process.env.DOCS==='1')await p.screenshot({path:'docs/sensor-fit-guide-'+name+'.png'})};
 await p.goto(root+'/#filter');await ready(23);await shot('overview');
 await p.locator('#next').click();await ready(9);await shot('closed');
 for(const id of ids)assert.equal(await p.locator('[data-part="'+id+'"]').count(),1);
 const before=await p.locator('.scene canvas').screenshot();
 await p.locator('#stage-progress').fill('100');await p.waitForSelector('.scene[data-stage-motion="1"]');assert(!before.equals(await p.locator('.scene canvas').screenshot()));await shot('open');
 await p.locator('#next').click();await ready(9);await p.locator('#stage-progress').fill('100');await p.waitForSelector('.scene[data-stage-motion="1"]');await shot('remove');
 await p.locator('#next').click();await ready(9);await p.locator('#stage-progress').fill('100');await p.waitForSelector('.scene[data-stage-motion="1"]');await shot('reassembled');
 await p.locator('#next').click();await ready(23);await shot('inspection');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);
 await p.context().setOffline(true);await p.reload();await ready(23);await p.context().setOffline(false);
 assert.deepEqual(errors,[]);console.log('AIR_IAT_STAGE_PASS: four inseparable-on-lid physical instances follow same motion, all five stages and offline');
}finally{await b.close()}
