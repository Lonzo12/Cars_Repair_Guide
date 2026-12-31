"""Registry and original road wheel placements from existing hub datums."""
import copy,json,math
from pathlib import Path
from math import sin,cos,pi,asin,atan2
P=Path(__file__).resolve().parent
E='https://xparts.kbsr.co.jp/chassis/EXZ10/disc-wheel-wheel-cap-05-1997-9705'
D='https://xparts.kbsr.co.jp/catalog/M/63c/63c7daada581b87659ba47902e3e27ac.png'
M='https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=19'
src=[E,D,M,'https://cars-japan.net/wheel/yea00100492000.html','https://fitment.tokyo/en/cars/toyota/raum/exz10']
cert='Оригинальная учебная реконструкция Toyota Raum GF-EXZ10 2000: 175/65R14, 14×5.5J, PCD100, центральное отверстие 54 мм. Для основной визуальной комплектации выбран стальной диск, ET45 по справочнику GF-EXZ10 2000 (в периодном руководстве также указан ET39). Профили обода, рисунок протектора, колпаки, вентиляция, крепёж и посадки оценочные; варианты A/C показаны отдельно, фактическая комплектация неизвестна. Балансировочный груз показан условно, количество/место неизвестны. Запаска T115/70D14 14×4T отдельно, место крепления уточняется при моделировании кузова. Не заводская CAD, не руководство по ремонту, подбору или допуску колёс.'
rows=[
 ('tyre-175-65r14','Шина 175/65R14 (полая, с протектором)','175/65R14 road tyre',None),
 ('spare-tyre-t115-70d14','Временная запасная шина T115/70D14','T115/70D14 temporary spare tyre',None),
 ('steel-wheel-14x55','Штампованный стальной диск 14×5.5J (тип B)','14×5.5J pressed steel wheel, type B','42611-18010-01'),
 ('spare-steel-wheel-14x4','Стальной диск запасного колеса 14×4T (тип D)','14×4T spare wheel','42611-1A330'),
 ('alloy-wheel-six-spoke','Литой шестиспицевый диск 14×5.5JJ (тип A)','14×5.5JJ six-spoke alloy wheel, type A','42611-16500'),
 ('alloy-wheel-mesh','Литой сетчатый диск 14×5.5J (тип C)','14×5.5J mesh-style alloy wheel, type C','42611-46010'),
 ('lug-nut','Конусная колёсная гайка с отверстием','Open tapered wheel lug nut','90942-01007 / 90942-01033'),
 ('valve-stem','Вентиль бескамерной шины с корпусом','Tubeless tyre valve stem','90942-05009 / 90080-94031'),
 ('valve-core','Золотник вентиля (условная геометрия)','Tyre valve core',None),
 ('valve-cap','Колпачок вентиля','Tyre valve dust cap',None),
 ('balance-weight','Балансировочный груз со скобой (пример)','Clip-on wheel balance weight',None),
 ('full-wheel-cap','Полноразмерный декоративный колпак стального диска','Full steel wheel trim cover','42602-16130 / 42602-46010'),
 ('centre-ornament','Центральная накладка литого диска','Alloy wheel centre ornament','42603-16321 / 42603-46010'),
]
def pid(n):return 'engine.suspension.road_wheel_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text());new=[]
for n,ru,en,oem in rows:
 asset='public/parts/raum-5efe/road-wheel-'+n+'.glb';assert (P.parent.parent/asset).is_file()
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant='Toyota Raum EXZ10 2000 2WD; учебная реконструкция',oemReference=oem,dimensionsMm=None,origin='glTF metres, local X outward wheel axis',sources=src,geometryCertainty=cert,minimumTriangles=48))
reg['parts']=[x for x in reg['parts'] if not x['id'].startswith('engine.suspension.road_wheel_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
def mm(v):return [round(x/1000,9) for x in v]
def group(id,title):return dict(id=id,title=title,instances=[])
def put(g,id,n,pos=(0,0,0),rot=(0,0,0),exp=(100,0,0),visible=True):
 g['instances'].append(dict(id=id,partId=pid(n),position=mm(pos),rotation=[round(x,9) for x in rot],explode=mm(exp),_visible=visible))
def R(v,rot):
 x,y,z=rot;a,b,c=v
 a,b=cos(z)*a-sin(z)*b,sin(z)*a+cos(z)*b
 a,c=cos(y)*a+sin(y)*c,-sin(y)*a+cos(y)*c
 b,c=cos(x)*b-sin(x)*c,sin(x)*b+cos(x)*c
 return (a,b,c)
def euler(X,Y,Z):
 y=asin(max(-1,min(1,Z[0])))
 if abs(Z[0])<.9999999:x=atan2(-Z[1],Z[2]);z=atan2(-Y[0],X[0])
 else:x=atan2(Y[2],Y[1]);z=0.
 return (x,y,z)
def mulrot(a,b):return euler(R(R((1,0,0),b),a),R(R((0,1,0),b),a),R(R((0,0,1),b),a))
def assembly(id,title,sub,groups,direction=[1.5,.7,1.0]):
 vis=[]
 for g in groups:
  for i in g['instances']:
   if i.pop('_visible'):vis.append(i['id'])
 return dict(id=id,title=title,subtitle=sub,group='suspension',description=cert,sources=src,direction=direction,groups=groups,initialVisible=vis)
def wheelgroups(kind):
 spare=kind=='spare';alloy=kind in ('six','mesh');off=39 if spare else 45;width=4 if spare else 5.5
 a=group('rim','Шина и открытый колёсный диск')
 put(a,'tyre','spare-tyre-t115-70d14' if spare else 'tyre-175-65r14',(-off,0,0),exp=(-160,0,0))
 r={'steel':'steel-wheel-14x55','spare':'spare-steel-wheel-14x4','six':'alloy-wheel-six-spoke','mesh':'alloy-wheel-mesh'}[kind]
 put(a,'rim',r,exp=(80,0,0))
 b=group('hardware','Колёсные гайки, вентиль и балансировочный груз')
 for j in range(4):
  t=j*pi/2;put(b,'nut-'+str(j+1),'lug-nut',((10.2 if alloy else 7.2),50*cos(t),50*sin(t)),exp=(160,70*cos(t),70*sin(t)),visible=not (kind=='steel' or spare))
 # Valve axis through actual rim wall from tyre cavity toward exterior.
 x=-off+width*25.4/2-(15 if spare else 22);r=167.5;p=(x,0,-r);vrot=(0,-pi/6,0)
 def valvep(t):
  t-=7 if spare else 0
  return (x+t*cos(pi/6),0,-r+t*sin(pi/6))
 put(b,'valve','valve-stem',valvep(0),vrot,exp=(150,0,-90))
 put(b,'core','valve-core',valvep(12),vrot,exp=(180,0,-160),visible=False)
 put(b,'cap','valve-cap',valvep(21),vrot,exp=(210,0,-195))
 put(b,'weight','balance-weight',(-off-width*25.4/2-22,181,0),exp=(-115,110,0),visible=False)
 c=group('trim','Декоративная накладка')
 if kind=='steel':put(c,'trim','full-wheel-cap',(18,0,0),exp=(265,0,0))
 elif alloy:put(c,'ornament','centre-ornament',(18,0,0),exp=(145,0,0))
 return [a,b]+([c] if c['instances'] else [])
local=[]
for kind,title in [('steel','Основное колесо Toyota Raum — стальной диск'),('six','Колесо Toyota Raum — шестиспицевый литой диск (вариант A)'),('mesh','Колесо Toyota Raum — сетчатый литой диск (вариант C)'),('spare','Временное запасное колесо Toyota Raum')]:
 local.append(assembly('road_wheel_'+kind,title,'Шина · диск · крепление · вентиль · декоративные детали',wheelgroups(kind)))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(q for q in vd['assemblies'] if q['id']=='vehicle_systems')
old={i['id']:i for g in car['groups'] for i in g['instances']}
wgs=[]
for ax in ('front','rear'):
 for side in ('lh','rh'):
  hub=old['wheelends/'+side+'/disc' if ax=='front' else 'rearhubs/'+side+'/drum']
  base=tuple(x*1000 for x in hub['position']);hrot=hub['rotation']
  if ax=='rear':
   d=R((54,0,0),hrot);base=tuple(x+y for x,y in zip(base,d))
  rot=mulrot(hrot,((pi/4 if ax=='rear' else pi/2),0,0))
  g=group(ax+'-'+side,('Переднее' if ax=='front' else 'Заднее')+(' левое' if side=='lh' else ' правое')+' колесо')
  for s in wheelgroups('steel'):
   for i in s['instances']:
    q=copy.deepcopy(i);q['id']=ax+'/'+side+'/'+q['id'];v=R(tuple(x*1000 for x in q['position']),rot)
    q['position']=mm(tuple(x+y for x,y in zip(base,v)));q['rotation']=[round(x,9) for x in mulrot(rot,q['rotation'])];q['explode']=mm(R(tuple(x*1000 for x in q['explode']),rot))
    g['instances'].append(q)
  wgs.append(g)
four=assembly('road_wheels','Четыре основных колеса Toyota Raum EXZ10','Колёса в общей системе координат ступиц',wgs)
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ids={a['id'] for a in [*local,four]};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[*local,four];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='road-wheels'
car['groups']=[q for q in car['groups'] if not q['id'].startswith(prefix+'-')];car['sections']=[q for q in car['sections'] if not q['id'].startswith(prefix+'-')];car['initialVisible']=[x for x in car['initialVisible'] if not x.startswith(prefix+'/')]
sec=dict(id=prefix+'-main',title=four['title'],sourceAssembly=four['id'],groupIds=[]);car['sections'].append(sec)
for g in four['groups']:
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':four['id'],'sourceInstanceId':i['id'],'sectionExplode':[.16 if 'rh/' in uid else -.16,0,0]})
  if i['id'] in four['initialVisible']:car['initialVisible'].append(uid)
 car['groups'].append(q)
car['sources']=list(dict.fromkeys(car['sources']+src))
warn=' Четыре основных колеса установлены на визуальные ступицы, альтернативные диски и запаска отдельно; зазоры и параметры шасси не являются заводскими измерениями.'
if warn not in car['description']:car['description']+=warn
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for a in [*local,four,car]:
 ii=[i for g in a['groups'] for i in g['instances']];print(a['id'],len(ii),len({i['partId'] for i in ii}),len(a['initialVisible']),len(a.get('sections',[])),len(a.get('physicalAliases',{})))
