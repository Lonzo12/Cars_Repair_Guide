"""Original visual vacuum components and engine sensor assemblies, EXZ10 2000."""
from pathlib import Path
import json,math
P=Path(__file__).resolve().parent;pi=math.pi
VAC='https://xparts.kbsr.co.jp/chassis/EXZ10/vacuum-piping-05-1997-04-2002-9705-0204-5efe-exz10-9705-5efe-exz15'
VPIC='https://xparts.kbsr.co.jp/catalog/M/c09/c091dce1804af754d0ffae7da76cc8d6.png'
VENT='https://xparts.kbsr.co.jp/chassis/EXZ10/ventilation-hose-05-1997-9705'
VENTPIC='https://xparts.kbsr.co.jp/catalog/M/3ab/3ab774e629cb95a2dbcab8ee7270955e.png'
EFI='https://xparts.kbsr.co.jp/chassis/EXZ10/electronic-fuel-injection-system-05-1997-9705'
EFIPIC='https://xparts.kbsr.co.jp/catalog/M/5e5/5e57051a1e6e30a686c3018d3d080800.png'
SENS='https://xparts.kbsr.co.jp/chassis/EXZ10/switch-relay-computer-05-1997-engine-transmission-9705'
SPIC='https://xparts.kbsr.co.jp/catalog/M/6e0/6e0d2b980c12737ce7458b20c88fb375.png'
TANK='https://toyotaepc.com/toyota/raum/JP/fuel-tank-tube?model_dir=146110'
TANKPIC='https://xparts.kbsr.co.jp/catalog/M/878/8788a0d03b6b978e0b0284dbf17a17e3.png'
NTK='https://www.ngk-sparkplugs.jp/ntk/o2_sensor/list.pdf#page=36'
NTKSEC='https://ngksparkplugs.com/wp-content/uploads/2020/10/NTKO2SensorQA.pdf#page=9'
DENSO='https://www.denso-technic.com/images/document/engine-management-systems/ro/sonde-lambda-2020.pdf#page=348'
KNOCK='https://autoparts.toyota.com/products/product/sensor-knock-control-8961552010'
PCVREF='https://n-parts.pl/en/2852-pcv-breather-valve-toyota-12204-11040.html'
VSVREF='https://baza.drom.ru/vladivostok/sell_spare_parts/vakuumnyj-klapan-toyota-original-japonija-104281222.html'
MREF='https://www.farpost.ru/ulan-ude/zapchasti/datchik-absoljutnogo-davlenija-toyota-raum-exz10-5efe-38152070.html'
C='77740-16270'; V='25860-11320';A='17630-11070';PC='12204-11040';M='89420-46010';O='89465-10060';ECT='89422-22030';IAT='89424-12010';K='89615-52010';G='90917-11030'
rows=[
('canister-shell','Цилиндрический корпус адсорбера','Charcoal canister outer body',C),
('canister-top','Верхняя крышка адсорбера со штуцерами','Charcoal canister upper cap with ports',C),
('canister-bottom','Нижняя крышка адсорбера с воздушным выходом','Charcoal canister bottom and fresh-air port',C),
('canister-charcoal','Гранулированный активированный уголь','Representative activated carbon bed',C),
('canister-screen','Перфорированная удерживающая пластина адсорбера','Canister perforated retainer plate',C),
('canister-foam','Пористый фильтр адсорбера','Canister porous end filter',C),
('canister-retainer-spring','Прижимная пружина наполнителя адсорбера','Canister media retaining spring',C),
('canister-bracket','Обжимная лента и крепление адсорбера','Canister support band and bracket',None),
('canister-bolt','Болт опоры адсорбера','Canister support bolt',None),
('canister-band-bolt','Стяжной болт обоймы адсорбера','Canister band bolt',None),
('canister-band-nut','Гайка стяжного болта обоймы','Canister band nut',None),
('vsv-body','Корпус вакуумного клапана продувки со штуцерами','Purge VSV body with open nozzles',V),
('vsv-solenoid-shell','Металлическая оболочка электромагнита VSV','Purge VSV solenoid casing',V),
('vsv-coil','Катушка электромагнита клапана','Purge VSV solenoid winding',V),
('vsv-plunger','Подвижный сердечник клапана','Purge VSV plunger',V),
('vsv-valve-seat','Уплотняющее седло клапана','Purge VSV seat',V),
('vsv-spring','Возвратная пружина клапана','Purge VSV return spring',V),
('vsv-endcap','Крышка и электрический разъём VSV','Purge VSV connector end cap',V),
('vsv-bracket','Крепёжная лапка клапана продувки','Purge VSV mounting bracket',V),
('vsv-mount-bolt','Болт крепления клапана продувки','Purge VSV mounting bolt',None),
('gas-filter-shell','Корпус вакуумного фильтра','Vacuum gas filter shell',G),
('gas-filter-end','Торцевая крышка вакуумного фильтра со штуцером','Vacuum gas filter end',G),
('gas-filter-media','Условный пористый элемент вакуумного фильтра','Gas filter medium',G),
('air-control-base','Резьбовой металлический корпус клапана воздуха','Air control valve threaded base',A),
('air-control-gasket','Уплотнение клапана воздуха','Air control valve seal',A),
('air-control-body','Корпус клапана воздуха с двумя штуцерами','Air control valve twin-port body',A),
('air-control-pintle','Внутренний шток клапана воздуха','Air control valve pintle',A),
('air-control-spring','Пружина клапана воздуха','Air control valve spring',A),
('pcv-body','Корпус клапана вентиляции картера PCV','PCV valve open lower body',PC),
('pcv-elbow','Угловой открытый патрубок клапана PCV','PCV open elbow',PC),
('pcv-pintle','Шток клапана вентиляции картера','PCV inner pintle',PC),
('pcv-spring','Возвратная пружина клапана PCV','PCV return spring',PC),
('pcv-grommet','Резиновая втулка клапана PCV','PCV rubber mounting grommet','90480-18006'),
('purge-hose-200','Вакуумный шланг продувки со стороны впуска','Intake side purge vacuum hose','90999-92002'),
('purge-hose-180','Вакуумный шланг VSV к адсорберу','Canister side purge vacuum hose','90999-92002'),
('map-hose','Изогнутый шланг вакуумной магистрали датчика','MAP manifold vacuum hose','17341-11390'),
('gas-filter-hose','Короткий шланг от фильтра к MAP','Short gas filter vacuum hose','90910-05211'),
('air-control-hose','Шланг клапана управления воздухом','Air control valve air hose','17302-11011'),
('vacuum-hose-clamp','Пружинный фиксатор вакуумного шланга','Vacuum hose clamp','90464-00295'),
('pcv-hose-two','Шланг вентиляции картера №2','Crankcase ventilation hose No.2','12262-11050'),
('ventilation-hose','Основной шланг вентиляции картера','Crankcase ventilation hose','12261-11180'),
('ventilation-pipe','Металлическая вентиляционная трубка','Ventilation pipe','12229-11020'),
('ventilation-clamp','Хомут шланга вентиляции картера','Ventilation hose clip','90467-14001'),
('map-housing','Корпус датчика абсолютного давления со штуцером','MAP sensor housing with open nipple',M),
('map-cover','Крышка датчика абсолютного давления','MAP sensor cover',M),
('map-board','Условная плата с чувствительным элементом MAP','Representative MAP sensor circuit',M),
('map-connector','Трёхконтактный разъём датчика давления','MAP sensor connector',M),
('map-bracket','Монтажная пластина датчика давления','MAP sensor bracket',M),
('map-bolt','Болт крепления датчика давления','MAP sensor mounting bolt','90119-06120'),
('oxygen-body','Резьбовой корпус и шестигранник лямбда-зонда','Oxygen sensor threaded hex body',O),
('oxygen-gasket','Металлическое посадочное кольцо лямбда-зонда','Oxygen sensor seating ring',O),
('oxygen-tip','Защитная трубка лямбда-зонда с отверстиями','Perforated oxygen sensor protective tip',O),
('oxygen-zirconia','Условный керамический чувствительный элемент','Representative zirconia sensing thimble',O),
('oxygen-heater','Условный нагреватель керамического элемента','Representative oxygen sensor heater',O),
('oxygen-terminal-insulator','Керамический изолятор выводов лямбда-зонда','Oxygen sensor terminal insulator',O),
('oxygen-upper-shell','Верхняя металлическая гильза датчика','Oxygen sensor upper crimped shell',O),
('oxygen-wire-grommet','Уплотнительная втулка провода датчика','Oxygen sensor wire grommet',O),
('oxygen-cable','Изолированная соединительная магистраль датчика','Oxygen sensor cable',O),
('oxygen-connector','Разъём лямбда-зонда','Oxygen sensor connector',O),
('coolant-temp-body','Резьбовой латунный корпус датчика температуры ОЖ','Coolant temperature sensor brass body',ECT),
('coolant-temp-gasket','Уплотнительная шайба датчика температуры ОЖ','Coolant temperature sensor gasket','90430-12221'),
('coolant-temp-thermistor','Условный терморезистор датчика температуры ОЖ','Representative coolant thermistor',ECT),
('coolant-temp-connector','Двухконтактный разъём датчика температуры ОЖ','Coolant temperature sensor connector',ECT),
('air-temp-body','Корпус и открытая защитная решётка датчика воздуха','Intake air temperature sensor protective cage',IAT),
('air-temp-element','Чувствительный элемент температуры воздуха','Representative air thermistor',IAT),
('air-temp-connector','Разъём датчика температуры воздуха','Intake air temperature connector',IAT),
('air-temp-grommet','Резиновая посадочная втулка датчика воздуха','Intake air temperature sensor seal',IAT),
('knock-body','Шестигранный корпус датчика детонации с резьбой','Threaded knock sensor hex body',K),
('knock-piezo','Условное пьезокерамическое кольцо','Representative knock sensor piezo ring',K),
('knock-mass','Инерционная масса датчика детонации','Knock sensor inertial mass',K),
('knock-seal','Красное кольцо корпуса датчика детонации','Knock sensor red housing seal',K),
('knock-cover','Верхняя крышка и разъём датчика детонации','Knock sensor connector cover',K),
]
def pid(n):return 'engine.air.vacuum_'+n.replace('-','_') if n.startswith(('canister','vsv','gas-filter','air-control','pcv','purge','map','vacuum','ventilation')) else 'engine.exhaust.sensor_'+n.replace('-','_') if n.startswith('oxygen') else 'engine.electrical.sensor_'+n.replace('-','_')
p=P/'parts.json';m=json.loads(p.read_text());new=[]
for n,ru,en,oem in rows:
 if n.startswith('canister'):src=[TANK,TANKPIC]
 elif n.startswith(('pcv','ventilation')):src=[VENT,VENTPIC,PCVREF]
 elif n.startswith('oxygen'):src=[SENS,SPIC,NTK,NTKSEC,DENSO]
 elif n.startswith('knock'):src=[SENS,SPIC,KNOCK]
 elif n.startswith(('coolant-temp','air-temp','map')):src=[EFI,EFIPIC,VAC,VPIC,MREF]
 else:src=[VAC,VPIC,VSVREF]
 variant='Toyota Raum EXZ10 2WD, 5E-FE, 2000; учебная визуальная реконструкция'
 if oem in [C,V,A,PC,M,O,ECT,IAT,K,G]:variant+='; артикул относится к целому заводскому узлу'
 if oem==ECT:variant+='; также вариант маркировки 89422-16010, требуется VIN'
 note='Оригинальная наглядная модель на основе каталога EXZ10 и доступных внешних видов. Внутреннее устройство, пропорции, крепления, размеры и положение оценочные. Герметичные части показаны отдельно только для понимания устройства. Не заводской CAD, не электрическая схема, не параметры датчика, не регламент ремонта и подключения.'
 v=dict(id=pid(n),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/vacuum-'+n+'.glb',variant=variant,oemReference=oem,dimensionsMm=None,origin='glTF metres Y up, illustrative local datum',sources=src,geometryCertainty=note)
 if n in ('air-temp-element','map-cover'):v['minimumTriangles']=100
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
base='Оригинальная разборная учебная реконструкция EXZ10 2000 5E-FE по каталогу. Внутренности, размеры, посадки, материалы и прокладка условны; не заводской CAD, не схема подключения, ремонтный регламент, калибровка или рабочие электрические/пневматические параметры. Завальцованные и герметичные узлы разделены только для изучения устройства.'
def assembly(id,title,subtitle,groups,src,extra='',group='air'):
 return dict(id=id,title=title,subtitle=subtitle,group=group,description=base+' '+extra,sources=src,direction=[1.15,.85,1.45],groups=groups)
newa=[]
g,add,i=groups();s=add('housing','Цилиндрическая оболочка и две крышки')
i(s,'shell','canister-shell',exp=(140,0,0));i(s,'top','canister-top',exp=(0,150,0));i(s,'bottom','canister-bottom',exp=(0,-135,0))
r=add('media','Активированный уголь, фильтры, перфорированные пластины и прижим')
i(r,'charcoal','canister-charcoal',exp=(-140,30,0))
for j,y in enumerate([-41,43],1):
 i(r,f'screen-{j}','canister-screen',(0,y,0),(-40,(-1 if j==1 else 1)*110,45))
 i(r,f'foam-{j}','canister-foam',(0,y+(-1 if j==1 else 1)*3,0),(-75,(-1 if j==1 else 1)*130,70))
i(r,'spring','canister-retainer-spring',(0,48,0),(55,150,80))
b=add('mount','Обойма и крепёж')
i(b,'bracket','canister-bracket',exp=(-140,-55,0))
for j,z in enumerate([-23,23],1):i(b,f'bolt-{j}','canister-bolt',(-55,0,z),(-175,-50,z*2),(0,0,-pi/2))
i(b,'band-bolt','canister-band-bolt',(55,0,5.5),(125,40,80),(pi/2,0,0));i(b,'band-nut','canister-band-nut',(55,0,-5.5),(125,40,-80),(-pi/2,0,0))
can=g;newa.append(assembly('charcoal_canister','Угольный адсорбер Toyota Raum','Корпус · гранулы · фильтры · крепления',g,[TANK,TANKPIC],'Внутреннее наполнение показано по типовой конструкции; место крепления пока условно.'))
g,add,i=groups();s=add('vsv','Клапан продувки: корпус, катушка, шток, седло и пружина')
for n,ex in [('vsv-body',(0,-75,0)),('vsv-solenoid-shell',(50,0,0)),('vsv-coil',(-50,45,0)),('vsv-plunger',(-75,70,0)),('vsv-endcap',(0,95,0)),('vsv-bracket',(75,-40,0))]:i(s,n,n,exp=ex)
i(s,'seat','vsv-valve-seat',(0,-12,0),(0,-95,45));i(s,'spring','vsv-spring',(0,0,0),(-75,90,30));i(s,'bolt','vsv-mount-bolt',(27,-8.7,0),(100,70,30))
vsv=g;newa.append(assembly('purge_vsv','Вакуумный клапан продувки VSV','Корпус · катушка · шток · пружина · разъём',g,[VAC,VPIC,VSVREF]))
g,add,i=groups();s=add('air-control','Клапан управления воздухом и условный внутренний механизм')
for n,pos,ex in [('air-control-base',(0,0,0),(0,-50,0)),('air-control-gasket',(0,1,0),(40,-45,0)),('air-control-body',(0,0,0),(0,65,0)),('air-control-pintle',(0,0,0),(-45,40,0)),('air-control-spring',(0,0,0),(-70,60,0))]:i(s,n,n,pos,ex)
i(s,'hose','air-control-hose',(5,22,0),(45,65,40))
newa.append(assembly('air_control_valve','Клапан управления воздухом 5E-FE','Корпус · штуцеры · шток · шланг',g,[VAC,VPIC]))
g,add,i=groups();s=add('pcv','Клапан вентиляции картера и втулка')
for n,pos,ex in [('pcv-body',(0,0,0),(0,-45,0)),('pcv-elbow',(0,0,0),(0,65,0)),('pcv-pintle',(0,0,0),(-40,30,0)),('pcv-spring',(0,0,0),(-60,45,0)),('pcv-grommet',(0,-3,0),(40,-50,0))]:i(s,n,n,pos,ex)
h=add('hoses','Шланги и отдельная металлическая вентиляционная трубка')
i(h,'hose-two','pcv-hose-two',(0,28,-22),(0,85,-40))
for j,pos in enumerate([(0,28,-22),(-90,55,-149)],1):i(h,f'clip-{j}','ventilation-clamp',pos,(35,80,-50),(pi/2 if j==1 else 0,0,0))
i(h,'breather-hose','ventilation-hose',(40,-3,0),(-30,-55,-75));i(h,'breather-pipe','ventilation-pipe',(-165,31,-74),(-70,-100,-75))
newa.append(assembly('crankcase_ventilation','Вентиляция картера Toyota Raum','Клапан PCV · втулка · трубка · шланги',g,[VENT,VENTPIC,PCVREF],'Трасса к крышке и впуску показана условно, пока не совмещена с моторным отсеком.'))
g,add,i=groups();s=add('map','Датчик абсолютного давления, разъём и плата')
i(s,'housing','map-housing',(0,80,0),(-75,40,0));i(s,'cover','map-cover',(0,89.5,0),(0,100,0));i(s,'board','map-board',(0,85,0),(75,60,0))
i(s,'connector','map-connector',(0,80,-24),(80,80,-40));i(s,'bracket','map-bracket',(0,70,0),(-90,-45,0))
for j,x in enumerate([-26,26],1):i(s,f'bolt-{j}','map-bolt',(x,72,0),(x*3,120,40))
r=add('filter','Вакуумный фильтр и открытые шланги')
i(r,'filter-shell','gas-filter-shell',(0,0,40),(55,-30,0));i(r,'filter-media','gas-filter-media',(0,0,40),(-55,-20,0))
i(r,'end-low','gas-filter-end',(0,-9,40),(0,-60,35));i(r,'end-high','gas-filter-end',(0,9,40),(0,70,30),(0,0,pi))
i(r,'short-hose','gas-filter-hose',(0,23,40),(0,80,65));i(r,'manifold-hose','map-hose',(0,-23,40),(0,-85,80),(0,0,pi))
newa.append(assembly('map_vacuum_sensor','Датчик абсолютного давления и вакуумный фильтр','Датчик MAP · фильтр · шланги · крепления',g,[EFI,EFIPIC,VAC,VPIC,MREF]))
# comparison: only the two physical assemblies, no duplicate part occurrences
g=[]
for source,offset,prefix in [(can,(220,-26,116),'canister'),(vsv,(150,100,0),'vsv')]:
 for q in source:
  g.append(dict(id=prefix+'-'+q['id'],title=q['title'],instances=[{**z,'id':prefix+'/'+z['id'],'position':[round(z['position'][k]+offset[k]/1000,8) for k in range(3)]} for z in q['instances']]))
q=dict(id='purge-hoses',title='Вакуумные магистрали продувки',instances=[])
i(q['instances'],'to-canister','purge-hose-180',(159,90,24),(0,100,0))
i(q['instances'],'to-intake','purge-hose-200',(141,90,24),(-80,85,0))
for j,(x,y,z) in enumerate([(159,90,24),(141,90,24),(236,54,109)],1):i(q['instances'],f'clamp-{j}','vacuum-hose-clamp',(x,y,z),(70,110,40),(pi/2 if j<3 else 0,0,0))
g.append(q);newa.append(assembly('evap_purge_system','Адсорбер и электромагнитный клапан продувки','Адсорбер · клапан VSV · шланги',g,[TANK,TANKPIC,VAC,VPIC],'Относительная укладка условна; конец к впуску свободный до проверки трассы.'))
g,add,i=groups();s=add('sensor','Корпус, защитная трубка, керамика и нагреватель')
for n,ex in [('oxygen-body',(65,0,0)),('oxygen-tip',(0,-70,0)),('oxygen-zirconia',(-60,-30,0)),('oxygen-heater',(-85,20,0)),('oxygen-terminal-insulator',(-50,65,0)),('oxygen-upper-shell',(60,70,0))]:i(s,n,n,exp=ex)
i(s,'gasket','oxygen-gasket',(0,0,0),(30,-50,0));i(s,'wire-grommet','oxygen-wire-grommet',(0,29,0),(65,100,0))
r=add('harness','Кабель и электрический разъём')
i(r,'cable','oxygen-cable',exp=(0,110,40));i(r,'connector','oxygen-connector',(160,110,18),(70,140,40),(0,0,-pi/2))
newa.append(assembly('oxygen_sensor','Лямбда-зонд Toyota Raum 5E-FE','Резьбовой корпус · защитная трубка · элемент · провод',g,[SENS,SPIC,NTK,NTKSEC,DENSO],'NTK OZA670-EE16 / OE 89465-10060 указан в каталоге для EXZ10 05.1997–04.2002. Типовой разрез нагреваемого циркониевого датчика; не точный внутренний чертёж.','exhaust'))
g,add,i=groups();s=add('coolant','Датчик температуры охлаждающей жидкости')
for n,pos,ex in [('coolant-temp-body',(-80,0,0),(-80,-60,0)),('coolant-temp-gasket',(-80,0,0),(40,-45,0)),('coolant-temp-thermistor',(-80,0,0),(60,-15,0)),('coolant-temp-connector',(-80,0,0),(0,75,0))]:i(s,n,n,pos,ex)
s=add('air','Датчик температуры воздуха на впуске')
for n,pos,ex in [('air-temp-body',(0,0,0),(-40,-60,0)),('air-temp-element',(0,0,0),(45,20,0)),('air-temp-connector',(0,0,0),(0,65,0)),('air-temp-grommet',(0,-3,0),(55,-40,0))]:i(s,n,n,pos,ex)
s=add('knock','Резьбовой датчик детонации')
for n,pos,ex in [('knock-body',(80,0,0),(0,-55,0)),('knock-piezo',(80,9,0),(-48,20,0)),('knock-mass',(80,12.5,0),(45,15,0)),('knock-seal',(80,17,0),(40,65,0)),('knock-cover',(80,0,0),(0,85,0))]:i(s,n,n,pos,ex)
newa.append(assembly('efi_temperature_knock_sensors','Датчики температуры и детонации 5E-FE','Три датчика · отдельные корпуса и элементы',g,[EFI,EFIPIC,SENS,SPIC,KNOCK],'Пока отдельная раскладка; точные посадки в двигателе не подтверждены.','electrical'))
a['assemblies']=[v for v in a['assemblies'] if v['id'] not in {q['id'] for q in newa}]+newa;path.write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n')
for q in newa:
 l=[i for g in q['groups'] for i in g['instances']];print(q['id'],len(l),len({i['partId'] for i in l}))
print('New physical meshes',len(new))
