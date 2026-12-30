"""Test actual openings of cast shells, sump and differential component meshes."""
from pathlib import Path
import bpy, math
from mathutils import Vector
from math import pi,sin,cos
P=Path(__file__).resolve().parent;AS=P.parent.parent/'public'/'parts'/'raum-5efe'
def load(n):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(AS/('a244l-'+n+'.glb')))
 return [o for o in bpy.context.scene.objects if o.type=='MESH']
def hits(objs,p,d):
 o=Vector([v*.001 for v in p]);u=Vector(d).normalized();q=[]
 for obj in objs:
  inv=obj.matrix_world.inverted();hit,loc,_,_=obj.ray_cast(inv@o,(inv.to_3x3()@u).normalized())
  if hit:q.append(tuple(1000*x for x in (obj.matrix_world@loc)))
 return sorted(q,key=lambda v:sum((v[i]-p[i])**2 for i in range(3)))
def no(objs,p,d):return not hits(objs,p,d)
def check_bore(name,r):
 o=load(name);assert no(o,(-500,0,0),(1,0,0)),name
 assert no(o,(-500,r,0),(1,0,0)),name
 return o
bell=load('bellhousing')
assert no(bell,(10,0,0),(-1,0,0)) and no(bell,(10,155,-46),(-1,0,0))
assert no(bell,(8,-145,20),(-1,0,0)) or hits(bell,(8,-145,20),(-1,0,0))[0][0]<-30
case=load('case-body')
assert no(case,(-140,0,0),(-1,0,0))
assert no(case,(-140,155,-46),(-1,0,0))
# Open underside: ray from within sump opening at Z=-150 toward main
# cavity encounters no false closing plane below the internal chamber.
h=hits(case,(-275,0,-150),(0,0,1));assert not h or h[0][2]>-72,h
pan=load('case-oil-pan');h=hits(pan,(-275,30,-100),(0,0,-1))
assert h and -159<h[0][2]<-155,h
assert no(pan,(-337,61,-100),(0,0,-1))
g=load('case-pan-gasket');assert no(g,(-275,30,-100),(0,0,-1))
assert hits(g,(-275,-82,-100),(0,0,-1))
ca=check_bore('diff-carrier',12)
assert no(ca,(0,70,0),(0,-1,0)) and no(ca,(0,0,70),(0,0,-1))
rg=check_bore('diff-ring-gear',39)
for j in range(8):
 a=pi/8+2*pi*j/8
 assert no(rg,(-40,52*cos(a),52*sin(a)),(1,0,0)),j
for n,r in [('diff-side-gear',10),('diff-spider-gear',6),('diff-bearing-cup',27),('diff-bearing-cone',18),('case-axle-seal',16),('diff-pinion-bearing-cup',19),('diff-pinion-bearing-cone',14)]:check_bore(n,r)
print('A244L_CASE_GEOMETRY_PASS: cast chambers, sump opening/drain, cage windows, gear holes and bearing/seal bores')
