"""Original EXZ10 rear quarter window garnish and removable covers.
Educational contour reconstruction from catalog and removed-part photographs."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_body_quarter.py').read_text().split('import os\nrail_only')[0])
trim=material('Light blue-grey textured interior garnish',(.48,.50,.51,1),.02,.73)
body=material('Rear garnish reverse-side polymer',(.30,.32,.33,1),.02,.75)
def face(y,z,s):return sx(y,z,s,True)-s*43
# Broad upper quarter panel, open window and return lip. Coordinates follow
# the existing reconstructed glass envelope rather than a generic window.
outer=rounded_polygon([(634,-2518),(634,-3380),(1103,-3127),(1103,-2548)],.075,8)
inner=rounded_polygon([(669,-2670),(669,-3312),(1077,-3092),(1077,-2753)],.045,8)
def ring(s):
 # contour profiles run from the inner return to the outer return, making a
 # thin open-backed shell, with real through opening and rolled lip edges.
 profiles=[(0,10),(.015,4),(.045,0),(.15,-2),(.5,-3),(.85,-2),(.96,0),(1,9),
 (.985,9),(.945,2),(.85,0),(.5,-1),(.15,0),(.045,2),(.015,6),(0.012,10)]
 vs=[];fs=[];N=len(inner)
 for t,dep in profiles:
  for a,b in zip(inner,outer):
   y,z=(mix(a[i],b[i],t) for i in range(2));vs.append((face(y,z,s)+s*dep,y,z))
 for j in range(len(profiles)):
  k=(j+1)%len(profiles)
  for i in range(N):h=(i+1)%N;fs.append((j*N+i,j*N+h,k*N+h,k*N+i))
 return mesh('rear_garnish.curved_window_surround',vs,fs,trim,True)
def slot(y,z,h,w,slope):
 return rounded_polygon([(y+dy,z+slope*dy+dz) for dy,dz in [(-h/2,-w/2),(-h/2,w/2),(h/2,w/2),(h/2,-w/2)]],.3,8)
def cap(s,outline):
 cy=sum(y for y,z in outline)/len(outline);cz=sum(z for y,z in outline)/len(outline)
 N=len(outline);vs=[];fs=[]
 # raised rounded cover face with recessed back, fits the separate aperture
 for factor,dep in [(.10,-4),(.82,-4),(.96,-2),(1,1),(.96,2),(.94,0),(.82,-2),(.10,-2)]:
  for y,z in outline:
   y=mix(cy,y,factor);z=mix(cz,z,factor);vs.append((face(y,z,s)+s*dep,y,z))
 for j in range(7):
  for i in range(N):k=(i+1)%N;fs.append((j*N+i,j*N+k,(j+1)*N+k,(j+1)*N+i))
 fs.extend([tuple(reversed(range(7*N,8*N))),tuple(range(N))])
 return mesh('rear_garnish.removable_narrow_cover',vs,fs,trim,True)
def save_trim(n,obs):
 save(n,obs);(OUT/('body-quarter-'+n+'.glb')).rename(OUT/('body-roof-side-trim-'+n+'.glb'))
import os
belt_only=os.environ.get("REAR_BELT_GARNISH_ONLY")=="1"
old=json.loads((P/"body_roof_side_trim_positions.json").read_text()) if belt_only else {}
instances=[];datum={}
for side,s in [('rh',1),('lh',-1)]:
 q=ring(s);obs=[q]
 # Refitted horizontal webbing passage, separate visual guide mounting bore
 # and unchanged removable rear cover.
 fslot=slot(891,-2632,15,54,0)
 mount=[(924+6.4*cos(2*pi*i/64),-2632+6.4*sin(2*pi*i/64)) for i in range(64)]
 cslot=slot(824,-3254,123,24,.54)
 # Triangulate curved ring prior to booleans for a deterministic closed input.
 bpy.context.view_layer.objects.active=q;md=q.modifiers.new('Triangulate curved ring','TRIANGULATE');bpy.ops.object.modifier_apply(modifier=md.name)
 cut(q,prism('_cover_opening',cslot,X0-1200,X0+1200,body));print('COVER_CUT',side,len(q.data.polygons),flush=True)
 cut(q,prism('_forward_slot',fslot,X0-1200,X0+1200,body));print('FRONT_CUT',side,len(q.data.polygons),flush=True)
 cut(q,prism('_visual_guide_mount_opening',mount,X0-1200,X0+1200,body))
 # Backside stiffening webs and tabs follow curved lower return.
 for k,z in enumerate([-2600,-2790,-2980,-3170,-3330]):
  y=644; x=face(y,z,s)+s*7
  obs.append(box('rear_garnish.integral_lower_attachment_tab',(x,y-7,z),(2.2,18,21),trim,.8))
 for y,z in [(745,-2600),(985,-2640),(725,-3330),(1015,-3176)]:
  x=face(y,z,s)+s*2.4
  obs.append(box('rear_garnish.hidden_stiffening_rib',(x,y,z),(4.5,17,2.0),body,.5))
 # Confirmed clip type is reused, not duplicated in the catalogue. Estimated
 # two discrete carrier sites selected in broad molded margins.
 for k,(y,z) in enumerate([(757,-2600),(700,-3323)]):
  x=face(y,z,s)+s*8
  carrier=box('rear_garnish.clip_carrier',(x,y,z),(2.5,19,19),trim,1)
  cut(carrier,prism('_clip_carrier_opening',slot(y,z,10,10,0),X0-1200,X0+1200,body));obs.append(carrier)
  instances.append(dict(id='clip-'+str(k+1)+'-'+side,side=side,p=[v*.001 for v in (x+s*5.8,y,z)],rot=[0,0,0] if s>0 else [0,pi,0],ex=[s*.12,.04,0]))
 if belt_only:
  n='garnish-'+side;save(n,obs,[v*1000 for v in old['assets'][n]]);(OUT/('body-quarter-'+n+'.glb')).rename(OUT/('body-roof-side-trim-'+n+'.glb'))
 else:
  save_trim('garnish-'+side,obs)
  save_trim('cover-'+side,[cap(s,inset(cslot,.88))])
 datum[side]=dict(window=[850,-2940],frontSlot=[891,-2632],cover=[824,-3254],beltGuideMount=[924,-2632])
(P/'body_roof_side_trim_positions.json').write_text(json.dumps(dict(assets=old['assets'] if belt_only else pos,instances=old['instances'] if belt_only else instances,datum=datum),indent=2)+'\n')
print('ROOF_SIDE_TRIM_ASSETS',len(pos),'CLIPS',len(instances))
