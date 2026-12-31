"""Actual openings in original teaching geometry, not engineering verification."""
import bpy,json,math
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_slide_regulator')
inst={i['id']:i for g in a['groups'] for i in g['instances']}
car=next(q for q in json.loads((P/'model/parts/vehicle_layouts.json').read_text())['assemblies'] if q['id']=='vehicle_systems')
existing={i['id']:i for g in car['groups'] for i in g['instances']}
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
def matrix(i):
 x,y,z=i['rotation'];return Matrix.Translation(Vector(i['position']))@Matrix.Rotation(x,4,'X')@Matrix.Rotation(y,4,'Y')@Matrix.Rotation(z,4,'Z')
def load(name,prefix=None):
 i=inst[name];bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(P/parts[i['partId']]['asset']));T=C@matrix(i)@C.inverted()
 q=[(o,T@o.matrix_world) for o in bpy.context.scene.objects if o.type=='MESH' and (prefix is None or prefix in o.name)]
 assert q,name
 return q
def hits(obs,p,d,limit=1):
 p=C@Vector(p);d=C.to_3x3()@Vector(d).normalized();out=[]
 for o,M in obs:
  I=M.inverted();ok,b,_,_=o.ray_cast(I@p,(I.to_3x3()@d).normalized())
  if ok and (M@b-p).length<limit:out.append((o.name,M@b))
 return out













datum=json.loads((P/'model/parts/body_slide_regulator_positions.json').read_text())['datum']
def pt(p,dx=0,dy=0,dz=0):
 return tuple((a+b)*.001 for a,b in zip(p,(dx,dy,dz)))
for side,sg in [('rh',1),('lh',-1)]:
 D=datum[side];q=load('guide-'+side)
 for d in D['rail']:
  # Narrow outward mouth and continuous inboard root.
  assert not hits(q,pt(d,sg*15),( -sg,0,0),.013),('closed guide slot',side,d)
  assert hits(q,pt(d,sg*15),(-sg,0,0),.025),('missing root',side,d)
  for z in (-8,8):
   assert hits(q,pt(d,sg*15,0,z),(-sg,0,0),.014),('missing returned guide lip',side,d,z)
 q=load('roller-'+side);d=D['roller']
 assert not hits(q,pt(d,sg*10),(-sg,0,0),.02),('roller bore obstructed',side)
 assert hits(q,pt(d,sg*10,5,0),(-sg,0,0),.02),('roller material absent',side)
 q=load('carrier-'+side,'mounting_eye');d=D['shoe']
 assert not hits(q,pt(d,sg*15),(-sg,0,0),.03),('carrier attachment bore obstructed',side)
 assert hits(q,pt(d,sg*15,6,0),(-sg,0,0),.03),('carrier lug missing',side)
 q=load('existing-shoe-'+side)
 assert not hits(q,pt(d,sg*15),(-sg,0,0),.03),('existing shoe mounting bore blocked',side)
 for j,d in enumerate(D['mounts'],1):
  q=load('mount-'+str(j)+'-'+side,'flange')
  assert not hits(q,pt(d,sg*12),(-sg,0,0),.025),('mount flange bore blocked',side,j)
  assert hits(q,pt(d,sg*12,6,0),(-sg,0,0),.025),('mount flange missing',side,j)
  q=load('existing-inner-'+side)
  assert not hits(q,pt(d,sg*12),(-sg,0,0),.025),('existing panel mount hole blocked',side,j)
 d=D['motor'];q=load('motor-output-bearing-'+side)
 assert not hits(q,pt(d,sg*20),(-sg,0,0),.03),('motor output bearing bore blocked',side)
 assert hits(q,pt(d,sg*20,8,0),(-sg,0,0),.03),('bearing material absent',side)
 q=load('motor-case-'+side)
 assert not hits(q,pt(d,sg*15),(-sg,0,0),.012),('case recess absent',side)
 assert not hits(q,pt(d,sg*15),(-sg,0,0),.030),('output through hole obstructed',side)
 assert not hits(q,pt(d,sg*15,8,0),(-sg,0,0),.006),('counterbore absent',side)
 assert hits(q,pt(d,sg*15,8,0),(-sg,0,0),.014),('counterbore floor absent',side)
 assert not hits(q,pt(d,-sg*15,8,0),(sg,0,0),.015),('gear cavity closed',side)
 assert hits(q,pt(d,-sg*15,8,0),(sg,0,0),.030),('gear cavity outer wall absent',side)
 # Photo-backed new details: verify real sheave bore, groove vs flange
 # radius, independent drum cavity and both cable exit openings.
 for key,d in zip(('upper','lower'),D['pulleys']):
  q=load('cable-pulley-'+side+'-'+key)
  assert not hits(q,pt(d,sg*14),(-sg,0,0),.028),('cable pulley bore blocked',side,key)
  g=hits(q,pt(d,0,0,14),(0,0,-1),.010)
  f=hits(q,pt(d,sg*2.2,0,14),(0,0,-1),.010)
  assert g and f,('groove or flange missing',side,key)
  gd=(g[0][1]-C@Vector(pt(d,0,0,14))).length
  fd=(f[0][1]-C@Vector(pt(d,sg*2.2,0,14))).length
  assert .0053<gd<.0062 and .0031<fd<.004,('incorrect separate groove radii',side,key,gd,fd)
  q=load('pulley-fork-'+key+'-'+side)
  assert not hits(q,pt(d,sg*18),(-sg,0,0),.036),('fork axle hole blocked',side,key)
 d=D['drum'];q=load('drum-spool-'+side)
 assert not hits(q,pt(d,sg*15),(-sg,0,0),.030),('drum centre bore obstructed',side)
 for x in (-1.6,2.0):
  g=hits(q,pt(d,sg*x,0,19),(0,0,-1),.010)
  assert g and .0050<(g[0][1]-C@Vector(pt(d,sg*x,0,19))).length<.0062,('drum groove absent',side,x)
 q=load('drum-shell-'+side)
 assert not hits(q,pt(d,sg*12),(-sg,0,0),.024),('annular drum cavity absent',side)
 for x,y in [(-1.5,14.8),(2.0,-14.8)]:
  assert not hits(q,pt(d,sg*x,y,0),(0,0,1),.030),('cable port blocked',side,x)
 assert hits(q,pt(d,0,0,0),(0,0,1),.025),('drum casing sidewall absent',side)
 for key,path in zip(('upper','lower'),D['sheaths']):
  a,b=map(Vector,path[:2]);p=(a+b)*.0005;d=(b-a).normalized();n=Vector((0,d.z,-d.y)).normalized()
  q=load('sheath-'+key+'-'+side)
  g=hits(q,p,n,.004)
  assert g and .0010<(g[0][1]-C@p).length<.0015,('hollow cable jacket lumen absent',side,key,g)
 d=Vector(D['motorCan'])*.001;ang=D['motorAngle'];a=Vector((0,math.cos(ang),math.sin(ang)))
 q=load('motor-can-'+side)
 assert not hits(q,d+a*.018,-a,.025),('motor can cavity blocked',side)
 assert hits(q,d+a*.018,-a,.04),('motor can bottom missing',side)
 assert hits(q,d,(sg,0,0),.018),('motor can side wall missing',side)
 # Verify separately rendered motor interior, using the actual tilted
 # axis rather than a world-axis approximation. The 8/32 teeth and coil
 # counts are modeled estimates, not manufacturer measurements.
 frame=Matrix.Rotation(ang,3,'X')
 def mp(t,x=0,z=0):return d+frame@Vector((x*.001,t*.001,z*.001))
 q=load('armature-core-'+side);center=mp(-2);axis=frame@Vector((0,1,0))
 assert not hits(q,center+axis*.010,-axis,.020),('armature bore absent',side)
 for k in range(8):
  for offset,lo,hi in [(0,.0025,.0031),(.5,.00095,.00145)]:
   theta=2*math.pi*(k+offset)/8;v=frame@Vector((math.cos(theta),0,math.sin(theta)));p=center+v*.0085
   g=hits(q,p,-v,.0045)
   assert g and lo<(g[0][1]-C@p).length<hi,('armature slot or tooth missing',side,k,offset,g)
 for j,sign in [(1,1),(2,-1)]:
  q=load('stator-magnet-'+side+'-'+str(j));p=mp(-2.1);v=Vector((sign,0,0));g=hits(q,p,v,.012)
  assert g and .0083<(g[0][1]-C@p).length<.0089,('stator arc material absent',side,j)
 for j,sign in [(1,-1),(2,1)]:
  q=load('brush-guide-'+side+'-'+str(j));p=Vector(inst['brush-guide-'+side+'-'+str(j)]['position'])
  assert not hits(q,p+Vector((.004,0,0)),(-1,0,0),.008),('brush guide channel obstructed',side,j)
 q=load('worm-'+side);center=mp(45.2)
 assert not hits(q,center+axis*.015,-axis,.030),('worm bore blocked',side)
 # More than one radial phase of true helical ridge protrudes beyond root.
 distances=[]
 for j in range(48):
  t=45.2;theta=2*math.pi*j/48;v=frame@Vector((math.cos(theta),0,math.sin(theta)));p=mp(t)+v*.0045
  g=hits(q,p,-v,.0031)
  if g:distances.append(min((hit[1]-C@p).length for hit in g))
 assert distances and min(distances)<.0022,('worm ridge absent',side,distances)
 q=load('reduction-wheel-'+side);center=Vector(D['gearCenter'])*.001
 assert not hits(q,center+Vector((.012,0,0)),(-1,0,0),.024),('wheel bore blocked',side)
 for k in range(32):
  for offset,lo,hi in [(0,.00245,.0031),(.5,.00110,.00165)]:
   theta=2*math.pi*(k+offset)/32;v=Vector((0,math.cos(theta),math.sin(theta)));p=center+v*.012
   g=hits(q,p,-v,.004)
   assert g and lo<(g[0][1]-C@p).length<hi,('reduction tooth or valley absent',side,k,offset,g)
for name in inst:
 q=load(name);assert all(len(o.data.polygons)>0 and all(math.isfinite(k) for v in o.data.vertices for k in v.co) for o,M in q),name
print('BODY_SLIDE_REGULATOR_GEOMETRY_PASS: actual C-guide opening, roller and carrier bores, existing panel holes, motor bearing and case cavity, both sides; pulley bores and groove flanges, drum grooves and exit slots, jacket lumen and motor can cavity; actual armature slots, magnet arcs, brush guides, helical worm, 32 wheel teeth and output bore')
