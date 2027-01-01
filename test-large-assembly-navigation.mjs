// Regression: leaving the full progressive vehicle overview after offline
// use must not synchronously block on WEBGL_lose_context.
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {GLOBAL_COUNTS} from './test-vehicle-counts.mjs';
import {assemblyHref,DEFAULT_VEHICLE_ID as vid} from './vehicle-registry.js';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
const path=assemblyHref(vid,'vehicle_systems');
try{
 const p=await browser.newPage({viewport:{width:390,height:844}});p.setDefaultTimeout(180000);
 const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const ready=()=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n&&+e.dataset.renderCalls>0&&+e.dataset.renderTriangles>0},GLOBAL_COUNTS.overview);
 await p.goto(root+'/'+path);await ready();console.log("large overview ready");
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);
 await p.context().setOffline(true);await p.reload({waitUntil:'domcontentloaded'});await ready();
 assert.equal(await p.evaluate(()=>navigator.onLine),false);
 await p.evaluate(()=>{window.__navigationCanvas=document.querySelector(".part-model-canvas canvas");if(!window.__navigationCanvas)throw Error("missing canvas")});
 console.log("offline overview ready");
 await p.context().setOffline(false);
 await p.goto(root+'/#engine');
 await p.waitForSelector('.motor-system-link',{timeout:45000});
 assert.equal(await p.locator('.motor-system-link').getAttribute('href'),path);
 await p.waitForSelector(".motor-canvas[data-ready=true] canvas",{timeout:120000});
 assert(await p.evaluate(()=>window.__navigationCanvas===document.querySelector(".motor-canvas canvas")));
 console.log("engine rendered in retained canvas");
 await p.locator('.motor-system-link').click();await ready();
 assert(await p.evaluate(()=>window.__navigationCanvas===document.querySelector(".part-model-canvas canvas")));
 assert.deepEqual(errors,[]);
 console.log('LARGE_ASSEMBLY_NAVIGATION_PASS offline overview → engine → full overview, no page errors');
}finally{await browser.close()}
