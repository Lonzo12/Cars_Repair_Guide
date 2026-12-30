"""Register original selector, parking lock, throttle cable and ATF circuit views."""
from pathlib import Path
import json,math,copy
from math import pi,atan2,asin,sqrt
from linkage_datum import COOLER_ROUTES,throttle_path,park_rod_path
P=Path(__file__).resolve().parent
PK='https://xparts.kbsr.co.jp/chassis/EXZ10/throttle-link-valve-lever-atm-05-1997-a244l-a244f-9705'
PD='https://xparts.kbsr.co.jp/catalog/M/b8d/b8d5c918dfdd19954a03916c555c2cba.png'
AT='https://xparts.kbsr.co.jp/chassis/EXZ10/oil-cooler-tube-atm-05-1997-a244l-a244f-9705'
AD='https://xparts.kbsr.co.jp/catalog/M/b5a/b5aa8f40f5572861e822152726ed16a4.png'
RAD='https://xparts.kbsr.co.jp/chassis/EXZ10/radiator-water-outlet-05-1997-9705'
rows=[
('link-manual-shaft','Вал ручного управления АКПП','Manual valve lever shaft','35561-12020'),
('link-manual-lever','Внутренний рычаг ручного золотника с фиксаторными выступами','Manual valve detent lever','35505-10030'),
('link-lever-pin','Разрезной пружинный штифт рычага','Manual lever slotted spring pin','90254-04011'),
('link-shaft-seal','Сальник вала ручного управления','Manual shaft radial lip seal','90311-12002'),
('link-shaft-spacer','Дистанционная втулка вала','Manual shaft spacer collar','90560-20006'),
('link-shaft-retainer','Пружинный стопор вала','Manual shaft retaining spring','90524-11001'),
('link-shaft-washer','Упорная шайба вала','Manual shaft thrust washer','90201-12028'),
('link-external-lever','Наружный рычаг выбранного режима','External transmission control lever','35572-16040'),
('link-external-nut','Гайка наружного рычага','External control lever nut','94110-50800'),
('link-external-washer','Шайба наружного рычага','External control lever washer','94512-00800'),
('link-parking-rod','Изогнутая тяга парковочной блокировки','Parking lock actuating rod','35501-12010'),
('link-rod-cam','Подвижный конус тяги парковочной блокировки','Parking lock rod sliding cam','35501-12010'),
('link-rod-spring','Условная пружина тяги парковочной блокировки','Representative parking rod spring','35501-12010'),
('link-rod-retainer','Условный удерживающий буртик тяги','Representative parking rod end collar','35501-12010'),
('link-pawl','Парковочная собачка с открытым отверстием под ось','Parking lock pawl with pivot bore','35557-12020'),
('link-pawl-shaft','Ось парковочной собачки','Parking pawl shaft','35556-12020'),
('link-pawl-spring','Торсионная пружина возврата парковочной собачки','Parking pawl torsion spring','90508-21003'),
('link-pawl-shaft-clamp','Пластина фиксации оси собачки','Parking pawl shaft clamp','35558-12010'),
('link-pawl-clamp-bolt','Болт пластины фиксации оси','Parking shaft clamp bolt','91611-B0610'),
('link-pawl-stopper','Стопорная пластина парковочной блокировки','Parking pawl stopper plate','35596-12010'),
('link-pawl-stopper-bolt','Болт стопорной пластины парковочной блокировки','Parking stopper plate bolt','90105-08070'),
('link-cam-guide','Направляющая втулка конуса','Parking cam guide sleeve','35593-12010'),
('link-spring-guide','Направляющая втулка пружины','Parking spring guide sleeve','35597-12010'),
('link-parking-lock-sleeve','Направляющая втулка парковочной блокировки','Parking lock sleeve','35598-12010'),
('link-throttle-sheath','Гибкая наружная оболочка троса дроссельного управления АКПП','Throttle cable outer Bowden sheath','35520-18010'),
('link-throttle-wire','Гибкая внутренняя жила троса дроссельного управления АКПП','Throttle cable sliding inner wire','35520-18010'),
('link-throttle-end','Резьбовой наконечник троса дроссельного управления','Throttle cable threaded ferrule','35520-18010'),
('link-throttle-boot','Защитный резиновый гофрированный чехол троса','Throttle cable rubber bellows','35520-18010'),
('link-throttle-clamp','Скоба крепления троса дроссельного управления','Throttle cable support clamp','35523-12080'),
('cooler-inlet-tube','Металлическая трубка подвода масла к теплообменнику АКПП','ATF cooler inlet rigid steel tube','32921-46010'),
('cooler-outlet-tube','Металлическая трубка отвода масла от теплообменника АКПП','ATF cooler outlet rigid steel tube','32922-16061'),
('cooler-inlet-hose','Гибкий шланг подвода масла к теплообменнику АКПП','ATF cooler inlet flexible hose','90445-15048'),
('cooler-outlet-hose','Гибкий шланг отвода масла от теплообменника АКПП','ATF cooler outlet flexible hose','90445-15014'),
('cooler-union-in','Резьбовой штуцер входной магистрали ATF','Inlet ATF tube union','32901-12030'),
('cooler-union-out','Резьбовой штуцер выходной магистрали ATF','Outlet ATF tube union','90404-14007'),
('cooler-union-oring','Кольцевое уплотнение штуцера ATF','ATF union O-ring','90301-10189'),
('cooler-hose-clamp-one','Пружинный хомут шланга ATF №1','ATF hose spring clamp No.1','90467-13039'),
('cooler-hose-clamp-two','Пружинный хомут шланга ATF №2','ATF hose spring clamp No.2','96135-51300'),
('cooler-tube-clamp','Двухканальная скоба крепления трубок ATF','ATF two-tube support clamp','90462-10082'),
('cooler-tube-cushion','Разрезная резиновая подушка крепления трубки ATF','ATF tube rubber support cushion','32926-10010'),
('cooler-clamp-bolt','Болт крепления скобы трубки ATF','ATF tube clamp mounting bolt','91611-60614'),
]
def pid(n):return 'engine.transmission.a244l_'+n.replace('-','_')
note='Оригинальная учебная реконструкция по EPC. Геометрия, размеры и положения оценочные; не заводская CAD, не руководство регулировки, не подтверждение механического зацепления или трассировки реальной машины.'
p=P/'parts.json';m=json.loads(p.read_text());new=[]
for n,ru,en,oem in rows:
 src=[AT,AD,RAD] if n.startswith('cooler-') else [PK,PD]
 variant='Toyota Raum EXZ10 2WD 2000; A244L-01A, иллюстративная геометрия'
 if oem in ('35501-12010','35520-18010'):variant+='; OE относится к узлу в сборе, внутренние компоненты разделены условно'
 if n.startswith('link-') and n in ('link-manual-lever','link-pawl','link-parking-rod','link-pawl-spring'):variant+='; альтернативный номер в EPC, сверять по VIN'
 if n=='cooler-clamp-bolt':variant+='; показан 91611-60614; альтернатива 91611-B0614 уже в каталоге регулятора'
 asset='public/parts/raum-5efe/a244l-'+n+'.glb'
 q=dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant=variant,oemReference=oem,dimensionsMm=None,origin='glTF metres Y up; approximate gearbox local datum along X',sources=src,geometryCertainty=note)
 if n.endswith(('retainer','clamp','stopper','lever','washer')) or n in ('link-parking-rod','link-throttle-wire'):q['minimumTriangles']=12
 assert (P.parent.parent/asset).is_file(),n
 new.append(q)
ids={x['id'] for x in new};m['parts']=[x for x in m['parts'] if x['id'] not in ids]+new;p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
allparts={x['id'] for x in m['parts']}
def mm(v):return [round(x/1000,8) for x in v]
def xyz(v):return (v[0],v[2],-v[1])
def delta(a,b):return tuple(x-y for x,y in zip(a,b))
def mix(a,b,t):return tuple(x+(y-x)*t for x,y in zip(a,b))
def axis(v):
 x,y,z=xyz(v);L=sqrt(x*x+y*y+z*z);x,y,z=x/L,y/L,z/L
 return (atan2(z,y),0,asin(-x))
def groups():
 g=[]
 def add(id,title):
  q=dict(id=id,title=title,instances=[]);g.append(q);return q['instances']
 def item(group,id,n,pos=(0,0,0),exp=(0,0,0),rot=(0,0,0)):
  pp=n if n.startswith('engine.') else pid(n)
  assert pp in allparts,n
  group.append(dict(id=id,partId=pp,position=mm(xyz(pos)),rotation=list(rot),explode=mm(xyz(exp))))
 return g,add,item
def assembly(id,title,subtitle,g,src,extra='',**kwargs):
 return dict(id=id,title=title,subtitle=subtitle,group='transmission',description=note+' '+extra,sources=src,direction=[1.1,.8,1.5],groups=g,**kwargs)
g,add,i=groups();s=add('shaft','Вал, сальник, дистанционная втулка и наружный рычаг')
X,Z=-270,-36;Y=-124
r=( -pi/2,0,0 )
for n,y,e in [('manual-shaft',Y,0),('shaft-seal',Y+2,-55),('shaft-spacer',Y+12,-20),('shaft-retainer',Y+20,20),('shaft-washer',Y+27,45),('external-lever',Y-7,-85),('external-washer',Y-11,-100),('external-nut',Y-16,-120)]:
 i(s,n,'link-'+n,(X,y,Z),(0,e,0),r)
s=add('manual','Внутренний ручной рычаг, штифт и тяга парковочной блокировки')
i(s,'manual-lever','link-manual-lever',(X,-26,Z),(0,40,5),r)
i(s,'manual-pin','link-lever-pin',(X,-26,Z),(0,62,30),(0,0,-pi/2))
i(s,'parking-rod','link-parking-rod',exp=(0,-15,40))
p0,p1=park_rod_path[-2:];rr=axis(delta(p1,p0))
for j,(n,t,e) in enumerate([('rod-cam',.72,25),('rod-spring',.1,-25),('rod-retainer',1,45),('cam-guide',1.7,70),('spring-guide',.0,-55),('parking-lock-sleeve',2.6,100)]):
 i(s,n,'link-'+n,mix(p0,p1,t),(0,e,35+j*9),rr)
s=add('pawl','Парковочная собачка, ось, торсионная пружина и стопор')
pivot=(-355,70,107);r=(0,0,-pi/2)
i(s,'pawl','link-pawl',pivot,(0,35,0),r)
i(s,'pawl-shaft','link-pawl-shaft',(-355,70,107),(90,0,0),r)
i(s,'pawl-spring','link-pawl-spring',(-362,70,107),(-50,0,50),r)
i(s,'shaft-clamp','link-pawl-shaft-clamp',(-376,70,107),(-90,0,5),r)
i(s,'shaft-clamp-bolt','link-pawl-clamp-bolt',(-380,70,102),(-120,0,15),(0,0,pi/2))
i(s,'pawl-stopper','link-pawl-stopper',(-340,90,54),(55,50,-20),r)
for j,(y,z) in enumerate([(96,67),(76,41)],1):i(s,f'pawl-stopper-bolt-{j}','link-pawl-stopper-bolt',(-337,y,z),(110,55,-20),r)
newa=[assembly('a244l_parking_linkage','Парковочная блокировка и ручной вал АКПП A244L','Рычаг · тяга · собачка · оси · фиксаторы',g,[PK,PD],'Локальная ось совпадает с общей системой коробки. Механизм показан разборным; точное расположение парковочной шестерни и контакт с собачкой пока не подтверждены. Не утверждается механическая кинематика.')]
g,add,i=groups();s=add('cable','Трос дроссельного управления: оболочка, внутренняя жила и наконечники')
i(s,'sheath','link-throttle-sheath',exp=(0,30,20));i(s,'wire','link-throttle-wire',exp=(0,-30,-20))
for j,(a,b) in enumerate([(throttle_path[0],throttle_path[1]),(throttle_path[-1],throttle_path[-2])],1):
 rr=axis(delta(b,a));i(s,f'ferrule-{j}','link-throttle-end',a,(0,-40 if j==1 else 40,50),rr)
 i(s,f'boot-{j}','link-throttle-boot',mix(a,b,.45),(0,-70 if j==1 else 70,30),rr)
s=add('bracket','Скоба крепления троса')
i(s,'clamp','link-throttle-clamp',(-240,-12,139),(0,50,-45))
newa.append(assembly('a244l_throttle_cable','Трос дроссельного управления АКПП A244L','Жила · гибкая оболочка · наконечники · скоба',g,[PK,PD],'Внешняя форма и длина троса условны, это не схема регулировки kickdown.'))
g,add,i=groups()
for key,ru in [('inlet','Подвод'),('outlet','Отвод')]:
 s=add(key,ru+' масла: штуцер, уплотнение, жёсткая трубка, гибкий шланг')
 route=COOLER_ROUTES[key];tube,hose=route['tube'],route['hose']
 start=tube[0];union=(start[0],start[1],start[2]-14)
 i(s,key+'-union','cooler-union-'+('in' if key=='inlet' else 'out'),union,(0,0,-65))
 i(s,key+'-oring','cooler-union-oring',(union[0],union[1],union[2]-5),(30,0,-40))
 i(s,key+'-tube','cooler-'+key+'-tube',exp=(-45 if key=='inlet' else 45,-15,30))
 i(s,key+'-hose','cooler-'+key+'-hose',exp=(-55 if key=='inlet' else 55,-80,-25))
 for j,(a,b) in enumerate([(hose[0],hose[1]),(hose[-1],hose[-2])],1):
  rr=axis(delta(b,a));i(s,key+f'-clamp-{j}','cooler-hose-clamp-'+('one' if key=='inlet' else 'two'),mix(a,b,.28),(0,-65,-45),rr)
s=add('supports','Общие скобы трубок и разрезные подушки')
# The two bracket centres lie on the parallel sections of both reconstructed
# lines. Both tube channels are open and coaxial with the routed centerlines;
# no assertion of actual chassis attachment locations.
def norm(v):
 L=sqrt(sum(q*q for q in v));return tuple(q/L for q in v)
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def dot(a,b):return sum(p*q for p,q in zip(a,b))
def addv(a,b,k=1):return tuple(x+k*y for x,y in zip(a,b))
# Rotation of a Blender XY plate's local +Y and +Z axes in global coordinates,
# represented as the equivalent glTF Euler (XYZ).
def plate_rot(yy,zz):
 yy=norm(yy);zz=norm(zz);xx=norm(cross(yy,zz));yy=norm(cross(zz,xx))
 a,b,c=xyz(xx),xyz(zz),xyz(tuple(-v for v in yy))
 m11,m12,m13=a[0],b[0],c[0];m22,m23=b[1],c[1];m32,m33=b[2],c[2]
 sy=max(-1,min(1,m13))
 return (atan2(-m23,m33),asin(sy),atan2(-m12,m11)) if abs(sy)<.999999 else (atan2(m32,m22),asin(sy),0)
a,b=(-180,-143,111),(-128,-203,68)
v=norm(delta(b,a));off=(-26,-22,0);q=norm(addv(off,v,-dot(off,v)))
rot=plate_rot(q,v)
for j,t in enumerate([.26,.74],1):
 p=mix(a,b,t);p2=addv(p,off);c=addv(p,q,-5)
 i(s,f'bracket-{j}','cooler-tube-clamp',c,(0,40,40),rot)
 for k,pt in enumerate([p,p2],1):i(s,f'cushion-{j}-{k}','cooler-tube-cushion',pt,(0,65,75),rot)
 i(s,f'bracket-bolt-{j}','cooler-clamp-bolt',addv(addv(c,q,-7),v,2),(0,65,-42),rot)
# Existing radiator cooler assets in same position as radiator_module after converting common datum.
s=add('radiator-cooler','Теплообменник в радиаторе (уже существующие модели)')
i(s,'radiator/cooler','engine.cooling.radiator_at_oil_cooler',(204.5,-390,-60),(0,-95,90))
for j,x in enumerate([-5.5,414.5],1):
 for n,z,e in [('at_cooler_fitting',-80,-105),('at_cooler_oring',-81,-120),('at_cooler_washer',-84,-135),('at_cooler_nut',-93,-155)]:
  i(s,f'radiator/{n}-{j}','engine.cooling.radiator_'+n,(x,-390,z),(0,0,e))
newa.append(assembly('a244l_atf_cooling','Магистрали охлаждения ATF коробки A244L','Две трубки · два шланга · штуцеры · теплообменник',g,[AT,AD,RAD],'Теплообменник и его крепёж переиспользованы из радиатора, а не новые дубликаты. Концы гибких шлангов совпадают с оценочной системой координат ранее созданного радиатора. Трассы и точки крепления не измерены.'))
path=P/'transmission_layouts.json';d=json.loads(path.read_text());d['assemblies']=[x for x in d['assemblies'] if x['id'] not in {q['id'] for q in newa}]+newa;path.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n')
for q in newa:
 l=[z for s in q['groups'] for z in s['instances']];print(q['id'],len(l),len(set(z['partId'] for z in l)))
print('NEW_MODELS',len(new))
