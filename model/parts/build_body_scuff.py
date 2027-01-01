"""EXZ10 640244-E door scuff trim: original shell geometry from used-part
silhouettes and estimated common body datum. Not measured fitment CAD."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_body_side.py').read_text().split('# Common width')[0])
CX=-103.45
plastic=material('Dark blue-grey grained interior polypropylene',(.075,.086,.098,1),.03,.71)
ribmat=material('Dark grey moulded underside',(.059,.068,.079,1),.02,.76)
clipmat=material('Charcoal nylon clip',(.039,.043,.046,1),.02,.72)
springmat=material('Black polymer scuff retainer',(.052,.056,.062,1),.04,.65)
def interp(t,seq):
 for (a,*v),(b,*w) in zip(seq,seq[1:]):
  if t<=b:
   u=max(0,min(1,(t-a)/(b-a)))
   return [p+(q-p)*u for p,q in zip(v,w)]
 return seq[-1][1:]
# mm: t, inner edge width coordinate, outer edge, top height. Smooth tapered
# long front pieces and rear part with distinctly stepped/widened rear end
# based on the genuine used-part photos. Underneath is an open shell.
profiles={
'front-outer':[(0,781,790,218),(.035,775,806,218),(.1,774,809,218),(.88,774,809,219),(.96,777,804,220),(1,784,794,221)],
'front-inner':[(0,701,725,212),(.035,684,735,215),(.12,676,738,215),(.8,675,737,215),(.93,671,738,217),(.985,680,729,217),(1,692,719,217)],
'rear':[(0,650,670,243),(.04,632,683,244),(.55,629,682,249),(.65,625,682,251),(.73,605,691,254),(.83,595,685,258),(.91,592,671,265),(.97,600,654,273),(1,615,635,276)]
}
zrange={'front-outer':(-760,-1392),'front-inner':(-746,-1410),'rear':(-1640,-2395)}
# Edge caps remain actual continuous moulded walls; open underside is clear.
def station(key,s,t):
 x0,x1,y=interp(t,profiles[key]);z=zrange[key][0]+t*(zrange[key][1]-zrange[key][0])
 if key=='front-outer':
  w=math.exp(-((t-.974)/.047)**4);y+=10-2.8*w;xa=x0-3-5*w;xb=x1-4-5*w;x0,x1=xa,xb
 if key=='front-inner' and s<0:y+=12*math.exp(-(t/.10)**4)
 if key=='rear' and s<0:
  # LH filler envelope extends into rear quarter; visual trim follows
  # reconstructed clearance, not a claim of factory asymmetry.
  x0-=105*math.exp(-((z+2300)/300)**4);x1-=105*math.exp(-((z+2300)/300)**4)
 return x0,x1,y,z
def loc(s,x,y,z):return (CX+s*x,y,z)
def plate(n,key,s):
 vs=[];fs=[];N=0;M=120
 # Formed crown with downturned edges, 2 mm shell; actual hollow underside.
 for j in range(M+1):
  t=j/M;xa,xb,y,z=station(key,s,t);W=xb-xa;k=min(4.0,W*.19)
  top=[(xa,y-5),(xa+.8,y-2.1),(xa+k,y-.3),(xa+W*.31,y),(xa+W*.69,y),(xb-k,y-.3),(xb-.8,y-2.1),(xb,y-5)]
  inner=[(xa+1.8,y-5),(xa+2.3,y-2.9),(xa+k+.8,y-2.25),(xa+W*.31,y-2),(xa+W*.69,y-2),(xb-k-.8,y-2.25),(xb-2.3,y-2.9),(xb-1.8,y-5)]
  prof=top+inner[::-1];N=len(prof);vs.extend([loc(s,x,a,z) for x,a in prof])
 for j in range(M):
  for k in range(N):
   l=(k+1)%N;fs.append((j*N+k,j*N+l,(j+1)*N+l,(j+1)*N+k))
 fs.extend([tuple(reversed(range(N))),tuple(range(M*N,(M+1)*N))])
 return mesh(n,vs,fs,plastic,True)
def saved(n,objs,origin=None):
 save(n,objs,origin);(OUT/('body-side-'+n+'.glb')).rename(OUT/('body-scuff-'+n+'.glb'))
instances=[];datum={}
# Independent clip with cap; shaft and ribbed tapered locking skirt.
q=cyl('scuff_clip.flat_round_head',6.3,1.6,(0,.8,0),clipmat,48)
stem=cyl('scuff_clip.central_stem',2.7,7.8,(0,-3.9,0),clipmat,32)
# Three true split flexible fins, separated by narrow grooves.
parts=[q,stem]
for a in range(3):
 ang=2*pi*a/3;vs=[];fs=[]
 for y,r in [(-1.7,3.15),(-3.2,3.2),(-6.9,2.4),(-7.8,2.1)]:
  for t in range(9):
   th=ang-.72+1.44*t/8;vs.append((r*cos(th),y,r*sin(th)))
 for j in range(3):
  for k in range(8):i=j*9+k;fs.append((i,i+1,i+10,i+9))
 # make fins as closed thin wall via solidify
 o=mesh('scuff_clip.split_flexible_fin',vs,fs,clipmat,True)
 bpy.context.view_layer.objects.active=o;mod=o.modifiers.new('Nylon wall','SOLIDIFY');mod.thickness=.0012;bpy.ops.object.modifier_apply(modifier=mod.name);parts.append(o)
saved('clip',parts,(0,0,0))
def clamp(n,w,h):
 # Flattened open-jaw U clip, two sprung tabs, actual rectangular opening.
 prof=[(-w/2,0),(-w/2,-h),(w/2,-h),(w/2,0),(w/2-1.4,0),(w/2-1.4,-h+1.5),(-w/2+1.4,-h+1.5),(-w/2+1.4,0)]
 N=len(prof);vs=[(x,y,z) for z in (-5.5,5.5) for x,y in prof]
 fs=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(j,(j+1)%N,N+(j+1)%N,N+j) for j in range(N)]
 q=mesh(n+'.open_sprung_jaw',vs,fs,springmat)
 # Notches at each side: model external clasp shoulders.
 ears=[box(n+'.snap_shoulder',(a*(w/2+.6),-2.0,0),(1.1,2.0,5.5),springmat,.25) for a in (-1,1)]
 saved(n,[q]+ears,(0,0,0))
clamp('clamp-one',8.6,5.1);clamp('clamp-two',11,6.2)
for side,s in [('rh',1),('lh',-1)]:
 for key in profiles:
  n=key+'-'+side;o=plate(n+'.formed_hollow_shell',key,s);objs=[o];mounts=[]
  # Separate small transverse ribs, within the open underside.
  for t in (.18,.33,.50,.68,.82):
   xa,xb,y,z=station(key,s,t);x=(xa+xb)/2
   objs.append(box(n+'.integral_underside_web',loc(s,x,y-3.25,z),(max(4,xb-xa-9),1.7,1.7),ribmat,.3))
  if key=='rear':
   # Visible circular retaining hole at the widened, curved end.
   t=.90;xa,xb,y,z=station(key,s,t);x=(xa+xb)/2;p=loc(s,x,y,z)
   cut(o,cyl('_clip_aperture',3.6,30,p,clipmat,48))
   instances.append(dict(id='clip-'+side,name='clip',side=side,p=[v*.001 for v in loc(s,x,y+1.5,z)],ex=[s*.11,.09,-.06]))
   mounts.append(dict(type='clip',point=list(p)))
  else:
   # Hidden scuff plate retainers sit under molded attachment pads.
   for j,t in enumerate((.24,.72)):
    xa,xb,y,z=station(key,s,t);x=(xa+xb)/2-(7 if key=='front-outer' else 0);p=loc(s,x,y,z)
    # open tab pocket molded beneath shell; clamp jaws are independently
    # selectable and the nominal positions are explanatory, not measured.
    pad=box(n+'.moulded_mounting_pad',loc(s,x,y-3.25,z),(15,2,15),ribmat,.8)
    cut(pad,box('_retainer_slot',loc(s,x,y-3.25,z),(7.8,10,10),clipmat,.25));objs.append(pad)
    c='clamp-one' if key=='front-outer' else 'clamp-two'
    instances.append(dict(id=c+'-'+side+'-'+str(j+1),name=c,side=side,p=[v*.001 for v in loc(s,x,y-4.65,z)],ex=[s*.12,-.08,.02 if j==0 else -.02]))
    mounts.append(dict(type=c,point=list(p)))
  saved(n,objs)
  datum[n]={'mounts':mounts,'profile':[station(key,s,t) for t in (.18,.4,.6,.9)],'position':pos[n]}
(P/'body_scuff_positions.json').write_text(json.dumps(dict(assets=pos,instances=instances,datum=datum),indent=2)+'\n')
print('BODY_SCUFF_ASSETS',len(pos),'RETAINERS',len(instances))
