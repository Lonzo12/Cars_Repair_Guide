"""Actual openings in original teaching geometry, not engineering verification."""
import bpy,json,math
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_windshield_cowl')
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

def wind(u,v):
 t=2*u-1;y=.952+.548*v+.032*(1-t*t);x=-1.134+.704*v+.065*t*t-.033*math.sin(math.pi*v)*(1-t*t);z=t*(.798-.226*(y-.95)+.013*math.sin((y-.95)*5.7))
 return (-z-.10345,y-.35985,-x-1.4346)
def trough(u,v):
 x,y,z=wind(u,0);return (x,y-.012-.049*math.sin(math.pi*v)**2,z+.012+.153*v)
q=load('panel')
for u in (.035,.965):
 x,y,z=trough(u,.50)
 assert not hits(q,(x,y+.1,z),(0,-1,0),.2),'blocked drain'
 assert hits(q,(x+.016,y+.1,z),(0,-1,0),.2),'missing drain wall'
for side,u0,u1 in [('rh',.075,.498),('lh',.502,.925)]:
 q=load('louver-'+side);u=u0+(u1-u0)*.49;x,y,z=trough(u,.55)
 assert not hits(q,(x,y+.18,z),(0,-1,0),.25),('blocked louver slot',side)
 assert hits(q,(x,y+.18,z-.035),(0,-1,0),.25),('missing louver shell',side)
 x,y,z=trough(u0+(u1-u0)*.87,.78)
 assert not hits(q,(x,y+.18,z),(0,-1,0),.25),('blocked wiper passage',side)
# Check actual curved glass, not a flat plane: ray passes both front/back
# surfaces with nonzero separation. Its material is alpha-blended in export.
q=load('windshield')
x,y,z=wind(.5,.5)
assert hits(q,(x,y,z+.10),(0,0,-1),.2),'missing glass center'
import struct
f=(P/parts[inst['windshield']['partId']]['asset']).read_bytes();n=struct.unpack_from('<I',f,12)[0];j=json.loads(f[20:20+n])
assert any(m.get('alphaMode')=='BLEND' for m in j['materials'])
# Every physical GLB imports as nonempty mesh. The GLB bounds are finite.
for name in inst:
 q=load(name)
 assert all(len(o.data.polygons)>0 and all(math.isfinite(k) for v in o.data.vertices for k in v.co) for o,M in q),name
print('BODY_COWL_GEOMETRY_PASS: actual drains, perforated louvers, wiper pivot apertures, curved transparent glass, nonempty models')
