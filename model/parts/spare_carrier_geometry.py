"""Shared visual carrier geometry, using build_body_floor mesh helpers.
EPC 510121 temporary spare carrier 51900-18010 and cover clamp
64777-32030. A reconstructed long upper stud accommodates the existing
educational well/cover; no real fit, torque or thread spec is asserted."""
import math
def spare_lathe_ring(name,prof,m,N=96):
 V=[];F=[]
 for r,y in prof:
  V.extend((r*math.cos(2*math.pi*j/N),y,-3075+r*math.sin(2*math.pi*j/N)) for j in range(N))
 for k in range(len(prof)):
  l=(k+1)%len(prof)
  for j in range(N):q=(j+1)%N;F.append((k*N+j,k*N+q,l*N+q,l*N+j))
 return mesh(name,V,F,m,True)
def thread_phase(y,a):
 p=((y-82.6)/1.85-a/(2*math.pi))%1
 return 1-abs(2*p-1)
def spare_carrier_objects():
 # Lower and upper threaded sections continuous, with smooth shank
 # between them. Ends pass through existing open anchor and cover.
 N=48;K=700;V=[];F=[]
 lo=82.6;hi=290.7
 for k in range(K+1):
  y=lo+(hi-lo)*k/K
  fade=max(0,min(1,(114-y)/3)) if y<114 else max(0,min(1,(y-270)/3))
  for j in range(N):
   a=2*math.pi*j/N;r=4.65+.55*fade*thread_phase(y,a)
   V.append((r*math.cos(a),y,-3075+r*math.sin(a)))
 for k in range(K):
  for j in range(N):l=(j+1)%N;F.append((k*N+j,k*N+l,(k+1)*N+l,(k+1)*N+j))
 F.extend([tuple(reversed(range(N))),tuple(range(K*N,(K+1)*N))])
 sh=mesh('spare_carrier.integral_two_threaded_ends_and_shank',V,F,zinc,True)
 # Dished stamped washer: flange follows the existing rim around
 # central bore; base clearance verified separately against wheel.
 prof=[(4.55,225),(10,225),(18,216.0),(28,212.45),(35,212.40),(42,212.40),(43,213.2),(42,214.1),(35,214.1),(27.5,214.1),(16.5,218.1),(9.5,227),(4.55,227)]
 dish=spare_lathe_ring('spare_carrier.integral_pressed_dished_retainer',prof,zinc)
 # Integral butterfly-style grip on tapered central hub.
 hub=spare_lathe_ring('spare_carrier.integral_central_grip_hub',[(4.55,226.8),(10.8,226.8),(10.8,239.8),(8.6,241),(4.55,241)],zinc)
 # Rounded opposing wings, matching EPC silhouette; not a separate
 # unthreaded tool. The centre opening is intentionally occupied by shaft.
 left=box('spare_carrier.integral_wing_left',(-14.0,238.1,-3075),(19.6,5.6,15),zinc,2)
 right=box('spare_carrier.integral_wing_right',(14.0,238.1,-3075),(19.6,5.6,15),zinc,2)
 return [sh,dish,hub,left,right]
def spare_cover_clamp_objects():
 dark=mat('Black moulded spare wheel cover clamp',(.06,.065,.065),.04,.75)
 insert=mat('Zinc plated captive nut',(.58,.59,.55),.83,.35)
 # Thin rounded circular disk, actual annular centre opening.
 prof=[(7.35,281.65),(41.3,281.65),(43.4,282.2),(44,283.0),(43.5,284.4),(41.2,285.0),(7.35,285.0)]
 disk=spare_lathe_ring('spare_cover_clamp.integral_round_disk',prof,dark)
 obs=[disk]
 # Two raised curved finger-grip lobes in the observed photo, with
 # rounded boundary roots and open gaps.
 for sign in (-1,1):
  V=[];F=[];N=52;R=10
  for layer in (0,1):
   for i in range(N+1):
    u=i/N;a=(.18+u*(math.pi-.36))+(math.pi if sign<0 else 0)
    s=math.sin(math.pi*u)
    for j in range(R+1):
     v=j/R;r=8.2+(27.1-8.2)*v
     y=284.9 if layer==0 else 285.15+5.4*(s**.20)*(.55+.45*math.sin(math.pi*v))
     V.append((r*math.cos(a),y,-3075+r*math.sin(a)))
  L=(N+1)*(R+1)
  for i in range(N):
   for j in range(R):
    a=i*(R+1)+j;b=a+R+1;F.extend([(a,a+1,b+1,b),(L+a,L+b,L+b+1,L+a+1)])
  edge=list(range(R+1))+[(i+1)*(R+1)+R for i in range(N)]+[N*(R+1)+j for j in range(R-1,-1,-1)]+[i*(R+1) for i in range(N-1,0,-1)]
  for j,a in enumerate(edge):b=edge[(j+1)%len(edge)];F.append((a,b,L+b,L+a))
  obs.append(mesh('spare_cover_clamp.integral_curved_grip_lobe',V,F,dark,True))
 # Real captive open metal nut with helical bore. Model tolerances
 # chosen solely to avoid overlap with the illustrative carrier stud.
 N=72;K=48;V=[];F=[]
 for wall in (0,1):
  for k in range(K+1):
   y=281.7+9.55*k/K
   for j in range(N):
    a=2*math.pi*j/N;r=7.55 if wall else 5.47+.56*thread_phase(y,a)
    V.append((r*math.cos(a),y,-3075+r*math.sin(a)))
 H=(K+1)*N
 for base in (0,H):
  for k in range(K):
   for j in range(N):l=(j+1)%N;F.append((base+k*N+j,base+k*N+l,base+(k+1)*N+l,base+(k+1)*N+j))
 for k in (0,K):
  for j in range(N):a=k*N+j;b=k*N+(j+1)%N;F.append((a,b,H+b,H+a))
 obs.append(mesh('spare_cover_clamp.integral_captive_threaded_nut',V,F,insert,True))
 return obs
