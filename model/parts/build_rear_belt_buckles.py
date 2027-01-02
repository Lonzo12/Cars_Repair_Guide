"""Static external rear inner buckle visual assemblies for EXZ10.
No latch internals, operating mechanisms, strength, repair or real installation.
Catalog lists 73380-46010-B0 as rear inner assembly; exact handed variant unknown.
"""
from pathlib import Path
P=Path(__file__).resolve().parent
s=(P/'build_front_belt_buckles.py').read_text()
exec(s[:s.index('# The metal eye')].replace("'body-front-belt-buckle-'","'body-rear-belt-buckle-'"))
REF='73380-46010-B0 · наружные компоненты по типу сборки; точные номера не подтверждены'
AX=176.;AY=159.9;AZ=-2304.;BX=176.;BY=389.;BZ=-2317.
# Rear soft strap and its external slot, rather than front rigid stalk.
# A shallow closed outer shell, with a real top and lower visual opening.
q=box('rear_buckle.rounded_outer_shell',(0,-.7,0),(43.2,47.8,27.6),black,3.4)
cut(q,box('_open_top_recess',(0,10.0,0),(38.0,34,22.6),black,2.0))
cut(q,box('_strap_passage',(0,-22.5,0),(29.5,12.0,8.4),black,1.0))
cut(q,box('_opaque_shell_visual_channel',(0,-11.8,0),(29.0,15.0,8.0),black,1.0))
finish('housing',[q],'Чёрный наружный корпус внутреннего замка заднего ремня','Rear buckle outer housing, exterior visual',REF,(0,0,0))
# Open top bezel with distinct aperture and external static red button.
q=pierced('rear_buckle.top_bezel_open_mouth',rr(0,0,42.5,26.9,4.2),[rr(0,-6.1,32.4,12.3,2.3),rr(0,7.25,28.0,5.3,1.5)],lambda x,z,d:(x,23.5+d,z),3.0,topmat)
finish('bezel',[q],'Верхняя накладка заднего замка с открытым входом для язычка','Rear buckle bezel with actual mouth aperture',REF,(0,0,0))
q=box('rear_buckle.red_exterior_release_button',(0,25.5,-6.1),(31.4,4.0,11.3),red,1.1)
finish('button',[q],'Красная наружная кнопка заднего замка (статическая)','Rear buckle red exterior button (static)',REF,(0,0,0))
# Short hollow external exit surround; the soft strap remains inspectable.
q=pierced('rear_buckle.open_lower_polymer_collar',rr(0,0,34.8,13.2,3.4),[rr(0,0,29.0,7.7,1.8)],lambda x,z,d:(x,-32.3+d,z),7.35,bootmat)
finish('collar',[q],'Полимерная окантовка выхода текстильной стойки заднего замка','Rear buckle open lower strap surround',REF,(0,0,0))
# A static generic bent anchor shape with actual bore and visible strap slot.
# No OEM geometry or mechanical behavior is asserted.
L=roundcorners([(-8,14),(10,13),(14,5),(14,-11),(19,-21),(19,-35),(15,-40),(-15,-40),(-19,-35),(-19,-21),(-14,-11),(-14,5)],.16)
H=[circle(0,0,5.65,56),rr(0,-30,29.5,8.6,3.5)]
def eye_y(z):return 29*smoothstep((-11-z)/14)
# Use the original constrained-triangulation helper from the outer belt.
src=(P/'build_front_belt_webbing.py').read_text()
exec(src[src.index('def distance('):src.index('def smoothstep(')])
q=dense_panel('rear_inner_buckle.bent_pierced_visual_eye',L,H,lambda x,z,d:(x,eye_y(z)+d,z),2.1,metal,2)
finish('eye',[q],'Нижняя металлическая проушина внутреннего замка заднего ремня (схема)','Illustrative rear inner buckle mounting eye',REF,(0,0,0))
# Original woven visual texture, not a downloaded photograph.
fabric=mat('Dark woven rear buckle textile',(.065,.073,.086),.015,.94)
edge=mat('Woven dark edge',(.035,.04,.046),.005,.98)
img=bpy.data.images.new('Original rear buckle fabric repeat',64,64,alpha=True);rng=random.Random(152);px=[]
for j in range(64):
 for i in range(64):
  w=.145+.022*(1 if (i%4<2)==(j%4<2) else -1)+.008*sin(2*pi*i/8)+rng.uniform(-.007,.007);px.extend((w*.94,w,w*1.07,1))
img.pixels.foreach_set(px);img.pack();nt=fabric.node_tree;tex=nt.nodes.new('ShaderNodeTexImage');tex.image=img;tex.extension='REPEAT';nt.links.new(tex.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color'])
# Continuous short static woven connector. It passes the actual openings
# in the reconstructed pad/cover and ends in the opaque shell passage.
# Width and path educational only, no restraint or strength data.
origin=Vector((0,280,-2334))
def pathfun(y):
 return Vector((0,y,-2334+17*smoothstep((y-338)/17)))
N=math.ceil((BY-17-185.4)/1.8)
path=[pathfun(185.4+(BY-17-185.4)*j/N) for j in range(N+1)]
pts=[q-origin for q in path];w=12.5;t=1.22
cross=[(-w+.22,-t),(w-.22,-t),(w,-t+.18),(w,t-.18),(w-.22,t),(-w+.22,t),(-w,t-.18),(-w,-t+.18)]
V=[];F=[];K=len(cross);dist=[0.]
for j,p in enumerate(pts):
 if j:dist.append(dist[-1]+(p-pts[j-1]).length)
 tan=(pts[min(j+1,len(pts)-1)]-pts[max(j-1,0)]).normalized()
 u=Vector((1,0,0));v=tan.cross(u).normalized()
 V.extend(tuple(p+u*x+v*z) for x,z in cross)
for j in range(len(pts)-1):
 for k in range(K):l=(k+1)%K;F.append((j*K+k,j*K+l,(j+1)*K+l,(j+1)*K+k))
F.extend([tuple(reversed(range(K))),tuple(range((len(pts)-1)*K,len(pts)*K))])
q=mesh('rear_inner_buckle.continuous_soft_textile_stalk',V,F,fabric,True);q.data.materials.append(edge);uv=q.data.uv_layers.new(name='Original woven repeat')
for p in q.data.polygons:
 if p.index>=K*(len(pts)-1) or p.index%K not in (0,4):p.material_index=1
 for k in p.loop_indices:
  i,l=divmod(q.data.loops[k].vertex_index,K);uv.data[k].uv=((cross[l][0]+w)/5.5,dist[i]/5.5)
finish('strap',[q],'Мягкая текстильная стойка внутреннего замка заднего ремня','Rear inner buckle soft woven strap',REF,(0,0,0))
def pl(n,asset,side,x,y,z,group,e):
 sg=1 if side=='rh' else -1
 instances.append(dict(id=side+'-'+n,asset=asset,p=[round((CX+sg*x)*.001,9),round(y*.001,9),round(z*.001,9)],r=[0,0,0],side=side,group=side+'-'+group,ex=[sg*e[0],e[1],e[2]]))
datum=[]
for side in ('rh','lh'):
 for n,ex in [('housing',[.12,.05,0]),('bezel',[.12,.08,0]),('button',[.12,.13,0]),('collar',[.12,-.05,0])]:pl(n,n,side,BX,BY,BZ,'housing',ex)
 pl('strap','strap',side,AX,origin.y,origin.z,'stalk',[.10,.02,0])
 pl('eye','eye',side,AX,AY,AZ,'eye',[.08,-.06,0])
 # Reuse the exact generic visual bolt from B151, not an asserted factory
 # bolt part number. Separate physical copies in the canonical vehicle.
 pl('bolt','existing-visual-bolt',side,AX,AY+2.35,AZ,'fasteners',[.14,.05,0])
 datum.append(dict(side=side,eye=[AX,AY,AZ],housing=[BX,BY,BZ],passage=[AX,-2334],path=[list(q) for q in path]))
(P/'rear_belt_buckle_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,datum=datum),ensure_ascii=False,indent=2)+'\n')
print('REAR_BELT_BUCKLES',len(assets),len(instances))
