"""Static educational center lap belt. Reuses identical visual buckle exterior.
No real fastening, rated dimensions, repair, or functional internals.
"""
from pathlib import Path
P=Path(__file__).resolve().parent
h=(P/'build_front_belt_buckles.py').read_text()
exec(h[:h.index('# The metal eye')].replace("'body-front-belt-buckle-'","'body-rear-center-lap-'"))
src=(P/'build_front_belt_webbing.py').read_text()
exec(src[src.index('def distance('):src.index('def smoothstep(')])
exec(src[src.index('def rounded_path('):src.index('path=rounded_path(stations)')])
REF='73350-46010-B0 / C0 · тип центральной поясной сборки, оценочно'
fabric=mat('Dark woven central lap belt textile',(.065,.073,.086),.015,.94)
edge=mat('Woven dark edge',(.035,.04,.046),.005,.98)
img=bpy.data.images.new('Original center belt fabric repeat',64,64,alpha=True);rng=random.Random(153);px=[]
for j in range(64):
 for i in range(64):
  w=.145+.022*(1 if (i%4<2)==(j%4<2) else -1)+.008*sin(2*pi*i/8)+rng.uniform(-.007,.007);px.extend((w*.94,w,w*1.07,1))
img.pixels.foreach_set(px);img.pack();nt=fabric.node_tree;tex=nt.nodes.new('ShaderNodeTexImage');tex.image=img;tex.extension='REPEAT';nt.links.new(tex.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color'])
# Distinct wider illustrative metal anchor for lap webbing.
L=roundcorners([(-8,14),(10,13),(14,5),(14,-11),(28,-21),(28,-35),(23,-40),(-23,-40),(-28,-35),(-28,-21),(-14,-11),(-14,5)],.16)
H=[circle(0,0,5.65,56),rr(0,-30,48.5,8.6,3.5)]
q=dense_panel('center_lap.bent_wide_visual_eye',L,H,lambda x,z,d:(x,29*smoothstep((-11-z)/14)+d,z),2.1,metal,2)
finish('wide-eye',[q],'Широкая проушина центрального поясного ремня (схема)','Illustrative wider center lap belt eye',REF,(0,0,0))
# Separate static exterior adjustment tongue, no working clamping mechanism.
L=roundcorners([(-26,-13),(26,-13),(26,13),(15,20),(13,42),(8,46),(-8,46),(-13,42),(-15,20),(-26,13)],.15)
H=[rr(0,-6,47.8,7.5,2.8),rr(0,7,47.8,6.8,2.5),rr(0,35,8.2,10.0,1.7)]
q=dense_panel('center_lap.two_slot_exterior_adjusting_tongue',L,H,lambda x,z,d:(x,d,z),2.0,metal,2)
finish('tongue',[q],'Металлический язычок-регулятор центрального поясного ремня (внешний вид)','Static exterior center lap belt adjustment tongue',REF,(0,0,0))
q=pierced('center_lap.polymer_adjustment_surround',rr(0,.5,55,28,4.5),[rr(0,-6,47,7.5,2.8),rr(0,7,47,6.8,2.5)],lambda x,z,d:(x,2.3+d,z),2.5,black)
finish('tongue-trim',[q],'Полимерная окантовка регулятора центрального ремня','Center lap belt adjustment tongue trim',REF,(0,0,0))
AX=115.;AY=148.35;AZ=-2050.;PZ=-2334.;BY=389.;BZ=-2317.
origin=Vector((0,280,-2250))
# Common beneath-seat path goes rearward under the reconstructed frame,
# rises behind it, then passes separate real apertures in cushion and cover.
def route(x,main):
 coords=[(0,174.0,-2080),(0,212,-2080),(0,219,-2100),(0,219,-2280),(0,219,-2315),(0,229,PZ),(0,240,PZ),(0,325,PZ)]
 if main:coords += [(0,349,PZ),(0,360,-2325),(0,370,-2300),(0,373,-2230),(0,373,-2201),(0,381,-2196),(0,389,-2196)]
 else:coords += [(0,338,PZ),(0,355,BZ),(0,BY-17,BZ)]
 return rounded_path(coords)
def ribbon(path,w,t,n):
 pts=[p-origin for p in path];cross=[(-w+.22,-t),(w-.22,-t),(w,-t+.18),(w,t-.18),(w-.22,t),(-w+.22,t),(-w,t-.18),(-w,-t+.18)]
 V=[];F=[];K=len(cross);dist=[0.]
 for j,p in enumerate(pts):
  if j:dist.append(dist[-1]+(p-pts[j-1]).length)
  tan=(pts[min(j+1,len(pts)-1)]-pts[max(j-1,0)]).normalized();u=Vector((1,0,0));v=tan.cross(u).normalized();V.extend(tuple(p+u*x+v*z) for x,z in cross)
 for j in range(len(pts)-1):
  for k in range(K):
   l=(k+1)%K;F.append((j*K+k,j*K+l,(j+1)*K+l,(j+1)*K+k))
 F.extend([tuple(reversed(range(K))),tuple(range((len(pts)-1)*K,len(pts)*K))])
 q=mesh(n,V,F,fabric,True);q.data.materials.append(edge);uv=q.data.uv_layers.new(name='Original woven repeat')
 for p in q.data.polygons:
  if p.index>=K*(len(pts)-1) or p.index%K not in (0,4):p.material_index=1
  for k in p.loop_indices:
   i,l=divmod(q.data.loops[k].vertex_index,K);uv.data[k].uv=((cross[l][0]+w)/5.5,dist[i]/5.5)
 return q
def pl(n,asset,x,y,z,g,e,r=None):
 instances.append(dict(id=n,asset=asset,p=[round((CX+x)*.001,9),round(y*.001,9),round(z*.001,9)],r=r or [0,0,0],group=g,ex=e))
for main,x in [(False,AX),(True,-AX)]:
 n='ribbon' if main else 'buckle-strap';g='lap' if main else 'buckle'
 path=route(x,main);finish(n,[ribbon(path,22.25 if main else 12.5,.575 if main else 1.22,n+'.continuous_woven_visual')],'Текстильная лента центрального поясного ремня' if main else 'Мягкая стойка отдельного замка центрального ремня','Center lap woven ribbon' if main else 'Center lap buckle soft strap',REF,(0,0,0))
 pl(n,n,x,origin.y,origin.z,g,[-.12 if main else .12,.07,0]);pl(g+'-eye','wide-eye' if main else 'existing-eye',x,AY,AZ,'anchors',[-.14 if main else .14,-.08,0]);pl(g+'-bolt','existing-bolt',x,AY+2.35,AZ,'anchors',[-.17 if main else .17,.03,0])
for n,ex in [('housing',[.15,.05,0]),('bezel',[.15,.08,0]),('button',[.15,.13,0]),('collar',[.15,-.05,0])]:pl(n,'existing-'+n,AX,BY,BZ,'buckle',ex)
pl('tongue','tongue',-AX,382,-2190,'tongue',[-.16,.08,0])
pl('tongue-trim','tongue-trim',-AX,382,-2190,'tongue',[-.16,.12,0])
(P/'rear_center_lap_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,datum={'anchorY':AY,'anchorZ':AZ,'passageZ':PZ,'buckleX':AX,'lapX':-AX,'housing':[AX,BY,BZ],'tongue':[-AX,382,-2190]}),ensure_ascii=False,indent=2)+'\n')
print('REAR_CENTER_LAP',len(assets),len(instances))
