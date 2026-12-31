"""Original front EXZ10 trim card and trim/fastener parts.
Photo-informed grey cabin variant; dimensions approximate, not factory CAD."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_front_door_handles.py').read_text().split("# Shared fasteners")[0])
def save(n,obs,origin=None):
 _base_save('doortrim-'+n,obs,origin)
 pos[n]=pos.pop('doortrim-'+n)
 (OUT/('body-side-doortrim-'+n+'.glb')).rename(OUT/('body-door-trim-'+n+'.glb'))
grey=material('Warm grey molded polypropylene door card',(.33,.35,.37,1),.025,.70)
upper=material('Graphite grey instrument and belt trim',(.115,.128,.145,1),.025,.68)
pocketmat=material('Dark gray molded map pocket',(.235,.25,.265,1),.02,.72)
grillemat=material('Lower gray perforated speaker molding',(.26,.28,.29,1),.015,.79)
foam=material('Dark charcoal upholstery foam backing',(.07,.075,.08,1),.01,.92)
felt=material('Soft graphite anti-squeak felt',(.085,.09,.095,1),.015,.92)
clipmat=material('Off-white nylon trim fastener',(.76,.74,.66,1),.03,.64)
cloth=material('Original woven grey-blue upholstery pattern',(.36,.4,.44,1),0,.92)
# Original woven pattern, inspired by the general color palette only. No
# photo pixels, logos, or external textile artwork used.
import random
R=random.Random(724)
N=256;pixels=[]
for j in range(N):
 for i in range(N):
  weave=(.013 if i%3==0 else -.008)+(.012 if j%3==1 else -.004)
  n=R.uniform(-.021,.021);t=(i-1.8*j)%70
  # short slanted blue-grey dashes, alternating rows
  band=(8<t<18 and (j%64)<34) or (37<t<43 and (j%64)>42)
  v=(.27,.32,.40) if band else (.43,.46,.49)
  pixels.extend([max(0,min(1,x+weave+n)) for x in v]+[1])
im=bpy.data.images.new('Original Rauma grey-blue weave',width=N,height=N,alpha=False)
im.pixels.foreach_set(pixels);im.pack()
node=cloth.node_tree.nodes.new('ShaderNodeTexImage');node.image=im;node.interpolation='Linear';node.extension='REPEAT'
cloth.node_tree.links.new(node.outputs['Color'],cloth.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
def uvcloth(o):
 uv=o.data.uv_layers.new(name='Woven pattern UV')
 for p in o.data.polygons:
  for l in p.loop_indices:
   v=o.data.vertices[o.data.loops[l].vertex_index].co
   uv.data[l].uv=(((-1000*v.y)+1450)/135,(1000*v.z-235)/135)
# All coordinates are the established legacy common-body datum, mirrored at
# the viewer boundary. Trim face resides inboard of inner-door assemblies.
Y0=242;Y1=584
HANDLE=(510,-890,77,146)
SPEAKER=(310,-815,64)
POCKET=(312,-1260,63,225)
CLIPS=[(260,-950,780.31),(260,-1185,780.33),(265,-1350,778.87),(350,-1410,787.24),(540,-1415,783.82),(550,-680,783.76),(470,-730,789.8),(560,-1020,783.64)]
def clamp(x):return max(0,min(1,x))
def smooth(t):t=clamp(t);return t*t*(3-2*t)
def blend(x,target,w):return x*(1-w)+target*w
def region(y,z,Y,Z,hy,hz,fall):
 a=max(abs(y-Y)-hy,abs(z-Z)-hz,0);return 1-smooth(a/fall)
def face(y,z):
 # Modest sculpted crown; cavity behind upper trim leaves room for actuator.
 v=clamp((y-Y0)/(Y1-Y0));u=clamp((edge(y,0)-z)/(edge(y,0)-edge(y,1)))
 x=754.0-6.3*sin(pi*v)*sin(pi*u)+4.4*smooth((y-478)/105)
 # Local flat seating pads for the handle, speaker opening and map pocket.
 x=blend(x,758.7,region(y,z,510,-890,46,82,15))
 r=math.hypot(y-SPEAKER[0],z-SPEAKER[1]);x=blend(x,749.0,1-smooth((r-74)/25))
 x=blend(x,748.0,region(y,z,POCKET[0],POCKET[1],48,125,20))
 # Sculpt the front moulding around the previously modelled door check.
 x=blend(x,726.0,region(y,z,375,-720,32,42,40))
 # Local relief for the window motor connector on the lower inner face.
 x=blend(x,735.0,region(y,z,349,-1082,10,10,23))
 # Keep the speaker rim on its own flat seating pad; the nearby check
 # relief starts beyond the rim circumference.
 x=blend(x,749.0,1-smooth((r-75)/7))
 return x
def lim(y):
 # Rounded corners at both ends, continuous front-door silhouette.
 b=24*max(0,1-(y-Y0)/28)**2
 t=14*max(0,1-(Y1-y)/18)**2
 return edge(y,0)-29-b-t,edge(y,1)+25+b+t
def cardp(s,u,v,offset=0):
 y=Y0+(Y1-Y0)*v;f,r=lim(y);z=f+(r-f)*u
 return at(s,face(y,z)+offset,y,z)
def seam(z):return 473+.052*max(0,-z-835)
def cut_handle(o,s):
 y,z,h,w=HANDLE;cut(o,box('_real_handle_aperture',at(s,760,y,z),(90,h,w),grey,12))
def round_mount(o,s,y,z,r):cut(o,ax('_trim_mount_bore',r,130,at(s,768,y,z),clipmat))
def ring_poly(n,s,sections,mat,closed=False,skip=(),caps=()):
 # Rounded cross section through the Y/Z plane.
 polys=[[at(s,x,yy,zz) for yy,zz in rounded(y,z,h,w,r)] for x,y,z,h,w,r in sections];N=len(polys[0]);fs=[]
 for j in range(len(polys) if closed else len(polys)-1):
  if j in skip:continue
  k=(j+1)%len(polys)
  for i in range(N):
   l=(i+1)%N;fs.append((j*N+i,j*N+l,k*N+l,k*N+i))
 for j in caps:fs.append(tuple(range(j*N,(j+1)*N)))
 return mesh(n,[p for q in polys for p in q],fs,mat,True)
def own(n,obs,side,g,ex):save(n,obs);instances.append(dict(name=n,id=n,p=pos[n],side=side,g=g,ex=ex,rot=[0,0,0]))
def add(n,id,s,side,p,g,ex,rot=None):instances.append(dict(name=n,id=id+'-'+side,p=[round(x*.001,9) for x in p],side=side,g=g,ex=ex,rot=rot or [0,0,0]))
def shared(n,obs):save(n,obs,(0,0,0))
# One shared push retainer with true volumetric molded barbs and flange.
pieces=[ax('door_trim.clip.stem',2.8,8.5,(2.1,0,0),clipmat),ax('door_trim.clip.head',5.65,1.6,(-2.8,0,0),clipmat)]
for j in range(3):
 bpy.ops.mesh.primitive_cone_add(vertices=48,radius1=4.55*S,radius2=2.9*S,depth=1.5*S,location=B((-.2+j*2.0,0,0)))
 o=bpy.context.object;o.name='door_trim.clip.volumetric_barb';o.rotation_euler.y=pi/2;o.data.materials.append(clipmat);pieces.append(o)
shared('retainer-clip',pieces)
shared('retainer-felt',[ringx('door_trim.soft_anti_rattle_washer',3.2,6.8,1.0,(0,0,0),felt)])
# Both panel apertures support the previous handles. The main substrate
# contains a genuine speaker opening and a genuine map-pocket opening.
counts=[]
for side,s in [('rh',1),('lh',-1)]:
 def ex(x,y=0,z=0):return [s*x,y,z]
 rx=[0,0,0] if s==1 else [0,pi,0]
 q=sheet('door_trim.'+side+'.sculpted_main_substrate',lambda u,v:cardp(s,u,v),140,82,(s*2.8,0,0),grey)
 cut_handle(q,s)
 sy,sz,sr=SPEAKER;cut(q,ax('_speaker_real_aperture',sr,30,at(s,750,sy,sz),grillemat,128))
 py,pz,ph,pw=POCKET;cut(q,box('_map_pocket_real_aperture',at(s,750,py,pz),(45,ph,pw),grey,12))
 # Two alternative mounting clearances for future armrest; actual modeled
 # trim/controls will be added later, not represented by empty "switches".
 for yy,zz in [(420,-970),(407,-1230)]:round_mount(q,s,yy,zz,4.4)
 towers=[q]
 for j,(yy,zz,xx) in enumerate(CLIPS):
  # Integral molded hollow rear bosses, staggered in length to reach the
  # underlying reconstructed metal. They belong to the same plastic card.
  x0=face(yy,zz)+2.9;x1=xx-6.0;h=x1-x0
  assert h>3,(yy,zz,x0,x1)
  tower=ringx('door_trim.mount_tower',3.3,5.35,h,at(s,(x0+x1)/2,yy,zz),grey)
  flange=ringx('door_trim.mount_tower_foot',3.4,8,1.0,at(s,x0+.8,yy,zz),grey)
  towers.extend((tower,flange))
  add('retainer-felt','felt'+str(j),s,side,at(s,xx-5.2,yy,zz),'mount',ex(.07,.06,-.02),rx)
  add('retainer-clip','clip'+str(j),s,side,at(s,xx-1.0,yy,zz),'mount',ex(.13,.08,.025),rx)
 own('card-'+side,towers,side,'panel',ex(-.25,-.015))
 # Shaped dark belt skin, following the panel contour and the opening around
 # the existing handle. Its top return reaches toward the inner weatherstrip.
 def upp(u,v):
  y0=seam(-495-924*u);y=y0+(Y1-y0)*v;f,r=lim(y);z=f+(r-f)*u
  return at(s,face(y,z)-2.7,y,z)
 q=sheet('door_trim.'+side+'.upper_graphite_skin',upp,74,18,(s*.8,0,0),upper)
 cut_handle(q,s)
 def top(u,v):
  f,r=lim(Y1);z=f+(r-f)*u
  return at(s,(face(Y1,z)-2.7)+(770.0-(face(Y1,z)-2.7))*v,Y1+1.5+2.4*sin(pi*v/2),z)
 lip=sheet('door_trim.'+side+'.belt_return_lip',top,72,8,(0,-1.2,0),upper)
 # Vertical lock-control knob guide opening in the return lip.
 cut(lip,cyl('_lock_knob_vertical_guide_passage',4.35,22,at(s,764,586.5,-1375),upper,64))
 own('upper-'+side,[q,lip],side,'panel',ex(-.18,.08))
 # Upholstery insert and its resilient backing; same original curve in both.
 def fabricp(u,v,dx):
  z=-982-412*u
  yy0=376+16*sin(pi*u)-7*u
  yy1=seam(z)-7-8*(1-u)**2
  # Soft corners narrow the end of the panel at top and bottom.
  z+=13*((1-v)**8+v**8)*(2*u-1)*-1
  y=yy0+(yy1-yy0)*v
  return at(s,face(y,z)+dx,y,z)
 q=sheet('door_trim.'+side+'.fabric_foam_pad',lambda u,v:fabricp(u,v,-3.5),40,20,(s*1.2,0,0),foam)
 round_mount(q,s,407,-1230,4.5)
 own('fabric-foam-'+side,[q],side,'upholstery',ex(-.13,.045,.03))
 q=sheet('door_trim.'+side+'.woven_fabric_insert',lambda u,v:fabricp(u,v,-5.1),40,20,(s*1.35,0,0),cloth)
 round_mount(q,s,407,-1230,4.5)
 uvcloth(q);own('fabric-'+side,[q],side,'upholstery',ex(-.22,.06,.04))
 # Lower map pocket cavity. The visible rim overlaps the opening without
 # penetrating the substrate; the closed recess is within the door cavity.
 q=ring_poly('door_trim.'+side+'.molded_map_pocket',s,[
  (744.8,py,pz,72,234,20),(746.4,py,pz,72,234,20),
  (746.9,py,pz,60,222,16),(750.9,py,pz,60,222,16),
  (769.0,py-4,pz,48,201,14),(771.0,py-4,pz,45,198,13),
  (768.6,py-4,pz,40,193,12),(765.9,py-4,pz,40,193,12),
  (751.0,py,pz,55,216,15),(745.0,py,pz,55,216,15)
 ],pocketmat,closed=True,skip=(5,),caps=(5,6))
 own('pocket-'+side,[q],side,'pocket',ex(-.20,-.10,.03))
 # Integrated speaker grille, perforated through, with actual openings.
 q=ax('door_trim.'+side+'.perforated_speaker_face',62.6,2.1,at(s,747.6,sy,sz),grillemat,128)
 holes=[]
 for iy in range(-6,7):
  for iz in range(-6,7):
   yy=iy*9.0;zz=(iz+.5*(iy%2))*9.0
   if yy*yy+zz*zz>54.0**2:continue
   holes.append(ax('_speaker_perforation',2.65,18,at(s,747.6,sy+yy,sz+zz),grillemat,20))
 bpy.ops.object.select_all(action='DESELECT')
 for h in holes:h.select_set(True)
 bpy.context.view_layer.objects.active=holes[0];bpy.ops.object.join()
 cut(q,bpy.context.object)
 rim=ringx('door_trim.speaker_grille_rounded_rim',61.9,67.1,1.15,at(s,746.35,sy,sz),grillemat)
 own('grille-'+side,[q,rim],side,'speaker',ex(-.23,-.08,.03))
 counts.append(len(holes))
(P/'front_door_trim_positions.json').write_text(json.dumps(dict(assets=pos,instances=instances,datum=dict(handle=HANDLE,speaker=SPEAKER,pocket=POCKET,clips=CLIPS,holes=counts)),indent=2)+'\n')
print('FRONT_DOOR_TRIM_ASSETS',len(pos),'INSTANCES',len(instances),'SPEAKER_HOLES',counts)
