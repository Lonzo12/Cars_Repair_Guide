"""Register original A244L visual components and separable assemblies."""
from pathlib import Path
import json, math, copy
from math import pi,sin,cos
P=Path(__file__).resolve().parent
EPC='https://xparts.kbsr.co.jp/chassis/EXZ10/torque-converter-front-oil-pump-chain-atm-05-1997-a244l-a244f-9705'
PIC='https://xparts.kbsr.co.jp/catalog/M/7c8/7c813bc99fc14dfabc52d6bd5da88432.png'
PHOTO='https://ruavto.com/toyota/p1143'
AT='https://baza.drom.ru/g18362807717.html'
MAN='https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=80'
TRAIN='https://gt4.mwp.id.au/Toyota%20Manuals/Mechanics%20Training/Toyota%20-%20Automatic%20Transmissions%20-%2010%20Electrical%20Control.pdf#page=5'
TC='32000-16120'; DP='32101-16021'
rows=[
('drive-plate','Штампованный приводной диск гидротрансформатора','Pressed drive plate',DP),
('starter-ring-gear','Зубчатый венец стартера на приводном диске','Drive plate starter ring gear',DP),
('drive-front-spacer','Передняя проставка приводного диска','Drive plate front spacer','32116-16010'),
('drive-rear-spacer','Задняя проставка приводного диска','Drive plate rear spacer','32117-16010'),
('drive-crank-bolt','Болт крепления приводного диска к коленвалу','Drive plate to crankshaft bolt','90105-10048'),
('converter-mount-bolt','Болт крепления гидротрансформатора к диску','Torque converter mounting bolt','90109-08113'),
('converter-front-cover','Передняя сварная крышка гидротрансформатора с центровкой','Welded front cover and pilot',TC),
('converter-rear-cover','Задняя сварная оболочка гидротрансформатора','Welded rear cover',TC),
('converter-pad','Приваренная опора крепления гидротрансформатора','Converter welded mounting pad',TC),
('converter-pump-hub','Втулка привода масляного насоса гидротрансформатора','Converter pump drive hub',TC),
('converter-turbine-hub','Шлицевая ступица турбинного колеса','Turbine splined hub',TC),
('impeller-backplate','Чаша насосного колеса','Impeller pressed bowl',TC),
('impeller-inner-ring','Внутреннее направляющее кольцо насосного колеса','Impeller inner flow ring',TC),
('impeller-vane','Отдельная лопатка насосного колеса','Individual impeller curved vane',TC),
('turbine-shell','Чаша турбинного колеса','Turbine bowl',TC),
('turbine-inner-ring','Внутреннее направляющее кольцо турбинного колеса','Turbine inner flow ring',TC),
('turbine-vane','Отдельная лопатка турбинного колеса','Individual turbine curved vane',TC),
('stator-hub','Ступица реактора гидротрансформатора','Stator hub',TC),
('stator-outer-ring','Наружное кольцо реактора','Stator outer ring',TC),
('stator-vane','Отдельная лопатка реактора','Individual stator vane',TC),
('stator-oneway-outer','Наружная обойма муфты свободного хода','One-way clutch outer race',TC),
('stator-oneway-inner','Внутренняя обойма муфты свободного хода','One-way clutch inner race',TC),
('stator-oneway-sprag','Заклинивающий элемент муфты свободного хода','Representative one-way clutch sprag',TC),
('stator-thrust-washer','Упорная шайба реактора','Stator thrust washer',TC),
('lockup-piston','Поршень блокировки гидротрансформатора','Lock-up piston',TC),
('lockup-friction','Фрикционная накладка блокировки','Lock-up friction lining',TC),
('lockup-damper','Пластина демпфера блокировки','Lock-up damper plate',TC),
('lockup-spring','Пружина демпфера блокировки','Lock-up damper spring',TC),
('lockup-retainer-rivet','Заклёпка демпфера блокировки','Lock-up damper retainer rivet',TC),
('front-pump-body','Корпус переднего масляного насоса с втулкой','Front oil pump body with bushing','35035-20010'),
('front-pump-o-ring','Наружное уплотнительное кольцо масляного насоса','Oil pump external O-ring','90301-99024'),
('front-pump-seal','Передний радиальный сальник масляного насоса','Front radial oil pump seal','90311-38020'),
('front-pump-drive-gear','Ведущая шестерня переднего насоса','Oil pump drive gear','35321-12070'),
('front-pump-driven-gear','Ведомая шестерня внутреннего зацепления','Oil pump internal driven gear','35322-12060'),
('front-pump-stator-shaft','Опора и шлицевой вал реактора','Stator support and shaft','35370-12040'),
('front-pump-stator-bolt','Болт опоры реактора','Stator support bolt','90119-06808'),
('front-pump-mount-bolt','Болт крепления насоса к картеру','Pump housing mounting bolt','90105-08198'),
('front-pump-thrust-race','Упорная дорожка подшипника','Front pump thrust bearing race','35789-12080'),
('front-pump-thrust-washer','Упорная шайба барабана','Clutch drum thrust washer','35616-32010'),
('front-pump-seal-ring','Разрезное кольцо уплотнения барабана','Clutch drum seal ring','35617-32011'),
]
def pid(n):return 'engine.transmission.a244l_'+n.replace('-','_')
note='Оригинальная наглядная реконструкция по каталогу, внешнему виду и типовой схеме. Пропорции, размеры, внутренние детали, расположение, зубья и количество элементов условны. Не заводской CAD, не гидравлическая схема и не инструкция по ремонту.'
p=P/'parts.json';m=json.loads(p.read_text())
new=[]
for n,ru,en,oem in rows:
 variant='Toyota Raum EXZ10 2WD 2000, 5E-FE; A244L-01A, учебная реконструкция'
 certainty=note
 if oem in (DP,TC):variant+='; OE относится ко всему заводскому неразборному узлу'
 if n=='converter-mount-bolt':variant+='; альтернативная позиция 90119-08498, уточнить по VIN'
 if n=='front-pump-seal':variant+='; вариант с 09.2000 90311-38082, VIN не проверен'
 if n in ('front-pump-drive-gear','front-pump-driven-gear','front-pump-thrust-race'):variant+='; одна условно выбранная размерная разновидность, не набор всех альтернатив'
 if n=='front-pump-stator-bolt':variant+='; также 90119-06559'
 src=[EPC,PIC,AT]+([PHOTO,TRAIN,MAN] if oem in (DP,TC) else [TRAIN,MAN])
 q=dict(id=pid(n),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/a244l-'+n+'.glb',variant=variant,oemReference=oem,dimensionsMm=None,origin='glTF metres Y up; X crank axis, negative X toward transaxle; estimated local interface datum',sources=src,geometryCertainty=certainty)
 if n in ('stator-oneway-sprag','lockup-retainer-rivet'):q['minimumTriangles']=80
 assert (P.parent.parent/q['asset']).is_file(),n
 new.append(q)
ids={x['id'] for x in new}
m['parts']=[x for x in m['parts'] if x['id'] not in ids]+new
p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
def mm(v):return [round(x/1000,8) for x in v]
def groups():
 g=[]
 def add(id,title):
  q=dict(id=id,title=title,instances=[]);g.append(q);return q['instances']
 def item(group,id,n,pos=(0,0,0),exp=(0,0,0),rot=(0,0,0)):
  assert pid(n) in ids,n
  group.append(dict(id=id,partId=pid(n),position=mm(pos),rotation=list(rot),explode=mm(exp)))
 return g,add,item
def radial(x,r,a):return (x,r*sin(a),-r*cos(a))
def assembly(id,title,subtitle,g,extra=''):
 return dict(id=id,title=title,subtitle=subtitle,group='transmission',description=note+' '+extra,sources=[EPC,PIC,AT,PHOTO,TRAIN,MAN],direction=[1.15,.85,1.45],groups=g)
newa=[]
g,add,i=groups();s=add('drive-disc','Приводной диск, венец и проставки')
i(s,'front-spacer','drive-front-spacer',(-.75,0,0),(85,0,0))
i(s,'disc','drive-plate',(-.5,0,0),(0,0,0))
i(s,'starter-ring','starter-ring-gear',exp=(0,0,-145))
i(s,'rear-spacer','drive-rear-spacer',(-5.3,0,0),(-65,0,0))
s=add('drive-fasteners','Болты к коленвалу и к гидротрансформатору')
for j in range(6):
 a=2*pi*j/6
 i(s,f'crank-bolt-{j+1}','drive-crank-bolt',radial(-6.3,31,a),radial(-118,17,a),(0,0,pi/2))
 a+=pi/6
 i(s,f'converter-bolt-{j+1}','converter-mount-bolt',radial(-5.3,106,a),radial(85,32,a),(0,0,-pi/2))
drive=g
newa.append(assembly('a244l_drive_plate','Приводной диск АКПП A244L','Диск · венец · проставки · крепёж',g,'Разделение сварного венца условное. Шесть отверстий и опор по внешнему виду; параметры зубчатого зацепления не проверены.'))
g,add,i=groups();s=add('converter-shell','Сварные половины корпуса, ступица и опоры')
i(s,'front-cover','converter-front-cover',exp=(255,0,0))
i(s,'back-cover','converter-rear-cover',exp=(-255,0,0))
i(s,'pump-hub','converter-pump-hub',exp=(-305,0,0))
for j in range(6):
 a=pi/6+2*pi*j/6
 i(s,f'welded-pad-{j+1}','converter-pad',radial(0,106,a),radial(250,35,a),(a,0,0))
s=add('lockup','Блокировка: поршень, накладка, демпфер и пружины')
for n,ex in [('lockup-piston',(155,0,0)),('lockup-friction',(220,0,0)),('lockup-damper',(115,0,0))]:i(s,n,n,exp=ex)
for j in range(4):
 a=pi/2*j
 # Y is spring cylinder axis; set it tangential with same axial orientation
 i(s,f'damper-spring-{j+1}','lockup-spring',radial(-34,61,a),radial(145,38,a),(a,0,0))
for j in range(8):
 a=pi/4*j+pi/8
 i(s,f'damper-rivet-{j+1}','lockup-retainer-rivet',radial(-32,43,a),radial(195,22,a),(0,0,-pi/2))
s=add('turbine','Турбинное колесо, шлицевая ступица и отдельные лопатки')
for n,ex in [('turbine-shell',(75,0,0)),('turbine-inner-ring',(40,0,0)),('converter-turbine-hub',(45,-55,0))]:i(s,n,n,exp=ex)
for j in range(26):
 a=2*pi*j/26
 i(s,f'turbine-vane-{j+1:02d}','turbine-vane',exp=radial(55,26,a),rot=(a,0,0))
s=add('stator','Реактор, лопатки и муфта свободного хода')
i(s,'stator-hub','stator-hub',exp=(0,0,0))
i(s,'stator-outer-ring','stator-outer-ring',exp=(0,0,-40))
for j in range(16):
 a=2*pi*j/16
 i(s,f'stator-vane-{j+1:02d}','stator-vane',exp=radial(0,25,a),rot=(a,0,0))
i(s,'oneway-outer','stator-oneway-outer',(-77,0,0),(0,-105,0))
i(s,'oneway-inner','stator-oneway-inner',(-77,0,0),(0,-140,0))
for j in range(12):
 a=2*pi*j/12
 i(s,f'oneway-sprag-{j+1:02d}','stator-oneway-sprag',radial(-77,20.7,a),radial(0,25,a),(a,0,0))
for j,x in enumerate([-88,-66],1):i(s,f'stator-washer-{j}','stator-thrust-washer',(x,0,0),(-45 if j==1 else 45,-70,0))
s=add('impeller','Насосное колесо и отдельные лопатки')
i(s,'impeller-bowl','impeller-backplate',exp=(-165,0,0))
i(s,'impeller-inner','impeller-inner-ring',exp=(-85,0,0))
for j in range(30):
 a=2*pi*j/30
 i(s,f'impeller-vane-{j+1:02d}','impeller-vane',exp=radial(-115,30,a),rot=(a,0,0))
converter=g
newa.append(assembly('a244l_torque_converter','Гидротрансформатор АКПП A244L','Корпус · блокировка · турбина · реактор · насосное колесо',g,'Запаянный/сварной заводской узел разобран виртуально для изучения. Количество лопаток, пружин и элементов муфты представляет типовую схему, не точную комплектацию.'))
g,add,i=groups();s=add('pump-body','Корпус переднего насоса и уплотнения')
i(s,'body','front-pump-body',exp=(-90,0,0))
i(s,'o-ring','front-pump-o-ring',exp=(0,65,0))
i(s,'radial-seal','front-pump-seal',(-145,0,0),(120,0,0))
s=add('pump-gears','Условное внутреннее зацепление шестерён')
i(s,'drive-gear','front-pump-drive-gear',exp=(75,0,0))
i(s,'driven-gear','front-pump-driven-gear',(0,0,-6),(75,55,0))
s=add('stator-support','Опора реактора, упорные и уплотнительные кольца')
i(s,'stator-support','front-pump-stator-shaft',exp=(-150,0,0))
i(s,'thrust-race','front-pump-thrust-race',(-170,0,0),(-220,50,0))
i(s,'thrust-washer','front-pump-thrust-washer',(-173,0,0),(-260,50,0))
for j,x in enumerate([-176,-180],1):i(s,f'seal-ring-{j}','front-pump-seal-ring',(x,0,0),(-220,-60*j,0))
s=add('pump-fasteners','Крепёж корпуса и опоры реактора')
for j in range(7):
 a=2*pi*j/7
 i(s,f'pump-bolt-{j+1}','front-pump-mount-bolt',radial(-144,100,a),radial(140,25,a),(0,0,-pi/2))
for j in range(8):
 a=2*pi*j/8
 i(s,f'stator-bolt-{j+1}','front-pump-stator-bolt',radial(-169,89,a),radial(-210,30,a),(0,0,pi/2))
pump=g
newa.append(assembly('a244l_front_oil_pump','Передний масляный насос АКПП A244L','Корпус · шестерни · вал реактора · уплотнения',g,'Эксцентриситет и профиль зубьев наглядные, не рабочий гидравлический расчёт. Варианты размеров шестерён и число креплений уточняются по VIN/разборке.'))
# Same physical locations in common interface, no duplicate parts across sections.
g=[]
for prefix,gs,shift in [('drive',drive,360),('converter',converter,0),('pump',pump,-360)]:
 for group in gs:
  q=copy.deepcopy(group);q['id']=prefix+'-'+q['id']
  for z in q['instances']:
   z['id']=prefix+'/'+z['id'];z['explode'][0]=round(z['explode'][0]+shift/1000,8)
  g.append(q)
newa.append(assembly('a244l_converter_interface','АКПП A244L: приводной диск, гидротрансформатор и насос','Общий разъём двигателя и АКПП · отдельные детали',g,'Нулевая плоскость условно соответствует заднему торцу коленвала 5E-FE. Весь картер, редукторы и дифференциал пока не включены; компоновка ещё не подтверждена на полной сборке.'))
a=P/'transmission_layouts.json';d=json.loads(a.read_text()) if a.exists() else {**json.loads((P/'assemblies.json').read_text()),'assemblies':[]};d['assemblies']=[x for x in d['assemblies'] if x['id'] not in {q['id'] for q in newa}]+newa
a.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n')
for q in newa:
 l=[z for group in q['groups'] for z in group['instances']];print(q['id'],len(l),len({x['partId'] for x in l}))
print('New physical models',len(new))
