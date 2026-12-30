"""Illustrative EXZ10 stamped fuel tank, pump carrier, sender and filler neck."""
from pathlib import Path
from rear_body_datum import flap_local,FILLER_SHIELD,FILLER_PROTECTOR,FILLER_COVERS
import json,math
P=Path(__file__).resolve().parent;pi=math.pi
EPC='https://toyotaepc.com/toyota/raum/JP/fuel-tank-tube?model_dir=146110'
X='https://xparts.kbsr.co.jp/chassis/EXZ10/fuel-tank-tube-05-1997-9705-exz10'
PIC='https://xparts.kbsr.co.jp/catalog/M/878/8788a0d03b6b978e0b0284dbf17a17e3.png'
MAN='https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=63'
PHOTO='https://baza.drom.ru/g17429683195.html'
CARRIER='https://baza.drom.ru/g16080847299.html'
SENDER='https://xparts.kbsr.co.jp/chassis/EXZ10/switch-relay-computer-05-1997-front-rear-door-roof-9705'
T='77001-46020'; PUMP='77203-16040'; SEN='83320-16260'; F='77011-16100';UPPER='77201-46010';CAP='77310-48010';VENT='77380-26010'
rows=[
 ('upper-shell','Штампованная верхняя половина бака','Stamped upper fuel tank shell',T),
 ('lower-shell','Штампованная нижняя половина бака','Stamped lower fuel tank shell',T),
 ('side-spacer','Установочная боковая пластина топливного бака','Fuel tank side mounting spacer','77113-10020'),
 ('mount-bolt','Болт крепления бака','Fuel tank mounting bolt','90119-08928'),
 ('pump-gasket','Прокладка фланца бензонасоса','Fuel pump carrier flange gasket','77169-20050'),
 ('pump-carrier-plate','Крышка и фланец кронштейна бензонасоса','Pump carrier mounting plate',PUMP),
 ('pump-plate-screw','Винт фланца насосного модуля и горловины','Pump and filler flange screw','90159-50219'),
 ('pump-support','Кронштейн бензонасоса и датчика','Fuel pump and sender metal support',PUMP),
 ('pump-outlet-tube','Трубка подачи от бензонасоса','Fuel pump delivery tube','77209-16070'),
 ('pump-return-tube','Возвратная трубка бака','Tank return pipe','77204-16010'),
 ('sender-housing','Корпус датчика уровня топлива','Fuel sender housing',SEN),
 ('sender-float-arm','Проволочный рычаг поплавка','Sender formed float arm',SEN),
 ('sender-float','Поплавок датчика уровня топлива','Fuel level sender float',SEN),
 ('sender-plate','Керамическая пластина с условными дорожками датчика','Representative resistive sender plate',SEN),
 ('sender-contact','Подвижный контакт датчика уровня','Fuel sender sliding contact',SEN),
 ('sender-screw','Винт крепления датчика уровня','Fuel sender mounting screw',None),
 ('pump-connector','Корпус электрического разъёма бензонасоса','Fuel pump electrical connector housing','90980-11078'),
 ('pump-connector-seal','Уплотнение проходного электроразъёма','Pump connector seal',PUMP),
 ('connector-terminal','Электрический вывод разъёма','Pump connector contact terminal','90980-11078'),
 ('connector-screw','Винт крепления электроразъёма','Pump connector retainer screw',None),
 ('pump-wire','Провода внутреннего питания насоса','Pump internal insulated leads',PUMP),
 ('hatch-cover','Крышка сервисного люка пола','Rear floor fuel pump access cover',None),
 ('hatch-seal','Контурное уплотнение сервисного люка','Pump access cover seal',None),
 ('vent-flange','Фланец вентиляции топливного бака','Fuel tank vapour vent flange','77018-16060'),
 ('vent-gasket','Прокладка фланца вентиляции','Fuel vapour vent gasket','77179-26010'),
 ('vent-screw','Винт крепления вентиляционного фланца','Fuel tank vent flange screw','90159-40155'),
 ('vent-cutoff-body','Корпус клапана отсечки топлива','Fuel cutoff valve housing',VENT),
 ('vent-float','Условный поплавок клапана вентиляции','Representative fuel cutoff valve float',VENT),
 ('vent-valve-seal','Уплотнение седла клапана вентиляции','Fuel cutoff valve seat seal',VENT),
 ('vent-tube','Трубка вентиляции топливного бака','Fuel tank evaporation vent tube','77018-16060'),
 ('filler-flange','Нижний фланец заливной трубы','Lower fuel filler pipe flange',F),
 ('filler-gasket','Прокладка нижней заливной трубы','Lower filler pipe gasket','77178-20030'),
 ('lower-filler-pipe','Нижняя полая заливная труба','Lower fuel filler pipe',F),
 ('filler-hose','Большой гибкий шланг заливной трубы','Fuel tank filler connecting hose','77213-16080'),
 ('inlet-pipe','Верхняя заливная труба с горловиной','Fuel tank inlet neck',UPPER),
 ('filler-breather-hose','Шланг дыхательной магистрали горловины','Fuel filler breather hose','95311-13028'),
 ('filler-breather-nipple','Приваренный открытый штуцер вентиляции','Welded open breather fitting',None),
 ('filler-clamp','Хомут большого заливного шланга','Filler hose clamp','90460-46003'),
 ('breather-clamp','Хомут дыхательного шланга','Filler breather hose clamp','90460-22002'),
 ('clamp-screw','Стяжной винт хомута горловины','Filler clamp screw',None),
 ('filler-cap','Рукоятка и наружный корпус пробки бака','Fuel cap outer shell and grip',CAP),
 ('cap-thread','Резьбовая часть пробки бака','Fuel cap threaded insert',CAP),
 ('cap-gasket','Уплотнение пробки бака','Fuel cap gasket','77316-16010'),
 ('filler-shield','Защитный щиток заливной трубы','Fuel filler pipe shield','77291-46010'),
 ('tank-heat-shield','Теплоизоляционный экран заднего пола','Rear floor heat insulator','58321-10020'),
 ('shield-bolt','Болт крепления защитного экрана','Shield fastening bolt',None),
 ('inlet-box-ring-one','Наружное кольцо ниши горловины','Fuel inlet box ring No.1','77391-12020'),
 ('inlet-box-ring-two','Внутреннее кольцо ниши горловины','Fuel inlet box ring No.2','77391-46010'),
 ('filler-cover','Накладка заливной трубы','Fuel filler pipe cover','77219-32030'),
 ('filler-protector','Наружный защитный кожух заливной трубы','Fuel filler pipe protector','77277-46010'),
]
def pid(n):return 'engine.fuel.tank_'+n.replace('-','_')
p=P/'parts.json';m=json.loads(p.read_text());new=[]
for n,ru,en,oem in rows:
 src=[EPC,X,PIC,MAN,PHOTO]+([CARRIER] if n.startswith('pump-') or n.startswith('connector-') else [SENDER,CARRIER] if n.startswith('sender-') else [])
 variant='Toyota Raum 2000 EXZ10 2WD 5E-FE стандартный климат; учебная реконструкция'
 if oem in (T,PUMP,SEN,F,UPPER,CAP,VENT,'77018-16060','90980-11078'):variant+='; составная деталь узла, артикул относится к узлу'
 if oem==SEN:variant+='; замена 83320-16280, точный вариант зависит от VIN'
 if oem=='77179-26010':variant+='; замена 77179-26011'
 note='Оригинальная наглядная геометрия по схеме EXZ10, применимости EPC и общему виду деталей. Размеры, форма внутренностей, крепёж и трассы оценочные, не измеренный заводской CAD. Сварные и герметичные части разделены только в учебных целях. Не инструкция по ремонту, эксплуатации или подбору деталей, не схема электрических параметров/герметичности.'
 v=dict(id=pid(n),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/tank-'+n+'.glb',variant=variant,oemReference=oem,dimensionsMm=None,origin='glTF metres Y up; local component or shared tank datum',sources=src,geometryCertainty=note)
 if n in ('connector-terminal','sender-float','sender-contact'):v['minimumTriangles']=50
 assert (P.parent.parent/v['asset']).is_file(),n
 new.append(v)
ids={v['id'] for v in new};m['parts']=[v for v in m['parts'] if v['id'] not in ids]+new
known={v['id']:v for v in m['parts']};p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
def mm(v):return [round(x/1000,8) for x in v]
def groups():
 g=[]
 def add(id,title):
  q=dict(id=id,title=title,instances=[]);g.append(q);return q['instances']
 def item(group,id,n,pos=(0,0,0),exp=(0,0,0),rot=(0,0,0),title=None):
  p=n if n.startswith('engine.') else pid(n);assert p in known,p
  i=dict(id=id,partId=p,position=mm(pos),rotation=list(rot),explode=mm(exp))
  if title:i['nameRu']=title
  group.append(i)
 return g,add,item
path=P/'assemblies.json';a=json.loads(path.read_text());by={v['id']:v for v in a['assemblies']}
g,add,i=groups()
carrier=add('carrier','Фланец, металлический кронштейн, трубки')
i(carrier,'carrier-plate','pump-carrier-plate',exp=(0,110,0))
i(carrier,'carrier-gasket','pump-gasket',(0,-3.6,0),(0,-70,60))
i(carrier,'support','pump-support',exp=(100,-40,-40))
i(carrier,'delivery','pump-outlet-tube',exp=(-65,135,40))
i(carrier,'return','pump-return-tube',exp=(75,145,-50))
for n in range(8):
 t=n*pi/4;i(carrier,f'carrier-screw-{n+1}','pump-plate-screw',(59*math.cos(t),2,-59*math.sin(t)),(80*math.cos(t),150,-80*math.sin(t)))
elect=add('carrier-electric','Электрический проходной разъём, контакты и проводка')
i(elect,'connector','pump-connector',(6,7,-17),(0,130,-85))
i(elect,'connector-seal','pump-connector-seal',(6,-2.6,-17),(0,70,65))
for n,(x,z) in enumerate([(4,-20),(8,-20),(4,-14),(8,-14)],1):i(elect,f'connector-terminal-{n}','connector-terminal',(x,5,z),(30+12*n,145,-80))
for n,x in enumerate([-5,17],1):i(elect,f'connector-screw-{n}','connector-screw',(x,15,-17),(60*(-1 if n==1 else 1),155,-60))
i(elect,'wiring','pump-wire',exp=(-85,15,40))
sender=add('sender','Отдельные корпус, резистивная дорожка, контакт, рычаг и поплавок')
i(sender,'sender-housing','sender-housing',(36,-55,0),(100,50,20))
i(sender,'sender-plate','sender-plate',(36,-55,-3.5),(130,70,-55))
i(sender,'sender-contact','sender-contact',(36,-55,-5),(150,90,-75))
i(sender,'float-arm','sender-float-arm',(36,-55,0),(100,-20,80))
i(sender,'float','sender-float',(136,-95,8),(175,-50,80))
for n,x in enumerate([23,49],1):i(sender,f'sender-screw-{n}','sender-screw',(x,-55,-6),(100,95,-50),( -pi/2,0,0))
# Physically reuse the existing in-tank pump once, without duplicate files.
for q in by['fuel_pump']['groups']:
 group=add('pump-'+q['id'],'Бензонасос · '+q['title'])
 for v in q['instances']:
  group.append({**v,'id':'pump/'+v['id'],'position':[v['position'][0],round(v['position'][1]-.1192,8),v['position'][2]],'explode':[round(v['explode'][0]*.8-.08,8),round(v['explode'][1]*.8-.075,8),round(v['explode'][2]*.8+.02,8)]})
module_groups=g
base='Учебная реконструкция топливного бака EXZ10 2WD (77001-46020), стандартная комплектация 2000 года по EPC 770461E и руководству, стр.63–64. Штампованный сварной бак, посадки, трубки и крепления оценочные; не измеренный CAD. Герметичные сварные и внутренние части показаны отдельно только для изучения конструкции. Не регламент разборки, ремонта, давления, ёмкости, сопротивления датчика или монтажа. Точный артикул зависит от VIN. Горловина перепроложена при согласовании задней оси и прежнего условного положения лючка внешней модели; это не заводской обмер. Длинные кузовные магистрали и адсорбер показаны в отдельной общей компоновке.'
def assembly(id,title,subtitle,groups,extra='',direction=[1.4,.85,1.3]):
 return dict(id=id,title=title,subtitle=subtitle,group='fuel',description=base+' '+extra,sources=[EPC,X,PIC,MAN,PHOTO,CARRIER,SENDER],direction=direction,groups=groups)
module=assembly('fuel_pump_carrier','Бензонасос в сборе с кронштейном и датчиком','Фланец · насос · датчик уровня · поплавок · разъём',module_groups,'Ранее изготовленный насос повторно используется по тем же физическим ID; положение на кронштейне условно.')
# Full tank main shells, spacers, and the service hatch positioned above tank
g,add,i=groups();shell=add('tank-shell','Штампованные половины бака и четыре установочные пластины')
i(shell,'upper-shell','upper-shell',exp=(0,190,0));i(shell,'lower-shell','lower-shell',exp=(0,-160,0))
for j,(x,z) in enumerate([(-345,-215),(310,-205),(-345,210),(305,205)],1):
 i(shell,f'side-spacer-{j}','side-spacer',(x,-5,z),(95*(1 if x>0 else -1),-70,80*(1 if z>0 else -1)))
 i(shell,f'mount-bolt-{j}','mount-bolt',(x,0,z),(95*(1 if x>0 else -1),-100,120*(1 if z>0 else -1)),(0,0,pi))
hatch=add('service-hatch','Крышка сервисного люка заднего пола (отдельный кузовной уровень)')
i(hatch,'hatch','hatch-cover',(-125,160,-15),(0,250,50))
i(hatch,'hatch-seal','hatch-seal',(-125,155,-15),(0,220,-80))
# translate actual module parts in tank once. Existing pump preserved.
for src in module_groups:
 q=add('installed-'+src['id'],src['title'])
 for z in src['instances']:
  q.append({**z,'id':'module/'+z['id'],'position':[round(z['position'][0]-.125,8),round(z['position'][1]+.0992,8),round(z['position'][2]-.015,8)],'explode':[round(z['explode'][0]*.65-.16,8),round(z['explode'][1]*.65+.26,8),round(z['explode'][2]*.65+.075,8)]})
vent=add('vent','Вентиляция бака и условный внутренний клапан отсечки')
i(vent,'vent-gasket','vent-gasket',(15,95,83),(0,120,-100))
i(vent,'vent-flange','vent-flange',(15,98,83),(0,180,-100))
i(vent,'cutoff-body','vent-cutoff-body',(15,96,83),(55,145,-100))
i(vent,'valve-float','vent-float',(15,76,83),(100,160,-90))
i(vent,'valve-seal','vent-valve-seal',(15,91,83),(130,180,-90))
i(vent,'vent-tube','vent-tube',exp=(80,220,145))
for j in range(4):
 t=pi/4+j*pi/2;i(vent,f'vent-screw-{j+1}','vent-screw',(15+29*math.cos(t),100,83-29*math.sin(t)),(65*math.cos(t),210,-90-65*math.sin(t)))
heat=add('heat-shield','Теплоизоляционный экран заднего пола')
i(heat,'tank-heat-shield','tank-heat-shield',(225,-105,0),(20,-165,170))
for j,(x,z) in enumerate([(x,z) for x in [120,330] for z in [-73,73]],1):i(heat,f'heat-shield-bolt-{j}','shield-bolt',(x,-104,z),(0,-190,170),(0,0,pi))
tank_groups=g
# Filler separate local groups using the same route datum as the tank.
g,add,i=groups();f=add('lower-neck','Нижняя заливная труба, фланец и уплотнение')
i(f,'lower-flange','filler-flange',(235,98,-102),(0,100,-40))
i(f,'filler-gasket','filler-gasket',(235,95,-102),(0,65,60))
i(f,'lower-pipe','lower-filler-pipe',exp=(0,145,65))
for j in range(5):
 t=j*2*pi/5;i(f,f'filler-screw-{j+1}','pump-plate-screw',(235+31*math.cos(t),100,-102-31*math.sin(t)),(60*math.cos(t),145,60*math.sin(t)))
q=add('inlet','Входная горловина, гибкий шланг, хомуты и дыхательная трубка')
i(q,'filler-hose','filler-hose',exp=(0,0,105))
i(q,'inlet-pipe','inlet-pipe',exp=(70,95,0))
for j,(x,y,z) in enumerate([(350,130,-105),(438,166,-138)],1):
 i(q,f'filler-clamp-{j}','filler-clamp',(x,y,z),(0,-65,60),(0,0,-pi/2))
 i(q,f'clamp-screw-{j}','clamp-screw',(x,y-31.2,z-5),(0,-110,45),(-pi/2,0,0))
i(q,'breather-hose','filler-breather-hose',exp=(0,125,-40))
for j,(x,y,z,c) in enumerate([(305,130,-78,-67),(510,234,-131,-120)],1):
 i(q,f'nipple-{j}','filler-breather-nipple',(x,y,z),(0,75,45),(pi/2,0,0))
 i(q,f'breather-clamp-{j}','breather-clamp',(x,y,c),(0,110,55),(pi/2,0,0))
 i(q,f'breather-screw-{j}','clamp-screw',(x+15,y-4,c),(75,100,70),(pi,0,0))
cap=add('cap','Пробка, резьбовая вставка, уплотнение и кольца ниши')
i(cap,'cap','filler-cap',flap_local((638,566,-190)),(125,0,0),(0,0,-pi/2))
i(cap,'cap-thread','cap-thread',flap_local((638,566,-190)),(80,-70,0),(0,0,-pi/2))
i(cap,'cap-gasket','cap-gasket',flap_local((634.5,566,-190)),(95,55,0),(0,0,-pi/2))
i(cap,'ring-one','inlet-box-ring-one',flap_local((620,566,-190)),(90,75,50),(0,0,-pi/2))
i(cap,'ring-two','inlet-box-ring-two',flap_local((627,566,-190)),(95,-75,50),(0,0,-pi/2))
protect=add('guards','Защитные кожухи и накладки горловины')
i(protect,'filler-shield','filler-shield',FILLER_SHIELD,(-40,-110,-100),(0,0,pi/3))
i(protect,'filler-protector','filler-protector',FILLER_PROTECTOR,(55,-90,-100),(0,0,pi/2))
for j,(x,y,z,rot) in enumerate(FILLER_COVERS,1):
 i(protect,f'cover-{j}','filler-cover',(x,y,z),(100,30,-125),rot)
filler_groups=g
filler=assembly('fuel_filler','Заливная горловина Toyota Raum','Фланец · шланги · хомуты · пробка · защитные кожухи',filler_groups,'Горловина показана отдельно до моделирования кузова и лючка. Габарит и трасса шлангов условны.',[1.15,.9,1.6])
full=assembly('fuel_tank','Топливный бак Toyota Raum EXZ10','Бак · насос · поплавок · вентиляция · заливная горловина',tank_groups+filler_groups,'Все экземпляры насоса включены ровно один раз. Крышка люка и теплоэкран показаны на отдельных условных уровнях. Подводящие к двигателю магистрали и адсорбер будут добавлены отдельно.',[1.05,.85,1.4])
newa=[module,filler,full]
a['assemblies']=[v for v in a['assemblies'] if v['id'] not in {q['id'] for q in newa}]+newa;path.write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n')
for q in newa:
 l=[i for g in q['groups'] for i in g['instances']];print(q['id'],len(l),len({i['partId'] for i in l}))
print('New physical meshes',len(new))
