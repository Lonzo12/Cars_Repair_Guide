"""Rear EXZ10 moving-coil drivers and representative mounts from EPC 860370.
Handed mounting flanges and six installed blind rivets. Educational 3D."""
from pathlib import Path
import json,struct,math
from mathutils import Matrix
from mathutils.geometry import delaunay_2d_cdt
P=Path(__file__).resolve().parent
exec((P/'build_body_deck_side.py').read_text().split("\nfor side,s,words,en,refs")[0].replace("'body-deck-side-'+n+'.glb'","'body-rear-speaker-'+n+'.glb'"))
def ax(n,r,h,p,mat,N=64):
 o=cyl(n,r,h,p,mat,N);o.rotation_euler.y=pi/2;return o
SCALE=.88;instances=[];shared_assets=[]
def shared(n,obs,scale=True):
 if scale:
  bpy.context.view_layer.update()
  M=Matrix.Diagonal((1,SCALE,SCALE,1))
  for o in obs:o.matrix_world=M@o.matrix_world
 save(n,obs,(0,0,0));shared_assets.append(n)
# Same generic moving-coil physical principles as the previously approved
# front model, but a smaller original rear-driver geometry. Not a factory
# crossover, power or impedance specification.
front=(P/'build_front_door_speakers.py').read_text()
exec(front[front.index("paper=material"):front.index("# Gasket sealing ring")])
al=material('Blind rivet aluminum sleeve',(.67,.70,.72,1),.73,.40)
mandrel=material('Fractured steel mandrel',(.43,.47,.5,1),.72,.38)
# Installed blind rivet, photo shows flanged hollow sleeve and long pull
# mandrel before installation. Here the pin is broken flush; upset end
# retained on the reverse, without reproducing an installation procedure.
shared('rivet',[lathe('rear_speaker_rivet.flanged_sleeve_and_upset_end',[(-1.05,1.15),(-1.05,4.6),(-.7,5.1),(-.15,5.1),(0,4.7),(.08,2.4),(3.35,2.4),(3.55,3.2),(4.4,3.6),(5.1,2.7),(5.1,1.15)],al),ax('rear_speaker_rivet.retained_mandrel_stub',1.03,5.7,(2.1,0,0),mandrel,48)],False)
# Reuse the validated append-only GLB technique for new mounting returns.
helper=(P/'build_body_deck_mounts.py').read_text()
exec(helper[helper.index('def readglb'):helper.index("old=json.loads")].replace("'deck_mount.'","'rear_speaker_mount.'"))
exec(helper[helper.index('def seat('):helper.index('def readglb')])
Y=545;Z=-3190;BASE=711
def at(s,x,y,z):return (X0+s*x,y,z)
def ex(s,a):return [s*a,0,0]
def put(n,tag,s,side,p,g,ee,rot=None):
 instances.append(dict(name=n,id=tag+'-'+side,p=[round(v*.001,9) for v in p],side=side,g=g,ex=ee,rot=rot or [0,0,0]))
def own(n,obs,s,side,g,ee):
 save(n,obs);instances.append(dict(name=n,id=n,p=pos[n],side=side,g=g,ex=ee,rot=[0,0,0]))
def circ(y,z,r,N=64):return [(y+r*cos(2*pi*j/N),z+r*sin(2*pi*j/N)) for j in range(N)]
def ringworld(n,s,profile,mat):
 N=96;vs=[at(s,BASE+a,Y+r*cos(2*pi*j/N),Z+r*sin(2*pi*j/N)) for a,r in profile for j in range(N)];fs=[]
 for k in range(len(profile)):
  l=(k+1)%len(profile)
  for j in range(N):i=(j+1)%N;fs.append((k*N+j,k*N+i,l*N+i,l*N+j))
 return mesh(n,vs,fs,mat,True)
def flange(s,mounts):
 # Contoured outer flange has three separate extended mounting ears and
 # actual through-bore loops. Use planar constrained triangulation for a
 # clean, manifold shape rather than piling cylinders into the ring.
 outer=[]
 for j in range(384):
  a=2*pi*j/384;r=55.6
  for yy,zz in mounts:
   ang=math.atan2(zz-Z,yy-Y);d=math.atan2(sin(a-ang),cos(a-ang));distance=math.hypot(yy-Y,zz-Z)
   r=max(r,55.6+(distance+8.5-55.6)*exp(-(d/.16)**4))
  outer.append((Y+r*cos(a),Z+r*sin(a)))
 loops=[outer,circ(Y,Z,50.45,128)]+[circ(y,z,2.7,48) for y,z in mounts]
 pts=[];edges=[];faces=[]
 for L in loops:
  k=len(pts);pts.extend(L);edges.extend((k+i,k+(i+1)%len(L)) for i in range(len(L)));faces.append(list(range(k,k+len(L))))
 V,E,F,_,_,orig=delaunay_2d_cdt([Vector(p) for p in pts],edges,faces,1,.00001,True)
 F=[tuple(f) for f,o in zip(F,orig) if len(f)==3 and 0 in o and len(o)==1]
 used=sorted(set(k for f in F for k in f));m={i:j for j,i in enumerate(used)};V=[V[k] for k in used];F=[tuple(m[k] for k in f) for f in F];N=len(V)
 vs=[at(s,BASE+dep,y,z) for dep in (4.5,6.15) for y,z in V];fs=F+[tuple(N+k for k in reversed(f)) for f in F]
 from collections import Counter
 ct=Counter(tuple(sorted((a,b))) for f in F for a,b in zip(f,f[1:]+f[:1]))
 fs.extend((a,b,b+N,a+N) for (a,b),num in ct.items() if num==1)
 return mesh('rear_speaker.'+('rh' if s>0 else 'lh')+'.handed_three_ear_pierced_flange',vs,fs,steel,True)
car=next(a for a in json.loads((P/'vehicle_layouts.json').read_text())['assemblies'] if a['id']=='vehicle_systems');datum={}
for side,s in [('rh',1),('lh',-1)]:
 rot=[0,0,0] if s>0 else [0,pi,0]
 for n,g,d in [('surround','diaphragm',-.10),('cone','diaphragm',-.13),('dust-cap','diaphragm',-.18),('basket','frame',.04),('spider','diaphragm',.095),('bobbin','motor',.12),('voice-coil','motor',.16),('top-plate','motor',.20),('magnet','motor',.25),('back-plate','motor',.31),('pole-piece','motor',.36),('terminal-block','terminal',.14)]:
  put(n,n,s,side,at(s,BASE,Y,Z),g,ex(s,d),rot)
 for j,zz in enumerate((-5,5)):put('terminal-contact','contact'+str(j),s,side,at(s,BASE+21,Y+47.9*SCALE,Z+zz*SCALE),'terminal',[s*.18,-.08,0],rot)
 # Differently shaped handed mounting ears around the same axis.
 mounts=[(616,-3218),(493,-3127),(486,-3250)] if s>0 else [(615,-3220),(495,-3128),(482,-3248)]
 own('flange-'+side,[flange(s,mounts)],s,side,'frame',ex(s,-.035))
 own('gasket-'+side,[ringworld('rear_speaker.'+side+'.annular_soft_flange_gasket',s,[(6.33,50.5),(6.33,55.15),(6.6,55.15),(6.6,50.5)],rubber)],s,side,'mount',ex(s,-.058))
 supports=[]
 for k,(y,z) in enumerate(mounts,1):
  n='rear_speaker_mount.'+side+'.'+str(k);xx=X0+s*(BASE+6.28)
  supports.append(seat(n+'.pierced_body_seat',xx,xx+s*1.38,y,z,2.7,6.4,6.4,steel))
  # Two open stamped return legs, integrated into canonical quarter.
  for sign in (-1,1):
   def fn(u,v):
    yy=y+(v-.5)*9.5;zz=z+sign*5.6
    return mix(xx+s*1.1,sx(yy,zz,s)-s*1.0,u),yy,zz
   supports.append(sheet(n+'.integral_body_return',fn,24,8,(0,0,sign*1.2),steel,False))
  put('rivet','rivet-'+str(k),s,side,at(s,BASE+4.37,y,z),'mount',[s*-.14,.07,.02],rot)
 orig=next(i['position'] for g in car['groups'] for i in g['instances'] if i['id']=='body-quarter/panel-'+side)
 name='support-'+side;save(name,supports,[1000*v for v in orig]);merge(OUT/('body-quarter-panel-'+side+'.glb'),OUT/('body-rear-speaker-'+name+'.glb'))
 datum[side]=dict(center=list(at(s,BASE,Y,Z)),mounts=mounts,sign=s)
(P/'rear_deck_speaker_positions.json').write_text(json.dumps(dict(assets={n:p for n,p in pos.items() if not n.startswith('support-')},instances=instances,datum=datum),indent=2)+'\n')
print('REAR_DECK_SPEAKERS',len(instances),len(pos)-2,flush=True)
