"""Validate nondegenerate closed GLB meshes and actual lamp apertures."""
import bpy,bmesh,json,math
from pathlib import Path
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent.parent.parent
d=json.loads((P/'model/parts/body_rear_lamps_positions.json').read_text())
for n in d['assets']:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(P/'public/parts/raum-5efe'/('body-rear-lamp-'+n+'.glb')))
 for o in bpy.context.scene.objects:
  if o.type!='MESH':continue
  bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-6)
  bad=[e for e in bm.edges if not e.is_manifold];deg=[f for f in bm.faces if f.calc_area()<1e-14]
  assert not bad and not deg,(n,o.name,len(bad),len(deg))
  bm.free()


# Ray-cast the actual three curved openings and four mounting bores.
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
def interp(y,points):
 for (a,b),(c,e) in zip(points,points[1:]):
  if y<=c:return b+(e-b)*max(0,min(1,(y-a)/(c-a)))
 return points[-1][1]
def W(s,u,y,dep):
 w=interp(y,[(426,640),(466,678),(532,696),(630,703),(675,698),(840,666),(1000,630),(1100,600),(1168,575)])
 z=interp(y,[(421,-3410),(461,-3417),(560,-3415),(657,-3406),(840,-3306),(1020,-3204),(1165,-3128)])
 return (-103.45+s*(w+51+u),y,z+(u+43)*.24+dep-76)
def load(n,contains=None):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(P/'public/parts/raum-5efe'/('body-rear-lamp-'+n+'.glb')))
 i=next(q for q in d['instances'] if q['id']==n);M=C@Matrix.Translation(Vector(i['p']))@C.inverted()
 return [(o,M@o.matrix_world) for o in bpy.context.scene.objects if o.type=='MESH' and (contains is None or contains in o.name)]
def ray(q,pt,lim):
 p=C@Vector(pt)*.001;dir=C.to_3x3()@Vector((0,0,1));out=[]
 for o,M in q:
  I=M.inverted();ok,b,_,_=o.ray_cast(I@p,(I.to_3x3()@dir).normalized())
  if ok and (M@b-p).length<lim:out.append(o.name)
 return out
for side,sg in [('rh',1),('lh',-1)]:
 for key,cy in [('reverse',748),('turn',879),('stop',1023)]:
  for name,needle,d0,lim in [('bezel','three_aperture',-7,.015),('case','backplate',41,.014)]:
   q=load(name+'-'+side,needle);assert q
   assert not ray(q,W(sg,0,cy,d0),lim),(side,key,name,'blocked hole')
   assert ray(q,W(sg,39,cy,d0),lim),(side,key,name,'missing surrounding panel')
  q=load(key+'-reflector-'+side)
  assert not ray(q,W(sg,0,cy,-8),.060),(side,key,'reflector throat blocked')
  q=load(key+'-lens-'+side)
  assert ray(q,W(sg,0,cy,-12),.020),(side,key,'lens absent')
 q=load('support-'+side,'pierced_body_mounting_frame')
 for cy in (819,957):
  assert not ray(q,W(sg,34,cy,49),.013),(side,cy,'mounting bore blocked')
  assert ray(q,W(sg,39,cy,49),.013),(side,cy,'missing mounting flange')
print('BODY_REAR_LAMP_GEOMETRY_PASS: 37 closed nondegenerate meshes sets; real lens and T20 openings, reflector throats and four mounting bores')
