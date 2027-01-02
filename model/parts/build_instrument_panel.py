"""Original educational EXZ10 instrument panel, EPC 550637-D and 2000 cabin photo.
Shell is drafted in an unfolded (lateral x, profile s) plane and mapped
to a curved continuous moulding; every opening is a genuine mesh boundary.
Dimensions, surface contour and attachment not measured; no SRS internals.
"""
from pathlib import Path
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from collections import Counter
import bpy,bmesh,math,json,random
P=Path(__file__).resolve().parent
exec((P/'build_body_floor.py').read_text().split('# Front passenger foot wells')[0].replace("'body-floor-'+name+'.glb'","'body-instrument-panel-'+name+'.glb'"))
polymer=mat('Dark gray fine-grain moulded dash',(.105,.115,.125),0,.75)
black=mat('Dark graphite instrument cluster surround',(.027,.031,.036),0,.72)
fascia=mat('Graphite radio opening finish',(.063,.069,.076),0,.62)
edge=mat('Moulded cut edge',(.067,.073,.08),0,.78)
def tex(m,seed,col):
 img=bpy.data.images.new('Original micrograin '+str(seed),64,64,alpha=True);rng=random.Random(seed);px=[]
 for j in range(64):
  for i in range(64):
   a=(rng.random()-.5)*.045+.009*math.sin(i*1.7+j*.8);px.extend((max(0,col[0]+a),max(0,col[1]+a),max(0,col[2]+a),1))
 img.pixels.foreach_set(px);img.pack()
 n=m.node_tree.nodes.new('ShaderNodeTexImage');n.image=img;n.extension='REPEAT';m.node_tree.links.new(n.outputs['Color'],m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
tex(polymer,160,(.34,.355,.37));tex(black,161,(.18,.19,.2));tex(fascia,162,(.26,.27,.28))
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def ccw(L):return L if sum(a*d-b*c for (a,b),(c,d) in zip(L,L[1:]+L[:1]))>0 else L[::-1]
def rounded(L,r=10,steps=8):
 out=[]
 for i,p in enumerate(L):
  a,b,c=map(Vector,(L[i-1],p,L[(i+1)%len(L)]))
  l=b+(a-b)*min(.33,r/(a-b).length);q=b+(c-b)*min(.33,r/(c-b).length)
  out.extend(tuple((1-t)**2*l+2*(1-t)*t*b+t*t*q) for t in (k/steps for k in range(steps+1)))
 return ccw(out)
def rr(x,s,w,h,r):return rounded([(x-w/2,s-h/2),(x+w/2,s-h/2),(x+w/2,s+h/2),(x-w/2,s+h/2)],r)
def inside(p,L):
 x,z=p;return sum((a[1]>z)!=(b[1]>z) and x<(b[0]-a[0])*(z-a[1])/(b[1]-a[1])+a[0] for a,b in zip(L,L[1:]+L[:1]))%2==1
def distance(p,L):
 x,z=p;out=1e9
 for (a,b),(c,d) in zip(L,L[1:]+L[:1]):
  dx=c-a;dz=d-b;t=max(0,min(1,((x-a)*dx+(z-b)*dz)/(dx*dx+dz*dz)));out=min(out,math.hypot(x-a-t*dx,z-b-t*dz))
 return out
def dense(L):
 q=[]
 for a,b in zip(L,L[1:]+L[:1]):
  n=max(1,math.ceil(math.dist(a,b)/12));q.extend(tuple(a[k]+(b[k]-a[k])*i/n for k in (0,1)) for i in range(n))
 return q
# Continuous swept upper and lower surface; the crown above the RH cluster
# and high centre stack are integral features of the main moulding.
profile=[(-140,397,-925),(-75,453,-902),(0,511,-874),(70,566,-887),(150,646,-899),(235,724,-893),(290,763,-865),(350,779,-805),(430,766,-710),(520,718,-620),(600,661,-531),(640,629,-481)]
def spline(s,k):
 for i in range(len(profile)-1):
  a,b=profile[i:i+2]
  if s<=b[0] or i==len(profile)-2:
   t=(s-a[0])/(b[0]-a[0]);p=profile[max(0,i-1)];q=profile[min(i+2,len(profile)-1)]
   m0=(b[k]-p[k])/(b[0]-p[0])*(b[0]-a[0]);m1=(q[k]-a[k])/(q[0]-a[0])*(b[0]-a[0])
   return (2*t**3-3*t*t+1)*a[k]+(t**3-2*t*t+t)*m0+(-2*t**3+3*t*t)*b[k]+(t**3-t*t)*m1
def surface(x,s):
 y=spline(s,1);z=spline(s,2);side=(abs(x)/700)**2
 # sculpt the passenger lobe and the swept lower edge; recess outer ends
 # to the windshield and pillar trim, not a perfectly rectangular dashboard.
 y+=64*math.exp(-((x+385)/255)**4)*(1-smooth(s/230))
 y+=32*math.exp(-((x-500)/150)**4)*math.exp(-((s-300)/110)**4)
 y+=17*math.exp(-(x/150)**4)*math.exp(-((s-250)/150)**4)
 y-=25*side*smooth((s-100)/230)
 z+=32*side*(1-smooth((s-230)/300))
 z-=12*math.exp(-(x/160)**4)*math.exp(-((s-200)/170)**4)
 return Vector((x,y,z))
def normal(x,s):
 a=surface(x+.1,s)-surface(x-.1,s);b=surface(x,s+.1)-surface(x,s-.1)
 n=a.cross(b).normalized()
 # parameter increases up and forward, outward face rearward then upward
 return -n
def point(x,s,off):return tuple(surface(x,s)+off*normal(x,s))
def solid(name,L,holes,lo,hi,m,step=10):
 loops=[dense(L)]+[dense(h) for h in holes];pts=[];edges=[];faces=[]
 for h in loops:
  k=len(pts);pts.extend(h);edges.extend((k+i,k+(i+1)%len(h)) for i in range(len(h)));faces.append(list(range(k,k+len(h))))
 for x in range(math.floor(min(p[0] for p in L)),math.ceil(max(p[0] for p in L)),step):
  for s in range(math.floor(min(p[1] for p in L)),math.ceil(max(p[1] for p in L)),step):
   p=(x+.217,s+.313)
   if inside(p,L) and not any(inside(p,h) for h in holes) and all(distance(p,h)>1.5 for h in loops):pts.append(p)
 V,E,F,_,_,of=delaunay_2d_cdt([Vector(p) for p in pts],edges,faces,1,.00001,True)
 fs=[tuple(f) for f,ids in zip(F,of) if len(f)==3 and 0 in ids and len(ids)==1];used=sorted(set(i for f in fs for i in f));mp={k:i for i,k in enumerate(used)};V=[tuple(V[k]) for k in used];fs=[tuple(mp[k] for k in f) for f in fs];N=len(V)
 v=[point(x,s,lo) for x,s in V]+[point(x,s,hi) for x,s in V];bd=Counter(tuple(sorted((a,b))) for f in fs for a,b in zip(f,f[1:]+f[:1]))
 q=mesh(name,v,fs+[tuple(N+k for k in reversed(f)) for f in fs]+[(a,b,b+N,a+N) for (a,b),n in bd.items() if n==1],m,True)
 q.data.materials.append(edge);uv=q.data.uv_layers.new(name='Procedural grain')
 for f in q.data.polygons:
  if f.index>=2*len(fs):f.material_index=1;f.use_smooth=False
  for k in f.loop_indices:
   x,s=V[q.data.loops[k].vertex_index%N];uv.data[k].uv=(x/30,s/30)
 return q
# Lower exterior edge steps up under the driver's column and glove door.
outer=rounded([(-680,105),(-666,-102),(-624,-130),(-171,-130),(-147,13),(-135,0),(150,0),(173,72),(308,95),(368,114),(610,112),(660,94),(681,140),(687,216),(655,336),(620,465),(677,595),(658,640),(-655,640),(-682,595),(-620,465),(-658,336),(-686,210)],18)
# Main panel apertures, with actual lips represented by later separate inserts.
meter=rounded([(345,165),(593,165),(608,205),(594,263),(569,286),(427,285),(365,255),(339,208)],19)
radio=rr(0,235,269,132,15)
vent=rr(0,147,267,41,8)
heater=rr(0,84,255,63,11)
glove=rounded([(-617,-107),(-177,-107),(-178,98),(-202,127),(-381,118),(-575,143),(-605,126)],20)
airbag=rr(-383,356,354,112,27)
side_l=rr(-605,207,111,47,12)
side_r=rr(649,188,55,44,9)
def_l=rr(-355,535,414,21,9);def_r=rr(355,535,414,21,9)
top_l=rr(-573,400,60,44,11);top_r=rr(573,400,60,44,11)
holes=[meter,radio,vent,heater,glove,airbag,side_l,side_r,def_l,def_r,top_l,top_r]
assert all(all(inside(p,outer) for p in h) for h in holes)
q=solid('instrument_panel.single_curved_hollow_moulding',outer,holes,-3.2,0,polymer)
save('main',[q],(0,705,-720))
# Separate cluster and radio finish rings: genuine openings, not graphics.
# Stay inside their aperture with a measured-to-model 1.8 mm clearance.
def shrink(L,c,f):return [tuple(c[k]+(p[k]-c[k])*f for k in (0,1)) for p in L]
q=solid('instrument_cluster_finish.curved_recessed_bezel',shrink(meter,(491,220),.969),[shrink(meter,(491,220),.81)],-8,1.8,black,7)
save('meter-bezel',[q],(491,730,-870))
q=solid('central_radio_finish.curved_open_bezel',shrink(radio,(0,235),.965),[rr(0,235,223,101,10)],-7,1.6,fascia,7)
save('radio-bezel',[q],(0,735,-890))
(P/'instrument_panel_positions.json').write_text(json.dumps(positions,indent=2)+'\n')
print('INSTRUMENT_PANEL_ASSETS',len(positions))
