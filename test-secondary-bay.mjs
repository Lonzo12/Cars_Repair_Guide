import assert from "node:assert/strict";
import {chromium} from "playwright";
import {DEFAULT_VEHICLE_ID as vid,assemblyHref} from "./vehicle-registry.js";
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||"/usr/bin/chromium",args:["--enable-unsafe-swiftshader","--use-gl=angle","--use-angle=swiftshader"]});
const root=process.env.TEST_URL||"http://127.0.0.1:4173";
try{
 const p=await browser.newPage({viewport:{width:1200,height:900}});p.setDefaultTimeout(150000);let errors=[];p.on("pageerror",e=>errors.push(e.message));
 const host=p.locator(".part-model-canvas"),route=root+"/"+assemblyHref(vid,"engine_bay");
 async function settle(n){await p.waitForFunction(n=>{const e=document.querySelector(".part-model-canvas");return e?.dataset.selectionState==="ready"&&+e.dataset.visibleInstances===n},n);return await host.evaluate(e=>({visible:+e.dataset.visibleInstances,batched:+e.dataset.batchedVisible,avoided:+e.dataset.avoidedMeshDraws,calls:+e.dataset.renderCalls}))}
 await p.goto(route);console.log("SECONDARY_BAY overview",await settle(486));
 if(process.env.DOCS==="1")await p.screenshot({path:"docs/engine-bay-secondary-overview-desktop.png"});
 for(const [id,n] of [["accessory_drive",12],["secondary_accessory_drive",4],["ac_compressor",79],["power_steering_pump_core",53]]){
  await p.locator('[data-isolate-section="'+id+'"]').click();await settle(n);
  console.log("SECONDARY_BAY isolate",id,n);
  if(id==="secondary_accessory_drive"){assert.equal(await p.locator(".assembly-section").filter({has:p.locator('[data-isolate-section="secondary_accessory_drive"]')}).locator(".assembly-shared-parts a").count(),3);
   if(process.env.DOCS==="1")await p.screenshot({path:"docs/engine-bay-secondary-isolated-desktop.png"});}
 }
 await p.locator("#assembly-overview").click();await settle(486);
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.locator("#assembly-show-all").click();console.log("SECONDARY_BAY all",await settle(1168));
 await p.locator('#assembly-overview').click();await settle(486);
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);
 await p.context().setOffline(true);await p.goto(route);await settle(486);await p.context().setOffline(false);
 assert.deepEqual(errors,[]);console.log("SECONDARY_BAY_PASS: shared drives, compressor, PS, all 1168, mobile and offline");
}finally{await browser.close()}
