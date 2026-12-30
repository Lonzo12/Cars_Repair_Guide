"""Check physically open visual geometry, not production tolerances."""
import bpy,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent/'public'/'parts'/'raum-5efe'
def load(name,clear=True):
 if clear:bpy.ops.wm.read_factory_settings(use_empty=True)
 before=set(bpy.context.scene.objects)
 bpy.ops.import_scene.gltf(filepath=str(P/('ac-'+name+'.glb')))
 return [o for o in bpy.context.scene.objects if o not in before and o.type=='MESH']
def hit(o,a,d):
 inv=o.matrix_world.inverted();ok,pt,_,_=o.ray_cast(inv@Vector(a),(inv.to_3x3()@Vector(d)).normalized())
 return ok,o.matrix_world@pt if ok else None
def clear_ray(objs,a,d,name):
 assert all(not hit(o,a,d)[0] for o in objs),(name,[o.name for o in objs if hit(o,a,d)[0]])
def one(objs,name):return next(o for o in objs if o.name.startswith(name))
r=load('clutch-rotor');rotor=one(r,'ac.clutch_rotor')
for x in [-.00534,-.00178,.00178,.00534]:
 ok,p=hit(rotor,(x,0,.08),(0,0,-1));assert ok and abs(p.z-.052)<.00015,(x,p)
for x in [-.00712,-.00356,0,.00356,.00712]:
 ok,p=hit(rotor,(x,0,.08),(0,0,-1));assert ok and abs(p.z-.055)<.00015,(x,p)
clear_ray(r,(-.03,0,0),(1,0,0),'rotor bearing bore')
ok,p=hit(rotor,(-.03,.040,0),(1,0,0));assert ok and .0055<p.x<.0065,('clutch cup not hollow',p)
for name in ['bearing-outer','bearing-inner','bearing-shield','stator-bobbin','stator-coil','clutch-hub','clutch-friction-disc','clutch-shim','housing-gasket','shaft-seal','needle-inner','needle-outer','anti-rotation-ring']:
 objs=load(name);clear_ray(objs,(-.20,0,0),(1,0,0),name+' axial bore')
for name in ['snap-bearing','snap-stator']:
 objs=load(name);clear_ray(objs,(0,0,0),(0,1,0),name+' open split')
cage=load('bearing-cage')
for j in range(10):
 a=2*math.pi*j/10;clear_ray(cage,(0,0,0),(0,math.cos(a),math.sin(a)),f'clutch bearing cage window {j}')
cage=load('needle-cage')
for j in range(12):
 a=2*math.pi*j/12;clear_ray(cage,(-.012,.00945*math.cos(a),.00945*math.sin(a)),(1,0,0),f'needle cage window {j}')
stator=load('stator-case')
ok,p=hit(one(stator,'ac.stator.open_annular_cup'),(.02,.037,0),(-1,0,0));assert ok and abs(p.x+.011)<.0003
f=load('front-housing');clear_ray(f,(-.18,0,0),(1,0,0),'front shaft bore')
for y,z in [(50,38),(-50,38),(50,-38),(-50,-38)]:
 clear_ray(f,(-.18,y/1000,z/1000),(1,0,0),f'front ear {y,z}')
rear=load('rear-cover')
for d in [(0,1,0),(0,0,1)]:
 clear_ray(rear,(-.1325,0,0),d,'rear-cover open radial channel')
for y,z in [(50,38),(-50,38),(50,-38),(-50,-38)]:
 clear_ray(rear,(-.18,y/1000,z/1000),(1,0,0),f'rear ear {y,z}')
bracket=load('mount-bracket')
for y,z in [(-50,-38),(50,-38),(50,38),(-96,-19),(-96,19),(-66,-19),(-66,19)]:
 clear_ray(bracket,(-.19,y/1000,z/1000),(1,0,0),f'bracket open bore {y,z}')
s=load('fixed-scroll')
clear_ray(s,(-.15,0,0),(1,0,0),'central discharge opening')
fixed=one(s,'ac.scroll.fixed_open_wrap')
s2=load('orbiting-scroll',False);moving=one(s2,'ac.scroll.orbiting_open_wrap')
def bvh(o):
 verts=[o.matrix_world@v.co for v in o.data.vertices]
 faces=[tuple(p.vertices) for p in o.data.polygons]
 return BVHTree.FromPolygons(verts,faces)
assert not bvh(fixed).overlap(bvh(moving)), 'visual scroll wraps intersect'
shaft=load('crankshaft')
ok,p=hit(one(shaft,'ac.crankshaft.main_shaft'),(.04,0,0),(-1,0,0));assert ok and p.x<.005,'clutch setting blind bore blocked'
print('AC_GEOMETRY_QA_PASS: four PK grooves, open cup, ring and shaft bores, cage windows, cast lugs, ports, bracket holes and nonintersecting visual scroll wraps',flush=True)
