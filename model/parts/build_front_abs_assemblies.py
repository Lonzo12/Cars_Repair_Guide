"""Front wheel speed sensors and reluctor rings; share existing CV/knuckle instances."""
from pathlib import Path
import json
from math import pi,cos,sin,asin,atan2
P=Path(__file__).resolve().parent
E='https://xparts.kbsr.co.jp/chassis/EXZ10/abs-vsc-05-1997-9705'
D='https://xparts.kbsr.co.jp/catalog/M/83d/83d04d871f4e6cc783202b45e823c749.png'
M='https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=131'
G='https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=127'
src=[E,D,M,G]
cert='Учебная реконструкция передних датчиков скорости Toyota Raum EXZ10 2000 2WD по каталожным схемам и руководству. Наружные ШРУСы и кулаки используются из прежней модели. Профили датчика и зубчатого кольца, число зубьев (48 условно), зазор, крепление и трасса кабеля оценочные, не заводская CAD и не руководство по ремонту.'
rows=[
('front-reluctor','Зубчатый ротор переднего датчика скорости ABS (условный профиль)','Front wheel speed sensor reluctor ring (illustrative)',None),
('front-sensor-rh','Правый передний датчик скорости ABS с кабелем и разъёмом','Right front wheel speed sensor','89542-10020'),
('front-sensor-lh','Левый передний датчик скорости ABS с кабелем и разъёмом','Left front wheel speed sensor','89543-10020'),
('front-sensor-bolt','Болт крепления переднего датчика скорости','Front wheel speed sensor mounting bolt','91651-B0620'),
('front-cable-bolt','Болт крепления кронштейна кабеля переднего датчика скорости','Front wheel speed sensor cable bracket bolt','91651-A0614')]
def pid(n):return 'engine.brakes.abs_'+n.replace('-','_')
p=P/'parts.json';reg=json.loads(p.read_text());new=[]
for n,ru,en,ref in rows:
 asset='public/parts/raum-5efe/abs-modulator-'+n+'.glb';assert (P.parent.parent/asset).is_file(),asset
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant='Toyota Raum EXZ10 2000 2WD; передняя ось, учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres, local outer CV datum; hardware native',sources=src,geometryCertainty=cert))
reg['parts']=[q for q in reg['parts'] if not q['id'].startswith('engine.brakes.abs_front_')]+new
for k in ['engine.suspension.front_hub_knuckle_lh','engine.suspension.front_hub_knuckle_rh']:
 q=next(x for x in reg['parts'] if x['id']==k);q['sources']=list(dict.fromkeys(q.get('sources',[])+src))
 warn=' Добавлено условное литое ухо крепления переднего ABS-датчика с реальными отверстиями; заводские размеры не измерены.'
 if warn not in q['geometryCertainty']:q['geometryCertainty']+=warn
p.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
def rnd(v):return [round(x,9) for x in v]
def mm(v):return rnd([x/1000 for x in v])
def add(a,b):return rnd([x+y for x,y in zip(a,b)])
def mat(a):
 x,y,z=a;cx,sx=cos(x),sin(x);cy,sy=cos(y),sin(y);cz,sz=cos(z),sin(z)
 return [[cy*cz,-cy*sz,sy],[cx*sz+sx*sy*cz,cx*cz-sx*sy*sz,-sx*cy],[sx*sz-cx*sy*cz,sx*cz+cx*sy*sz,cx*cy]]
def mul(a,b):return [[sum(a[i][k]*b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def vec(M,a):return rnd([sum(x*y for x,y in zip(r,a)) for r in M])
def euler(R):
 y=asin(max(-1,min(1,R[0][2])))
 if abs(R[0][2])<.9999999:x,z=atan2(-R[1][2],R[2][2]),atan2(-R[0][1],R[0][0])
 else:x,z=atan2(R[2][1],R[1][1]),0
 return rnd([x,y,z])
def one(side):
 sg=1 if side=='rh' else -1
 context=dict(id='context',title='Существующий наружный ШРУС и поворотный кулак',instances=[])
 system=dict(id='sensors',title='Зубчатый ротор, датчик, кабель и крепёж',instances=[])
 def at(g,id,n,x,y,z,e=(0,0,0),r=(0,0,0)):
  g['instances'].append(dict(id=id,partId=n if n.startswith('engine.') else pid(n),position=mm((x,z,-y)),rotation=rnd(r),explode=mm(e)))
 at(context,'outer-housing','engine.transmission.front_axle_outer_housing',0,0,0,(-90,0,0))
 at(context,'knuckle','engine.suspension.front_hub_knuckle_'+side,48,0,0,(95,0,0))
 at(system,'reluctor','front-reluctor',0,0,0,(-60,0,0))
 at(system,'sensor','front-sensor-'+side,0,0,0,(0,75,-sg*58))
 angle=-sg*pi*55/180
 at(system,'sensor-bolt','front-sensor-bolt',13,-70*sin(angle),70*cos(angle),(20,125,-sg*75),(angle,0,0))
 for j,(x,y,z) in enumerate([(-107,sg*75,156),(-150,sg*111,318)],1):
  at(system,'cable-bolt-'+str(j),'front-cable-bolt',x+3,y,z,(40,40,-sg*75),(0,0,-pi/2))
 gs=[context,system];vis=[i['id'] for g in gs for i in g['instances']]
 return dict(id='front_abs_'+side,title=('Правый' if side=='rh' else 'Левый')+' передний датчик ABS Toyota Raum',subtitle='Датчик · кабель · зубчатый ротор · крепление · существующий кулак и ШРУС',group='brakes',description=cert,sources=src,direction=[1.4,.8,1.4],groups=gs,initialVisible=vis)
lh,rh=one('lh'),one('rh')
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems')
car['groups']=[g for g in car['groups'] if not g['id'].startswith('frontabs-')]
car['sections']=[s for s in car['sections'] if not s['id'].startswith('frontabs-')]
car['initialVisible']=[x for x in car['initialVisible'] if not x.startswith('frontabs/')]
car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith('frontabs/')}
previous={i['id']:i for g in car['groups'] for i in g['instances']}
groups=[];sections=[];visible=[]
for a,side in [(lh,'lh'),(rh,'rh')]:
 ax=previous['axles/'+side+'/outer-housing'];B=mat(ax['rotation']);off=ax['position'];sg=-1 if side=='lh' else 1
 sec=dict(id=side,title=a['title'],sourceAssembly=a['id'],groupIds=[]);sections.append(sec)
 shared=['axles/'+side+'/outer-housing','wheelends/'+side+'/knuckle']
 carsec=dict(id='frontabs-'+side,title=a['title'],sourceAssembly=a['id'],groupIds=[],sharedInstanceIds=shared);car['sections'].append(carsec)
 for g in a['groups']:
  q=dict(id=side+'__'+g['id'],title=g['title'],instances=[]);groups.append(q);sec['groupIds'].append(q['id'])
  v=dict(id='frontabs-'+q['id'],title=q['title'],instances=[])
  for i in g['instances']:
   uid=side+'/'+i['id'];j={**i,'id':uid,'position':add(off,vec(B,i['position'])),'rotation':euler(mul(B,mat(i['rotation']))),'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'explode':add(vec(B,i['explode']),[sg*.10,0,0]),'sectionExplode':[sg*.22,0,0]}
   if i['id'] in ('outer-housing','knuckle'):
    prev=previous[shared[0 if i['id']=='outer-housing' else 1]];j['position']=prev['position'];j['rotation']=prev['rotation']
    car['physicalAliases']['frontabs/'+uid]=prev['id']
   else:
    vi={**j,'id':'frontabs/'+uid,'sectionExplode':[sg*.42,0,0]}
    v['instances'].append(vi);car['initialVisible'].append(vi['id'])
   q['instances'].append(j);visible.append(uid)
  if v['instances']:car['groups'].append(v);carsec['groupIds'].append(v['id'])
pair=dict(id='front_abs_wheel_sensors',title='Передние датчики скорости ABS Toyota Raum — две стороны',subtitle='Два зубчатых ротора, два датчика с кабелем и крепёж',group='brakes',description=cert+' Две стороны установлены на условные оси существующих ШРУСов; кулаки и ШРУСы не дублируются в общей машине.',sources=src,direction=[1.4,.8,1.4],groups=groups,initialVisible=visible,sections=sections)
car['sources']=list(dict.fromkeys(car['sources']+src));note=' Передние датчики скорости и иллюстративные зубчатые роторы установлены на обеих передних осях; трассы кабелей и зазоры оценочные.'
if note not in car['description']:car['description']+=note
vd['assemblies']=[a for a in vd['assemblies'] if a['id'] not in [lh['id'],rh['id'],pair['id']]]+[lh,rh,pair]
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for a in (lh,rh,pair,car):
 i=[i for g in a['groups'] for i in g['instances']];print(a['id'],len(i),len({v['partId'] for v in i}),len(a['initialVisible']),len(a.get('sections',[])),len(a.get('physicalAliases',{})))
