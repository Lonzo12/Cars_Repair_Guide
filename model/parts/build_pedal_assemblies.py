"""Three RHD pedal assemblies, original approximate visual hardware."""
from pathlib import Path
import json
from math import pi,sqrt,atan2,asin,sin,cos
P=Path(__file__).resolve().parent
B='https://xparts.kbsr.co.jp/chassis/EXZ10/brake-pedal-bracket-05-1997-9705'
BD='https://xparts.kbsr.co.jp/catalog/M/d8c/d8c4491ce696c1947bb29f7d22fc4781.png'
K='https://xparts.kbsr.co.jp/chassis/EXZ10/parking-brake-cable-05-1997-9705-exz10'
KD='https://xparts.kbsr.co.jp/catalog/M/e70/e70917df01f446adfb678e7b0084cfe9.png'
A='https://xparts.kbsr.co.jp/chassis/EXZ10/accelerator-link-05-1997-9705'
AD='https://xparts.kbsr.co.jp/catalog/M/b05/b057c5757c5ecdd679002aa0fe025c68.png'
SW='https://xparts.kbsr.co.jp/chassis/EXZ10/switch-relay-computer-05-1997-instrument-panel-cowl-9705'
S='https://xparts.kbsr.co.jp/chassis/EXZ10/abs-vsc-05-1997-9705'
M='https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf'
src=[B,BD,K,KD,A,AD,SW,S,M+'#page=119',M+'#page=125',M+'#page=132']
cert='Оригинальная учебная реконструкция педальных узлов праворульной Toyota Raum EXZ10 2000 2WD АКПП по EPC и иллюстрациям руководства. Размеры, положение кузовных креплений, профили, положения пружин и резьб, зазоры оценочные; внутренние механизмы не измерены. Не заводская CAD, не спецификация ремонта и не расчёт прочности или работоспособности.'
rows=[
('brake-arm','Штампованный рычаг педали рабочего тормоза','Brake pedal stamped arm','47101-46030'),
('brake-pad','Резиновая накладка педали рабочего тормоза','Brake pedal rubber pad','47121-12020'),
('brake-support','Кронштейн и опора педали рабочего тормоза','Brake pedal support bracket','55106-46030'),
('brake-pivot-bush','Полимерная втулка оси педали тормоза','Brake pedal pivot bush','90386-13015'),
('brake-pivot-collar','Дистанционная втулка оси педали тормоза','Brake pedal shaft collar','90387-10003'),
('brake-pivot-bolt','Болт-ось педали рабочего тормоза','Brake pedal pivot shaft bolt','90101-10015'),
('brake-pivot-washer','Шайба оси педали рабочего тормоза','Brake pedal pivot washer','94512-01000'),
('brake-pivot-nut','Гайка оси педали тормоза','Brake pedal pivot nut','94110-51000'),
('clevis-pin','Палец соединения педали и вилки штока усилителя','Brake booster clevis pin','90249-08051'),
('clevis-clip','Пружинный шплинт пальца вилки усилителя','Brake booster clevis pin retaining hairpin','90468-16142'),
('brake-return-spring','Возвратная пружина педали тормоза','Brake pedal return spring','90507-20031'),
('stop-cushion-one','Резиновый упор педали тормоза №1','Brake pedal stop cushion No.1','90541-06036'),
('stop-cushion-two','Резиновый упор педали тормоза №2','Brake pedal stop cushion No.2','90541-06049'),
('support-bolt','Болт опоры педали тормоза','Brake pedal support mounting bolt','91651-60816 / 90080-11396'),
('support-nut','Гайка опоры педали тормоза','Brake pedal support mounting nut','90179-08186'),
('stop-switch','Выключатель стоп-сигнала с толкателем и разъёмом','Brake stop lamp switch','84340-32050'),
('stop-switch-nut','Контргайка выключателя стоп-сигнала','Brake stop lamp switch locknut',None),
('stroke-sensor','Датчик перемещения педали тормоза (условная внешняя модель)','Brake pedal stroke sensor (illustrative)','89510-46010'),
('stroke-sensor-arm','Условный поворотный поводок датчика перемещения','Brake stroke sensor rotary link (illustrative)',None),
('stroke-sensor-bolt','Винт крепления датчика перемещения педали','Brake stroke sensor mounting screw',None),
('parking-arm','Педаль стояночного тормоза ножного привода','Foot-operated parking brake pedal arm','46210-46010'),
('parking-pad','Резиновая накладка педали стояночного тормоза','Parking brake pedal rubber pad','46252-33010'),
('parking-bracket','Штампованный кронштейн педали стояночного тормоза','Parking brake pedal support bracket','46130-46010'),
('parking-pivot-bush','Втулка оси педали стояночного тормоза','Parking brake pedal pivot bush','90386-16022'),
('parking-pivot-bolt','Крепёжная ось педали стояночного тормоза','Parking brake pedal pivot shaft','90109-10033'),
('parking-return-spring','Возвратная пружина педали стояночного тормоза','Parking brake pedal tension spring','90506-19005'),
('parking-spring-damper','Эластичный демпфер возвратной пружины стояночного тормоза','Parking brake return spring damper','47149-22010'),
('parking-stop','Упор педали стояночного тормоза','Parking brake pedal stop',None),
('parking-ratchet','Зубчатый сектор фиксатора стояночного тормоза (условный)','Parking brake ratchet sector (illustrative)',None),
('parking-pawl','Собачка храпового фиксатора стояночного тормоза (условная)','Parking brake ratchet pawl (illustrative)',None),
('parking-pawl-pin','Ось собачки стояночного тормоза (условная)','Parking brake pawl pin (illustrative)',None),
('parking-pawl-spring','Пружина собачки стояночного тормоза (условная)','Parking brake pawl spring (illustrative)',None),
('parking-switch','Выключатель контрольной лампы стояночного тормоза','Parking brake warning lamp switch','84550-33010'),
('parking-mount-bolt','Болт верхнего крепления кронштейна стояночной педали','Parking brake pedal bracket mounting bolt','91651-60820 / 91651-B0820'),
('accelerator-rod','Рычаг педали акселератора с накладкой','Accelerator pedal rod assembly','78120-46010'),
('accelerator-support','Стальная опора оси рычага акселератора','Accelerator pedal pivot support','78120-46010 (состав)'),
('accelerator-pivot-pin','Ось поворота рычага акселератора','Accelerator pedal pivot pin','78120-46010 (состав)'),
('accelerator-return-spring','Возвратная торсионная пружина акселератора','Accelerator pedal torsion spring','90508-20114'),
('accelerator-clip','Разрезное стопорное кольцо акселератора','Accelerator pivot E-ring','96160-00600'),
('accelerator-mount-bolt','Болт крепления опоры акселератора','Accelerator pedal support bolt','91651-60640 / 91651-B0640')]
def pid(n):
 if n=='shared-clevis':return 'engine.brakes.hydraulic_booster_clevis'
 if n=='shared-booster-nut':return 'engine.brakes.hydraulic_booster_firewall_nut'
 return 'engine.controls.pedal_'+n.replace('-','_')
p=P/'parts.json';reg=json.loads(p.read_text());new=[]
for n,ru,en,ref in rows:
 asset='public/parts/raum-5efe/pedal-'+n+'.glb';assert (P.parent.parent/asset).is_file(),asset
 note=cert+(' Детали фиксатора иллюстрируют общий принцип защёлки, не подтверждённую конструкцию.' if n.startswith('parking-pawl') or n=='parking-ratchet' else '')
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant='Toyota Raum EXZ10 2000 2WD RHD АКПП; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres; X lateral, Y up, Z forward or native hardware frame',sources=src,geometryCertainty=note,minimumTriangles=48))
reg['parts']=[x for x in reg['parts'] if not x['id'].startswith('engine.controls.pedal_')]+new;p.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
def mm(v):return [round(x/1000,9) for x in v]
def g(id,title):return dict(id=id,title=title,instances=[])
def put(g,id,n,pos=(0,0,0),rot=(0,0,0),e=(0,65,0),visible=True):
 g['instances'].append(dict(id=id,partId=pid(n),position=mm(pos),rotation=[round(x,9) for x in rot],explode=mm(e),_visible=visible))
def xrot(d):
 norm=sqrt(sum(x*x for x in d));d=[x/norm for x in d];return (0,atan2(-d[2],d[0]),asin(max(-1,min(1,d[1]))))
def assembly(id,title,sub,groups,extra=''):
 vis=[i['id'] for q in groups for i in q['instances'] if i.pop('_visible')]
 return dict(id=id,title=title,subtitle=sub,group='controls',description=cert+extra,sources=src,direction=[1.4,.8,1.5],groups=groups,initialVisible=vis)
# Brake pedal pivot world (.430,.470,-.682); clevis pin world (.430,.380,-.682).
bracket=g('support','Опора педали, болты и гайка')
put(bracket,'support','brake-support',e=(-100,75,30))
for j,x in enumerate((-27,27),1):put(bracket,'support-bolt-'+str(j),'support-bolt',(x,27,13),e=(x*2,108,35))
put(bracket,'support-nut','support-nut',(27,18,13),e=(55,125,35))
lever=g('pedal','Рычаг, резиновая накладка и упоры')
put(lever,'arm','brake-arm',e=(75,-15,0))
put(lever,'pad','brake-pad',(0,-272.3,-113.9),(-.55,0,0),(105,-55,-30))
for j,(name,y,z) in enumerate([('stop-cushion-one',15,-44),('stop-cushion-two',-8,-125)],1):put(lever,'cushion-'+str(j),name,(0,z,-y),(0,0,0) if j==1 else (0,pi,0),(25,-40,52))
pivot=g('pivot','Ось, втулки, распорка, шайба и гайка')
for j,x in enumerate((-8.5,8.5),1):put(pivot,'bush-'+str(j),'brake-pivot-bush',(x,0,0),(0,0,0) if x<0 else (0,pi,0),(x*9,25,0),False)
put(pivot,'collar','brake-pivot-collar',e=(0,135,0),visible=False)
put(pivot,'pivot-bolt','brake-pivot-bolt',(23,0,0),(0,0,-pi/2),(165,20,0))
put(pivot,'washer','brake-pivot-washer',(22,0,0),(0,0,-pi/2),(112,10,0))
put(pivot,'nut','brake-pivot-nut',(-24.8,0,0),(0,0,-pi/2),(-155,15,0))
link=g('clevis','Шток усилителя, палец вилки, шплинт и возвратная пружина')
put(link,'clevis-context','shared-clevis',(0,-90,9),(0,-pi/2,0),(-65,-20,75))
put(link,'clevis-pin','clevis-pin',(0,-90,0),e=(130,-40,30))
put(link,'clevis-clip','clevis-clip',(-13,-90,0),(pi/2,pi,0),(-120,-40,35))
put(link,'return-spring','brake-return-spring',(7,-7.5,23.5),xrot((0,35,31)),(65,60,75))
sw=g('switches','Выключатель стоп-сигнала, датчик перемещения и крепёж')
put(sw,'stop-switch','stop-switch',(0,-44,-45),(0,0,0),(125,0,40))
put(sw,'switch-nut','stop-switch-nut',(0,-44,-38.5),(pi/2,0,0),(145,10,35))
put(sw,'stroke-sensor','stroke-sensor',(34,-24,-20),e=(145,90,10))
put(sw,'stroke-arm','stroke-sensor-arm',(20.5,-24,-20),e=(110,80,40))
for j,z in enumerate((-40,-8),1):put(sw,'stroke-screw-'+str(j),'stroke-sensor-bolt',(36,z,-20),(0,0,-pi/2),(155,z*3,35))
brake=assembly('brake_pedal','Педаль тормоза Toyota Raum EXZ10','Кронштейн · рычаг · втулки · ось · возвратная пружина · датчики',[bracket,lever,pivot,link,sw],' Вилка усилителя уже создана в тормозной системе; в общей машине повторно не дублируется.')
pg=g('parking-support','Кронштейн ножной стояночной педали и крепление')
put(pg,'bracket','parking-bracket',e=(-95,55,25))
for j,(x,z) in enumerate([(-26,-38),(26,-38),(0,35)],1):put(pg,'mount-nut-'+str(j),'shared-booster-nut',(x,z,36.4),(pi/2,0,0),(x*2,60,65))
for j,x in enumerate((-24,24),1):put(pg,'upper-bolt-'+str(j),'parking-mount-bolt',(x,46,25),e=(x*3,115,30))
pa=g('parking-lever','Рычаг, накладка и ось')
put(pa,'arm','parking-arm',e=(65,-10,-15))
put(pa,'pad','parking-pad',(0,-240.1,-76.5),(-.48,0,0),(90,-42,-20))
for j,x in enumerate((-7,7),1):put(pa,'bush-'+str(j),'parking-pivot-bush',(x,0,0),(0,0,0) if x<0 else (0,pi,0),(x*11,40,0),False)
put(pa,'pivot-bolt','parking-pivot-bolt',(21,0,0),(0,0,-pi/2),(135,25,0))
put(pa,'pivot-nut','brake-pivot-nut',(-22.8,0,0),(0,0,-pi/2),(-130,20,0))
pm=g('parking-ratchet','Фиксатор и пружины (условный принцип работы)')
put(pm,'ratchet','parking-ratchet',(10,0,0),e=(90,55,0))
put(pm,'pawl','parking-pawl',(9,20,21),e=(100,65,30))
put(pm,'pawl-pin','parking-pawl-pin',(0,20,23),e=(-125,70,25))
put(pm,'pawl-spring','parking-pawl-spring',(24,24,5),xrot((0,3,18)),(95,125,55))
put(pm,'return-spring','parking-return-spring',(-27,-2.5,11),xrot((0,45,32)),(-50,100,65))
put(pm,'damper','parking-spring-damper',(-27,-2.5,11),xrot((0,45,32)),(-70,125,85))
put(pm,'stop','parking-stop',(0,-39,36),(0,pi,0),(25,-10,80))
put(pm,'switch','parking-switch',(29,-19,25),(0,0,0),(100,-15,75))
park=assembly('parking_brake_pedal','Ножная педаль стояночного тормоза Toyota Raum','Кронштейн · педаль · храповой сектор · пружины · контрольный выключатель',[pg,pa,pm],' Форма храпового сектора и собачки — общая иллюстрация фиксатора, не подтверждённая заводская деталировка. Тросы добавляются отдельно.')
ac=g('accelerator','Педальный рычаг акселератора и крепление')
put(ac,'rod','accelerator-rod',e=(75,-25,-20))
put(ac,'support','accelerator-support',e=(-70,55,20))
put(ac,'pivot-pin','accelerator-pivot-pin',e=(92,28,0))
put(ac,'return','accelerator-return-spring',e=(65,60,15))
put(ac,'clip','accelerator-clip',(-17,0,0),e=(-94,40,0))
for j,z in enumerate((-16,16),1):put(ac,'support-bolt-'+str(j),'accelerator-mount-bolt',(0,z,23),(-pi/2,0,0),(45,z*2,60))
acc=assembly('accelerator_pedal','Педаль акселератора Toyota Raum EXZ10','Рычаг и накладка · опора · ось · пружина · кольцо',[ac],' Трос акселератора к дросселю добавляется отдельно.')
ORIG={'brake':(.430,.470,-.682),'parking':(.270,.420,-.690),'accelerator':(.560,.360,-.660)}
goods=[];vis=[];sections=[]
for pref,a in [('brake',brake),('parking',park),('accelerator',acc)]:
 sec=dict(id=pref,title=a['title'],sourceAssembly=a['id'],groupIds=[]);sections.append(sec)
 for group in a['groups']:
  q=dict(id=pref+'__'+group['id'],title=group['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in group['instances']:
   uid=pref+'/'+i['id'];q['instances'].append({**i,'id':uid,'position':[round(a+b,9) for a,b in zip(i['position'],ORIG[pref])],'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':[.16 if pref=='accelerator' else -.16,.14,-.28]})
   if i['id'] in a['initialVisible']:vis.append(uid)
  goods.append(q)
unit=dict(id='pedal_controls',title='Педали Toyota Raum EXZ10 — правый руль',subtitle='Рабочий тормоз · ножной стояночный тормоз · акселератор · датчики',group='controls',description=cert+' Педаль рабочего тормоза совмещена с ранее созданной вилкой штока вакуумного усилителя. Кузовная панель, тросы и окончательные крепления добавляются отдельно.',sources=src,direction=[1.25,.65,1.45],groups=goods,sections=sections,initialVisible=vis)
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ad['assemblies']=[a for a in ad['assemblies'] if a['id'] not in (brake['id'],park['id'],acc['id'],unit['id'])]+[brake,park,acc,unit];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems')
prefix='pedals';car['groups']=[q for q in car['groups'] if not q['id'].startswith(prefix+'-')];car['sections']=[q for q in car['sections'] if not q['id'].startswith(prefix+'-')];car['initialVisible']=[x for x in car['initialVisible'] if not x.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
old={i['id']:i for g in car['groups'] for i in g['instances']}
target='bay-hydraulics/booster/clevis'
for sec in sections:
 q={**sec,'id':prefix+'-'+sec['id'],'groupIds':[prefix+'-'+i for i in sec['groupIds']]}
 if sec['id']=='brake':q['sharedInstanceIds']=[target]
 car['sections'].append(q)
for group in goods:
 q=dict(id=prefix+'-'+group['id'],title=group['title'],instances=[])
 for i in group['instances']:
  uid=prefix+'/'+i['id']
  if i['id']=='brake/clevis-context':
   t=old[target];assert i['position']==t['position'] and i['rotation']==t['rotation'];car['physicalAliases'][uid]=target;continue
  q['instances'].append({**i,'id':uid})
  if i['id'] in vis:car['initialVisible'].append(uid)
 if q['instances']:car['groups'].append(q)
car['sources']=list(dict.fromkeys(car['sources']+src));warn=' Добавлены три педальных узла праворульной машины, положение под будущим щитом и крепления оценочные; тросы и кузовная панель пока отсутствуют.'
if warn not in car['description']:car['description']+=warn
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for a in (brake,park,acc,unit,car):
 ii=[i for g in a['groups'] for i in g['instances']];print(a['id'],len(ii),len({i['partId'] for i in ii}),len(a['initialVisible']),len(a.get('sections',[])),len(a.get('physicalAliases',{})))
