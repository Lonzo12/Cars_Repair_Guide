"""Validate nondegenerate closed GLB meshes and actual lamp apertures."""
import bpy,bmesh,json,math
from pathlib import Path
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent.parent.parent
d=json.loads((P/'model/parts/body_back_garnish_positions.json').read_text())
for n in d['assets']:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(P/'public/parts/raum-5efe'/('body-back-garnish-'+n+'.glb')))
 for o in bpy.context.scene.objects:
  if o.type!='MESH':continue
  bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-6)
  bad=[e for e in bm.edges if not e.is_manifold];deg=[f for f in bm.faces if f.calc_area()<1e-14]
  assert not bad and not deg,(n,o.name,len(bad),len(deg))
  bm.free()




# Cast through precise apertures in the actual exported mesh, not just
# nominal dimensions in the generator.
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
def load(asset,id,needle=None):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(P/'public/parts/raum-5efe'/('body-back-garnish-'+asset+'.glb')))
 i=next(q for q in d['instances'] if q['id']==id);x,y,z=i['r'];T=Matrix.Translation(Vector(i['p']))@Matrix.Rotation(x,4,'X')@Matrix.Rotation(y,4,'Y')@Matrix.Rotation(z,4,'Z')
 M=C@T@C.inverted();return [(o,M@o.matrix_world) for o in bpy.context.scene.objects if o.type=='MESH' and (needle is None or needle in o.name)]
def ray(q,p,dr,limit):
 v=C@Vector(p)*.001;dr=C.to_3x3()@Vector(dr).normalized();out=[]
 for o,M in q:
  I=M.inverted();ok,b,_,_=o.ray_cast(I@v,(I.to_3x3()@dr).normalized())
  if ok and (M@b-v).length<limit:out.append(o.name)
 return out
for lp in d['lightData']:
 side=lp['side'];x,y,z=lp['p'];p=(x,y,z-8.5)
 for key,needle,testX in [('lamp-housing','socket_bearing_frame',8.0),('lamp-reflector','chromed_inner_reflector',7.5),('lamp-socket','open_twist_neck',6.7)]:
  q=load(key,key+'-'+side,needle);assert q
  pt=(x,y,z-8.5-29);assert not ray(q,pt,(0,0,1),.046),(side,key,'closed axial passage')
  assert ray(q,(x+testX,y,pt[2]),(0,0,1),.046),(side,key,'missing surrounding material')
 q=load('lamp-lens','lamp-lens-'+side,'clear_prismatic_downward_lens')
 assert ray(q,(x,y-3.4,z-8.5-35),(0,0,1),.027),(side,'missing clear light surface')
 q=load('lamp-gasket-'+side,'lamp-gasket-'+side)
 assert not ray(q,(x,y,z-50),(0,0,1),.085),(side,'gasket blocks opening')
 assert ray(q,(x+22.4,y,z-50),(0,0,1),.085),(side,'gasket absent')
# Existing canonical door panel retains the original two real openings.
bpy.ops.wm.read_factory_settings(use_empty=True)
parts={e['id']:e for e in json.loads((P/'model/parts/parts.json').read_text())['parts']}
car=next(a for a in json.loads((P/'model/parts/vehicle_layouts.json').read_text())['assemblies'] if a['id']=='vehicle_systems')
i=next(i for g in car['groups'] for i in g['instances'] if i['id']=='body-back-door/outer-panel')
bpy.ops.import_scene.gltf(filepath=str(P/parts[i['partId']]['asset']))
M=C@Matrix.Translation(Vector(i['position']))@C.inverted()
q=[(o,M@o.matrix_world) for o in bpy.context.scene.objects if o.type=='MESH' and 'stamped_outer_skin' in o.name]
for lp in d['lightData']:
 x,y,z=lp['p'];assert not ray(q,(x,y,z-50),(0,0,1),.085),('body lamp aperture blocked',lp)
 assert ray(q,(x+26,y,z-50),(0,0,1),.085),('missing body panel',lp)
for j,x,y,z,start,end in d['hardwareDatum']:
 q=load('garnish','garnish','mount_tower_'+str(j))
 assert q and not ray(q,(x,y,start-5),(0,0,1),(z-start+15)/1000),(j,'closed tower bore')
 assert ray(q,(x+5.1,y,start-5),(0,0,1),(z-start+15)/1000),(j,'missing molded tower')
print('BODY_BACK_GARNISH_GEOMETRY_PASS: closed manifold meshes, actual lamp/socket/door openings, real mounting tower and seal bores')
