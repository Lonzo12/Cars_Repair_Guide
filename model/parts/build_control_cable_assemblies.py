"""Separate parts and estimated cable routing for Toyota Raum EXZ10."""
from pathlib import Path
from math import asin,atan2,sqrt,pi,sin,cos
import json
from cable_routes import ROUTES,FIXTURES
P=Path(__file__).resolve().parent
K='https://xparts.kbsr.co.jp/chassis/EXZ10/parking-brake-cable-05-1997-9705-exz10'
KD='https://xparts.kbsr.co.jp/catalog/M/e70/e70917df01f446adfb678e7b0084cfe9.png'
A='https://xparts.kbsr.co.jp/chassis/EXZ10/accelerator-link-05-1997-9705'
AD='https://xparts.kbsr.co.jp/catalog/M/b05/b057c5757c5ecdd679002aa0fe025c68.png'
M='https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf'
src=[K,KD,A,AD,M+'#page=125']
cert='Оригинальная учебная реконструкция по номенклатуре EXZ10 и схеме стояночного тормоза. Форма, размеры, длины трасс, посадки, положение креплений и защитной оболочки оценочные; не заводские чертежи и не указание по ремонту или прокладке тросов. Тросы показаны условно разобранными на оболочку и сердечник; в действительности поставляются узлами.'
rows=[]
for name,ru,en,oem in [('parking-one','троса стояночного тормоза №1','Parking brake cable No.1','46410-46010'),('parking-two','троса стояночного тормоза №2','Parking brake cable No.2','46420-46010'),('parking-three','троса стояночного тормоза №3','Parking brake cable No.3','46430-46010'),('accelerator','троса акселератора','Accelerator control cable','78180-46010')]:
 rows.extend([(name+'-sheath','Оболочка '+ru,en+' sheath with ferrules',oem+' (состав)'),(name+'-core','Стальной сердечник '+ru,en+' inner wire with terminals',oem+' (состав)')])
rows += [
 ('parking-intermediate-lever','Промежуточный рычаг стояночного тормоза','Parking brake intermediate lever','46320-46010'),
 ('parking-equalizer','Уравнитель тросов стояночного тормоза','Parking brake equalizer','46304-17020'),
 ('parking-support','Кронштейн опоры тросов стояночного тормоза','Parking brake cable support bracket','46451-46010'),
 ('parking-clip-one','Хомут крепления троса №1','Parking brake cable clamp no.1','90949-01799'),
 ('parking-clip-two','Хомут крепления троса №2','Parking brake cable clamp no.2','90949-01585'),
 ('parking-polymer-clip','Обойма троса стояночного тормоза','Parking brake cable retainer','90461-10641'),
 ('parking-heat-sleeve','Теплозащитная оболочка троса стояночного тормоза','Parking brake cable heat insulator','46439-46010'),
 ('parking-swivel-nut','Регулировочная гайка соединительного шарнира','Parking brake linkage swivel nut','90179-08061'),
 ('parking-clip-bolt','Болт крепления хомута троса','Parking cable bracket bolt','91651-40614'),
 ('parking-eye-spacer','Дистанционная шайба рычага троса','Parking brake linkage spacer','90560-08026'),
 ('parking-pin','Условный соединительный палец рычага','Parking brake linkage pin (illustrative)',None),
 ('parking-clevis-clip','Пружинный зажим малого диаметра','Parking brake retaining clip','90468-06063'),
 ('parking-e-ring','Разрезное стопорное кольцо соединения','Parking brake retaining ring','90468-08001'),
 ('accelerator-clamp','Хомут троса акселератора','Accelerator control cable clamp','78183-46010'),
]
def pid(n):
 return {'shared-nut':'engine.brakes.hydraulic_booster_firewall_nut','shared-acc-bolt':'engine.transmission.a244l_cooler_clamp_bolt','shared-bush':'engine.controls.pedal_parking_pivot_bush'}.get(n,'engine.controls.cable_'+n.replace('-','_'))
rp=P/'parts.json';reg=json.loads(rp.read_text());template=next(x for x in reg['parts'] if x['id']=='engine.controls.pedal_brake_arm');new=[]
for n,ru,en,oem in rows:
 asset='public/parts/raum-5efe/control-'+n+'.glb';assert (P.parent.parent/asset).is_file(),asset
 new.append(dict(template,id=pid(n),asset=asset,oemReference=oem,sources=src,geometryCertainty=cert,dimensionsMm=None,minimumTriangles=48))
 # Preserve the registry's actual Russian/English labels regardless of legacy fields.
 for k in ('title','nameRu','label'):
  if k in template:new[-1][k]=ru
 for k in ('nameEn','englishName'):
  if k in template:new[-1][k]=en
reg['parts']=[x for x in reg['parts'] if not x['id'].startswith('engine.controls.cable_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
def mm(v):return [round(x/1000,9) for x in v]
def group(id,title):return dict(id=id,title=title,instances=[])
def put(g,id,n,pos=(0,0,0),rot=(0,0,0),explode=(0,70,0),visible=True):
 g['instances'].append(dict(id=id,partId=pid(n),position=mm(pos),rotation=[round(x,9) for x in rot],explode=mm(explode),_visible=visible))
def tangent(name,p):
 pts=ROUTES[name];i=pts.index(p);a=pts[max(0,i-1)];b=pts[min(len(pts)-1,i+1)];d=[b[k]-a[k] for k in range(3)];l=sqrt(sum(x*x for x in d));return [x/l for x in d]
def yrot(d):
 # glTF local Y to tangent under Three.js XYZ Euler.
 return (atan2(d[2],d[1]),0,-asin(max(-1,min(1,d[0]))))
def mounted_bolt(g,id,part,p,rot,tab,skin):
 # Local mounting ear centre and through axis transformed with the 3D clamp.
 x,_,z=rot;t=( -sin(z),cos(x)*cos(z),sin(x)*cos(z));v=(0,-sin(x),cos(x))
 q=tuple(p[k]+v[k]*tab+t[k]*(skin/2+1.25) for k in range(3))
 put(g,id,part,q,rot,(80,140,25))
def assembly(id,title,sub,groups):
 vis=[i['id'] for g in groups for i in g['instances'] if i.pop('_visible')]
 return dict(id=id,title=title,subtitle=sub,group='controls',description=cert,sources=src,direction=[1.25,.75,1.45],groups=groups,initialVisible=vis)
g1=group('primary','Трос №1 от ножной педали')
g2=group('rear-left','Задний трос №2')
g3=group('rear-right','Задний трос №3')
for g,n in [(g1,'parking-one'),(g2,'parking-two'),(g3,'parking-three')]:
 put(g,n+'-sheath',n+'-sheath',explode=(0,75,0));put(g,n+'-core',n+'-core',explode=(0,-140,0),visible=False)
 for j,p in enumerate(FIXTURES[n]):
  rot=yrot(tangent(n,p));put(g,n+'-clamp-'+str(j+1),['parking-clip-one','parking-polymer-clip','parking-clip-two'][j%3],p,rot,(70,120,0))
  mounted_bolt(g,n+'-clamp-bolt-'+str(j+1),'parking-clip-bolt',p,rot,[12.1,10.7,14.6][j%3],[1.3,2.4,1.6][j%3])
 # Keep only verified OEM parts in registry; exact number of floor clips not established.
link=group('equalizer','Промежуточный рычаг · уравнитель · кронштейн')
put(link,'lever','parking-intermediate-lever',(200,35,-1880),explode=(-95,95,0))
put(link,'equalizer','parking-equalizer',(200,30,-1907),explode=(95,90,0))
put(link,'support','parking-support',(200,23,-1926.5),explode=(0,140,-35))
for j,x in enumerate((175,225),1):put(link,'bracket-bolt-'+str(j),'parking-clip-bolt',(x,26,-1926.5),explode=(x-200,165,0))
put(link,'pin','parking-pin',(200,35,-1880),explode=(-60,170,0))
put(link,'equalizer-pin','parking-pin',(200,34,-1907),explode=(65,170,40))
put(link,'spacer','parking-eye-spacer',(200,42,-1880),explode=(-70,190,0))
put(link,'retainer','parking-e-ring',(200,48,-1880),explode=(-75,210,0))
put(link,'swivel-nut','parking-swivel-nut',(200,42,-1907),explode=(50,180,0))
put(link,'locknut','shared-nut',(200,53,-1907),explode=(65,220,30))
put(link,'small-retainer','parking-clevis-clip',(200,43,-1853),explode=(-100,180,30))
heat=group('heat','Защита троса от нагрева')
put(heat,'insulator','parking-heat-sleeve',explode=(80,150,0))
parking=assembly('parking_brake_cables','Тросы стояночного тормоза Toyota Raum EXZ10','Тросы №1, №2, №3 · уравнитель · кронштейн · крепления',[g1,g2,g3,link,heat])
g=group('control','Трос акселератора с оболочкой и креплением')
put(g,'sheath','accelerator-sheath',explode=(0,100,0));put(g,'core','accelerator-core',explode=(0,-140,0),visible=False)
p=FIXTURES['accelerator'][0];rot=yrot(tangent('accelerator',p));put(g,'clamp','accelerator-clamp',p,rot,(70,100,0));mounted_bolt(g,'clamp-bolt','shared-acc-bolt',p,rot,13.6,1.25)
accelerator=assembly('accelerator_cable','Трос акселератора Toyota Raum EXZ10','Оболочка · внутренний сердечник · хомут',[g])
import copy
lg=copy.deepcopy(link);
for i in lg['instances']:
 i['position']=[round(x-y,9) for x,y in zip(i['position'],(.200,.035,-1.880))];i['_visible']=True
linkage=assembly('parking_brake_cable_linkage','Уравнитель и рычаг стояночного тормоза Toyota Raum','Промежуточный рычаг · уравнитель · опора и крепёж',[lg])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ad['assemblies']=[a for a in ad['assemblies'] if a['id'] not in (parking['id'],accelerator['id'],linkage['id'])]+[parking,accelerator,linkage];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems')
prefix='control-cables';car['groups']=[q for q in car['groups'] if not q['id'].startswith(prefix+'-')];car['sections']=[q for q in car['sections'] if not q['id'].startswith(prefix+'-')];car['initialVisible']=[x for x in car['initialVisible'] if not x.startswith(prefix+'/')]
for name,a in [('parking',parking),('accelerator',accelerator)]:
 sec=dict(id=prefix+'-'+name,title=a['title'],sourceAssembly=a['id'],groupIds=[]);car['sections'].append(sec)
 for group in a['groups']:
  q=dict(id=prefix+'-'+name+'-'+group['id'],title=group['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in group['instances']:
   uid=prefix+'/'+name+'/'+group['id']+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':[.12,.15,-.15]})
   if i['id'] in a['initialVisible']:car['initialVisible'].append(uid)
  car['groups'].append(q)
car['sources']=list(dict.fromkeys(car['sources']+src));warn=' Условные трассы тросов стояночного тормоза и акселератора добавлены; кузовные крепления и сопряжения уточняются по мере модели.'
if warn not in car['description']:car['description']+=warn
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for a in (parking,accelerator,linkage,car):
 ii=[i for g in a['groups'] for i in g['instances']];print(a['id'],len(ii),len({i['partId'] for i in ii}),len(a['initialVisible']),len(a.get('sections',[])),len(a.get('physicalAliases',{})))
