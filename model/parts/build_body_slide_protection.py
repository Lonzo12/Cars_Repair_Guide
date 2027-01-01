"""Original EXZ10 sliding door water barrier, lower strips and protectors.
EPC 67-05 illustration 670673-G; reconstructed dimensions and interfaces.
Do not interpret the geometry as a factory CAD or installation specification.
"""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_body_rear_sliding_doors.py').read_text().split('metadata={}')[0])
film=material('Frosted blue-gray polyethylene service barrier',(.24,.37,.44,.72),.015,.67)
butyl=material('Charcoal flexible sealing bead',(.028,.032,.035,1),.015,.9)
rub=material('Soft black molded weatherstrip elastomer',(.045,.049,.054,1),.02,.83)
rub_lip=material('Satin black reinforced protector',(.075,.082,.091,1),.05,.53)
nylon=material('Graphite molded retainer polymer',(.12,.13,.14,1),.025,.62)
def at(s,w,y,z):return (CX+s*w,y,z)
def iw(s,y,z):
 u=cl((edge(y,0)-15-z)/(edge(y,0)-edge(y,1)-30))
 v=cl((y-bottom(u)-12)/(belt(u)-21-bottom(u)-12))
 return depth(y,z,s)-47+6*sin(pi*u)*sin(pi*v)-3*exp(-((y-510)/23)**2)-1.8
def axial(n,r,h,p,mat,N=64):
 q=cyl(n,r,h,p,mat,N=N);q.rotation_euler.y=pi/2;return q
def save_p(n,obs,origin=None):
 save(n,obs,origin);(OUT/('body-side-'+n+'.glb')).rename(OUT/('body-slide-protect-'+n+'.glb'))
instances=[];datum={}
def own(n,obs,side,g,ex):
 save_p(n,obs);instances.append(dict(name=n,id=n,p=pos[n],side=side,g=g,ex=ex,rot=[0,0,0]))
def add(n,id,side,p,g,ex,rot=None):
 instances.append(dict(name=n,id=id+'-'+side,p=[round(x*.001,9) for x in p],side=side,g=g,ex=ex,rot=rot or [0,0,0]))
def shared(n,obs):save_p(n,obs,(0,0,0))
# Clip family 90467-08011. Diagram labels eight; use four estimated sites per door.
# Separate molded push clip with integral serrated stem and rounded flange.
obs=[axial('slide_protect.clip.crowned_flange',4.2,1.3,(-2.05,0,0),nylon),
 axial('slide_protect.clip.central_stem',1.85,7.4,(2.5,0,0),nylon)]
for j in range(2):
 bpy.ops.mesh.primitive_cone_add(vertices=48,radius1=2.6*S,radius2=1.8*S,depth=1.25*S,location=B((1.7+j*1.75,0,0)))
 q=bpy.context.object;q.name='slide_protect.clip.integral_retention_barb';q.rotation_euler.y=pi/2;q.data.materials.append(nylon);obs.append(q)
shared('clip',obs)
# Both large service openings under a single irregular membrane. Contour
# follows the already modeled stamping, not a trace/copied CAD item.
# The slight relief/wrinkle is original and hides no extra physical objects.
def interp1(u,stations):
 for (a,x),(b,z) in zip(stations,stations[1:]):
  if u<=b:return mix(x,z,smooth((u-a)/(b-a)))
 return stations[-1][1]
def yz(u,v):
 low=interp1(u,[(0,325),(.08,280),(.25,267),(.57,278),(.84,286),(1,340)])
 high=interp1(u,[(0,490),(.07,551),(.30,566),(.58,578),(.86,581),(1,523)])
 y=mix(low,high,v)
 z=mix(-1627-15*(1-v)**4-8*v**8,-2405+17*(1-v)**4+8*v**6,u)
 return y,z
# Generate a gently rippled membrane on the cabin side of the inner stamping.
# Offsets are assessed only versus current educational geometry.
def wfilm(s,y,z):
 w=iw(s,y,z)-2.7
 # shallow relief folds, no sharp solid intersections
 return w-0.35*(1+sin((z+1740)/38+sin(y/46)))*exp(-((y-420)/105)**2)
def cp(s,u,v):
 y,z=yz(u,v);return at(s,wfilm(s,y,z),y,z)
# Helpers for real cutouts through the thin sheet.
def cutround(o,s,y,z,r):cut(o,axial('_true_barrier_round_clearance',r,110,at(s,iw(s,y,z)-8,y,z),film,80))
def cutrect(o,s,y,z,h,w,r):cut(o,box('_true_barrier_service_clearance',at(s,iw(s,y,z)-10,y,z),(110,h,w),film,r))
# Long molded cross-sections along lower edge; curved in Z and X.
def long(n,s,z0,z1,profile,mat,dy=0,endtaper=.35):
 vs=[];fs=[];N=len(profile);J=100
 for j in range(J+1):
  t=j/J;z=mix(z0,z1,t);u=cl((edge(400,0)-z)/(edge(400,0)-edge(400,1)))
  y=bottom(u)+dy;scale=mix(endtaper,1,smooth(min(t,1-t)/.045))
  dx0=sum(p[0] for p in profile)/N;dy0=sum(p[1] for p in profile)/N
  for dx,ey in profile:
   yy=y+dy0+(ey-dy0)*scale;w=depth(yy,z,s)+dx0+(dx-dx0)*scale
   vs.append(at(s,w,yy,z))
 for j in range(J):
  for k in range(N):
   l=(k+1)%N;fs.append((j*N+k,j*N+l,(j+1)*N+l,(j+1)*N+k))
 fs.extend((tuple(reversed(range(N))),tuple(range(J*N,(J+1)*N))))
 return mesh(n,vs,fs,mat,True)
for side,s in [('rh',1),('lh',-1)]:
 def ex(x,y=0,z=0):return [s*x,y,z]
 rot=[0,0,0] if s>0 else [0,pi,0]
 D=datum[side]={'coverHoles':[],'stripClips':[]}
 q=sheet('slide_protect.'+side+'.irregular_water_barrier',lambda u,v:cp(s,u,v),196,100,(-s*.42,0,0),film)
 # Apertures for canonical existing inside handle support and trim retainers.
 # The panel cover is one original flexible member; clearances remain real.
 for y,z,r in [(548,-1664,18.5),(290,-1775,7.2),(290,-2195,7.2),(423,-1640,7.2),(429,-2406,7.2),(537,-2030,7.2),(548,-2280,7.2)]:
  cutround(q,s,y,z,r);D['coverHoles'].append([y,z,r])
 # New switch, connector and its harness pass through this panel cover area.
 cutrect(q,s,552,-1808,34,78,5)
 # Two small separate tool/service openings in upper field, diagram-inspired
 # positions estimated to clear already modeled inner stamping.
 cutrect(q,s,531,-1900,22,29,3.5);cutround(q,s,531,-1932,8.2)
 # Relief pockets for canonical regulator flanges, screws and centre hinge
 # mount. Clear the entire existing metal pieces rather than inventing
 # a hidden overlap through the membrane.
 for y,z,h,w,r in [(505,-2001.3,23,34.5,5),(327,-2018,23,28,4.5),(354,-2018,23,28,4.5),(339,-2051.5,26,37,5),(500,-2405,71,39,6)]:
  cutrect(q,s,y,z,h,w,r);D['coverHoles'].append([y,z,h,w,r])
 own('cover-'+side,[q],side,'barrier',ex(-.19,.12,0))
 # Thin laid perimeter sealing bead on edge; a closed flexible path except
 # for intentional mounting clearances. It is not a claimed factory part #.
 uv=[(j/76,0) for j in range(77)]+[(1,j/36) for j in range(1,37)]+[(1-j/76,1) for j in range(1,77)]+[(0,1-j/36) for j in range(1,36)]
 pts=[]
 for u,v in uv:
  # slight inset avoids torn edge and follows shape
  y,z=yz(.034+.932*u,.082+.87*v);pts.append(at(s,iw(s,y,z)-1.48,y,z))
 q=tube('slide_protect.'+side+'.flexible_perimeter_sealing_bead',pts,.53,butyl,closed=True,N=12)
 own('bead-'+side,[q],side,'barrier',ex(-.12,-.22,0))
 # OEM diagram depicts 67341/67342 as a lower elongated straight strip,
 # not the already present generic perimeter gasket. Tapered ends plus
 # a narrow integral compliant lip. Four nominal clip apertures per side.
 profile=[(-16.5,-4.5),(-14.0,-4.1),(-12.7,-1.1),(-13.1,4.4),(-15.2,4.8),(-17.3,2.5),(-18.1,-1.0),(-20.0,-5.6),(-19.8,-8.0),(-18.9,-7.6)]
 z0,z1=-1660,-2345;dy=15.5
 q=long('slide_protect.'+side+'.tapered_lower_weatherstrip',s,z0,z1,profile,rub,dy)
 for z in (-1720,-1905,-2090,-2275):
  u=cl((edge(400,0)-z)/(edge(400,0)-edge(400,1)));y=bottom(u)+dy+.3;w=depth(y,z,s)-15.2
  cut(q,axial('_lower_strip_retainer_bore',3.15,25,at(s,w,y,z),rub,64))
  add('clip','strip-clip-'+str(len(D['stripClips'])),side,at(s,w-4.4,y,z),'lower',ex(.032,-.365,.015),rot)
  D['stripClips'].append(at(s,w,y,z))
 own('lower-seal-'+side,[q],side,'lower',ex(-.065,-.30,0))
 # Slender protective strip follows the lower painted panel, without
 # recreating the existing central rail protector or outer steel skin.
 q=long('slide_protect.'+side+'.lower_panel_protector',s,-1657,-2409,[(1.55,-4.8),(2.35,-5.2),(3.65,-3.3),(4.1,3.7),(3.2,6.0),(1.7,5.1)],rub_lip,dy=13.5)
 own('panel-protector-'+side,[q],side,'lower',ex(.065,-.40,0))
 # Secondary narrow front-edge sealing strip, visible in EPC as a separate
 # vertical part above belt line. No exact variant or material claim.
 p=[(-16.1,-2.8),(-15.5,-2.1),(-15.5,1.8),(-16.7,3.1),(-18.9,4.2),(-19.25,2.15),(-17.7,.8),(-17.6,-2.5)]
 vs=[];fs=[];J=70;N=len(p)
 for j in range(J+1):
  t=j/J;y=mix(640,1031,t);z=frontwin(y)-4.2;sc=mix(.45,1,smooth(min(t,1-t)/.04))
  for dx,dz in p:vs.append(winpt(s,y,z+dz*sc,-17.4+(dx+17.4)*sc))
 for j in range(J):
  for k in range(N):
   l=(k+1)%N;fs.append((j*N+k,j*N+l,(j+1)*N+l,(j+1)*N+k))
 fs.extend([tuple(reversed(range(N))),tuple(range(J*N,(J+1)*N))])
 q=mesh('slide_protect.'+side+'.secondary_front_edge_weatherstrip',vs,fs,rub,True)
 own('secondary-seal-'+side,[q],side,'lower',ex(-.045,.055,.075))
(P/'body_slide_protection_positions.json').write_text(json.dumps(dict(assets=pos,instances=instances,datum=datum),indent=2)+'\n')
print('SLIDE_PROTECTION_ASSETS',len(pos),'INSTANCES',len(instances))
