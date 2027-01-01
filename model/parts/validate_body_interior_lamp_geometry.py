"""Verify actual GLB surfaces and openings, not factory fit or weatherproofing."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_interior_lamps')
inst={i['id']:i for g in a['groups'] for i in g['instances']}
data=json.loads((P/'model/parts/body_interior_lamps_positions.json').read_text())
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



for key in ('map','room'):
 base=Vector(data['datums'][key]['base'])
 def below(x,z,obs):
  return hits(obs,base+Vector((x,-25,z)),(0,1,0))
 h=load(key+'-housing');ex=extent(h);assert ex[0]>125 and ex[2]>75 and ex[1]>10,(key,ex)
 flange=[(o,M) for o,M in h if 'rounded_face_flange' in o.name];assert len(flange)==1
 assert not below(0,-9 if key=='map' else 0,flange),(key,'lens opening blocked')
 assert below(0,40,flange) and below(0,-40,flange),(key,'rim missing')
 if key=='map':assert not below(0,26,flange) and below(31,26,flange),(key,'slider opening')
 bosses=[(o,M) for o,M in h if 'pierced_mounting_tower' in o.name];assert len(bosses)==2
 for x,z in ([(-35,-17),(35,15)] if key=='map' else [(-16,-22),(39,18)]):
  assert not below(x,z,bosses),(key,'mounting bore blocked')
  assert below(x+4.4,z,bosses),(key,'mounting boss absent')
 q=load(key+'-lens');assert len(q)==3
 shell=[(o,M) for o,M in q if 'domed_clear_shell' in o.name]
 prism=[o for o,M in q if 'optical_prisms' in o.name]
 assert len(shell)==1 and len(prism)==1 and len(prism[0].data.polygons)>1000
 for x,z,dx in ([(-16,-9,16),(16,-9,16)] if key=='map' else [(-43,0,24)]):
  assert not below(x,z,q),(key,'lens aperture blocked')
  assert below(x+dx/2+2.8,z,shell),(key,'lens aperture rim absent')
 bulb=load(key+'-bulb');ex=extent(bulb)
 assert 30<max(ex)<34 and 8<min(ex)<10,(key,ex)
 assert any('hollow_glass_envelope' in o.name for o,M in bulb) and any('coiled_tungsten_filament' in o.name for o,M in bulb)
 assert len([o for o,M in bulb if 'metal_end_cap' in o.name])==2
 for n in ('terminal-one','terminal-two','connector','slider','switch-contact','wire-1','wire-2','screw'):assert load(key+'-'+n)
print('BODY_INTERIOR_LAMP_GEOMETRY_PASS: open flange, lens/access and mounting holes, actual optical prisms, glass festoon with caps and coiled filament and separate contacts')
