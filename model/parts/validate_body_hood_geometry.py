"""Actual openings in original teaching geometry, not engineering verification."""
import bpy,json,math
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_hood_fenders')
inst={i['id']:i for g in a['groups'] for i in g['instances']}
car=next(q for q in json.loads((P/'model/parts/vehicle_layouts.json').read_text())['assemblies'] if q['id']=='vehicle_systems')
existing={i['id']:i for g in car['groups'] for i in g['instances']}
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
def matrix(i):
 x,y,z=i['rotation'];return Matrix.Translation(Vector(i['position']))@Matrix.Rotation(x,4,'X')@Matrix.Rotation(y,4,'Y')@Matrix.Rotation(z,4,'Z')
def load(name,prefix=None):
 i=inst[name];bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(P/parts[i['partId']]['asset']));T=C@matrix(i)@C.inverted()
 q=[(o,T@o.matrix_world) for o in bpy.context.scene.objects if o.type=='MESH' and (prefix is None or prefix in o.name)]
 assert q,name
 return q
def hits(obs,p,d,limit=1):
 p=C@Vector(p);d=C.to_3x3()@Vector(d).normalized();out=[]
 for o,M in obs:
  I=M.inverted();ok,b,_,_=o.ray_cast(I@p,(I.to_3x3()@d).normalized())
  if ok and (M@b-p).length<limit:out.append((o.name,M@b))
 return out




CX=-.10345
q=load('panel','painted_crowned_outer_skin')
for x,z in [(CX,.4),(CX,.1),(CX-.35,.15),(CX+.35,.15),(CX,-.07)]:
 assert hits(q,(x,.85,z),(0,-1,0),.5),'missing hood skin'
assert load('panel','integral_diagonal_inner')
# Fender wheel opening and uninterrupted skin above it.
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def mix(a,b,t):return a+(b-a)*t
def hc(t,v):
 return CX+t*(.500+.188*v+.036*math.sin(math.pi*v)),mix(.421,.608,smooth(v))+.016*(1-t*t)+.005*math.sin(math.pi*v)*(1-t*t),mix(.568-.038*t*t,-.120-.065*t*t,v)
def sw(y,z):
 oldx=-z-1.4346;oldy=y+.35985
 return .8425-.119*(abs(oldx)/2.0225)**9-.049*((oldy-.62)/.42)**2-.009*math.exp(-((oldy-.547)/.032)**2)-.012*math.exp(-((oldy-.264)/.036)**2)
for side,sg,cz in [('rh',1,-.19688),('lh',-1,-.20006)]:
 x=CX+sg*.99;d=(-sg,0,0)
 q=load('fender-'+side,'outer_wheel_arch_skin')
 assert not hits(q,(x,.14,cz),d,.34),('blocked wheel opening',side)
 assert hits(q,(x,.36,cz),d,.34),('missing fender arch crown',side)
 q=load('fender-'+side,'contoured_shoulder')
 for z in (-.14,-.055,.085,.230,.408):
  vv=max(0,min(1,(.568-z)/.688));xx,yy,_=hc(sg,vv);y=hc(1,vv)[1]-.003;xo=sw(y,z);xin=abs(xx-CX)+.008;x=CX+sg*mix(xo,xin,.92)
  assert not hits(q,(x,.8,z),(0,-1,0),.5),('blocked fender bolt hole',side,z)
 q=load('liner-'+side)
 # Real radial clip bore and intact neighboring curved liner.
 a=math.pi*(.07+.86*.36);r=mix(.325,.315,.08);x=CX+sg*mix(.805,.696,.08)
 d=Vector((0,math.sin(a),math.cos(a)));p=Vector((x,-.0684+r*d.y,cz+r*d.z))
 assert not hits(q,p+.035*d,-d,.06),('blocked liner clip',side)
 b=math.pi*(.07+.86*.40);d=Vector((0,math.sin(b),math.cos(b)));p=Vector((x,-.0684+r*d.y,cz+r*d.z))
 assert hits(q,p+.035*d,-d,.06),('missing liner',side)
for name in inst:
 q=load(name);assert all(len(o.data.polygons)>0 and all(math.isfinite(k) for v in o.data.vertices for k in v.co) for o,M in q),name
print('BODY_HOOD_GEOMETRY_PASS: hood reinforced skin, real front arch openings, 10 fender mount bores and actual liner clips')
