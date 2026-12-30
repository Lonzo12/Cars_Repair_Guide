"""Validate visual openings and matched illustrative rotor/vanes, not fit/spec."""
import bpy,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent.parent.parent/'public'/'parts'/'raum-5efe'
def load(name,clear=True):
 if clear:bpy.ops.wm.read_factory_settings(use_empty=True)
 before=set(bpy.context.scene.objects)
 bpy.ops.import_scene.gltf(filepath=str(P/('ps-'+name+'.glb')))
 return [o for o in bpy.context.scene.objects if o not in before and o.type=='MESH']
def hit(o,a,d):
 inv=o.matrix_world.inverted();ok,pt,_,_=o.ray_cast(inv@Vector(a),(inv.to_3x3()@Vector(d)).normalized())
 return ok,o.matrix_world@pt if ok else None
def clear_ray(objs,a,d,name):
 bad=[o.name for o in objs if hit(o,a,d)[0]];assert not bad,(name,bad)
def bounds(o):
 vs=[o.matrix_world@Vector(c) for c in o.bound_box]
 return [1000*(max(v[i] for v in vs)-min(v[i] for v in vs)) for i in range(3)]
def tree(o,t=None):
 vs=[o.matrix_world@v.co for v in o.data.vertices]
 if t is not None:vs=[t@v for v in vs]
 return BVHTree.FromPolygons(vs,[tuple(p.vertices) for p in o.data.polygons])
p=load('pulley');assert len(p)==1
for x in [-.00534,-.00178,.00178,.00534]:
 ok,pt=hit(p[0],(x,0,.070),(0,0,-1));assert ok and abs(pt.z-.042)<.00015,(x,pt)
for x in [-.00712,-.00356,0,.00356,.00712]:
 ok,pt=hit(p[0],(x,0,.070),(0,0,-1));assert ok and abs(pt.z-.045)<.00015,(x,pt)
clear_ray(p,(-.03,0,0),(1,0,0),'pulley axle bore')
for j in range(4):
 a=math.pi/4+j*math.pi/2;clear_ray(p,(-.03,.026*math.cos(a),.026*math.sin(a)),(1,0,0),f'pulley lightening hole {j}')
for n,expected in [('pin-short',[28,4,4]),('pin-long',[43,4,4])]:
 b=bounds(load(n)[0]);assert max(abs(x-y) for x,y in zip(b,expected))<.08,(n,b)
v=load('vane');assert abs(bounds(v[0])[0]-14.997)<.04
rotor=load('rotor')
clear_ray(rotor,(-.08,0,0),(1,0,0),'rotor spline bore')
for j in range(10):
 a=2*math.pi*j/10;clear_ray(rotor,(-.08,.016*math.cos(a),.016*math.sin(a)),(1,0,0),f'rotor slot {j}')
cam=load('cam-ring',False)
clear_ray(cam,(-.08,0,0),(1,0,0),'open cam ring')
for z in [-.0265,.0265]:clear_ray(cam,(-.08,0,z),(1,0,0),'cam locating pin bore')
v=load('vane',False);rt,ct=tree(rotor[0]),tree(cam[0])
for j in range(10):
 a=2*math.pi*j/10;r=(22.4+1.8*math.cos(2*a)-4.3-.30)/1000
 tf=Matrix.Translation((-.0445,r*math.cos(a),r*math.sin(a)))@Matrix.Rotation(a,4,'X')
 vt=tree(v[0],tf)
 assert not vt.overlap(rt) and not vt.overlap(ct),('illustrative vane interpenetration',j)
for n,phase in [('front-side-plate',0),('rear-side-plate',math.pi/2)]:
 p=load(n);clear_ray(p,(-.1,0,0),(1,0,0),n+' shaft')
 for j in range(2):
  a=phase+j*math.pi;clear_ray(p,(-.1,.020*math.cos(a),.020*math.sin(a)),(1,0,0),n+' kidney port')
 for z in [-.0265,.0265]:clear_ray(p,(-.1,0,z),(1,0,0),n+' locator hole')
h=load('front-housing');clear_ray(h,(-.11,0,0),(1,0,0),'housing shaft axis')
clear_ray(h,(-.045,0,-.008),(0,-1,0),'suction port')
clear_ray(h,(-.039,.023,0),(0,0,1),'pressure tower port')
for y,z in [(-29,43),(37,-31)]:clear_ray(h,(-.11,y/1000,z/1000),(1,0,0),'cast pump mounting bore')
for n,axis in [('pressure-union',(0,0,1)),('pressure-seal',(0,0,1)),('shaft-seal',(1,0,0))]:
 p=load(n);clear_ray(p,tuple(-.08*x for x in axis),axis,n+' axial through bore')
for n in ['snap-cover','snap-shaft']:
 p=load(n);clear_ray(p,(0,0,0),(0,1,0),n+' open split')
v=load('wave-washer');assert bounds(v[0])[0]>2.4,'wave washer must undulate'
r=load('reservoir');clear_ray(r,(0,0,.08),(0,0,-1),'reservoir open neck and suction outlet')
clear_ray(r,(0,0,-.021),(0,1,0),'reservoir open return outlet')
b=load('reservoir-bracket')
for y in [-14,0,14]:clear_ray(b,(.058,y/1000,.06),(0,0,-1),'reservoir bracket bolt hole')
b=load('pump-bracket')
for y,z in [(-29,43),(37,-31)]:clear_ray(b,(-.12,y/1000,z/1000),(1,0,0),'pump bracket bore')
a=load('adjusting-strut');clear_ray(a,(-.12,.0615,.0095),(1,0,0),'adjusting slot open')
print('PS_GEOMETRY_QA_PASS: four grooves and holes, matched visual vane/rotor/cam, measured nominal pin/vane bounds, port/disc/bore continuity and reservoir openings',flush=True)
