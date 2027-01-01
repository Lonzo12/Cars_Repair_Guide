"""Original EXZ10 sliding door cards: molded contoured trim and woven insert.
Photo-informed same-generation FC10 dark-gray cards; shape and fasteners
illustrative, not factory CAD. Rear cards have no invented front-door armrest
or integrated speaker grille."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_body_rear_sliding_doors.py').read_text().split('metadata={}')[0])
import random
grey=material('Dark graphite molded polypropylene rear card',(.115,.127,.140,1),.02,.67)
foam=material('Charcoal soft upholstery backing',(.055,.057,.063,1),.01,.95)
felt=material('Graphite anti-rattle felt ring',(.072,.077,.080,1),.01,.90)
clipmat=material('Off-white nylon rear trim retainer',(.73,.71,.65,1),.03,.65)
cloth=material('Original dark plum-gray woven textile',(.27,.24,.27,1),0,.94)
# Original procedural textile with a fine, muted burgundy/charcoal weave;
# photo was used for overall palette and broad outline only.
R=random.Random(67630);N=256;pixels=[]
for j in range(N):
 for i in range(N):
  weave=(.012 if i%3==0 else -.006)+(.013 if j%3==1 else -.005)
  grain=R.uniform(-.020,.020)
  dash=((i+0.65*j)%15<4 and (j%16)<6) or ((i-0.8*j)%17<3 and (j%19)>13)
  rgb=(.31,.245,.27) if dash else (.20,.19,.211)
  pixels.extend([max(0,min(1,v+weave+grain)) for v in rgb]+[1])
im=bpy.data.images.new('Original plum charcoal weave',width=N,height=N,alpha=False)
im.pixels.foreach_set(pixels);im.pack()
tex=cloth.node_tree.nodes.new('ShaderNodeTexImage');tex.image=im;tex.interpolation='Linear';tex.extension='REPEAT'
cloth.node_tree.links.new(tex.outputs['Color'],cloth.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
def uvcloth(o):
 uv=o.data.uv_layers.new(name='Original textile UV')
 for poly in o.data.polygons:
  for l in poly.loop_indices:
   v=o.data.vertices[o.data.loops[l].vertex_index].co
   uv.data[l].uv=(((-1000*v.y)+1600)/100,(1000*v.z-235)/100)
def at(s,w,y,z):return (CX+s*w,y,z)
def iw(s,y,z):
 u=cl((edge(y,0)-15-z)/(edge(y,0)-edge(y,1)-30))
 v=cl((y-bottom(u)-12)/(belt(u)-21-bottom(u)-12))
 return depth(y,z,s)-47+6*sin(pi*u)*sin(pi*v)-3*exp(-((y-510)/23)**2)-1.8
def axial(n,r,h,p,mat,N=64):
 q=cyl(n,r,h,p,mat,N=N);q.rotation_euler.y=pi/2;return q
def ring(n,ri,ro,h,p,mat):
 q=axial(n,ro,h,p,mat);cut(q,axial('_circular_bore',ri,h+6,p,mat));return q
def save_t(n,obs,origin=None):
 save(n,obs,origin);(OUT/('body-side-'+n+'.glb')).rename(OUT/('body-slide-trim-'+n+'.glb'))
instances=[];datum={}
def own(n,obs,side,g,ex):
 save_t(n,obs);instances.append(dict(name=n,id=n,p=pos[n],side=side,g=g,ex=ex,rot=[0,0,0]))
def add(n,id,side,p,g,ex,rot=None):
 instances.append(dict(name=n,id=id+'-'+side,p=[round(x*.001,9) for x in p],side=side,g=g,ex=ex,rot=rot or [0,0,0]))
def shared(n,obs):save_t(n,obs,(0,0,0))
# Retainer corresponds to the catalogue family 67771-12050, not a
# measured clip spec. Six nominal positions on existing panel holes.
pieces=[axial('slide_trim.clip.stem',2.65,8.0,(1.9,0,0),clipmat),axial('slide_trim.clip.head',5.4,1.5,(-2.8,0,0),clipmat)]
for j in range(3):
 bpy.ops.mesh.primitive_cone_add(vertices=48,radius1=4.3*S,radius2=2.8*S,depth=1.45*S,location=B((-.25+j*1.95,0,0)))
 o=bpy.context.object;o.name='slide_trim.clip.retaining_barb';o.rotation_euler.y=pi/2;o.data.materials.append(clipmat);pieces.append(o)
shared('retainer',pieces)
shared('felt-pad',[ring('slide_trim.felt_anti_rattle',3.1,6.35,1.0,(0,0,0),felt)])
HANDLE=(548,-1664,16.9);SWITCH=(552,-1808,28,45)
CLIPS=[(290,-1775),(290,-2195),(423,-1640),(429,-2406),(537,-2030),(548,-2280)]
# Seam placement from same-generation removed cards: rounded lower corners
# and a single asymmetric fabric insert that sweeps downward toward the
# leading portion of the door; no front armrest/pocket/speaker details.
def yz(u,v):
 low=mix(245,266,smooth(u))+8*max(0,(u-.92)/.08)**2+19*exp(-((u-.57)/.12)**4)
 high=belt(u)-4.0
 y=mix(low,high,v)
 f=edge(y,0)-20-16*(1-v)**5-7*v**8
 r=edge(y,1)+20+34*(1-v)**2+6*v**9
 return (y,mix(f,r,u))
def inv(y,z):
 u=.5;v=.5
 for _ in range(5):
  low=mix(245,266,smooth(u))+8*max(0,(u-.92)/.08)**2+19*exp(-((u-.57)/.12)**4);high=belt(u)-4
  v=cl((y-low)/(high-low));f=edge(y,0)-20-16*(1-v)**5-7*v**8;r=edge(y,1)+20+34*(1-v)**2+6*v**9
  u=cl((f-z)/(f-r))
 return u,v
# Smooth closed outline in the parameter plane, then map to actual card.
controls=[(.82,.84),(.73,.91),(.58,.89),(.43,.80),(.30,.68),(.18,.51),(.13,.35),(.21,.27),(.38,.25),(.55,.31),(.69,.43),(.79,.60)]
def curve(points,N=12):
 q=[]
 for i,p1 in enumerate(points):
  p0=points[(i-1)%len(points)];p2=points[(i+1)%len(points)];p3=points[(i+2)%len(points)]
  for j in range(N):
   t=j/N
   q.append(tuple(.5*((2*p1[k])+(-p0[k]+p2[k])*t+(2*p0[k]-5*p1[k]+4*p2[k]-p3[k])*t*t+(-p0[k]+3*p1[k]-3*p2[k]+p3[k])*t*t*t) for k in range(2)))
 return q
outline=[yz(u,v) for u,v in curve(controls)]
cy=sum(y for y,z in outline)/len(outline);cz=sum(z for y,z in outline)/len(outline)
def dist_inside(y,z):
 inside=False;d=1e6
 for a,b in zip(outline,outline[1:]+outline[:1]):
  ay,az=a;by,bz=b;dy=by-ay;dz=bz-az;t=cl(((y-ay)*dy+(z-az)*dz)/(dy*dy+dz*dz))
  d=min(d,(y-ay-t*dy)**2+(z-az-t*dz)**2)
  if (az>z)!=(bz>z) and y<(by-ay)*(z-az)/(bz-az)+ay:inside=not inside
 return sqrt(d) if inside else -sqrt(d)
def region(y,z,Y,Z,hy,hz,fall):
 a=max(abs(y-Y)-hy,abs(z-Z)-hz,0);return 1-smooth(a/fall)
def face(s,y,z):
 u,v=inv(y,z);w=iw(s,y,z)-41.0-2.8*sin(pi*u)*sin(pi*v)
 # Seat the unchanged B100 circular escutcheon at its exact approximate
 # trim plane. Its elastomer and sleeve fit through the real aperture.
 hw=iw(s,HANDLE[0],HANDLE[1])-15.3
 hdist=math.hypot(y-HANDLE[0],z-HANDLE[1])
 w=mix(w,hw,max(1-smooth((hdist-23)/30),region(y,z,548,-1705,21,65,34)))
 # Small flat pad around real future single rear window switch opening.
 sw=iw(s,SWITCH[0],SWITCH[1])-15.3
 w=mix(w,sw,region(y,z,SWITCH[0],SWITCH[1],20,30,12))
 # Genuine molded recessed fabric field, gradual fillet at boundary.
 w+=7.0*smooth(dist_inside(y,z)/24.0)
 # Edge cavities clear existing front/rear service modules; card face stays
 # inboard of the reconstructed metal without asserting factory tolerance.
 w-=7.0*region(y,z,420,-1602,30,12,16)
 w-=7.0*region(y,z,398,-2430,37,13,22)
 # Cover the previously reconstructed inboard sill rail and regulator.
 # These are rounded illustrative packaging envelopes, not verified
 # factory dimensions; exact prior physical components are unchanged.
 for target,Y0,Z0,hy,hz,fall in [
  (729.0,248,-2005,36,425,48),  # lower rail, min world X ~633
  (724.0,445,-2025,160,68,66), # guide and both upper/lower pulley sets
  (687.0,320,-2075,49,37,75),  # opaque motor, connector and lead
 ]:
  w=mix(w,min(w,target),region(y,z,Y0,Z0,hy,hz,fall))
 return w
def cp(s,u,v):
 y,z=yz(u,v);return at(s,face(s,y,z),y,z)
def fabric(s,n,offset,thick,mat,scale):
 # A solid, gently shaped fabric/foam insert; fine radial tessellation
 # shares the real depression curve, preserving a seam at the edge.
 pts=[(mix(cy,y,scale),mix(cz,z,scale)) for y,z in outline];N=len(pts);R=48;vs=[];fs=[]
 for layer in (0,1):
  for j in range(1,R+1):
   for y0,z0 in pts:
    y=mix(cy,y0,j/R);z=mix(cz,z0,j/R);vs.append(at(s,face(s,y,z)+offset+layer*thick,y,z))
  vs.append(at(s,face(s,cy,cz)+offset+layer*thick,cy,cz))
 M=R*N+1
 for layer in (0,1):
  a=layer*M;c=a+R*N
  for i in range(N):fs.append((c,a+i,a+(i+1)%N))
  for j in range(R-1):
   for k in range(N):
    l=(k+1)%N;fs.append((a+j*N+k,a+j*N+l,a+(j+1)*N+l,a+(j+1)*N+k))
 for k in range(N):
  l=(k+1)%N;a=(R-1)*N+k;b=(R-1)*N+l;fs.append((a,b,b+M,a+M))
 return mesh(n,vs,fs,mat,True)
for side,s in [('rh',1),('lh',-1)]:
 def ex(x,y=0,z=0):return [s*x,y,z]
 rx=[0,0,0] if s>0 else [0,pi,0]
 D=datum[side]={'handle':at(s,face(s,*HANDLE[:2]),*HANDLE[:2]),'switch':at(s,face(s,*SWITCH[:2]),*SWITCH[:2]),'clips':[]}
 q=sheet('slide_trim.'+side+'.contoured_polymer_card',lambda u,v:cp(s,u,v),160,88,(s*2.35,0,0),grey)
 hy,hz,hr=HANDLE;cut(q,axial('_true_round_inside_handle_opening',hr,85,at(s,iw(s,hy,hz)-15,hy,hz),grey,96))
 sy,sz,sh,sw=SWITCH;cut(q,box('_true_single_switch_aperture',at(s,iw(s,sy,sz)-15,sy,sz),(85,sh,sw),grey,3.5))
 obs=[q]
 # Integral upper return lip reaches toward the existing inner belt seal,
 # but does not duplicate the seal. A softly rounded return wraps inward.
 def top(u,v):
  y,z=yz(u,1);w=face(s,y,z)
  # Stay below the actual glazing lower edge and belt seal.
  return at(s,mix(w+2.1,depth(y,z,s)-32.0,v),y+1.6+3.3*sin(pi*v/2),z)
 lip=sheet('slide_trim.'+side+'.molded_upper_return_lip',top,100,9,(0,-1.2,0),grey)
 obs.append(lip)
 for j,(yy,zz) in enumerate(CLIPS):
  x=iw(s,yy,zz);start=face(s,yy,zz)+2.7;end=x-6.1;h=end-start
  assert h>1.3,(side,j,h)
  # Molded hollow boss is part of the same card, not a second body panel.
  tower=ring('slide_trim.mount_boss',3.2,5.3,h,at(s,(start+end)/2,yy,zz),grey)
  flange=ring('slide_trim.mount_boss_root',3.2,6.7,1.05,at(s,start+.65,yy,zz),grey)
  obs.extend((tower,flange))
  add('felt-pad','felt-'+str(j),side,at(s,x-5.5,yy,zz),'mount',ex(-.065,.06,-.015),rx)
  add('retainer','retainer-'+str(j),side,at(s,x-.95,yy,zz),'mount',ex(.085,.045,.022),rx)
  D['clips'].append(at(s,x,yy,zz))
 own('card-'+side,obs,side,'panel',ex(-.12,-.08))
 q=fabric(s,'slide_trim.'+side+'.resilient_foam_backing',-2.7,.70,foam,.96)
 own('foam-'+side,[q],side,'upholstery',ex(-.18,.33,.035))
 q=fabric(s,'slide_trim.'+side+'.original_woven_textile',-5.8,1.30,cloth,.97)
 uvcloth(q);own('cloth-'+side,[q],side,'upholstery',ex(-.23,.61,.04))
 D['fabricCenter']=at(s,face(s,cy,cz),cy,cz)
 D['outer']=at(s,face(s,*yz(.53,.15)),*yz(.53,.15))
 D['lip']=[top(u,.5) for u in (.18,.45,.73)]
(P/'body_slide_trim_positions.json').write_text(json.dumps(dict(assets=pos,instances=instances,datum=datum,switch=SWITCH),indent=2)+'\n')
print('SLIDE_TRIM_ASSETS',len(pos),'INSTANCES',len(instances))
