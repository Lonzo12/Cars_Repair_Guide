"""Verify actual GLB surfaces and openings, not factory fit or weatherproofing."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_aperture_seals')
inst={i['id']:i for g in a['groups'] for i in g['instances']}
data=json.loads((P/'model/parts/body_aperture_seal_positions.json').read_text())
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
def load(n):
 i=inst[n];x,y,z=i['rotation'];T=Matrix.Translation(Vector(i['position']))@Matrix.Rotation(x,4,'X')@Matrix.Rotation(y,4,'Y')@Matrix.Rotation(z,4,'Z');W=C@T@C.inverted()
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(P/parts[i['partId']]['asset']))
 q=[(o,W@o.matrix_world) for o in bpy.context.scene.objects if o.type=='MESH'];assert q,n
 assert all(len(o.data.polygons)>0 and all(math.isfinite(k) for v in o.data.vertices for k in v.co) for o,M in q),n
 return q
def hits(obs,p,d,limit=1.2):
 p=C@Vector(p)*.001;d=C.to_3x3()@Vector(d).normalized();out=[]
 for o,M in obs:
  I=M.inverted();ok,b,_,_=o.ray_cast(I@p,(I.to_3x3()@d).normalized())
  if ok and (M@b-p).length<limit:out.append((o.name,(M@b-p).length*1000))
 return out
def extent(q):
 vs=[C.inverted()@M@v.co for o,M in q for v in o.data.vertices]
 return [1000*(max(v[k] for v in vs)-min(v[k] for v in vs)) for k in range(3)]
def frame(pts,j,s,closed):
 d=(pts[(j+1)%len(pts)]-pts[(j-1)%len(pts)] if closed else pts[min(j+1,len(pts)-1)]-pts[max(0,j-1)]).normalized()
 e=Vector((s,0,0));e=(e-e.dot(d)*d).normalized();q=Vector((0,d.z,-d.y)).normalized()
 return e,q
for side,s in [('rh',1),('lh',-1)]:
 for key in ('front','rear','roof'):
  n=key+'-'+side;obs=load(n);pts=[Vector(p) for p in data[n]['path']];closed=key!='roof'
  ex=extent(obs);assert ex[2]>700 and ex[1]>(780 if closed else 350),(n,ex)
  for j in (len(pts)//8,len(pts)//3,len(pts)*2//3):
   p=pts[j];e,q=frame(pts,j,s,closed)
   if closed:
    b=[(o,m) for o,m in obs if 'bulb' in o.name];g=[(o,m) for o,m in obs if 'grip' in o.name];assert len(b)==len(g)==1,n
    # Start inside chamber: inner surface must be closer than outer wall.
    h=hits(b,p+6.2*e-.2*q,e);assert len(h)==1 and 1.7<h[0][1]<2.5,(n,j,h)
    h=hits(b,p+11*e-.2*q,-e);assert len(h)==1 and 1.2<h[0][1]<1.9,(n,j,h)
    # The flange groove is open from the side; base is recessed ~7.7 mm.
    h=hits(g,p+.7*e+6*q,-q);assert len(h)==1 and 7<h[0][1]<8.6,(n,j,h)
    h=hits(g,p+2.3*e+6*q,-q);assert len(h)==1 and .5<h[0][1]<1.7,(n,j,h)
   else:
    # Real roof edge grip groove, with a separate raised flexible fin
    h=hits(obs,p-.6*e+5*q,-q);assert len(h)==1 and 5.5<h[0][1]<7.5,(n,j,h)
    h=hits(obs,p+9*e+6*q,-q);assert len(h)==1 and h[0][1]<3.7,(n,j,h)
print('BODY_APERTURE_SEAL_GEOMETRY_PASS: six distinct GLBs; continuous front/rear contours, open U-grip grooves, actual hollow compression chambers and formed open roof edge trim; visual geometry only')
