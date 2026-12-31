"""Check genuine visual openings. This is not shock/strut fit validation."""
from pathlib import Path
import bpy,math
from mathutils import Vector
P=Path(__file__).resolve().parent;AS=P.parent.parent/'public'/'parts'/'raum-5efe'
def load(n):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(AS/('front-strut-'+n+'.glb')))
 return [o for o in bpy.context.scene.objects if o.type=='MESH']
def hits(objs,p,d=(0,0,1),limit=9999):
 a=Vector(p)*.001;u=Vector(d).normalized();out=[]
 for o in objs:
  inv=o.matrix_world.inverted();hit,c,_,_=o.ray_cast(inv@a,(inv.to_3x3()@u).normalized())
  if hit:
   w=o.matrix_world@c
   if (w-a).length*1000<limit:out.append(tuple(w*1000))
 return sorted(out,key=lambda w:sum((x-y)**2 for x,y in zip(p,w)))
for side in ('lh','rh'):
 q=load('shell-'+side);ear=[o for o in q if 'integral_clevis_ear' in o.name]
 assert len(ear)==2
 for z in (63,84):assert not hits(ear,(25,0,z),(-1,0,0)),(side,z)
 assert hits(ear,(25,10,74),(-1,0,0))
 def p(z):return (-125-z*math.sin(.06),0,100+z*math.cos(.06))
 d=(math.sin(.06),0,-math.cos(.06))
 h=hits(q,p(292),d);assert h and h[0][2]<120,(side,h)
for n in ('working-cylinder','piston','piston-shim','base-shim','base-valve','rod-guide','rod-seal','spring-lower-insulator','spring-upper-insulator','spring-upper-seat','bump-stop','dust-bellows','coil-spring','top-bearing-outer','top-bearing-inner'):
 assert not hits(load(n),(0,0,-80)),n
q=load('piston')
for j in range(8):
 a=j*math.tau/8;assert not hits(q,(11*math.cos(a),11*math.sin(a),-20)),j
q=load('top-mount-shell')
for j in range(3):
 a=j*math.tau/3;assert not hits(q,(50*math.cos(a),50*math.sin(a),-20)),j
assert hits(q,(42,0,-20))
print('FRONT_STRUT_GEOMETRY_PASS: actual clevis bores, hollow angled strut shell, open working tube and piston, coil/insulators, top support stud bores')
