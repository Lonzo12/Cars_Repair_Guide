"""Original EXZ10 interior pillar/kick-panel trim from EPC and genuine
removed-part silhouettes. Static illustrative geometry, not measured CAD."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_body_side.py').read_text().split('# Common width')[0])
CX=-103.45
light=material('Light bluish gray textured pillar polymer',(.48,.50,.51,1),.02,.73)
dark=material('Dark gray lower interior moulding',(.075,.085,.095,1),.025,.74)
ribmat=material('Moulded reverse side rib',(.22,.23,.24,1),.02,.75)
white=material('Translucent ivory nylon retaining clip',(.78,.79,.76,1),.025,.52)
def loc(s,x,y,z):return (CX+s*x,y,z)
# y, side width, central z, full section width, depth. Ends flare like the
# molded removed panels; actual dimensions and clip seating are estimates.
paths={
'a':[(610,759,-420,43,10),(626,755,-441,88,17),(655,745,-472,94,20),(700,734,-523,73,19),(755,723,-596,58,15),(840,705,-703,54,13),(930,682,-817,51,12),(1010,661,-920,50,12),(1060,643,-985,49,12),(1080,638,-1009,42,10),(1093,635,-1026,25,8)],
'b-upper':[(615,742,-1520,75,12),(635,739,-1521,82,14),(690,729,-1526,77,16),(760,715,-1530,69,15),(845,696,-1537,65,15),(925,678,-1543,65,15),(1005,658,-1548,66,13),(1076,640,-1550,78,10),(1104,635,-1550,90,9),(1114,633,-1550,76,8)],
'b-lower':[(237,748,-1503,118,11),(247,747,-1505,137,17),(275,746,-1507,126,19),(320,743,-1510,88,17),(405,736,-1513,82,13),(500,731,-1515,76,12),(580,729,-1519,75,11),(608,730,-1520,72,10)],
'cowl':[(242,678,-765,82,9),(255,675,-760,125,19),(281,666,-753,133,24),(316,659,-749,137,25),(350,650,-744,131,24),(382,646,-740,114,21),(405,643,-736,87,14),(415,640,-735,50,8)]}
def interp(y,rows):
 for (a,*v),(b,*w) in zip(rows,rows[1:]):
  if y<=b:
   t=max(0,min(1,(y-a)/(b-a)))
   return [p+(q-p)*t for p,q in zip(v,w)]
 return rows[-1][1:]
def station(key,s,y):
 x,z,w,dep=interp(y,paths[key])
 if key=='a':
  z-=42+12*math.exp(-((y-690)/70)**4);x-=28+12*max(0,(y-900)/230)
 return Vector(loc(s,x,y,z)),w,dep
def section(key,s,y):
 p,w,d=station(key,s,y);a=station(key,s,y-.2)[0];b=station(key,s,y+.2)[0];t=(b-a).normalized()
 q=Vector((0,t.z,-t.y)).normalized()
 # open edge return in width direction; rolling into the inner face.
 return p,q,w,d
def trim(n,key,s,mat):
 y0,y1=paths[key][0][0],paths[key][-1][0];M=max(50,int((y1-y0)/4));N=0;vs=[];fs=[]
 for j in range(M+1):
  y=y0+(y1-y0)*j/M;p,q,w,d=section(key,s,y)
  # Top face across a broad rounded crown with lip returns. Cabin-facing
  # surface sits inward, and back is open, not a solid extruded panel.
  outer=[(-.5*w,d),(-.49*w,d*.48),(-.44*w,3.3),(-.31*w,1.0),(-.14*w,0),(0,0),(.14*w,0),(.31*w,1.0),(.44*w,3.3),(.49*w,d*.48),(.5*w,d)]
  inner=[(-.5*w+2.0,d),(-.49*w+1.8,d*.48+.7),(-.44*w+1,5),(-.31*w,3),(-.14*w,2),(0,2),(.14*w,2),(.31*w,3),(.44*w-1,5),(.49*w-1.8,d*.48+.7),(.5*w-2,d)]
  prof=outer+inner[::-1];N=len(prof)
  for u,v in prof:
   # Rectangular recessed region surrounding the real upper belt-guide hole.
   recess=0
   if key=='b-upper':
    recess=3.1*math.exp(-((y-900)/75)**8-(u/17)**8)
   vs.append(tuple(p+u*q+Vector((s*(v+recess),0,0))))
 for j in range(M):
  for i in range(N):
   k=(i+1)%N;fs.append((j*N+i,j*N+k,(j+1)*N+k,(j+1)*N+i))
 fs.extend([tuple(reversed(range(N))),tuple(range(M*N,(M+1)*N))])
 return mesh(n,vs,fs,mat,True)
def x_cyl(n,r,h,p,mat):
 o=cyl(n,r,h,p,mat,N=48);o.rotation_euler.y=pi/2;return o
def save_trim(n,obs,origin=None):
 save(n,obs,origin)
 if not os.environ.get('BODY_SIDE_ONLY') or n in os.environ['BODY_SIDE_ONLY'].split(','):(OUT/('body-side-'+n+'.glb')).rename(OUT/('body-pillar-trim-'+n+'.glb'))
# Product photo: double circular flange with recessed base and tapered
# longitudinally ribbed spear, not the old generic triple-barb door card clip.
def lathe_x(n,profile,mat,segments=64):
 vs=[(x,r*cos(2*pi*i/segments),r*sin(2*pi*i/segments)) for x,r in profile for i in range(segments)]
 fs=[]
 for j in range(len(profile)-1):
  for i in range(segments):
   k=(i+1)%segments;fs.append((j*segments+i,j*segments+k,(j+1)*segments+k,(j+1)*segments+i))
 fs.extend([tuple(reversed(range(segments))),tuple(range((len(profile)-1)*segments,len(profile)*segments))])
 return mesh(n,vs,fs,mat,True)
# closed axial profile with hollow recess at lower end via Boolean.
q=lathe_x('pillar_clip.double_flange_and_tapered_core',[(-3,.01),(-3,5.1),(-2.4,5.8),(-.7,5.7),(-.5,4.5),(0,4.5),(.2,7.2),(.9,7.3),(1.5,6.1),(2.0,3.3),(5.8,3.15),(7.6,2.55),(10.1,.7),(10.7,.01)],white)
# cap the tiny axis end with plug cores; cutter makes real shallow round recess
# and preserves the double flange exterior. Cone ribs integrated visually.
cut(q,x_cyl('_clip_base_recess',1.7,3.4,(-3.4,0,0),white))
obs=[q]
for j in range(4):
 a=pi*j/2
 v=[(x,r*cos(a+t),r*sin(a+t)) for x,r in [(1.8,3.0),(4.5,4.45),(7,3.6),(10.5,.5)] for t in (-.14,.14)]
 f=[(2*k,2*k+1,2*k+3,2*k+2) for k in range(3)]
 o=mesh('pillar_clip.longitudinal_gripping_fin',v,f,white,True);bpy.context.view_layer.objects.active=o;mod=o.modifiers.new('Moulded fin','SOLIDIFY');mod.thickness=.00115;bpy.ops.object.modifier_apply(modifier=mod.name);obs.append(o)
save_trim('clip',obs,(0,0,0))
instances=[];datum={}
for side,s in [('rh',1),('lh',-1)]:
 for key in paths:
  n=key+'-'+side;mat=light if key in ('a','b-upper') else dark;obj=trim(n+'.open_moulded_shell',key,s,mat);obs=[obj];holes=[]
  # B upper approximate rectangular height-adjuster opening. Real restraint
  # assembly, wall thickness and mounting torque not modeled/verified.
  if key=='b-upper':
   p,w,d=station(key,s,905);cut(obj,box('_actual_adjuster_opening',tuple(p),(100,126,22),mat,5));holes.append(list(p))
  if key=='cowl':
   p,w,d=station(key,s,387);p.z-=12;cut(obj,x_cyl('_cowl_trim_fastener_hole',3.8,65,tuple(p),mat));holes.append(list(p))
  # Real hollow back with several short transverse stiffening webs;
  # leave the central adjuster opening and odd-shaped face unrestricted.
  ys={'a':[670,815,960,1070],'b-upper':[665,775,1000,1080],'b-lower':[275,355,470,566],'cowl':[265,310,363]}[key]
  for y in ys:
   p,q,w,d=section(key,s,y)
   # Small ribs on back of outer face, along cross-section normal.
   v=[tuple(p+q*u+Vector((s*x,dy,0))) for u in (-.26*w,.26*w) for x,dy in ((2.2,-1.1),(5.6,-1.1),(5.6,1.1),(2.2,1.1))]
   obs.append(mesh(n+'.integral_back_web',v,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],mat))
  if key=='a':
   for j,y in enumerate((720,970)):
    p,w,d=station(key,s,y);p.x+=s*3.4
    # attachment plate with actual central clip slot on hidden back
    pad=box(n+'.moulded_clip_carrier',tuple(p),(2.3,18,17),mat,.9)
    cut(pad,x_cyl('_carrier_clip_opening',5.2,35,tuple(p),mat));obs.append(pad)
    cp=p.copy();cp.x+=s*6.2
    instances.append(dict(id='clip-'+str(j+1)+'-'+side,name='clip',side=side,p=[v*.001 for v in cp],ex=[s*.10,.04,.03],rot=[0,0,0] if s>0 else [0,pi,0]))
  save_trim(n,obs);datum[n]={'holes':holes,'position':pos[n],'sample':list(station(key,s,{'a':850,'b-upper':735,'b-lower':390,'cowl':340}[key])[0])}
(P/'body_pillar_trim_positions.json').write_text(json.dumps(dict(assets=pos,instances=instances,datum=datum),indent=2)+'\n')
print('PILLAR_TRIM_ASSETS',len(pos),'CLIPS',len(instances))
