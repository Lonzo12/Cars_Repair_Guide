"""Original rear seatback trim clips and LH silencer pad. EPC 710579P."""
from pathlib import Path
P=Path(__file__).resolve().parent
h=(P/'build_front_seat_cushions.py').read_text().split('# Actual through-apertures')[0]
exec(h.replace("'body-seat-cushion-'","'body-rear-seat-retainer-'"))
h=(P/'build_front_seat_tracks.py').read_text()
exec(h[h.index('def radial('):h.index('lev=[(-17,4.4')])
dark=mat('Dark grey nylon trim retainer',(.14,.16,.175),.015,.79)
grey=mat('Blue-grey nylon rear lower trim fastener',(.195,.218,.24),.025,.76)
felt=mat('Charcoal noise-isolating felt',(.078,.084,.089),0,.985)
TH=math.radians(12);CS=cos(TH);SN=sin(TH);BY=350;BZ=-2377
def T(x,s,d):return (x,BY+s*CS+d*SN,BZ-s*SN+d*CS)
def profile(length,r,head,tree):
 lev=[(-length,1.7,'round'),(-length+1.65,r*.70,'round')]
 if tree:
  for i in range(4):
   y=-length+2.1+i*3.6
   lev.extend([(y,r*.69,'round'),(y+1.2,r,'round'),(y+1.5,r*.99,'round'),(y+1.75,r*.69,'round')])
 else:
  lev.extend([(-length+2.3,r*.92,'round'),(-length+4.4,r,'round'),(-length+6.4,r*.69,'round'),(-length+8.8,r*.89,'round'),(-length+10.3,r*.67,'round')])
 lev.extend([(-1.7,r*.75,'round'),(-.1,r*.74,'round'),(0,head-.35,'round'),(.42,head,'round'),(1.55,head-.13,'round'),(2.20,head-.8,'round'),(2.6,head-2.0,'round')])
 return lev
for n,r,head,l,m,ref,ru in [
 ('cover-clip',3.58,7.7,20,dark,'90467-07049-B7','Клипса обивки задней спинки'),
 ('lower-clip',4.03,7.6,20,grey,'90467-08198-B3','Клипса нижней части задней спинки')]:
 finish(n,[radial(n+'.molded_cap_tapered_retention_stem',profile(l,r,head,n=='cover-clip'),m)],ru,'Rear seatback dark grey push retainer',ref,(0,0,0))
# Notched elongated felt patch, with true thin solid cross section.
outline=[(-31,-108),(15,-108),(15,-96),(28,-96),(28,103),(24,109),(-26,109),(-31,105),(-31,-91),(-24,-91),(-24,-99),(-31,-99)]
q=pierced('silencer_pad.notched_die_cut_felt',outline,[],lambda x,s,d:(x,s,d),4.8,felt)
finish('silencer',[q],'Противошумная прокладка левой задней спинки','Rear seatback silencer pad B','71672-46010',(0,0,0))
d=json.loads((P/'rear_seat_backs_positions.json').read_text())['datum']['backs']
for a in d:
 side=a['side']
 for st in a['retainers']:
  p=T(a['cx']+st['x'],st['s'],st['d'])
  instances.append(dict(id=side+'-'+st['name'],asset=st['kind'],p=[round((p[0]+CX)*.001,8),round(p[1]*.001,8),round(p[2]*.001,8)],r=[-pi/2-TH,0,0],side=side,group=side+'-'+st['kind'],ex=[0,-.035,-.13]))
# Pad is in LH rear cavity, off-center just beside the center stiffener.
p=T(-219-38,286,-42.2)
instances.append(dict(id='lh-silencer',asset='silencer',p=[round((p[0]+CX)*.001,8),round(p[1]*.001,8),round(p[2]*.001,8)],r=[-TH,0,0],side='lh',group='lh-silencer',ex=[-.075,0,-.14]))
(P/'rear_seat_retainers_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,stations=d),ensure_ascii=False,indent=2)+'\n')
print('REAR_SEAT_RETAINERS',len(assets),len(instances))
