"""Validate nondegenerate closed GLB meshes and actual lamp apertures."""
import bpy,bmesh,json,math
from pathlib import Path
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent.parent.parent
d=json.loads((P/'model/parts/body_rear_bumper_positions.json').read_text())
for n in d['assets']:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(P/'public/parts/raum-5efe'/('body-rear-bumper-'+n+'.glb')))
 for o in bpy.context.scene.objects:
  if o.type!='MESH':continue
  bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-6)
  bad=[e for e in bm.edges if not e.is_manifold];deg=[f for f in bm.faces if f.calc_area()<1e-14]
  assert not bad and not deg,(n,o.name,len(bad),len(deg))
  bm.free()



C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
def load(asset,id=None,needle=None):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(P/'public/parts/raum-5efe'/('body-rear-bumper-'+asset+'.glb')))
 if id is None:id=asset
 i=next(q for q in d['instances'] if q['id']==id);x,y,z=i['r'];T=Matrix.Translation(Vector(i['p']))@Matrix.Rotation(x,4,'X')@Matrix.Rotation(y,4,'Y')@Matrix.Rotation(z,4,'Z')
 M=C@T@C.inverted()
 return [(o,M@o.matrix_world) for o in bpy.context.scene.objects if o.type=='MESH' and (needle is None or needle in o.name)]
def ray(q,p,direction,limit):
 p=C@Vector(p)*.001;dr=C.to_3x3()@Vector(direction).normalized();out=[]
 for o,M in q:
  I=M.inverted();ok,b,_,_=o.ray_cast(I@p,(I.to_3x3()@dr).normalized())
  if ok and (M@b-p).length<limit:out.append(o.name)
 return out
CX=-103.45
q=load('lower-cover',needle='lower_curved_wrap')
# A genuine open slot at each side, surrounding cover remains intact.
for sg in (-1,1):
 x=CX+sg*535
 assert not ray(q,(x,270,-3600),(0,0,1),.16),(sg,'reflector aperture blocked')
 for yy in (242,291):assert ray(q,(x,yy,-3600),(0,0,1),.16),(sg,yy,'surrounding bumper surface absent')
for side,sg in [('rh',1),('lh',-1)]:
 q=load('reflector-lens-'+side)
 assert ray(q,(CX+sg*535,270,-3600),(0,0,1),.16),(side,'red reflector missing')
 # Check genuine screw opening of the rear-reflector receiving lug.
 x=next(v[1] for v in d['reflectorSites'] if v[0]==side);y=next(v[2] for v in d['reflectorSites'] if v[0]==side);z=next(v[3] for v in d['reflectorSites'] if v[0]==side)
 q=load('reflector-case-'+side,needle='integral_mount_lug')
 assert not ray(q,(x,y,z-10),(0,0,1),.023),(side,'reflector lug bore blocked')
 assert ray(q,(x+5,y,z-10),(0,0,1),.023),(side,'reflector lug missing')
for j,(x,y,z) in enumerate(d['jointSites'],1):
 for c in ('upper','lower'):
  q=load(c+'-cover',needle=c+'_join_tab_'+str(j))
  assert q and not ray(q,(x,y-15,z),(0,1,0),.035),(c,j,'mounting hole blocked')
  assert ray(q,(x+6,y-15,z),(0,1,0),.035),(c,j,'mounting tab missing')
for kind,id in [('moulding-washer','moulding-washer-1'),('moulding-nut','moulding-nut-1')]:
 q=load(kind,id);i=next(q for q in d['instances'] if q['id']==id);x,y,z=[v*1000 for v in i['p']]
 assert not ray(q,(x,y-5,z),(0,1,0),.020),(kind,'centre closed')
 assert ray(q,(x+4,y-5,z),(0,1,0),.020),(kind,'annulus missing')
for probe in d['sideHoleProbes']:
 side=probe['side'];p=Vector(probe['p']);axis=Vector(probe['axis']).normalized()
 q=load('side-support-'+side,needle='rear_bumper.side_support_'+side)
 assert q and not ray(q,p-axis*15,axis,.035),(side,'side support hole blocked')
 assert ray(q,p-axis*15+Vector((0,5.5,0)),axis,.035),(side,'side support plate absent')
print('BODY_REAR_BUMPER_GEOMETRY_PASS: 22 nondegenerate manifold asset sets; true reflector apertures, screw and cover tab bores, side-support bores and open washer/nut')
