import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {DEFAULT_VEHICLE_ID as vid,assemblyHref,getAssembly,assemblyInstances,validateAssembly} from './vehicle-registry.js';
const a=getAssembly(vid,'a244l_transaxle'),all=assemblyInstances(a),v=getAssembly(vid,'vehicle_systems'),whole=assemblyInstances(v);
assert.equal(validateAssembly(vid,a),1239);assert.equal(new Set(all.map(x=>x.partId)).size,455);
assert.equal(a.initialVisible.length,100);assert.equal(a.sections.length,11);assert.equal(Object.keys(a.physicalAliases).length,1);
assert.equal(validateAssembly(vid,v),GLOBAL_COUNTS.physical);
const by=new Map(whole.map(i=>[i.id,i]));const near=(a,b)=>a.every((n,k)=>Math.abs(n-b[k])<1e-7);
for(const i of all){const j=by.get('at/'+i.id);assert(j);assert.equal(j.partId,i.partId);assert(near(j.position,i.position.map((x,k)=>x+(k===0?-.2045:0))));assert.deepEqual(j.rotation,i.rotation)}
const radiator=whole.filter(i=>i.partId.startsWith('engine.cooling.radiator_at_'));assert.equal(radiator.length,9);
const aliases=v.physicalAliases;assert.equal(Object.keys(aliases).filter(x=>x.startsWith('atcool/radiator/')).length,9);
for(const [alias,id] of Object.entries(aliases)){assert(!by.has(alias));assert(by.has(id))}
assert.equal(whole.filter(i=>i.partId===all.find(i=>i.id===a.physicalAliases['planetary/shared-sun-gear']).partId).length,1);
assert.equal(a.sections.find(s=>s.id==='valvebody').groupIds.length,35);
const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
const root=process.env.TEST_URL||'http://127.0.0.1:4173';
try{
 const p=await b.newPage({viewport:{width:1440,height:1024}});p.setDefaultTimeout(240000);const errs=[];p.on('pageerror',e=>errs.push(e.message));
 const ready=async n=>p.waitForFunction(n=>{const e=document.querySelector('.part-model-canvas');return e?.dataset.selectionState==='ready'&&+e.dataset.visibleInstances===n},n);
 const shot=async n=>{if(process.env.DOCS==='1')await p.screenshot({path:'docs/'+n+'.png'})};
 await p.goto(root+'/'+assemblyHref(vid,a.id));await ready(100);await shot('a244l-complete-overview');
 await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('a244l-complete-exterior-exploded');
 for(const sec of ['converter','differential','clutches','planetary','underdrive','valvebody','parking','governor']){
  const s=a.sections.find(x=>x.id===sec);const n=s.groupIds.reduce((n,g)=>n+a.groups.find(x=>x.id===g).instances.length,0)+(s.sharedInstanceIds||[]).length;
  await p.locator('[data-isolate-section="'+sec+'"]').click();await ready(n);console.log('section',sec,n);
  if(sec==='underdrive'||sec==='valvebody')await shot('a244l-complete-section-'+sec);
 }
 await p.locator('#assembly-show-all').click();await ready(1239);await p.locator('#assembly-assemble').click();await p.waitForSelector('.part-model-canvas[data-explode="0"]');await shot('a244l-complete-all-assembled');
 await p.locator('button[data-explode-mode="sections"]').click();await p.locator('#assembly-disassemble').click();await p.waitForSelector('.part-model-canvas[data-explode="1"]');await shot('a244l-complete-all-exploded');
 await p.locator('#assembly-overview').click();await ready(100);
 await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await shot('a244l-complete-mobile');
 await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>navigator.serviceWorker.controller!==null);await p.context().setOffline(true);await p.reload();await ready(100);await p.context().setOffline(false);assert.deepEqual(errs,[]);
 console.log(`A244L_COMPLETE_PASS: 1239 instances, 455 types, 100 initial, 11 sections; vehicle ${GLOBAL_COUNTS.physical}, aliases and transforms correct`);
}finally{await b.close()}
