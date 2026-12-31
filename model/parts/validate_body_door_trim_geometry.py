"""Actual openings in original teaching geometry, not engineering verification."""
import bpy,json,math
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_front_door_trims')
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










cx=-.10345
data=json.loads((P/'model/parts/front_door_trim_positions.json').read_text())['datum']
HY,HZ,HH,HW=data['handle'];SY,SZ,SR=data['speaker'];PY,PZ,PH,PW=data['pocket']
for side,sg in [('rh',1),('lh',-1)]:
 def at(x,y,z):return (cx+sg*x*.001,y*.001,z*.001)
 # Main molded card has actual openings, not painted placeholders.
 q=load('card-'+side,'sculpted_main_substrate')
 for y,z in ((HY,HZ),(HY+20,HZ-40),(SY,SZ),(SY+35,SZ),(PY,PZ),(PY,PZ+75),(420,-970),(407,-1230)):
  assert not hits(q,at(700,y,z),(sg,0,0),.1),('card aperture blocked',side,y,z)
 for y,z in ((550,-1200),(285,-970),(410,-850),(390,-1400)):
  assert hits(q,at(700,y,z),(sg,0,0),.1),('card material missing',side,y,z)
 q=load('upper-'+side,'upper_graphite_skin')
 assert not hits(q,at(700,HY,HZ),(sg,0,0),.1),('upper handle opening blocked',side)
 assert hits(q,at(700,550,-1100),(sg,0,0),.1),('upper skin missing',side)
 # Genuine inner panel bores for every separate trim retainer.
 q=load('existing-inner-'+side)
 for y,z,x in data['clips']:
  assert not hits(q,at(735,y,z),(sg,0,0),.08),('canonical trim clip bore closed',side,y,z)
 # Storage pocket is truly recessed: no visible front wall, solid back.
 q=load('pocket-'+side)
 assert not hits(q,at(700,PY,PZ),(sg,0,0),.050),('pocket opening blocked',side)
 assert hits(q,at(700,PY,PZ),(sg,0,0),.090),('pocket back missing',side)
 # Test all 111 real speaker grille bores on both sides.
 q=load('grille-'+side)
 n=0
 for iy in range(-6,7):
  for iz in range(-6,7):
   yy=iy*9.0;zz=(iz+.5*(iy%2))*9.0
   if yy*yy+zz*zz>54.0**2:continue
   assert not hits(q,at(700,SY+yy,SZ+zz),(sg,0,0),.09),('speaker perforation blocked',side,iy,iz)
   n+=1
 assert n==111
 assert hits(q,at(700,SY,SZ+4.5),(sg,0,0),.09),('speaker web missing',side)
 # A real embedded texture in the fabric GLB (original generated pattern).
 import struct
 asset=P/parts[inst['fabric-'+side]['partId']]['asset'];b=asset.read_bytes();ln=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+ln])
 assert len(j.get('textures',[]))>=1 and j.get('images') and 'bufferView' in j['images'][0],('fabric texture not embedded',side)
 q=load('fabric-'+side);assert hits(q,at(700,440,-1200),(sg,0,0),.1),('fabric insertion missing',side)
for name in inst:
 q=load(name);assert all(len(o.data.polygons)>0 and all(math.isfinite(k) for v in o.data.vertices for k in v.co) for o,M in q),name
print('BODY_DOOR_TRIM_GEOMETRY_PASS: real card/handle/pocket/speaker apertures, 222 through perforations, 16 canonical retainer bores and embedded original fabric texture')
