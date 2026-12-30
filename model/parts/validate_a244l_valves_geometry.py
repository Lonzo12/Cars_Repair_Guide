"""Mesh-level shape and open-port checks, not a hydraulic simulation."""
from pathlib import Path
import bpy,math,sys
from mathutils import Vector
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P));from a244l_valve_datum import SPOOLS,SPRINGS,SLEEVES,TUBES
AS=P.parent.parent/'public'/'parts'/'raum-5efe'
def load(n):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(AS/('a244l-valve-'+n+'.glb')))
 return [o for o in bpy.context.scene.objects if o.type=='MESH']
def hits(objs,p,d=(1,0,0)):
 o=Vector([v*.001 for v in p]);u=Vector(d).normalized();q=[]
 for ob in objs:
  inv=ob.matrix_world.inverted();hit,loc,_,_=ob.ray_cast(inv@o,(inv.to_3x3()@u).normalized())
  if hit:q.append(tuple((ob.matrix_world@loc)*1000))
 return sorted(q,key=lambda v:sum((v[k]-p[k])**2 for k in range(3)))
def dims(o):
 v=[ob.matrix_world@Vector(c) for ob in o for c in ob.bound_box]
 return [1000*(max(x[k] for x in v)-min(x[k] for x in v)) for k in range(3)]
for n,_,__,___,L,R,k in SPOOLS:
 o=load(n);d=dims(o);assert abs(d[0]-L)<.08 and abs(d[1]-2*R)<.08,(n,d)
 assert hits(o,(-L,1,0)) and not hits(o,(-L,R+.5,0)),n
for n,_,__,___,L,r,t in SPRINGS:
 o=load('spring-'+n);assert not hits(o,(-L,0,0)) and hits(o,(-L,r,0)),n
for n,_,__,___,ro,ri,L in SLEEVES:
 o=load('sleeve-'+n);assert not hits(o,(-L,0,0)) and not hits(o,(-L,ri-.2,0)),n
 assert not hits(o,(-L*.22,-15,0),(0,1,0)),n
 assert hits(o,(-L,(ro+ri)/2,0)),n
for n,_,__,___,pts in TUBES:
 o=load('tube-'+n)
 for p,q in [(pts[0],pts[1]),(pts[-1],pts[-2])]:
  d=(Vector(q)-Vector(p)).normalized();start=Vector(p)-3*d;h=hits(o,start,d)
  assert not h or (Vector(h[0])-start).length>5.5,(n,h)
ball=load('check-ball');assert all(abs(x-5.2)<.04 for x in dims(ball))
for n,r in [('solenoid-shell',5.6),('solenoid-core',3.6),('solenoid-nozzle',1.9),('solenoid-o-ring',3)]:
 o=load(n);assert not hits(o,(-60,0,0)) and not hits(o,(-60,r,0)),n
print('A244L_VALVES_GEOMETRY_PASS: 24 stepped spools, 16 open coils, 4 bored sleeves, 9 hollow tubes, check ball and solenoid bore')
