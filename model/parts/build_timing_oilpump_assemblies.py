"""Original educational 5E-FE timing and oil-pump assemblies.
Keep documented belt nominal dimensions distinct from illustrative assembly positions.
"""
import json,math
from pathlib import Path
P=Path(__file__).resolve().parent
CAM='https://xparts.kbsr.co.jp/chassis/EXZ10/camshaft-valve-05-1997-9705'
COVER='https://xparts.kbsr.co.jp/chassis/EXZ10/timing-gear-cover-rear-end-plate-05-1997-9705'
PUMP='https://xparts.kbsr.co.jp/chassis/EXZ10/engine-oil-pump-05-1997-9705'
BELT='https://www.jikiu.jp/catalogue/113731'
MAN='https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf'
timing=[
('belt','Ремень ГРМ','Timing belt','13568-19116',CAM,{'nominalWidth':26,'nominalPitch':8,'nominalPitchLength':1024,'toothCount':128}),
('cam-pulley','Зубчатый шкив распредвала','Camshaft timing pulley','13523-11020',CAM,None),
('oil-pump-pulley','Шкив привода масляного насоса','Oil pump drive pulley','13524-11020',PUMP,None),
('idler-one','Натяжной ролик ГРМ №1','Timing belt tensioner No.1','13505-11040',CAM,None),
('idler-two','Обводной ролик ГРМ №2','Timing belt idler No.2','13503-11030',CAM,None),
('cover-upper','Верхняя крышка ГРМ','Upper timing belt cover','11302-11100',COVER,None),
('cover-lower','Нижняя крышка ГРМ','Lower timing belt cover','11303-11031',COVER,None),
('cover-back','Задняя крышка ГРМ','Rear timing belt cover','11323-10011',COVER,None),
('cover-gasket-one','Уплотнение крышки ГРМ №1','Timing cover gasket No.1','11328-11061',COVER,None),
('cover-gasket-two','Уплотнение крышки ГРМ №2','Timing cover gasket No.2','11329-11010',COVER,None),
('tension-spring','Пружина натяжителя ГРМ','Timing tensioner spring','90506-15003',CAM,None),
('tension-bracket','Кронштейн пружины натяжителя','Tensioner spring bracket','13558-11050',CAM,None),
('tension-arm','Рычаг крепления натяжного ролика','Tensioner support arm','13505-11040',CAM,None),
('cam-bolt','Болт шкива распредвала','Camshaft pulley bolt',None,CAM,None),
('cam-washer','Шайба болта шкива распредвала','Camshaft pulley bolt washer','13579-74010',CAM,None),
('cam-pin','Установочный штифт шкива распредвала','Camshaft pulley locating pin',None,CAM,None),
('idler-bolt','Болт крепления ролика ГРМ','Timing idler bolt',None,CAM,None),
('idler-washer','Шайба крепления ролика','Timing idler washer',None,CAM,None),
('cover-bolt','Болт крышки ГРМ','Timing cover bolt',None,COVER,None),
('cover-washer','Шайба болта крышки ГРМ','Timing cover bolt washer',None,COVER,None),
('backplate-bolt','Болт задней крышки ГРМ','Timing backplate bolt',None,COVER,None),
('engine-hanger-one','Проушина подъёма двигателя №1','Engine lifting hanger No.1','12281-11031',COVER,None),
('engine-hanger-two','Проушина подъёма двигателя №2','Engine lifting hanger No.2','12282-11062',COVER,None)]
pump=[
('housing','Корпус масляного насоса','Oil pump housing','15100-11110',PUMP,None),
('rear-cover','Крышка роторной камеры масляного насоса','Oil pump gerotor chamber cover',None,PUMP,None),
('rotor-inner','Ведущий ротор масляного насоса','Inner driven gerotor','15102-11080',PUMP,None),
('rotor-outer','Ведомый ротор масляного насоса','Outer gerotor','15102-11080',PUMP,None),
('shaft','Вал привода масляного насоса','Oil pump drive shaft',None,PUMP,None),
('cover-oring','Кольцевое уплотнение роторной камеры','Oil pump cover O-ring','90301-62006',PUMP,None),
('shaft-seal','Уплотнение вала масляного насоса','Oil pump drive shaft seal','90029-21020',PUMP,None),
('ring-dowel','Установочная втулка масляного насоса','Oil pump locating dowel','90253-09001',PUMP,None),
('relief-plunger','Плунжер редукционного клапана','Oil relief valve plunger','15310-10010',PUMP,None),
('relief-spring','Пружина редукционного клапана','Oil relief valve spring','15310-10010',PUMP,None),
('relief-seat','Упорная тарелка редукционного клапана','Oil relief valve spring seat','15310-10010',PUMP,None),
('relief-clip','Стопорное кольцо редукционного клапана','Oil relief valve circlip','15310-10010',PUMP,None),
('strainer-tube','Трубка с фланцем маслоприёмника','Oil strainer pickup tube and flange','15104-11180',PUMP,None),
('strainer-cup','Корпус сетки маслоприёмника','Oil strainer pressed cup','15104-11180',PUMP,None),
('strainer-screen','Сетка маслоприёмника','Oil strainer mesh screen','15104-11180',PUMP,None),
('strainer-oring','Уплотнительное кольцо маслоприёмника','Oil strainer O-ring','96721-24015',PUMP,None),
('crank-sensor','Датчик положения коленвала','Crankshaft position sensor','90919-05018',PUMP,None),
('body-bolt','Болт корпуса масляного насоса','Oil pump mounting bolt',None,PUMP,None),
('cover-screw','Винт крышки роторной камеры','Oil pump rotor cover screw',None,PUMP,None),
('sensor-bolt','Болт датчика положения коленвала','Crank sensor mounting bolt',None,PUMP,None),
('strainer-bolt','Болт фланца маслоприёмника','Oil strainer flange bolt',None,PUMP,None),
('pulley-nut','Гайка шкива масляного насоса','Oil pump pulley nut','90179-09004',PUMP,None)]
def pid(prefix,s):return 'engine.'+prefix+'.'+s.replace('-','_')
path=P/'parts.json';m=json.loads(path.read_text());parts=[]
for prefix,rows in [('timing',timing),('oilpump',pump)]:
 for suffix,ru,en,oem,source,dims in rows:
  variant='EXZ10 5E-FE; визуальная реконструкция'
  if oem is None:variant+='; отдельный артикул/вариант крепежа не подтверждён'
  if suffix.startswith('rotor-'):variant+='; физическая часть комплекта 15102-11080, отдельный номер не утверждается'
  if suffix.startswith('relief-'):variant+='; физическая часть узла 15310-10010, отдельный номер не утверждается'
  if suffix in ('strainer-tube','strainer-cup','strainer-screen'):variant+='; физическая часть маслоприёмника 15104-11180, не отдельная каталожная позиция'
  if suffix=='housing':variant+='; отливка узла 15100-11110'
  if suffix=='tension-arm':variant+='; физическая часть ролика 13505-11040, отдельный артикул не утверждается'
  sources=[source,MAN+('#page=31' if prefix=='timing' else '#page=50')]
  if suffix=='belt':
   sources.append(BELT);variant+='; JIKIU 128MY26 эквивалент, подтверждены номинальные ширина, длина шага, шаг и число зубьев; трасса условная'
  p=dict(id=pid(prefix,suffix),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/'+prefix+'-'+suffix+'.glb',variant=variant,oemReference=oem,dimensionsMm=dims,origin='local part datum; assembly positions in metres, glTF Y-up',sources=sources,geometryCertainty='Documented belt nominal dimensions only; all other geometry, positions, tooth profiles, gear lobe counts, fit, machining, flows, clearances and fasteners illustrative. Not factory CAD or repair/timing specification.')
  # Small simple mesh threshold may be lowered only when geometry is verified.
  parts.append(p)
assert all((P.parent.parent/p['asset']).is_file() for p in parts)
m['parts']=[p for p in m['parts'] if not p['id'].startswith(('engine.timing.','engine.oilpump.'))]+parts;path.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
def newgroups(prefix):
 gs=[]
 def group(id,title):
  g={'id':id,'title':title,'instances':[]};gs.append(g);return g['instances']
 def inst(g,part,p,e,id=None,r=(0,0,0)):
  g.append(dict(id=id or part,partId=part if part.startswith('engine.') else pid(prefix,part),position=p,rotation=r,explode=e))
 return gs,group,inst
pi=math.pi;H=.08766876813167855
# Axis +X toward timing drive exterior, crank axis X, local drive plane X=0.
gs,group,inst=newgroups('timing')
g=group('belt','Зубчатый ремень')
inst(g,'belt',[0,0,0],[.24,0,0])
g=group('sprockets','Зубчатые шкивы и крепления')
inst(g,'cam-pulley',[0,.330,.032],[.13,0,0])
inst(g,'cam-pin',[.014,.352,.032],[.18,.025,0],r=(0,0,-pi/2))
inst(g,'cam-washer',[.017,.330,.032],[.19,0,0],r=(0,0,-pi/2))
inst(g,'cam-bolt',[.020,.330,.032],[.22,0,0],r=(0,0,-pi/2))
inst(g,'oil-pump-pulley',[0,.035,H],[.13,0,0])
inst(g,'engine.oilpump.pulley_nut',[.018,.035,H],[.21,0,0],r=(0,0,-pi/2))
inst(g,'engine.shortblock.crank_timing_pulley',[0,0,0],[.13,0,0])
inst(g,'engine.shortblock.crank_timing_guide',[.017,0,0],[.17,0,0])
inst(g,'engine.shortblock.crank_key',[.002,0,-.014],[.18,.045,0])
inst(g,'engine.shortblock.crank_pulley',[.034,0,0],[.32,0,0])
inst(g,'engine.shortblock.crank_pulley_secondary',[.060,0,0],[.37,0,0])
inst(g,'engine.shortblock.crank_pulley_bolt',[.065,0,0],[.43,0,0],r=(0,0,-pi/2))
for i in range(4):
 a=i*pi/2
 inst(g,'engine.shortblock.secondary_pulley_bolt',[.065,.029*math.cos(a),.029*math.sin(a)],[.42,.025*math.cos(a),.025*math.sin(a)],f'aux_pulley_bolt_{i+1}',(0,0,-pi/2))
g=group('tensioners','Ролики, пружина и крепления')
for i,(part,y,z) in enumerate([('idler-one',.095,-.018),('idler-two',.200,.035)],1):
 inst(g,part,[0,y,z],[.13,0,0])
 inst(g,'idler-washer',[.015,y,z],[.19,0,0],f'idler_washer_{i}',(0,0,-pi/2))
 inst(g,'idler-bolt',[.018,y,z],[.23,0,0],f'idler_bolt_{i}',(0,0,-pi/2))
inst(g,'tension-arm',[-.018,.095,-.018],[-.095,0,-.02])
inst(g,'tension-spring',[-.018,.126,-.052],[-.08,0,-.05],r=(-.81,0,0))
inst(g,'tension-bracket',[-.018,.144,-.082],[-.10,0,-.06])
g=group('shields','Крышки, уплотнения и крепёж')
inst(g,'cover-upper',[0,0,0],[.43,.06,0])
inst(g,'cover-lower',[0,0,0],[.43,-.05,0])
inst(g,'cover-back',[-.022,0,0],[-.15,0,0])
inst(g,'cover-gasket-one',[-.016,0,0],[-.075,-.05,0])
inst(g,'cover-gasket-two',[-.016,0,0],[-.075,.06,0])
for i,(h,y) in enumerate([(-40,260),(49,382),(86,340),(56,245),(-45,75),(-35,225),(58,225),(111,48),(72,-25)],1):
 v=.06 if i<=4 else -.05
 depth=.008 if i<=4 else 0
 inst(g,'cover-washer',[.022+depth,y/1000,h/1000],[.48,v,0],f'cover_washer_{i}',(0,0,-pi/2))
 inst(g,'cover-bolt',[.024+depth,y/1000,h/1000],[.52,v,0],f'cover_bolt_{i}',(0,0,-pi/2))
for i,(h,y) in enumerate([(-35,250),(80,348),(45,375),(66,233)],1):
 inst(g,'backplate-bolt',[-.017,y/1000,h/1000],[-.095,0,0],f'backplate_bolt_{i}',(0,0,-pi/2))
timing_asm=dict(id='timing_drive',title='Газораспределительный механизм 5E-FE',subtitle='Зубчатый ремень · 128 зубьев · 26 мм',group='timing',description='Непрерывный ремень с 128 отдельными геометрическими зубьями, три зубчатых шкива, два ролика, пружина, крышки и крепёж. Ремень номинально 26 мм, шаг 8 мм, длина по линии шага 1024 мм (аналог JIKIU 128MY26). Расположение шкивов, форма зубьев, размеры болтов и трасса визуально оценочные, не инструкция установки фаз или регулировки натяжения. Проушины подъёма двигателя находятся в каталоге отдельно. Детали коленчатого вала используются повторно, без дублирования файлов.',sources=[CAM,COVER,PUMP,BELT,MAN+'#page=31'],direction=[1.8,.45,.85],groups=gs)
# Pump uses same conceptual crank/timing drive datum as timing assembly.
gs,group,inst=newgroups('oilpump')
g=group('casting','Корпус и уплотнения')
inst(g,'housing',[0,0,0],[-.05,0,0])
inst(g,'engine.shortblock.front_crank_seal',[-.017,0,0],[.10,0,0])
inst(g,'shaft-seal',[-.016,.035,H],[.11,0,0])
for i,(h,y) in enumerate([(-23,76),(110,67)],1):inst(g,'ring-dowel',[-.041,y/1000,h/1000],[-.09,0,0],f'pump_dowel_{i}')
for i,(h,y) in enumerate([(-42,-12),(-23,76),(8,86),(44,61),(110,67),(122,19),(68,-19),(9,-35)],1):
 inst(g,'body-bolt',[-.018,y/1000,h/1000],[.15,0,0],f'body_bolt_{i}',(0,0,-pi/2))
g=group('rotors','Роторная камера, вал и привод')
inst(g,'rotor-inner',[-.040,.035,H],[-.15,0,.005])
inst(g,'rotor-outer',[-.040,.035,H+.0014],[-.23,0,0])
inst(g,'rear-cover',[-.046,.035,H+.0014],[-.32,0,0])
inst(g,'cover-oring',[-.044,.035,H+.0014],[-.27,0,0])
for i,a in enumerate([pi/6,pi*5/6,pi*1.5],1):
 inst(g,'cover-screw',[-.049,.035+.0325*math.sin(a),H+.0014-.0325*math.cos(a)],[-.36,0,0],f'pump_cover_screw_{i}',(0,0,pi/2))
inst(g,'shaft',[-.025,.035,H],[.15,.02,0])
inst(g,'engine.timing.oil_pump_pulley',[0,.035,H],[.24,0,0])
inst(g,'pulley-nut',[.018,.035,H],[.29,0,0],r=(0,0,-pi/2))
g=group('regulator','Редукционный клапан')
inst(g,'relief-plunger',[-.032,-.004,.115],[.025,-.065,.075])
inst(g,'relief-spring',[-.032,-.029,.115],[.025,-.12,.075])
inst(g,'relief-seat',[-.032,-.033,.115],[.025,-.18,.075])
inst(g,'relief-clip',[-.032,-.036,.115],[.025,-.205,.075])
g=group('pickup','Маслоприёмник')
inst(g,'strainer-tube',[-.032,-.018,.050],[-.035,-.12,0])
inst(g,'strainer-oring',[-.032,-.015,.050],[-.035,-.075,0])
for i,x in enumerate([-.0445,-.0195],1):inst(g,'strainer-bolt',[x,-.020,.050],[-.035,-.18,.02],f'pickup_bolt_{i}',(0,0,pi))
inst(g,'strainer-cup',[-.110,-.106,.050],[-.035,-.16,0])
inst(g,'strainer-screen',[-.110,-.106,.050],[-.035,-.22,0])
g=group('sensor','Датчик положения коленвала')
inst(g,'crank-sensor',[-.008,.063,.014],[.17,.10,-.05])
inst(g,'sensor-bolt',[.010,.064,.014],[.19,.10,-.05])
pump_asm=dict(id='oil_pump',title='Масляный насос 5E-FE',subtitle='Роторная камера · редукционный клапан · маслоприёмник',group='oilpump',description='Визуальная разборная реконструкция корпуса, открытой камеры, ведущего и ведомого роторов, вала, крышки, редукционного клапана, маслоприёмника с отдельной сеткой, датчика и крепежа. Ведущий/ведомый ротор и подкомпоненты регулятора и маслоприёмника представлены как физические части комплектов. Сальник коленвала и приводной шкив повторно использованы. Точные размеры, сопряжения, число и форма лопастей, масляные каналы и расположение датчика условные; модель не моделирует поток масла, не задаёт давление и не заменяет руководство по ремонту.',sources=[PUMP,CAM,MAN+'#page=50'],direction=[1.7,.54,1.1],groups=gs)
path=P/'assemblies.json';m=json.loads(path.read_text());m['assemblies']=[a for a in m['assemblies'] if a['id'] not in ('timing_drive','oil_pump')]+[timing_asm,pump_asm]
# The prior visual crank timing pulley is widened to accommodate the
# documented nominal belt width; downstream visual offsets remain aligned.
short=next(a for a in m['assemblies'] if a['id']=='shortblock')
for g in short['groups']:
 for i in g['instances']:
  if i['id'] in ('crank-timing-guide','crank-pulley','crank-pulley-secondary','crank-pulley-bolt'):
   i['position'][0]={'crank-timing-guide':.230,'crank-pulley':.247,'crank-pulley-secondary':.267,'crank-pulley-bolt':.280}[i['id']]
  elif i['id'].startswith('secondary_bolt_'):i['position'][0]=.275
path.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
for a in (timing_asm,pump_asm):
 insts=[i for g in a['groups'] for i in g['instances']]
 print(a['id'],len(insts),'instances',len(set(i['partId'] for i in insts)),'unique')
print(len(parts),'new catalog models')
