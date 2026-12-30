"""A244L illustrative multiple-disc clutches and 2nd brake register."""
from pathlib import Path
import json,math,copy
from math import pi,sin,cos
P=Path(__file__).resolve().parent
CL='https://xparts.kbsr.co.jp/chassis/EXZ10/brake-band-multiple-disc-clutch-atm-05-1997-a244l-a244f-9705'
CP='https://xparts.kbsr.co.jp/catalog/M/30a/30a2701df44aa0b75b8cbad75a283aa8.png'
SUP='https://xparts.kbsr.co.jp/chassis/EXZ10/center-support-planetary-sun-gear-atm-05-1997-a244l-a244f-9705'
SP='https://xparts.kbsr.co.jp/catalog/M/6bc/6bcda2fedaa6c8bca263dd065e1278e5.png'
MAN='https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=80'
rows=[
('input-shaft','Первичный вал с барабаном переднего сцепления','Input shaft with forward clutch drum','35701-12060'),
('input-seal','Разрезное уплотнительное кольцо первичного вала','Input shaft split seal ring','35712-32010'),
('input-thrust-front','Передняя упорная дорожка первичного вала','Input shaft front thrust race','35789-32010'),
('input-thrust-rear','Задняя упорная дорожка первичного вала','Input shaft rear thrust race','35789-32040'),
('input-needle-cage','Сепаратор упорного игольчатого подшипника вала','Input shaft thrust needle bearing cage','90374-28005'),
('input-needle-roller','Отдельный игольчатый ролик подшипника вала','Input shaft individual thrust needle roller','90374-28005'),
('forward-piston','Кольцевой поршень переднего сцепления','Forward clutch piston','35602-12070'),
('forward-inner-seal','Внутреннее уплотнение поршня переднего сцепления','Forward piston inner O-ring','90301-46002'),
('forward-outer-seal','Наружное уплотнение поршня переднего сцепления','Forward piston outer O-ring','90301-99016'),
('forward-return-retainer','Обойма возвратных пружин переднего сцепления','Forward clutch return spring retainer','35603-12030'),
('forward-return-spring','Отдельная возвратная пружина переднего сцепления','Forward clutch return spring','35603-12030'),
('forward-retainer-snap','Стопорное кольцо возвратной пружины переднего сцепления','Forward clutch return spring snap ring','90520-44001'),
('forward-friction','Фрикционный диск переднего сцепления','Forward clutch friction disc','35633-16020'),
('forward-steel','Стальной диск переднего сцепления','Forward clutch steel plate','35634-12040'),
('forward-flange','Подборочная упорная пластина переднего сцепления','Forward clutch backing flange','35675-12010'),
('forward-flange-snap','Стопорное кольцо пакета переднего сцепления','Forward clutch flange snap ring','90521-99001'),
('direct-drum','Барабан прямого сцепления','Direct clutch drum','35605-17020'),
('direct-piston','Кольцевой поршень прямого сцепления','Direct clutch piston','35606-20010'),
('direct-inner-seal','Внутреннее уплотнение поршня прямого сцепления','Direct piston inner O-ring','90301-57188'),
('direct-outer-seal','Наружное уплотнение поршня прямого сцепления','Direct piston outer O-ring','90301-56007'),
('direct-return-retainer','Обойма возвратных пружин прямого сцепления','Direct clutch return spring retainer','35604-32010'),
('direct-return-spring','Отдельная возвратная пружина прямого сцепления','Direct clutch return spring','35604-32010'),
('direct-retainer-snap','Стопорное кольцо возвратной пружины прямого сцепления','Direct clutch return spring snap ring','90520-52002'),
('direct-friction','Фрикционный диск прямого сцепления','Direct clutch friction disc','35633-20031'),
('direct-cushion','Упругая промежуточная пластина прямого сцепления','Direct clutch cushion plate','35672-20010'),
('direct-steel','Стальной диск прямого сцепления','Direct clutch steel plate',None),
('direct-flange','Подборочная упорная пластина прямого сцепления','Direct clutch backing flange','35675-12020'),
('direct-flange-snap','Стопорное кольцо пакета прямого сцепления','Direct clutch flange snap ring','90521-99001'),
('direct-thrust','Упорная шайба барабана прямого сцепления','Direct clutch drum thrust washer','35616-12030'),
('band','Тормозная лента 2nd coast с фрикционной накладкой','Second coast brake band with bonded lining','35810-32020'),
('band-pin','Опорный палец тормозной ленты','Second coast brake band pin','90250-07001'),
('band-guide','Направляющая пластина тормозной ленты','Second coast brake band guide plate','35819-12020'),
('band-guide-retainer','Фиксатор направляющей пластины ленты','Brake band guide plate retainer','35816-12010'),
('band-servo-cover','Крышка сервопоршня тормозной ленты','Brake band servo cover','35815-32010'),
('band-cover-seal','Уплотнение крышки сервопоршня','Brake servo cover O-ring','90301-41002'),
('band-cover-snap','Стопорное кольцо крышки сервопоршня','Brake servo cover retaining ring','90521-53001'),
('band-servo-piston','Сервопоршень тормозной ленты 2nd coast','Second coast brake servo piston','35821-32010'),
('band-piston-seal','Уплотнение сервопоршня тормозной ленты','Second coast brake piston seal','35865-32010'),
('band-outer-spring','Наружная пружина сервопоршня','Second coast brake outer compression spring','90501-20051'),
('band-inner-spring','Внутренняя пружина сервопоршня','Second coast brake inner compression spring','90501-26024'),
('band-piston-washer','Упорная шайба штока сервопоршня','Second coast piston rod washer','90201-06557'),
('band-servo-rod','Ступенчатый шток сервопоршня тормоза','Second coast brake piston rod','35822-32010'),
('band-rod-ring','Е-образное стопорное кольцо штока','Second coast brake rod retaining E-ring','96160-00500'),
('second-cylinder','Неподвижный цилиндр второго многодискового тормоза','Second brake fixed cylinder','35664-32010'),
('second-piston','Кольцевой поршень второго тормоза','Second brake piston','35624-32010'),
('second-inner-seal','Внутреннее уплотнение поршня второго тормоза','Second brake piston inner O-ring','90301-99021'),
('second-outer-seal','Наружное уплотнение поршня второго тормоза','Second brake piston outer O-ring','90301-99023'),
('second-return-retainer','Обойма возвратных пружин второго тормоза','Second brake return retainer','35608-32010'),
('second-return-spring','Отдельная возвратная пружина второго тормоза','Second brake individual return spring','35608-32010'),
('second-friction','Фрикционный диск второго тормоза','Second brake friction disc','35677-12070'),
('second-steel','Стальной диск второго тормоза','Second brake steel plate','35648-32010'),
('second-flange','Упорная пластина второго тормоза','Second brake backing flange','35676-12030'),
('second-cylinder-snap','Стопорное кольцо цилиндра второго тормоза','Second brake cylinder retaining ring','90521-99013'),
('second-cylinder-bolt','Болт цилиндра второго тормоза','Second brake cylinder mounting bolt','90109-06060'),
('sun-gear','Полая солнечная шестерня планетарной передачи','Planetary sun gear hollow sleeve','35706-12010'),
('sun-drum','Входной барабан солнечной шестерни','Sun gear input drum','35755-32020'),
('sun-snap-small','Малое стопорное кольцо барабана солнечной шестерни','Sun gear input drum small snap ring','90520-44002'),
('sun-snap-large','Большое стопорное кольцо барабана солнечной шестерни','Sun gear input drum large snap ring','90520-47003'),
('sun-thrust','Упорная дорожка солнечной шестерни','Sun gear thrust race','35789-22010'),
('sun-needle-cage','Сепаратор игольчатого подшипника солнечной шестерни','Sun gear thrust needle bearing cage','90374-30006'),
('sun-needle-roller','Отдельный игольчатый ролик солнечной шестерни','Sun gear individual thrust needle roller','90374-30006'),
('second-oneway-inner','Внутренняя обойма муфты свободного хода второго тормоза','One-way clutch inner race','35790-32050'),
('second-oneway-outer','Наружная обойма муфты свободного хода второго тормоза','One-way clutch outer race','35790-32050'),
('second-oneway-sprag','Отдельный заклинивающий элемент муфты свободного хода','One-way clutch individual sprag','35790-32050'),
]
def pid(n):return 'engine.transmission.a244l_clutch_'+n.replace('-','_')
note='Оригинальная учебная визуальная реконструкция по EPC, не заводская CAD. Размеры, шлицы, число пластин/пружин/роликов, форма прокладок, порядок и посадки условны. Не инструкция ремонта, не параметры гидравлики или фрикционных зазоров.'
p=P/'parts.json';m=json.loads(p.read_text());new=[]
for n,ru,en,oem in rows:
 src=[SUP,SP,MAN] if n.startswith(('second','sun')) else [CL,CP,MAN]
 variant='Toyota Raum EXZ10 2WD 2000; A244L-01A, учебная геометрия'
 if n.endswith(('retainer','return-spring','needle-cage','needle-roller','oneway-inner','oneway-outer','oneway-sprag')):variant+='; артикул может относиться к узлу в сборе'
 if n.endswith('flange'):variant+='; одна условная толщина, варианты по VIN/подбору'
 if n=='direct-drum':variant+='; также 35605-32060'
 if n=='band-servo-rod':variant+='; также 35822-32020'
 asset='public/parts/raum-5efe/a244l-clutch-'+n+'.glb'
 q=dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant=variant,oemReference=oem,dimensionsMm=None,origin='glTF metres Y up; X along shaft',sources=src,geometryCertainty=note)
 if n.endswith('sprag') or n.endswith('needle-roller') or n=='band-pin':q['minimumTriangles']=80
 assert (P.parent.parent/asset).is_file(),n
 new.append(q)
ids={x['id'] for x in new};m['parts']=[x for x in m['parts'] if x['id'] not in ids]+new;p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
def mm(v):return [round(x/1000,8) for x in v]
def radial(x,r,a):return (x,r*sin(a),-r*cos(a))
def groups():
 g=[]
 def add(id,title):
  q=dict(id=id,title=title,instances=[]);g.append(q);return q['instances']
 def item(group,id,n,pos=(0,0,0),exp=(0,0,0),rot=(0,0,0)):
  assert pid(n) in ids,n
  group.append(dict(id=id,partId=pid(n),position=mm(pos),rotation=list(rot),explode=mm(exp)))
 return g,add,item
def assembly(id,title,subtitle,g,extra=''):
 return dict(id=id,title=title,subtitle=subtitle,group='transmission',description=note+' '+extra,sources=[CL,CP,SUP,SP,MAN],direction=[1.15,.85,1.45],groups=g)
newa=[]
g,add,i=groups();s=add('input','Первичный вал, упорные кольца и игольчатый подшипник')
i(s,'shaft','input-shaft',exp=(100,0,0))
for j,x in enumerate([-164,-169],1):i(s,f'shaft-seal-{j}','input-seal',(x,0,0),(110,30*j,0))
i(s,'front-race','input-thrust-front',(-173,0,0),(80,0,0))
i(s,'rear-race','input-thrust-rear',(-171,0,0),(115,0,0))
i(s,'needle-cage','input-needle-cage',(-172,0,0),(95,0,0))
for j in range(18):
 a=2*pi*(j+.5)/18
 i(s,f'needle-{j+1:02d}','input-needle-roller',radial(-172,21.5,a),radial(95,18,a),(a,pi/2,0))
s=add('forward-piston','Поршень, уплотнения, обойма и пружины')
i(s,'piston','forward-piston',(-181,0,0),(40,0,0))
i(s,'seal-inner','forward-inner-seal',(-184,0,0),(65,42,0))
i(s,'seal-outer','forward-outer-seal',(-184,0,0),(65,0,45))
i(s,'spring-retainer','forward-return-retainer',(-193,0,0),(15,0,0))
for j in range(12):
 a=2*pi*j/12;i(s,f'spring-{j+1:02d}','forward-return-spring',radial(-190,49,a),radial(30,24,a))
i(s,'spring-snap','forward-retainer-snap',(-194.5,0,0),(0,45,0))
s=add('forward-pack','Пакет переднего сцепления: чередующиеся диски и пластины')
for j in range(4):
 x=-195.5-4.4*j
 i(s,f'steel-{j+1}','forward-steel',(x,0,0),(-24-j*23,0,0))
 i(s,f'friction-{j+1}','forward-friction',(x-2.2,0,0),(-36-j*23,0,0))
i(s,'flange','forward-flange',(-214.2,0,0),(-145,0,0))
i(s,'flange-snap','forward-flange-snap',(-216,0,0),(-175,0,0))
forward=g;newa.append(assembly('a244l_forward_clutch','Переднее многодисковое сцепление A244L','Первичный вал · поршень · пружины · отдельные фрикционы',g,'Количество фрикционов и пружинок иллюстративное; первичный вал и барабан — единый заводской узел.'))
g,add,i=groups();s=add('direct-drum','Барабан прямого сцепления, подшипниковая шайба')
i(s,'drum','direct-drum',(-218,0,0),(90,0,0))
i(s,'drum-washer','direct-thrust',(-217,0,0),(125,0,0))
s=add('direct-piston','Поршень и возвратный механизм прямого сцепления')
i(s,'piston','direct-piston',(-224,0,0),(55,0,0))
i(s,'seal-inner','direct-inner-seal',(-227,0,0),(72,35,0))
i(s,'seal-outer','direct-outer-seal',(-227,0,0),(72,0,45))
i(s,'spring-retainer','direct-return-retainer',(-236,0,0),(10,0,0))
for j in range(14):
 a=2*pi*j/14;i(s,f'spring-{j+1:02d}','direct-return-spring',radial(-233,56,a),radial(30,18,a))
i(s,'spring-snap','direct-retainer-snap',(-237.7,0,0),(0,40,0))
s=add('direct-pack','Пакет прямого сцепления: отдельные фрикционы и стальные диски')
i(s,'cushion','direct-cushion',(-237.9,0,0),(-15,0,0))
for j in range(4):
 x=-240-4.2*j;i(s,f'steel-{j+1}','direct-steel',(x,0,0),(-30-j*23,0,0))
 i(s,f'friction-{j+1}','direct-friction',(x-2.1,0,0),(-43-j*23,0,0))
i(s,'flange','direct-flange',(-257.5,0,0),(-155,0,0));i(s,'flange-snap','direct-flange-snap',(-259.4,0,0),(-180,0,0))
s=add('band','Тормозная лента 2nd coast и направляющая')
i(s,'band','band',(-239,0,0),(0,125,0),(pi/2,0,0))
i(s,'pin','band-pin',(-239,99,32),(50,115,40))
i(s,'guide','band-guide',(-239,101,-32),(-35,115,-50))
i(s,'guide-clip','band-guide-retainer',(-235,101,-32),(30,145,-65))
s=add('servo','Сервопоршень, две пружины, шток и уплотнения')
# Servo represented adjacent to the band, its axis is tangential to band end.
for n,pos,ex in [('band-servo-cover',(-239,126,-64),(0,120,-140)),('band-cover-seal',(-239,124,-63),(0,110,-120)),('band-cover-snap',(-239,130,-66),(0,140,-150)),('band-servo-piston',(-239,107,-54),(0,95,-100)),('band-piston-seal',(-239,108,-54),(55,95,-85)),('band-outer-spring',(-239,87,-42),(0,80,-100)),('band-inner-spring',(-239,87,-42),(-55,80,-70)),('band-piston-washer',(-239,75,-35),(0,65,-65)),('band-servo-rod',(-239,75,-35),(0,55,-75)),('band-rod-ring',(-239,61,-26),(50,45,-55))]:
 i(s,n,n,pos,ex,(0,0,pi/2))
direct=g;newa.append(assembly('a244l_direct_clutch','Прямое сцепление и тормозная лента A244L','Барабан · диски · лента · сервопоршень',g,'Расположение и ось сервомеханизма ориентировочны. Геометрия ленты и пружин учебная.'))
g,add,i=groups();s=add('second-brake-cylinder','Цилиндр, кольцевой поршень и возвратные пружины')
i(s,'cylinder','second-cylinder',(-261,0,0),(95,0,0));i(s,'piston','second-piston',(-267,0,0),(65,0,0))
i(s,'inner-seal','second-inner-seal',(-270,0,0),(70,40,0));i(s,'outer-seal','second-outer-seal',(-270,0,0),(75,0,40))
i(s,'spring-retainer','second-return-retainer',(-278,0,0),(35,0,0))
for j in range(16):
 a=2*pi*j/16;i(s,f'second-spring-{j+1:02d}','second-return-spring',radial(-275,68,a),radial(50,20,a))
for j in range(6):
 a=2*pi*j/6;i(s,f'cylinder-bolt-{j+1}','second-cylinder-bolt',radial(-261,99,a),radial(135,20,a),(0,0,-pi/2))
s=add('second-brake-pack','Фрикционные пластины неподвижного второго тормоза')
for j in range(3):
 x=-279-j*3.8
 i(s,f'brake-steel-{j+1}','second-steel',(x,0,0),(-25-18*j,0,0))
 i(s,f'brake-friction-{j+1}','second-friction',(x-1.9,0,0),(-36-18*j,0,0))
i(s,'backing-flange','second-flange',(-290,0,0),(-112,0,0));i(s,'cylinder-snap','second-cylinder-snap',(-291.5,0,0),(-130,0,0))
s=add('sun','Входной барабан солнечной шестерни и упорный подшипник')
i(s,'sun-gear','sun-gear',(-306,0,0),(-175,0,0));i(s,'sun-drum','sun-drum',(-287,0,0),(-100,0,0))
i(s,'sun-snap-small','sun-snap-small',(-279,0,0),(-70,55,0));i(s,'sun-snap-large','sun-snap-large',(-298,0,0),(-145,55,0))
i(s,'sun-race','sun-thrust',(-300,0,0),(-155,-40,0));i(s,'sun-needle-cage','sun-needle-cage',(-302,0,0),(-175,-40,0))
for j in range(18):
 a=2*pi*(j+.5)/18
 i(s,f'sun-needle-{j+1:02d}','sun-needle-roller',radial(-302,24,a),radial(-175,16,a),(a,pi/2,0))
s=add('oneway','Муфта свободного хода: обоймы и отдельные заклинивающие элементы')
i(s,'inner','second-oneway-inner',(-284,0,0),(-60,-125,0));i(s,'outer','second-oneway-outer',(-284,0,0),(-25,-125,0))
for j in range(16):
 a=2*pi*j/16;i(s,f'sprag-{j+1:02d}','second-oneway-sprag',radial(-284,31.5,a),radial(-60,24,a),(a,0,0))
second=g;newa.append(assembly('a244l_second_brake','Второй многодисковый тормоз и солнечная шестерня A244L','Цилиндр · фрикционы · солнечная шестерня · муфта',g,'Зубчатые венцы и муфта визуальные; планетарные водила и передаточные числа не включены до следующего этапа.'))
g=[]
for prefix,gs,shift in [('forward',forward,250),('direct',direct,0),('second',second,-250)]:
 for source in gs:
  q=copy.deepcopy(source);q['id']=prefix+'-'+q['id']
  for x in q['instances']:
   x['id']=prefix+'/'+x['id'];x['explode'][0]=round(x['explode'][0]+shift/1000,8)
  g.append(q)
newa.append(assembly('a244l_clutch_train','Пакеты сцеплений и второй тормоз A244L','Переднее и прямое сцепление · лента · второй тормоз',g,'Общая осевая компоновка видимых механизмов, до добавления планетарных рядов, 1-й/реверсного тормоза, гидроблока и окончательной интеграции.'))
a=P/'transmission_layouts.json';d=json.loads(a.read_text());d['assemblies']=[q for q in d['assemblies'] if q['id'] not in {v['id'] for v in newa}]+newa;a.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n')
for q in newa:
 l=[z for s in q['groups'] for z in s['instances']];print(q['id'],len(l),len(set(x['partId'] for x in l)))
print('NEW_MODELS',len(new))
