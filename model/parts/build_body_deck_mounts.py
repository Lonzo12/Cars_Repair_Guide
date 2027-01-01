"""EPC 640245-B deck-side retainers and integrated seat geometry.
Use the existing EXZ10 trim and quarter surfaces. Dimensions educational."""
from pathlib import Path
import json,struct
P=Path(__file__).resolve().parent
exec((P/'build_body_deck_side.py').read_text().split("\nfor side,s,words,en,refs")[0].replace("'body-deck-side-'+n+'.glb'","'body-deck-mount-'+n+'.glb'"))
steel=material('Hidden pressed quarter attachment steel',(.42,.46,.49,1),.67,.44)
black=material('Black molded spring retainer polymer',(.065,.075,.082,1),.02,.64)
def lathe(n,profile,mat,N=64):
 vs=[(a,r*cos(2*pi*j/N),r*sin(2*pi*j/N)) for a,r in profile for j in range(N)]
 fs=[]
 for k in range(len(profile)-1):
  for i in range(N):j=(i+1)%N;fs.append((k*N+i,k*N+j,(k+1)*N+j,(k+1)*N+i))
 fs.extend([tuple(reversed(range(N))),tuple(range((len(profile)-1)*N,len(profile)*N))])
 return mesh(n,vs,fs,mat,True)
# Product photograph shows black head, narrow neck, wide thin flange and
# four tapered flexible lobes. Model is one catalog clip, not separate parts.
q=lathe('deck_mount_clip.head_neck_flange_and_tapered_core',[(-3.4,.03),(-3.4,3.4),(-3.1,4.2),(-2.4,4.3),(-1.8,3.75),(-1.6,2.65),(0,2.65),(.15,6),(.85,6.15),(1.3,4.6),(1.5,2.35),(7.5,2.1),(11,.15),(11.4,.03)],black)
obs=[q]
for j in range(4):
 a=pi*j/2
 # Shaped flexible lobes, thickened into actual solids.
 v=[(xx,r*cos(a)-w*sin(a),r*sin(a)+w*cos(a)) for xx,r,w in [(1.7,2.05,-.6),(4.2,4.0,-.6),(6.15,3.8,-.6),(10.9,.2,-.6),(1.7,2.05,.6),(4.2,4.0,.6),(6.15,3.8,.6),(10.9,.2,.6)]]
 obs.append(mesh('deck_mount_clip.tapered_retaining_lobe',v,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],black))
save('black-retainer',obs,(0,0,0))
# Square annular plates with round through-bores; continuous closed meshes.
def seat(n,x0,x1,y,z,r,w,h,mat,N=64):
 vs=[];fs=[]
 for xx,outer in [(x0,False),(x0,True),(x1,True),(x1,False)]:
  for j in range(N):
   a=2*pi*j/N;c=cos(a);d=sin(a);R=min(w/max(abs(c),1e-9),h/max(abs(d),1e-9)) if outer else r
   vs.append((xx,y+R*c,z+R*d))
 for k in range(4):
  l=(k+1)%4
  for j in range(N):
   i=(j+1)%N;fs.append((k*N+j,k*N+i,l*N+i,l*N+j))
 return mesh(n,vs,fs,mat)
def readglb(path):
 b=path.read_bytes();n=struct.unpack_from('<I',b,12)[0]
 return json.loads(b[20:20+n]),b[28+n:]
def merge(base,extra):
 # Append only new buffers/nodes, keep all existing accessor contents,
 # mesh primitives, materials and node transforms byte-exact.
 a,ab=readglb(base);b,bb=readglb(extra)
 assert not any('deck_mount.' in n.get('name','') for n in a['nodes']), 'Mount seats already present; regenerate base before refit'
 offsets={k:len(a[k]) for k in ['nodes','materials','meshes','accessors','bufferViews']}
 for m in b['bufferViews']:m['byteOffset']=m.get('byteOffset',0)+len(ab)
 for m in b['accessors']:m['bufferView']+=offsets['bufferViews']
 for m in b['meshes']:
  for r in m['primitives']:
   r['attributes']={k:v+offsets['accessors'] for k,v in r['attributes'].items()}
   r['indices']+=offsets['accessors'];r['material']+=offsets['materials']
 for n in b['nodes']:
  if 'mesh' in n:n['mesh']+=offsets['meshes']
  if 'children' in n:n['children']=[k+offsets['nodes'] for k in n['children']]
 for k in offsets:a[k]+=b[k]
 a['scenes'][a['scene']]['nodes'] += [k+offsets['nodes'] for k in b['scenes'][b['scene']]['nodes']]
 a['buffers'][0]['byteLength']=len(ab)+len(bb)
 jj=json.dumps(a,separators=(',',':')).encode();jj+=b' '*((-len(jj))%4);buf=ab+bb
 base.write_bytes(struct.pack('<III',0x46546c67,2,12+8+len(jj)+8+len(buf))+struct.pack('<II',len(jj),0x4e4f534a)+jj+struct.pack('<II',len(buf),0x004e4942)+buf)
 extra.unlink()
old=json.loads((P/'body_deck_side_positions.json').read_text());quarter=json.loads((P/'body_quarter_positions.json').read_text())
sites=[];instances=[]
# Four ivory snap retainers and two dark spring retainers each, as EPC.
# Selected representative locations clear the six covers and grille, not
# measured factory mounting coordinates. The body backing surrounds the
# seat and is integrated into the existing canonical stamped quarter.
locs=[(378,-2640),(548,-2665),(540,-3100),(433,-3270),(607,-2695),(608,-3170)]
for side,s in [('rh',1),('lh',-1)]:
 mold=[];metal=[]
 for k,(y,z) in enumerate(locs,1):
  t='white' if k<=4 else 'black'
  surf=x(y,z,s);cx=s*(max(s*x(y+dy,z+dz,s) for dy in (-9,0,9) for dz in (-9,0,9))+14)
  rtrim=4.9 if t=='white' else 3.0
  rmetal=3.65 if t=='white' else 3.25
  n='deck_mount.'+side+'.'+str(k)
  # Plastic carrier: round neck bore, broad flanged plate and two
  # web walls attached to the back of the curved molded shell.
  lo,hi=(-.43,-.05) if t=='white' else (-1.25,-.45)
  mold.append(seat(n+'.carrier_pierced_plate',cx+s*lo,cx+s*hi,y,z,rtrim,8.5,8.5,back))
  for sign in (-1,1):
   def fn(u,v):
    yy=y+(v-.5)*13;zz=z+sign*7.6
    return mix(x(yy,zz,s)+s*2.1,cx+s*(lo+.07),u),yy,zz
   mold.append(sheet(n+'.carrier_integral_web',fn,8,8,(0,0,sign*1.5),back,False))
  # Steel seat plate around the elastic fingers; returns to the body
  # along two stamped channel legs with curved spot-weld feet.
  xx=cx+s*4.6
  metal.append(seat(n+'.body_pierced_seat',xx,xx+s*1.25,y,z,rmetal,8.5,8.5,steel))
  for sign in (-1,1):
   def fn(u,v):
    yy=y+(v-.5)*13;zz=z+sign*7.7
    outer=sx(yy,zz,s)-s*1.1
    return mix(xx+s*.95,outer,u),yy,zz
   metal.append(sheet(n+'.body_integral_return',fn,16,8,(0,0,sign*1.4),steel,False))
  p=[round(cx*.001,9),y*.001,z*.001];id=t+'-'+str(k)+'-'+side
  instances.append(dict(id=id,partId='body.structure.pillar_trim_clip' if t=='white' else 'body.structure.deck_mount_black_retainer',position=p,rotation=[0,0,0] if s>0 else [0,pi,0],explode=[-s*.12,.03,.02]))
  sites.append(dict(id=id,side=side,kind=t,p=[cx,y,z],trimR=rtrim,bodyR=rmetal,bodyX=xx,boardX=surf,outerX=sx(y,z,s)))
 for kind,objs,orig,base in [('mold',mold,old['assets']['board-'+side]['p'],'body-deck-side-board-'+side),('metal',metal,quarter['panel-'+side],'body-quarter-panel-'+side)]:
  if kind=='metal':
   # canonical world position is authoritative (rail refits may differ).
   car=next(a for a in json.loads((P/'vehicle_layouts.json').read_text())['assemblies'] if a['id']=='vehicle_systems')
   orig=next(i['position'] for g in car['groups'] for i in g['instances'] if i['id']=='body-quarter/panel-'+side)
  name=kind+'-'+side;save(name,objs,[1000*v for v in orig])
  merge(OUT/(base+'.glb'),OUT/('body-deck-mount-'+name+'.glb'))
(P/'body_deck_mount_positions.json').write_text(json.dumps(dict(sites=sites,instances=instances),indent=2)+'\n')
print('DECK_MOUNTS',len(sites),flush=True)
