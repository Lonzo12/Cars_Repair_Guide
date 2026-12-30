"""Register A244L spool valves, tubes and single solenoid. Port assignment
is educational schematic, not a verified hydraulic or installation diagram."""
from pathlib import Path
import json,copy,math
from math import pi
from a244l_valve_datum import *
P=Path(__file__).resolve().parent
VB='https://xparts.kbsr.co.jp/chassis/EXZ10/valve-body-oil-strainer-atm-05-1997-a244l-a244f-9705'
VP='https://xparts.kbsr.co.jp/catalog/M/5c8/5c82bba4e1854a8f05bdc49977c5415d.png'
EL='https://xparts.kbsr.co.jp/chassis/EXZ10/overdrive-electronic-controlled-transmission-05-1997-9705'
EP='https://xparts.kbsr.co.jp/catalog/M/b76/b76945da747fe93d8138a6ada14555c5.png'
MAN='https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=80'
rows=[(n,ru,en,oem) for n,ru,en,oem,*_ in SPOOLS]
rows += [('spring-'+n,ru,en,oem) for n,ru,en,oem,*_ in SPRINGS]
rows += [('plug-'+n,ru,en,oem) for n,ru,en,oem,*_ in PLUGS]
rows += [('sleeve-'+n,ru,en,oem) for n,ru,en,oem,*_ in SLEEVES]
rows += [('key-'+n,ru,en,oem) for n,ru,en,oem in KEYS]+[('pin-'+n,ru,en,oem) for n,ru,en,oem in PINS]
rows += [
('check-ball','Отдельный шарик обратного клапана гидроблока','Individual valve body check ball','35495-22020'),
('pressure-washer','Упорная шайба первичного регулятора давления','Primary pressure regulator washer','90201-08021'),
('vibrating-stopper','Ограничитель вибрации клапана','Valve vibrating stopper','35422-22010'),
('direct-seat','Седло пробки модулятора прямого сцепления','Direct clutch modulator plug seat','35438-22020'),
('throttle-e-ring','Е-образный стопор дроссельного золотника','Throttle valve E-ring','90523-06023'),
('throttle-cam','Кулачок дроссельного золотника','Throttle valve cam','35521-46010'),
('throttle-cam-spring','Торсионная возвратная пружина кулачка','Throttle cam return spring','90508-11003'),
('throttle-cam-washer','Шайба оси кулачка','Throttle cam washer','90201-06472'),
('throttle-cam-bolt','Болт крепления кулачка','Throttle cam bolt','90105-06018'),
('throttle-cam-pin','Палец кулачка дроссельного золотника','Throttle cam pin','35522-22010'),
]
rows += [('tube-'+n,ru,en,oem) for n,ru,en,oem,pts in TUBES]
for j,oem in enumerate(['35195-12010','35196-12010','35197-12010','35198-20010'],1):rows.append((f'tube-clamp-{j}',f'Фиксатор металлической трубки ATF №{j}',f'ATF apply tube clamp No.{j}',oem))
rows += [
('tube-bracket','Опорная планка трубок гидроаккумулятора','Accumulator apply tube support bracket','35862-12020'),
('tube-clamp-bolt','Болт фиксатора трубок гидроблока','Valve body tube clamp bolt','91611-60620'),
('solenoid-shell','Металлическая полая оболочка электромагнитного клапана АКПП','Transmission solenoid open casing','85420-20180'),
('solenoid-core','Полый магнитопровод электромагнитного клапана','Transmission solenoid pole piece','85420-20180'),
('solenoid-coil','Условная катушка электромагнитного клапана','Representative transmission solenoid coil','85420-20180'),
('solenoid-plunger','Подвижный сердечник электромагнитного клапана','Transmission solenoid plunger','85420-20180'),
('solenoid-spring','Возвратная пружина электромагнитного клапана','Transmission solenoid return spring','85420-20180'),
('solenoid-nozzle','Открытая рабочая горловина электромагнитного клапана','Transmission solenoid nozzle','85420-20180'),
('solenoid-o-ring','Кольцо уплотнения электромагнитного клапана','Transmission solenoid O-ring','90301-06004'),
('solenoid-cap','Крышка электрического разъёма электромагнитного клапана','Transmission solenoid electrical connector cap','85420-20180'),
('solenoid-bracket','Монтажная лапка электромагнитного клапана','Transmission solenoid mounting ear','85420-20180'),
('wire','Изолированный провод электромагнитного клапана АКПП','Transmission solenoid wire','82125-20240'),
('wire-connector','Электрический разъём проводки АКПП','Transmission harness connector','82125-20240'),
('wire-grommet','Уплотнительная втулка проводки АКПП','Transmission harness grommet','82125-20240'),
('wire-retainer','Стопорная пластина проводки АКПП','Transmission wire lock plate','33485-30020'),
('wire-seal','Кольцо уплотнения прохода проводки','Transmission wire O-ring','96721-24018'),
('wire-bolt','Болт стопорной пластины проводки АКПП','Transmission wire retainer bolt','91611-60814'),
]
def pid(n):return 'engine.transmission.a244l_valve_'+n.replace('-','_')
note='Оригинальная учебная реконструкция по номенклатуре EXZ10. Геометрия золотников, пружин, проходов и маршрутов трубок условна; расположение и чередование элементов не являются подтверждённой гидравлической схемой, рабочими параметрами или инструкцией ремонта.'
p=P/'parts.json';m=json.loads(p.read_text());new=[]
for n,ru,en,oem in rows:
 src=[EL,EP,MAN] if n.startswith(('solenoid','wire')) else [VB,VP,MAN]
 variant='Toyota Raum EXZ10 2WD 2000; A244L-01A, учебная визуальная геометрия'
 if oem in ('85420-20180','82125-20240'):variant+='; артикул принадлежит узлу в сборе'
 if n=='spring-primary-regulator':variant+='; название/группа EPC неоднозначны, связь только учебная'
 asset='public/parts/raum-5efe/a244l-valve-'+n+'.glb'
 q=dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant=variant,oemReference=oem,dimensionsMm=None,origin='glTF metres Y up; X spool axis, approximate local datum',sources=src,geometryCertainty=note)
 if n.startswith(('key-','pin-','tube-')) or n.endswith(('stopper','e-ring','cam-pin')) or n=='wire':q['minimumTriangles']=36
 assert (P.parent.parent/asset).is_file(),n
 new.append(q)
ids={x['id'] for x in new};m['parts']=[x for x in m['parts'] if x['id'] not in ids]+new;p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
def mm(v):return [round(x/1000,8) for x in v]
def xyz(x,y,z):return (x,z,-y)
def groups():
 g=[]
 def add(id,title):
  q=dict(id=id,title=title,instances=[]);g.append(q);return q['instances']
 def item(group,id,n,pos=(0,0,0),exp=(0,0,0),rot=(0,0,0)):
  assert pid(n) in ids,n
  group.append(dict(id=id,partId=pid(n),position=mm(pos),rotation=list(rot),explode=mm(exp)))
 return g,add,item
def assembly(id,title,subtitle,g,extra=''):
 return dict(id=id,title=title,subtitle=subtitle,group='transmission',description=note+' '+extra,sources=[VB,VP,EL,EP,MAN],direction=[1.15,.85,1.45],groups=g)
def getdict(rows):return {r[0]:r for r in rows}
sp=getdict(SPOOLS);spr=getdict(SPRINGS);pl=getdict(PLUGS);sl=getdict(SLEEVES)
g,add,i=groups()

def stack(s,spec,x,y,z,vertical):
 label,spools,springs,plug,sleeves=spec;side=1 if x>0 else -1;inward=-side;rot=(0,pi if side==1 else 0,0)
 cursor=1.;num=0
 def put(n,L,offset=None,extra=0):
  nonlocal cursor,num
  loc=cursor+L/2 if offset is None else offset
  i(s,label+'/'+n,n,xyz(x+inward*loc,y,z),xyz(side*(24+num*18+extra),y*.3,vertical),rot)
  num+=1
  if offset is None:cursor+=L+.6
  return loc
 if plug:put('plug-'+plug,pl[plug][5])
 for j,k in enumerate(springs):
  if k.endswith('-inner'):put('spring-'+k,spr[k][4],cursor-spr[springs[j-1]][4]/2-.6,20)
  else:put('spring-'+k,spr[k][4])
 for j,k in enumerate(spools):
  pos=put(k,sp[k][4])
  if j<len(sleeves):put('sleeve-'+sleeves[j],sl[sleeves[j]][6],pos,25)
for spec,(x,y) in zip(UPPER_STACKS,UPPER):
 s=add('upper-'+spec[0],'Верхний ряд: '+sp[spec[1][0]][1]);stack(s,spec,x,y,12,65)
for spec,(x,y) in zip(LOWER_STACKS,LOWER):
 s=add('lower-'+spec[0],'Нижний ряд: '+sp[spec[1][0]][1]);stack(s,spec,x,y,-13,-65)
for j,spec in enumerate(AUX_STACKS):
 s=add('aux-'+spec[0],'Без подтверждённого гнезда: '+(sp[spec[1][0]][1] if spec[1] else 'пробка понижающей передачи'));stack(s,spec,-85,-92-j*19,15,0)
s=add('valve-retainers','Фиксаторы, штифты, седло, шайба и отдельные шарики')
for j,k in enumerate(KEYS):i(s,'key-'+k[0],'key-'+k[0],xyz(-89+j*22,-42,25),(0,135,45))
for j,k in enumerate(PINS):i(s,'pin-'+k[0],'pin-'+k[0],xyz(-65+j*55,28,23),(0,125,-45))
for j,(x,y) in enumerate([(-54,-30),(-5,-26),(47,-25),(-20,28),(43,30),(63,34)],1):i(s,f'check-ball-{j}','check-ball',xyz(x,y,-2),(0,72,-y*.3))
i(s,'pressure-washer','pressure-washer',xyz(-78,-35,12),(-125,115,45))
i(s,'vibrating-stopper','vibrating-stopper',xyz(18,31,0),(45,95,-50))
i(s,'direct-seat','direct-seat',xyz(82,-18,12),(125,115,40))
i(s,'throttle-e-ring','throttle-e-ring',xyz(-87,27,-13),(-135,-100,-35))
s=add('throttle-linkage','Кулачок, возвратная торсионная пружина, палец и крепёж')
for n,pos,exp in [('throttle-cam',(-99,27,-4),(-160,30,-40)),('throttle-cam-spring',(-100,27,-4),(-180,50,-40)),('throttle-cam-washer',(-102,27,-4),(-195,65,-40)),('throttle-cam-bolt',(-103,27,-4),(-220,80,-40)),('throttle-cam-pin',(-96,46,-4),(-145,70,-90))]:i(s,n,n,xyz(*pos),exp)
valves=g
g,add,i=groups();s=add('apply-tubes','Девять металлических трубок с открытыми торцами')
for j,(n,ru,en,oem,pts) in enumerate(TUBES):i(s,n,'tube-'+n,exp=(40*((j%3)-1),45+20*j,30*((j%2)*2-1)))
s=add('tube-clamps','Четыре фиксатора трубок и опорная планка')
for j,(x,y,z) in enumerate([(-61,47,38),(-34,-60,36),(27,52,40),(77,-46,37)],1):
 i(s,f'clamp-{j}',f'tube-clamp-{j}',xyz(x,y,z),(x*.4,120,-y*.4))
 i(s,f'clamp-bolt-{j}','tube-clamp-bolt',xyz(x,y,z-5),(x*.4,135,-y*.4),(0,0,-pi/2))
i(s,'support','tube-bracket',xyz(0,40,40),(0,145,-35),(0,0,pi/2))
tubes=g
g,add,i=groups();s=add('solenoid','Один электромагнитный клапан: корпус, катушка, сердечник и уплотнение')
base=(112,-13,-48)
for n,x,shift in [('solenoid-shell',0,0),('solenoid-core',0,-35),('solenoid-coil',0,45),('solenoid-plunger',-2,-65),('solenoid-spring',-10,-85),('solenoid-nozzle',-16,-112),('solenoid-o-ring',-20,-135),('solenoid-cap',12,85),('solenoid-bracket',0,30)]:
 i(s,n,n,(base[0]+x,base[1],base[2]),(shift,30 if n=='solenoid-bracket' else 0,0))
s=add('harness','Провод, электрический разъём и уплотнение прохода')
i(s,'wire','wire',exp=(75,90,0));i(s,'connector','wire-connector',xyz(126,14,57),(95,115,0))
i(s,'grommet','wire-grommet',xyz(102,49,49),(50,95,-35))
i(s,'retainer','wire-retainer',xyz(102,49,49),(70,90,-45))
i(s,'wire-seal','wire-seal',xyz(99,49,49),(35,100,-45))
i(s,'wire-bolt','wire-bolt',xyz(100,54,49),(90,120,-45),(0,0,-pi/2))
solenoid=g
newa=[
 assembly('a244l_valve_spools','Золотники и клапаны гидроблока A244L','Золотники · втулки · пружины · пробки · фиксаторы',valves,'Показано условное сопоставление 17 боковых отверстий; оставшиеся клапаны отдельно, без утверждения заводских гнёзд. Число шариков представительное.'),
 assembly('a244l_valve_tubes','Трубки подачи ATF и крепления гидроблока A244L','Девять открытых трубок · фиксаторы · опорная планка',tubes,'Маршруты условны, торцы не обозначают реальную гидросхему.'),
 assembly('a244l_transmission_solenoid','Электромагнитный клапан АКПП A244L и проводка','Один соленоид · катушка · шток · разъём',solenoid,'В EPC одна сборка 85420-20180. Внутренности условные, путь провода и контактная схема не подтверждены.'),
]
path=P/'transmission_layouts.json';d=json.loads(path.read_text());core=next(x for x in d['assemblies'] if x['id']=='a244l_valve_body_core')
g=[]
for prefix,gs in [('core',core['groups']),('valves',valves),('tubes',tubes),('electrical',solenoid)]:
 for q in gs:
  v=copy.deepcopy(q);v['id']=prefix+'-'+v['id']
  for z in v['instances']:z['id']=prefix+'/'+z['id']
  g.append(v)
full=assembly('a244l_valve_body','Гидроблок АКПП A244L с клапанами и трубками','Корпуса · фильтр · аккумуляторы · золотники · соленоид',g,'Все объекты остаются раздельно выбираемыми. Отдельные клапаны без подтверждённых гнёзд скрыты только в первичном обзоре; доступны при показе всех деталей. Каналы, клапанные гнёзда, маршруты и соединения наглядны; не рабочая гидравлическая модель.')
full['initialVisible']=[z['id'] for q in g if not q['id'].startswith('valves-aux-') for z in q['instances']]
full['sections']=[]
for prefix,title,src,vec in [('core','Корпуса, фильтр и аккумуляторы','a244l_valve_body_core',(0,0,0)),('valves','Золотники, пружины и фиксаторы','a244l_valve_spools',(0,180,120)),('tubes','Трубки и держатели','a244l_valve_tubes',(0,250,0)),('electrical','Электромагнитный клапан и проводка','a244l_transmission_solenoid',(180,100,0))]:
 qs=[q for q in g if q['id'].startswith(prefix+'-')]
 full['sections'].append(dict(id=prefix,title=title,sourceAssembly=src,groupIds=[q['id'] for q in qs]))
 for q in qs:
  for z in q['instances']:z['sectionExplode']=mm(vec)
newa.append(full)
d['assemblies']=[a for a in d['assemblies'] if a['id'] not in {q['id'] for q in newa}]+newa;path.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n')
for q in newa:
 l=[z for a in q['groups'] for z in a['instances']];print(q['id'],len(l),len(set(z['partId'] for z in l)))
all_ids={z['partId'] for q in newa for a in q['groups'] for z in a['instances']}
assert ids <= all_ids,ids-all_ids
print('NEW_MODELS',len(new))
