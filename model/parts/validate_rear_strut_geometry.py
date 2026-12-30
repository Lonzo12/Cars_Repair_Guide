"""Ray checks on educational rear shock components, not OEM dimensions."""
from pathlib import Path
import bpy,math
from mathutils import Vector
P=Path(__file__).resolve().parent;AS=P.parent.parent/'public'/'parts'/'raum-5efe'
def load(n):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(AS/('rear-strut-'+n+'.glb')))
 return [o for o in bpy.context.scene.objects if o.type=='MESH']
def hits(objs,p,d=(0,0,1),limit=9999):
 a=Vector(p)*.001;u=Vector(d).normalized();out=[]
 for o in objs:
  inv=o.matrix_world.inverted();hit,c,_,_=o.ray_cast(inv@a,(inv.to_3x3()@u).normalized())
  if hit:
   w=o.matrix_world@c
   if (w-a).length*1000<limit:out.append((o.name,tuple(w*1000)))
 return sorted(out,key=lambda r:sum((x-y)**2 for x,y in zip(p,r[1])))
q=load('shell')
assert not hits(q,(-25,0,0),(1,0,0),50),'lower eye obstructed'
h=hits(q,(0,0,265),(0,0,-1));assert h and 25<h[0][1][2]<40,('open shell and closed floor',h)
for n in ('lower-eye-bushing','working-tube','piston','piston-band','piston-shim','piston-nut','base-valve','base-shim','base-retainer','rod-guide','rod-seal','rod-retainer','coil-spring','lower-insulator','bumper-boot','support-rubber','upper-insulator','cushion-retainer','lower-nut','mount-nut','stem-nut'):
 assert not hits(load(n),(0,0,-60)),n
q=load('piston')
for j in range(6):
 a=j*math.tau/6;assert not hits(q,(10.2*math.cos(a),10.2*math.sin(a),-20)),j
q=load('support-shell')
for x in (-42,42):
 # upper support plate has actual stud holes. Lower spring dish may overlap
 # this ray in the axial direction but must not block plate thickness.
 plate=[o for o in q if 'integral_oval_body_mounting_flange' in o.name];assert len(plate)==1
 assert not hits(plate,(x,0,0)),x
print('REAR_STRUT_GEOMETRY_PASS: hollow damper, open lower eye, working tube, valve and guide bores, coil/bumper/support and mount holes')
