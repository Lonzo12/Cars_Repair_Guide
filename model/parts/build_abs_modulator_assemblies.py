"""Register the illustrated ABS actuator with the engine bay and whole vehicle."""
from pathlib import Path
import json
from math import pi
P=Path(__file__).resolve().parent
E='https://xparts.kbsr.co.jp/chassis/EXZ10/brake-tube-clamp-07-1999-9907'
ED='https://xparts.kbsr.co.jp/catalog/M/6a1/6a15e50363a77188f2f887469e0982ee.png'
M='https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=133'
S='https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=134'
L='https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=127'
R='https://partsworld.co.nz/parts/toyota/raum/1745_exz10/104_brake%2Bcomponents/787994454'
src=[E,ED,M,S,L,R]
cert='Учебная реконструкция модулятора ABS Toyota Raum EXZ10 с 07.1999 (44050-46040). Корпус, шесть внешних трубных гнёзд, мотор, два разъёма и кронштейн выполнены по внешней схеме руководства и EPC. Точные размеры, посадки и внутренние каналы не измерены. Это визуальная модель, не заводская CAD и не спецификация, схема гидравлики или руководство по ремонту.'
inside=cert+' Внутренние клапаны, насосные элементы, электродвигатель и их детали — условная модель общего принципа действия, не подтверждённая конструкция конкретного модулятора. Число шести соленоидов соответствует схеме электрооборудования, а размеры, профили и расположение внутри оценочные.'
rows=[
('block','Алюминиевый корпус гидроблока модулятора ABS','ABS hydraulic modulator block','44050-46040 (состав)',False),
('valve-sleeve','Гильза электромагнитного клапана ABS (условная)','ABS valve sleeve (illustrative)',None,True),
('valve-coil','Катушка электромагнитного клапана ABS (условная)','ABS solenoid coil (illustrative)',None,True),
('valve-armature','Якорь электромагнитного клапана ABS (условный)','ABS solenoid armature (illustrative)',None,True),
('valve-spring','Возвратная пружина клапана ABS (условная)','ABS solenoid return spring (illustrative)',None,True),
('valve-seal','Кольцевое уплотнение клапана ABS (условное)','ABS valve annular seal (illustrative)',None,True),
('valve-cover','Крышка блока электромагнитных клапанов ABS','ABS valve bank cover','44050-46040 (состав)',False),
('connector-a','Шестиконтактный разъём A модулятора ABS','ABS modulator six-pin connector A','44050-46040 (состав)',False),
('connector-b','Шестиконтактный разъём B модулятора ABS','ABS modulator six-pin connector B','44050-46040 (состав)',False),
('motor-shell','Корпус электродвигателя насоса ABS','ABS pump electric motor shell','44050-46040 (состав)',False),
('motor-shaft','Вал ротора электродвигателя ABS (условный)','ABS motor armature shaft (illustrative)',None,True),
('motor-core','Сердечник ротора электродвигателя ABS (условный)','ABS motor armature core (illustrative)',None,True),
('motor-windings','Обмотка ротора электродвигателя ABS (условная)','ABS motor armature windings (illustrative)',None,True),
('motor-commutator','Коллектор электродвигателя ABS (условный)','ABS motor commutator (illustrative)',None,True),
('motor-magnet','Дуговой постоянный магнит электродвигателя ABS (условный)','ABS motor permanent magnet (illustrative)',None,True),
('motor-bearing','Втулка опоры вала электродвигателя ABS (условная)','ABS motor shaft bearing bush (illustrative)',None,True),
('motor-brush-holder','Пластина щёткодержателей электродвигателя ABS (условная)','ABS motor brush holder plate (illustrative)',None,True),
('motor-brush','Угольная щётка электродвигателя ABS (условная)','ABS motor carbon brush (illustrative)',None,True),
('motor-brush-spring','Пружина щётки электродвигателя ABS (условная)','ABS motor brush spring (illustrative)',None,True),
('pump-eccentric','Эксцентрик привода насоса модулятора ABS (условный)','ABS pump eccentric (illustrative)',None,True),
('pump-piston','Плунжер насоса модулятора ABS (условный)','ABS pump plunger (illustrative)',None,True),
('pump-spring','Возвратная пружина плунжера ABS (условная)','ABS pump return spring (illustrative)',None,True),
('pump-cap','Резьбовая заглушка насосной камеры ABS (условная)','ABS pump chamber plug (illustrative)',None,True),
('mount-cushion','Резиновая опора модулятора ABS','ABS actuator mounting cushion','44546-12100',False),
('mount-spacer','Металлическая втулка резиновой опоры ABS','ABS actuator mounting spacer','90561-06013',False),
('mount-bracket','Трёхопорный штампованный кронштейн модулятора ABS','ABS actuator mounting bracket','44591-46020',False),
('mount-bolt','Болт крепления опоры модулятора ABS','ABS actuator cushion bolt','90119-06834 / 90119-06844',False),
('body-bolt','Болт кронштейна модулятора ABS','ABS actuator bracket bolt','90119-08934',False),
('body-nut','Гайка кронштейна модулятора ABS','ABS actuator bracket nut','90179-08189',False),
('cover-bolt','Винт крышки электромагнитных клапанов ABS','ABS valve cover screw',None,True),
('motor-bolt','Винт крепления электродвигателя ABS','ABS motor mounting screw',None,True),
('bleeder','Штуцер гидроблока модулятора ABS','ABS modulator bleeder screw','47547-22020',False)]
def pid(n):return 'engine.brakes.abs_'+n.replace('-','_') if n!='shared-bleeder-cap' else 'engine.brakes.rear_drum_bleeder_cap'
p=P/'parts.json';reg=json.loads(p.read_text());new=[]
for n,ru,en,ref,inner in rows:
 asset='public/parts/raum-5efe/abs-modulator-'+n+'.glb';assert (P.parent.parent/asset).is_file(),asset
 d=dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant='Toyota Raum EXZ10 2000 2WD; модулятор ABS, учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres; local X motor axis, Y up; hardware native',sources=src,geometryCertainty=inside if inner else cert)
 if n in ('body-nut','motor-bearing','pump-cap','valve-seal','motor-brush'):d['minimumTriangles']=48
 new.append(d)
reg['parts']=[x for x in reg['parts'] if not x['id'].startswith('engine.brakes.abs_') or x['id'].startswith('engine.brakes.abs_front_')]+new
# Same OEM protective cap: use existing physical GLB in another instance.
cap=next(x for x in reg['parts'] if x['id']==pid('shared-bleeder-cap'))
cap['sources']=list(dict.fromkeys(cap.get('sources',[])+[E,ED]))
p.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
def xyz(p):return [round(k/1000,9) for k in p]
def g(id,title):return dict(id=id,title=title,instances=[])
def at(g,id,n,x,y,z,e=(0,0,0),r=(0,0,0),visible=True):
 g['instances'].append(dict(id=id,partId=pid(n),position=xyz((x,z,-y)),rotation=[round(k,9) for k in r],explode=xyz(e),_visible=visible))
block=g('hydraulic-block','Гидравлический корпус с шестью трубными гнёздами')
at(block,'body','block',0,0,0)
at(block,'bleeder','bleeder',0,-39,24,(-15,55,85),(pi,0,0))
at(block,'cap','shared-bleeder-cap',0,-49,24,(-10,68,120),(0,-pi/2,0))
valves=g('six-solenoids','Шесть внутренних клапанов — иллюстрация принципа')
for j,(y,z) in enumerate([(y,z) for y in (-20,20) for z in (-24,0,24)],1):
 for n,x,dx in [('valve-sleeve',-40,-55),('valve-seal',-37,-85),('valve-coil',-49,-113),('valve-armature',-44,-143),('valve-spring',-38,-175)]:
  at(valves,n+'-'+str(j),n,x,y,z,(dx,z*2.0,-y*2.0),visible=False)
cover=g('cover-connectors','Крышка, два шестиконтактных разъёма и четыре винта')
at(cover,'cover','valve-cover',-40,0,0,(-235,0,0))
for j,z in enumerate((-20,20),1):at(cover,'connector-'+str(j),'connector-a' if j==1 else 'connector-b',-76,-12,z,(-285,35+z*2,55))
for j,(y,z) in enumerate([(y,z) for y in (-29,29) for z in (-28,28)],1):
 at(cover,'cover-screw-'+str(j),'cover-bolt',-69,y,z,(-285,z*2,-y*2),(0,0,pi/2))
motor_shell=g('motor-shell','Наружный корпус электродвигателя и крепления')
at(motor_shell,'shell','motor-shell',40,0,0,(180,0,0))
for j,y in enumerate((-34,34),1):at(motor_shell,'motor-screw-'+str(j),'motor-bolt',45,y,0,(210,28,-y*2),(0,0,-pi/2))
motor=g('motor-internals','Ротор, обмотка, коллектор, магниты и щётки (условно)')
for id,n,x,dx in [('shaft','motor-shaft',43,62),('core','motor-core',49,95),('winding','motor-windings',49,128),('commutator','motor-commutator',80,164),('holder','motor-brush-holder',85,200)]:
 at(motor,id,n,x,0,0,(dx,70,0),visible=False)
for j,(x,dx) in enumerate([(44,40),(94,242)],1):
 at(motor,'bearing-'+str(j),'motor-bearing',x,0,0,(dx,22,0),visible=False)
for j,y in enumerate((-1,1),1):
 at(motor,'magnet-'+str(j),'motor-magnet',45,0,0,(123,35*y,70*y),(0,0,0) if y==1 else (pi,0,0),False)
 at(motor,'brush-'+str(j),'motor-brush',85,y*14,0,(208,30,-y*60),visible=False)
 at(motor,'brush-spring-'+str(j),'motor-brush-spring',85,y*18,0,(205,55,-y*85),(0,y*pi/2,0),False)
pump=g('pump-internals','Привод и плунжеры возвратного насоса (условно)')
at(pump,'eccentric','pump-eccentric',34,0,0,(25,0,0),visible=False)
for j,y in enumerate((-1,1),1):
 at(pump,'piston-'+str(j),'pump-piston',28,y*22,0,(20,5,-y*85),(0,0,0) if y==1 else (pi,0,0),False)
 at(pump,'spring-'+str(j),'pump-spring',28,y*25,0,(20,5,-y*110),(0,y*pi/2,0),False)
 at(pump,'plug-'+str(j),'pump-cap',28,y*35,0,(20,5,-y*145),(0,0,0) if y==1 else (pi,0,0),False)
mount=g('mounting','Трёхопорный кронштейн, резиновые опоры, втулки и крепёж')
at(mount,'bracket','mount-bracket',0,0,-54,(0,-105,0))
for j,(x,y) in enumerate([(-25,-23),(25,-23),(0,25)],1):
 at(mount,'cushion-'+str(j),'mount-cushion',x,y,-47,(x*1.1,-60,-y*1.1))
 at(mount,'spacer-'+str(j),'mount-spacer',x,y,-48,(x*1.7,-85,-y*1.7))
 at(mount,'cushion-bolt-'+str(j),'mount-bolt',x,y,-62,(x*2,-150,-y*2),(pi,0,0))
for j,(x,y) in enumerate([(-64,-27),(64,-27)],1):
 at(mount,'body-bolt-'+str(j),'body-bolt',x,y,-80,(x*1.5,-170,-y*2))
at(mount,'body-nut','body-nut',0,60,-80,(0,-145,-110))
goods=[block,valves,cover,motor_shell,motor,pump,mount]
vis=[i['id'] for q in goods for i in q['instances'] if i.pop('_visible')]
a=dict(id='abs_modulator',title='Модулятор ABS Toyota Raum EXZ10',subtitle='Гидроблок · шесть клапанов · возвратный насос · электродвигатель · крепление',group='brakes',description=inside+' Соединение тормозных трубок и внешний электронный блок управления будут добавлены отдельными узлами. Защитный колпачок штуцера использует модель детали того же каталожного номера 31478-30010.',sources=src,direction=[1.3,.85,1.35],groups=goods,initialVisible=vis)
# Position near right front inner fender, estimated, not measurement.
ORIGIN=(.530,.230,.160)
def embed(target,prefix):
 target['groups']=[q for q in target['groups'] if not q['id'].startswith(prefix+'-')]
 target['sections']=[q for q in target['sections'] if q['id']!=prefix]
 target['initialVisible']=[x for x in target['initialVisible'] if not x.startswith(prefix+'/')]
 target['sections'].append(dict(id=prefix,title=a['title'],sourceAssembly=a['id'],groupIds=[prefix+'-'+q['id'] for q in goods]))
 for q in goods:
  group=dict(id=prefix+'-'+q['id'],title=q['title'],instances=[])
  for i in q['instances']:
   uid=prefix+'/'+i['id'];group['instances'].append({**i,'id':uid,'position':[round(x+y,9) for x,y in zip(i['position'],ORIGIN)],'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':[.32,.18,.25]})
   if i['id'] in vis:target['initialVisible'].append(uid)
  target['groups'].append(group)
 target['sources']=list(dict.fromkeys(target['sources']+src))
 note=' Модулятор ABS размещён ориентировочно у правого переднего крыла; скрытые детали иллюстрируют принцип, не подтверждённое устройство заводского узла.'
 if note not in target['description']:target['description']+=note
ap=P/'assemblies.json';ad=json.loads(ap.read_text());bay=next(x for x in ad['assemblies'] if x['id']=='engine_bay');embed(bay,'abs-modulator');ad['assemblies']=[x for x in ad['assemblies'] if x['id']!=a['id']]+[a];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(x for x in vd['assemblies'] if x['id']=='vehicle_systems');embed(car,'bay-abs-modulator');vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in [a,bay,car]:
 i=[i for q in x['groups'] for i in q['instances']];print(x['id'],len(i),len({v['partId'] for v in i}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
