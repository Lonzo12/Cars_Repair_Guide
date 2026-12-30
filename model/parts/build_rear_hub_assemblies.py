"""EXZ10 non-driven rear integrated drum/hub and opposed tapered bearings."""
from rear_hub_datum import *
from pathlib import Path
import json
P=Path(__file__).resolve().parent
from math import pi,cos,sin,atan2,asin
A='https://xparts.kbsr.co.jp/chassis/EXZ10/rear-axle-shaft-hub-05-1997-9705-exz10'
AD='https://xparts.kbsr.co.jp/catalog/M/3f1/3f11bc8bdf63b9b89cb54bf15c3556c1.png'
AQ='https://partsouq.com/en/catalog/toyota/diagram/JP/1999/RAUM/EXZ15-AHSSK/catalog/146110/category/2/diagram/4102/illustration/410393B'
MAN='https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=108'
BRAKE='https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=123'
BEAR='https://vehiclelifetimesolutions.schaeffler.si/en/catalog/oe/9036817017'
KING='https://manuals.plus/m/c8897e90cdbd32395fdd729dfaf6ecee73f32d0d51037cdcb2dbcbc9c78a560a.pdf#page=21'
KOYO='https://koyo.jtekt.co.jp/en/products/detail/?pno=HI-CAPLM11749R%2F10'
SEAL='https://www.nokcn-seals.com/products/38-65-11-18differential-pinion-shaft-oil-seal-for-toyota.html'
src=[A,AD,AQ,MAN,BRAKE,BEAR,KING,KOYO,SEAL]
note='Оригинальная учебная реконструкция задней ступицы EXZ10 2WD: барабан и ступичная часть образуют одну физическую деталь, два противоположных конических подшипника с отдельными чашками, конусами, сепараторами и роликами. Номинальный диаметр рабочей поверхности барабана 200 мм по руководству, габариты подшипников и сальника ориентированы на каталог аналогов. Остальные размеры, профиль, число роликов и зубьев, посадки и резьбы оценочные. Не заводская CAD, не руководство по тормозам, регулировке подшипников или ремонту.'
IC='90366-29001 (состав внутреннего конического подшипника)'
OC='90368-17017 (состав наружного конического подшипника; вариант 90366-17010)'
rows=[
('drum','Цельный задний тормозной барабан со ступичной частью','Integrated rear brake drum and wheel hub','42043-46010'),
('wheel-stud','Запрессовываемая шпилька заднего колеса','Rear hub wheel stud','90942-02047'),
('oil-seal','Радиальный сальник задней ступицы','Rear axle hub oil seal','90311-38037'),
('inner-cone','Внутренний конус внутреннего подшипника','Inner tapered bearing cone',IC),
('inner-cup','Наружная обойма внутреннего подшипника','Inner tapered bearing cup',IC),
('inner-cage','Сепаратор внутреннего подшипника','Inner tapered bearing cage',IC),
('inner-roller','Отдельный конический ролик внутреннего подшипника','Inner tapered bearing roller',IC),
('outer-cone','Внутренний конус наружного подшипника','Outer tapered bearing cone',OC),
('outer-cup','Наружная обойма наружного подшипника','Outer tapered bearing cup',OC),
('outer-cage','Сепаратор наружного подшипника','Outer tapered bearing cage',OC),
('outer-roller','Отдельный конический ролик наружного подшипника','Outer tapered bearing roller',OC),
('abs-rotor','Зубчатый ротор датчика ABS задней ступицы','Rear hub ABS toothed speed rotor','42043-46010 (комплектный ротор; число зубьев условное)'),
('claw-washer','Стопорная шайба с внутренним усиком','Rear axle keyed lock washer','90214-16010'),
('locknut','Гайка задней цапфы','Rear axle hub locknut','94125-41600'),
('lock-cap','Корончатый фиксатор гайки ступицы','Rear hub castellated adjusting lock cap','43525-20011'),
('cotter-pin','Разрезной шплинт фиксатора ступицы','Rear hub lock cap cotter pin','90252-04001'),
('grease-cap','Полый металлический колпачок задней ступицы','Rear hub grease cap','43514-10030')]
def pid(n):return 'engine.suspension.rear_hub_'+n.replace('-','_')
p=P/'parts.json';m=json.loads(p.read_text());new=[]
for n,ru,en,ref in rows:
 asset='public/parts/raum-5efe/rear-hub-'+n+'.glb';assert (P.parent.parent/asset).is_file()
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant='Toyota Raum EXZ10 2000 2WD; задний неприводной ступичный узел',oemReference=ref,dimensionsMm=None,origin='glTF metres Y up; axle X outward, drum origin at integral rear spindle shoulder',sources=src,geometryCertainty=note))
for q in new:
 if q['id'].endswith('cotter_pin'):q['minimumTriangles']=120
ids={q['id'] for q in new};m['parts']=[q for q in m['parts'] if q['id'] not in ids]+new;p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
def mm(v):return [round(x/1000,9) for x in v]
def group(id,title):return dict(id=id,title=title,instances=[])
vis=[]
def put(g,id,n,p=(0,0,0),e=(0,0,0),r=(0,0,0),visible=True):
 g['instances'].append(dict(id=id,partId=pid(n),position=mm(p),rotation=[round(x,9) for x in r],explode=mm(e)))
 if visible:vis.append(id)
drum=group('drum','Цельный барабан-ступица, четыре шпильки и ротор ABS')
put(drum,'drum','drum',e=(70,0,0))
for j in range(4):
 a=j*pi/2+pi/4;y=50*cos(a);z=50*sin(a);put(drum,'stud-'+str(j+1),'wheel-stud',(47,y,z),(105,y*.6,z*.6))
put(drum,'abs-rotor','abs-rotor',(10,0,0),(-55,0,0))
inn=group('inner-bearing','Сальник, внутренняя коническая обойма, сепаратор и ролики')
put(inn,'oil-seal','oil-seal',(SEAL_X,0,0),(-130,0,0),visible=False)
out=group('outer-bearing','Наружный конический подшипник, сепаратор и отдельные ролики')
for g,key,x,N,rsm,rlg,sg in [(inn,'inner',INNER_X,16,(18.15+21.6)/2,(19.5+23.05)/2,-1),(out,'outer',OUTER_X,14,(11.65+16.5)/2,(12.65+17.45)/2,1)]:
 for n,dx in [('cup',0),('cone',-42),('cage',32)]:put(g,key+'-'+n,key+'-'+n,(x,0,0),(((-90 if sg<0 else 135)+dx),0,0),visible=False)
 rm=(rsm+rlg)/2;tilt=atan2(rlg-rsm,INNER_WIDTH if key=='inner' else OUTER_WIDTH)
 for j in range(N):
  a=j*2*pi/N;put(g,key+'-roller-'+str(j+1),key+'-roller',(x,rm*cos(a),rm*sin(a)),((-72 if sg<0 else 160),35*cos(a),35*sin(a)),(a,0,tilt if sg>0 else pi-tilt),visible=False)
lock=group('lock','Стопорная шайба, гайка, корончатый фиксатор, шплинт и колпачок')
put(lock,'claw-washer','claw-washer',(63,0,0),(166,0,0),visible=False)
put(lock,'locknut','locknut',(LOCK_NUT_X,0,0),(195,0,0),visible=False)
put(lock,'lock-cap','lock-cap',(LOCK_CAP_X,0,0),(230,0,0),(pi/6,0,0),visible=False)
put(lock,'cotter','cotter-pin',(COTTER_X,0,0),(255,0,25),visible=False)
put(lock,'grease-cap','grease-cap',(DUST_CAP_X,0,0),(300,0,0))
one=dict(id='rear_hub',title='Задний барабан-ступица и конические подшипники Toyota Raum',subtitle='Барабан · два подшипника · сальник · крепёж',group='suspension',description=note,direction=[1.2,.9,1.5],sources=src,groups=[drum,inn,out,lock],initialVisible=vis)
# Mirrored rear wheel ends; source objects remain single physical units.
from front_arm_datum import mat as rotmat
def matmul(a,b):return [[sum(a[i][k]*b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def euler(R):
 y=asin(max(-1,min(1,R[0][2])))
 if abs(R[0][2])<.9999999:x,z=atan2(-R[1][2],R[2][2]),atan2(-R[0][1],R[0][0])
 else:x,z=atan2(R[2][1],R[1][1]),0
 return [round(k,9) for k in (x,y,z)]
gs=[];vis2=[];sections=[]
for side,sg in [('lh',-1),('rh',1)]:
 off=(sg*ROOT,0,0);sec=dict(id=side,title=('Левая' if side=='lh' else 'Правая')+' задняя ступица',sourceAssembly=one['id'],groupIds=[])
 for orig in one['groups']:
  q=dict(id=side+'__'+orig['id'],title=orig['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in orig['instances']:
   uid=side+'/'+i['id']
   j={**i,'id':uid,'position':[round(x/1000+sg*v if k in (0,2) else x/1000+v,9) for k,(x,v) in enumerate(zip(off,i['position']))],'rotation':euler(matmul(rotmat((0,pi,0)),rotmat(i['rotation']))) if sg<0 else i['rotation'],'explode':[sg*i['explode'][0],i['explode'][1],sg*i['explode'][2]],'sourceAssembly':one['id'],'sourceInstanceId':i['id'],'sectionExplode':[sg*.20,0,0]}
   q['instances'].append(j)
   if i['id'] in vis:vis2.append(uid)
  gs.append(q)
 sections.append(sec)
beam=dict(id='beam-context',title='Существующая задняя балка с цапфами',instances=[dict(id='axle',partId='engine.suspension.rear_beam_axle',position=[0,0,0],rotation=[0,0,0],explode=[0,-.15,0],sectionExplode=[0,-.15,0],sourceAssembly='rear_axle_beam',sourceInstanceId='axle')])
gs.append(beam);vis2.append('axle');sections.append(dict(id='beam',title='Задняя балка и интегральные цапфы',sourceAssembly='rear_axle_beam',groupIds=[beam['id']]))
pair=dict(id='rear_wheel_ends',title='Обе задние ступицы и барабаны Toyota Raum EXZ10',subtitle='Два барабана · четыре конических подшипника · задняя балка',group='suspension',description=note+' Ступицы совмещены с двумя ранее созданными интегральными цапфами. Тормозные щиты, колодки и рабочие цилиндры ещё моделируются.',direction=[1.2,.85,1.55],sources=src,groups=gs,initialVisible=vis2,sections=sections)
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());v=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems')
prefix='rearhubs';v['groups']=[g for g in v['groups'] if not g['id'].startswith(prefix+'-')];v['sections']=[s for s in v['sections'] if not s['id'].startswith(prefix+'-')];v['initialVisible']=[i for i in v['initialVisible'] if not i.startswith(prefix+'/')];v['physicalAliases']={k:q for k,q in v['physicalAliases'].items() if not k.startswith(prefix+'/')}
for s in sections[:2]:v['sections'].append({**s,'id':prefix+'-'+s['id'],'groupIds':[prefix+'-'+q for q in s['groupIds']],'sharedInstanceIds':['rear_axle_beam/axle']})
for g in gs:
 if g is beam:continue
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'position':[round(a+b/1000,9) for a,b in zip(i['position'],REAR_ORIGIN)],'sectionExplode':[(-.34 if i['id'].startswith('lh/') else .34),-.07,0]})
  if i['id'] in vis2:v['initialVisible'].append(uid)
 v['groups'].append(q)
v['physicalAliases'][prefix+'/axle']='rear_axle_beam/axle';v['sources']=list(dict.fromkeys(v['sources']+src))
v['description']=v['description'].replace('задние ступицы и тормоза','задние тормозные щиты, колодки и цилиндры')
warn='Обе задние ступицы-барабаны добавлены по прежним цапфам, конические подшипники и крепёж доступны на отдельных разборных видах.'
if warn not in v['description']:v['description']+=' '+warn
vd['assemblies']=[a for a in vd['assemblies'] if a['id'] not in (one['id'],pair['id'])]+[one,pair];vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for a in (one,pair,v):
 ii=[i for g in a['groups'] for i in g['instances']];print(a['id'],len(ii),len(set(i['partId'] for i in ii)),len(a['initialVisible']),len(a.get('sections',[])),len(a.get('physicalAliases',{})))
