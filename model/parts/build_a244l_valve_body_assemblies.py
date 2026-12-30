"""Register A244L valve body cast parts, filter and accumulator visual kit."""
from pathlib import Path
import json,copy,math
from math import pi
P=Path(__file__).resolve().parent
VB='https://xparts.kbsr.co.jp/chassis/EXZ10/valve-body-oil-strainer-atm-05-1997-a244l-a244f-9705'
VP='https://xparts.kbsr.co.jp/catalog/M/5c8/5c82bba4e1854a8f05bdc49977c5415d.png'
FILTER='https://global-uploads.webflow.com/5d4ad27f935075baaeb45f60/5ee11daa7f8405a09ae812eb_Allomatic_Filter_Catalog.pdf#page=64'
PHOTO='https://www.ebay.com/itm/356182187203'
MAN='https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=80'
rows=[
('upper-body','Верхняя литая половина гидроблока с наглядными каналами','Upper valve body casting with illustrative open channels','35410-46030'),
('lower-body','Нижняя литая половина гидроблока с наглядными каналами','Lower valve body casting with illustrative open channels','35410-46030'),
('separator','Стальная разделительная пластина гидроблока с отверстиями','Valve body perforated separator plate','35432-12240'),
('gasket-upper','Верхняя прокладка разделительной пластины','Upper valve body plate gasket','35433-20030'),
('gasket-lower','Нижняя прокладка разделительной пластины','Lower valve body plate gasket','35434-20010'),
('upper-cover','Верхняя крышка-пластина гидроблока','Valve body upper cover plate','35437-20010'),
('upper-cover-gasket','Прокладка крышки гидроблока','Valve body cover gasket','35477-20010'),
('lower-cover','Нижняя крышка гидроблока','Valve body lower cover','35472-20020'),
('body-bolt-short','Короткий стяжной болт гидроблока','Short valve body assembly bolt','90105-05007'),
('body-bolt-long','Длинный стяжной болт гидроблока','Long valve body assembly bolt','90105-06055'),
('cover-bolt','Болт крышки гидроблока','Valve body cover bolt','90105-06017'),
('case-plate-two','Пластина картера АКПП №2','Transmission case plate No.2','35156-20010'),
('case-plate-gasket','Прокладка пластины картера №2','Transmission case plate gasket','35158-20020'),
('case-plate-bolt','Болт пластины картера №2','Transmission case plate bolt','90105-06049'),
('case-plate-screw','Винт пластины картера №2','Transmission case plate screw','90149-60041'),
('strainer-top','Верхняя штампованная половина сетчатого фильтра ATF','ATF strainer stamped upper shell','35330-12020'),
('strainer-bottom','Нижняя половина фильтра ATF с открытым окном','ATF strainer lower cover with mesh opening','35330-12020'),
('strainer-mesh','Сетчатый фильтрующий элемент ATF','ATF wire mesh filter element','35330-12020'),
('strainer-gasket','Кольцевая прокладка горловины фильтра ATF','ATF strainer outlet gasket','35339-12010'),
('strainer-bolt','Болт крепления фильтра ATF','ATF strainer mounting bolt',None),
]
for key,ru,ref,spring,seal in [('b2','B2','35423-20030','90905-01024','90301-22185'),('c1','C1','35424-20030','90501-19027','90301-23194'),('c2','C2','35425-12020','90501-23063',None),('c3','C3','35426-12020','90501-25001','90301-20002'),('b4','B4','35427-12010','90501-26078',None)]:
 rows += [(f'acc-{key}-piston',f'Ступенчатый поршень гидроаккумулятора {ru}',f'Accumulator {ru} piston',ref),
 (f'acc-{key}-spring',f'Возвратная пружина гидроаккумулятора {ru}',f'Accumulator {ru} return spring',spring),
 (f'acc-{key}-seal',f'Уплотнение поршня гидроаккумулятора {ru}',f'Accumulator {ru} piston O-ring',seal)]
rows += [
('acc-b2-second-seal','Дополнительное кольцевое уплотнение аккумулятора B2','B2 secondary accumulator O-ring','90301-29187'),
('acc-b2-inner-spring','Внутренняя пружина аккумулятора B2','B2 accumulator inner compression spring','35209-20010'),
('acc-cover','Общая крышка гидроаккумуляторов','Accumulator cover','35474-12010'),
('acc-cover-gasket','Прокладка крышки гидроаккумуляторов','Accumulator cover gasket','35478-32010'),
('acc-cover-bolt','Болт крышки гидроаккумуляторов','Accumulator cover bolt','90105-06020'),
('detent-spring','Пружинный фиксатор ручного золотника АКПП','Manual valve detent spring','35409-20010'),
('detent-cover','Крышка пружины фиксатора ручного золотника','Manual detent spring cover','35599-12010'),
('manual-rod','Тяга ручного золотника гидроблока','Manual valve connecting rod','35554-12011'),
('manual-rod-clip','Е-образное стопорное кольцо тяги','Manual valve rod E-ring','96160-00400'),
('line-pressure-strainer','Малая сетка канала давления ATF','Line pressure oil strainer','35439-20010'),
('throttle-strainer','Малая сетка канала модулятора дросселя','Throttle modulator oil strainer','35442-32010'),
]
def pid(n):return 'engine.transmission.a244l_vb_'+n.replace('-','_')
note='Оригинальная учебная геометрия по EPC, а не измеренный гидроблок. Контуры каналов и отверстий схематические и не показывают рабочую гидравлическую схему. Пропорции, число креплений, клапанные посадки и фильтрующий шаг оценочные; не заводской CAD, схема давления или руководство по ремонту.'
p=P/'parts.json';m=json.loads(p.read_text());new=[]
for n,ru,en,oem in rows:
 variant='Toyota Raum EXZ10 2WD 2000; A244L-01A, иллюстративная геометрия'
 if oem in ('35410-46030','35330-12020','35209-20010'):variant+='; OE относится к узлу в сборе'
 if n=='separator':variant+='; другой каталожный номер 35432-12180, точную дату сверять по VIN'
 src=[VB,VP,MAN]+([FILTER,PHOTO] if n.startswith('strainer') else [])
 asset='public/parts/raum-5efe/a244l-vb-'+n+'.glb'
 q=dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant=variant,oemReference=oem,dimensionsMm=None,origin='glTF metres Y up; local plate datum',sources=src,geometryCertainty=note)
 if n.endswith(('cover','screw','clip')) or n in ('detent-spring','manual-rod'):q['minimumTriangles']=12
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
 return dict(id=id,title=title,subtitle=subtitle,group='transmission',description=note+' '+extra,sources=[VB,VP,FILTER,MAN],direction=[1.15,.85,1.45],groups=g)
BOLTS=[(-85,-35),(-70,-48),(-36,-56),(-8,-56),(26,-56),(64,-45),(83,-30),(86,23),(72,46),(35,48),(-5,45),(-42,43),(-80,36),(-63,-9),(-30,13),(6,-17),(35,15),(65,5)]
g,add,i=groups();s=add('castings','Верхняя и нижняя половины гидроблока')
i(s,'upper','upper-body',exp=(0,90,0));i(s,'lower','lower-body',exp=(0,-90,0))
s=add('separator','Разделительная стальная пластина и две прокладки')
i(s,'separator','separator',exp=(70,0,0));i(s,'gasket-upper','gasket-upper',exp=(-60,45,0));i(s,'gasket-lower','gasket-lower',exp=(-60,-45,0))
s=add('covers','Крышки гидроблока, прокладка и крепёж')
i(s,'upper-cover','upper-cover',exp=(0,155,0));i(s,'upper-cover-gasket','upper-cover-gasket',exp=(65,125,0));i(s,'lower-cover','lower-cover',exp=(0,-145,0))
for j,(x,y) in enumerate(BOLTS):
 i(s,f'body-bolt-{j+1:02d}','body-bolt-long' if j%3==0 else 'body-bolt-short',xyz(x,y,28),(x*.3,190,-y*.3))
for j,(x,y) in enumerate([(-63,-9),(-30,13),(6,-17),(35,15),(-5,45),(-42,43)],1):
 i(s,f'cover-bolt-{j}','cover-bolt',xyz(x,y,-25),(x*.4,-175,-y*.4),(0,0,pi))
s=add('external-plate','Пластина картера №2 с прокладкой и двумя видами крепежа')
i(s,'case-plate','case-plate-two',xyz(-96,0,12),(-145,0,0),(0,0,pi/2));i(s,'case-plate-gasket','case-plate-gasket',xyz(-96,0,12),(-105,0,0),(0,0,pi/2))
for j,(y,z) in enumerate([(-17,-10),(17,-10),(-17,33),(17,33)],1):
 i(s,f'case-plate-fastener-{j}','case-plate-bolt' if j<4 else 'case-plate-screw',xyz(-97,y,z),(-180,(z-12)*2,-y*2),(0,0,pi/2))
s=add('linkages','Тяга ручного золотника, фиксатор и малые сетки')
i(s,'detent-spring','detent-spring',xyz(-5,48,29),(10,130,-70))
i(s,'detent-cover','detent-cover',xyz(-5,48,35),(10,165,-70))
i(s,'manual-rod','manual-rod',xyz(74,25,18),(140,60,-40))
i(s,'manual-rod-clip','manual-rod-clip',xyz(97,25,18),(170,75,-45))
i(s,'line-pressure-screen','line-pressure-strainer',xyz(-54,-30,-2),(-90,85,25))
i(s,'throttle-screen','throttle-strainer',xyz(43,30,-2),(90,85,-25))
core=g
g,add,i=groups();s=add('filter','Две штампованные половины фильтра и открытая проволочная сетка')
i(s,'top','strainer-top',exp=(0,60,0));i(s,'bottom','strainer-bottom',exp=(0,-65,0));i(s,'mesh','strainer-mesh',exp=(0,0,-65))
i(s,'outlet-gasket','strainer-gasket',xyz(47,-6,-24.7),(55,115,0))
for j,(x,y) in enumerate([(-75,22),(62,-22),(64,26)],1):
 i(s,f'filter-bolt-{j}','strainer-bolt',xyz(x,y,-36),(x*.25,-100,-y*.4),(0,0,pi))
filter=g
g,add,i=groups();s=add('acc-cover','Общая крышка и прокладка четырёх гидроаккумуляторов')
i(s,'cover','acc-cover',xyz(0,62,29),(0,-85,0))
i(s,'gasket','acc-cover-gasket',xyz(0,62,29),(30,-55,35))
for j,x in enumerate([-60,-4,60],1):i(s,f'cover-bolt-{j}','acc-cover-bolt',xyz(x,82,27),(x*.4,-120,-20),(0,0,pi))
s=add('accumulators','Пять гидроаккумуляторов с отдельными поршнями, кольцами и пружинами')
for j,(key,x,y,h,L) in enumerate([('b2',-51,62,26,27),('c1',-17,62,23,25),('c2',17,62,24,25),('c3',51,62,21,24),('b4',84,42,25,26)],1):
 i(s,key+'-piston','acc-'+key+'-piston',xyz(x,y,31),(0,40,0))
 i(s,key+'-seal','acc-'+key+'-seal',xyz(x,y,31+h*.4),(0,70,35))
 i(s,key+'-spring','acc-'+key+'-spring',xyz(x,y,31+h+L/2),(0,100,0))
i(s,'b2-second-seal','acc-b2-second-seal',xyz(-51,62,47),(0,74,-35));i(s,'b2-inner-spring','acc-b2-inner-spring',xyz(-51,62,66),(0,110,-38))
acc=g
newa=[
 assembly('a244l_atf_strainer','Сетчатый фильтр ATF коробки A244L','Штампованные половины · сетка · кольцо · крепёж',filter,'Сварной/завальцованный фильтр разобран виртуально; внешний вид 35330-12020, шаг сетки увеличен для видимости.'),
 assembly('a244l_accumulators','Гидроаккумуляторы АКПП A244L','B2 · C1 · C2 · C3 · B4 · отдельные поршни и пружины',acc,'Фактические цилиндры находятся в картере, их посадки пока не воссозданы. Общий порядок и форма учебные.'),
]
g=[]
for prefix,gs,shift in [('body',core,0),('filter',filter,-140),('acc',acc,140)]:
 for src in gs:
  q=copy.deepcopy(src);q['id']=prefix+'-'+q['id']
  for z in q['instances']:
   z['id']=prefix+'/'+z['id'];z['explode'][1]=round(z['explode'][1]+shift/1000,8)
  g.append(q)
newa.append(assembly('a244l_valve_body_core','Гидроблок АКПП A244L: корпуса, фильтр и аккумуляторы','Разделительные пластины · каналы · фильтр · поршни',g,'На этом этапе не добавлены все отдельные золотники боковых отверстий, пружины клапанов и соленоид. Каналы не являются точной гидравлической картой.'))
path=P/'transmission_layouts.json';d=json.loads(path.read_text());d['assemblies']=[x for x in d['assemblies'] if x['id'] not in {q['id'] for q in newa}]+newa;path.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n')
for q in newa:
 l=[z for s in q['groups'] for z in s['instances']];print(q['id'],len(l),len(set(z['partId'] for z in l)))
print('NEW_MODELS',len(new))
