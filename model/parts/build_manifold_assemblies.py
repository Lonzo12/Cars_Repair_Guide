"""Original educational 5E-FE manifold, throttle, ISC and injection parts.

EXZ10 early variant confirmed by EPC 170708A/220292B; physical subparts of
kits use kit reference, but aren't asserted separately orderable.
"""
import json,math
from pathlib import Path
P=Path(__file__).resolve().parent
X='https://xparts.kbsr.co.jp/chassis/EXZ10/manifold-05-1997-9705-5efe-exz10'
M='https://partsouq.com/en/catalog/toyota/diagram/JP/1997/RAUM/EXZ10-AHSXK/catalog/146110/category/1/diagram/1701/illustration/170708A'
F='https://xparts.kbsr.co.jp/chassis/EXZ10/fuel-injection-system-05-1997-9705'
T='https://toyotaepc.com/toyota/raum/JP/fuel-injection-system?model_dir=146110'
EL='https://xparts.kbsr.co.jp/chassis/EXZ10/electronic-fuel-injection-system-05-1997-9705'
PHOTO='https://autoparts.beforward.jp/detail/Engine---Components/Engines/PA01605806/'
PHOTO2='https://evomotus.ru/dvigatel-na-5e-fe-toyota-raum-exz10-toyota-raum/'
rows=[
 ('intake-casting','air','Впускной коллектор','Intake manifold','17101-11380',X,''),
 ('intake-gasket','air','Прокладка впускного коллектора','Intake manifold to head gasket','17177-11070',X,''),
 ('manifold-stay','air','Распорка впускного коллектора','Intake manifold stay','17118-11290',X,''),
 ('surge-stay','air','Распорка ресивера впуска','Intake surge tank stay','17125-11060',X,''),
 ('exhaust-support','exhaust','Кронштейн выпускного коллектора','Exhaust manifold support bracket','25591-11080',X,'1997-05–2002-04 EXZ10'),
 ('exhaust-casting','exhaust','Выпускной коллектор','Exhaust manifold','17141-11300',X,'1997-05–2002-04 EXZ10'),
 ('exhaust-gasket','exhaust','Прокладка выпускного коллектора','Exhaust manifold to head gasket','17173-11050',X,''),
 ('heat-shield','exhaust','Теплозащитный экран выпускного коллектора','Exhaust manifold heat shield','17167-11310',X,'1997-05–2002-04 EXZ10'),
 ('head-stud-eight','air','Шпилька впускного коллектора','Intake manifold head stud','92132-60825',X,''),
 ('head-stud-ten','exhaust','Шпилька выпускного коллектора','Exhaust manifold head stud','90116-10196',X,''),
 ('head-nut-ten','exhaust','Гайка выпускного коллектора','Exhaust manifold head nut','90179-10096',X,''),
 ('stay-bolt','air','Болт кронштейна коллектора','Manifold support mounting bolt',None,X,''),
 ('shield-bolt','exhaust','Болт теплозащитного экрана','Heat shield mounting bolt',None,X,''),
 ('throttle-housing','air','Корпус дроссельного узла','Throttle body housing','22210-11600',F,'часть узла, до 04/2002 EXZ10'),
 ('throttle-gasket','air','Прокладка дроссельного узла','Throttle body gasket','22271-11030',F,''),
 ('butterfly-plate','air','Дроссельная заслонка','Throttle butterfly plate','22210-11600',F,'часть узла'),
 ('butterfly-shaft','air','Вал дроссельной заслонки','Throttle butterfly shaft','22210-11600',F,'часть узла'),
 ('butterfly-screw','air','Винт крепления дроссельной заслонки','Throttle plate screw',None,F,''),
 ('throttle-cam','air','Сектор троса дроссельной заслонки','Throttle cable cam','22210-11600',F,'часть узла'),
 ('throttle-return-spring','air','Возвратная пружина дросселя','Throttle torsion return spring','22210-11600',F,'часть узла'),
 ('throttle-shaft-washer','air','Шайба вала дросселя','Throttle shaft washer',None,F,''),
 ('throttle-shaft-nut','air','Гайка вала дросселя','Throttle shaft nut',None,F,''),
 ('throttle-mount-stud','air','Шпилька крепления дроссельного узла','Throttle body mounting stud','90126-08015',F,''),
 ('throttle-mount-bolt','air','Болт крепления дроссельного узла','Throttle body mounting bolt',None,F,''),
 ('throttle-tps','air','Датчик положения дроссельной заслонки','Throttle position sensor housing','89452-20130',EL,'корпус узла датчика'),
 ('throttle-tps-rotor','air','Ротор датчика положения дросселя','Throttle position sensor rotor','89452-20130',EL,'физическая часть датчика'),
 ('tps-screw','air','Винт датчика положения дросселя','Throttle sensor mounting screw',None,EL,''),
 ('isc-housing','air','Корпус клапана холостого хода','Idle speed control valve housing','22270-11020',F,'часть узла'),
 ('isc-gasket','air','Прокладка клапана холостого хода','Throttle body cover gasket','22215-74400',F,''),
 ('isc-pintle','air','Плунжер клапана холостого хода','Idle speed control valve pintle','22270-11020',F,'визуальная физическая часть узла'),
 ('isc-coil','air','Катушка клапана холостого хода','Idle speed control solenoid coil','22270-11020',F,'часть узла'),
 ('isc-cover','air','Крышка и разъём клапана холостого хода','Idle speed control actuator cover','22270-11020',F,'часть узла'),
 ('isc-screw','air','Винт клапана холостого хода','Idle speed control mounting screw','21821-25180',F,''),
 ('fuel-rail','fuel','Топливная рампа','Fuel delivery rail','23814-11030',F,''),
 ('injector-body','fuel','Топливная форсунка','Fuel injector','23209-11130',F,''),
 ('injector-oring','fuel','Верхнее кольцо форсунки','Fuel injector O-ring','90301-07024',F,''),
 ('injector-insulator','fuel','Нижний уплотнительный изолятор форсунки','Injector vibration insulator','23291-41010',F,''),
 ('fuel-rail-spacer','fuel','Проставка топливной рампы','Fuel delivery pipe spacer','23891-11020',F,''),
 ('fuel-rail-bolt','fuel','Болт крепления топливной рампы','Fuel rail mounting bolt','90119-08145',F,''),
 ('fuel-regulator','fuel','Регулятор давления топлива','Fuel pressure regulator shell','23280-11040',F,'корпус узла'),
 ('fuel-regulator-diaphragm','fuel','Мембрана регулятора давления топлива','Fuel pressure regulator diaphragm','23280-11040',F,'часть узла'),
 ('fuel-damper','fuel','Демпфер пульсаций топлива','Fuel pressure pulsation damper','23207-46010',F,'вариант до уточнения номера кузова'),
]
def pid(s):
 row=next((r for r in rows if r[0]==s),None)
 return 'engine.'+row[1]+'.manifold_'+s.replace('-','_') if row else s
p=P/'parts.json';m=json.loads(p.read_text());new=[]
for name,category,ru,en,oem,source,detail in rows:
 variant='EXZ10 5E-FE; визуальная реконструкция'+('; '+detail if detail else '')
 if oem is None:variant+='; точный отдельный номер не подтверждён'
 sources=[source]+([M,PHOTO,PHOTO2] if source==X else [T,PHOTO])
 v=dict(id=pid(name),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/manifold-'+name+'.glb',variant=variant,oemReference=oem,dimensionsMm=None,origin='local visual datum; glTF Y-up, metres',sources=sources,geometryCertainty='Original educational geometry based on EPC and EXZ10 visual reference. Port alignment based on the project head model, dimensions/routing, internals, fastener sizes, electrical details and material estimates, not factory CAD or a repair, flow, fuel pressure or electrical specification.')
 if name=='throttle-cam':v['geometryCertainty']+=' The separate secondary cable anchor is an unmeasured illustrative addition.'
 if name=='butterfly-plate':v['minimumTriangles']=130
 new.append(v)
assert all((P.parent.parent/v['asset']).is_file() for v in new)
m['parts']=[v for v in m['parts'] if v['id'] not in {i['id'] for i in new}]+new
p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
known={v['id'] for v in m['parts']}
pi=math.pi
def groups():
 gs=[]
 def g(id,title):
  v={'id':id,'title':title,'instances':[]};gs.append(v);return v['instances']
 def i(g,part,pos,exp,id=None,r=(0,0,0),label=None):
  def conv(t):return [round(t[0]/1000,8),round(t[2]/1000,8),round(-t[1]/1000,8)]
  part=pid(part);assert part in known,(part,id)
  v=dict(id=id or part.split('.')[-1],partId=part,position=conv(pos),rotation=r,explode=conv(exp))
  if label:v['nameRu']=label
  g.append(v)
 return gs,g,i
# Intake assembly: datum at cylinder head port surface, +Y Blender toward inlet,
# +Z up. Throttle flange at X=-153, local body extends to negative X.
gs,g,i=groups()
body=g('manifold','Четыре канала, ресивер и прокладка')
i(body,'intake-casting',[0,0,0],[0,90,25],'casting')
i(body,'intake-gasket',[0,0,0],[0,40,0],'gasket')
# EPC lists 3 intake studs, 6 exhaust studs. Remaining visual mount apertures
# show bolts or are left unused; exact hole locations are illustrative.
mounts=[x+d for x in [-132,-44,44,132] for d in [-25,25]]
for n,x in enumerate(mounts,1):
 if n in [1,4,8]:
  i(body,'head-stud-eight',[x,6,0],[x*.15,75,0],f'intake_stud_{n}',(pi/2,0,0))
  i(body,'engine.cooling.pump_nut',[x,14,0],[x*.15,135,0],f'intake_nut_{n}',(pi/2,0,0),'Гайка крепления впускного коллектора')
 else:i(body,'stay-bolt',[x,9,0],[x*.15,120,0],f'intake_bolt_{n}',(pi/2,0,0))
st=g('stays','Распорки и крепёж')
i(st,'manifold-stay',[110,94,9],[65,100,-95],'manifold-stay',(-.31,0,0))
i(st,'surge-stay',[-105,106,70],[-75,110,-65],'surge-stay',(-.3,0,0))
for n,(x,y,z) in enumerate([(110,94,-39),(110,94,57),(-105,106,35),(-105,106,105)],1):i(st,'stay-bolt',[x,y,z],[x*.7,145,-10],f'stay_bolt_{n}',(pi/2,0,0))
intake=dict(id='intake_manifold',title='Впускной коллектор 5E-FE',subtitle='Четыре полых канала · ресивер · прокладка и крепёж',group='air',description='Оригинальная визуальная реконструкция литого коллектора со всеми четырьмя проходными каналами и открытым ресивером, прокладкой, распорками и повторными крепёжными деталями. Порты согласованы с учебной моделью головки блока, а не с заводским чертежом. Вид по EPC и фотографиям снятого двигателя; форма каналов, литьё, размеры, посадки и число остальных креплений оценочные. Дроссель и рампа представлены отдельными сборками.',sources=[X,M,PHOTO,PHOTO2],direction=[1.2,.85,-1.65],groups=gs)
gs,g,i=groups()
ex=g('casting','Выпускные каналы и прокладка')
i(ex,'exhaust-casting',[0,0,0],[0,-100,-10],'casting')
i(ex,'exhaust-gasket',[0,0,0],[0,-42,0],'gasket')
for n,x in enumerate(mounts,1):
 if n not in [3,6]:
  i(ex,'head-stud-ten',[x,-7,0],[x*.13,-80,5],f'exhaust_stud_{n}',(-pi/2,0,0))
  i(ex,'head-nut-ten',[x,-18,0],[x*.13,-135,5],f'exhaust_nut_{n}',(-pi/2,0,0))
heat=g('shield','Тепловой экран и крепления')
i(heat,'heat-shield',[0,-155,-42],[0,-190,20],'heat-shield')
for n,(x,z) in enumerate([(-130,43),(130,43),(-47,-54),(47,-54)],1):
 i(heat,'shield-bolt',[x,-157,z-42],[x*.12,-240,z*.1],f'shield_bolt_{n}',(-pi/2,0,0))
st=g('support','Опора коллектора и крепления')
i(st,'exhaust-support',[25,-94,-110],[90,-75,-80],'exhaust-support',(.35,0,0))
for n,z in enumerate([-151,-69],1):i(st,'stay-bolt',[25,-99,z],[115,-95,-90],f'exhaust_support_bolt_{n}',(-pi/2,0,0))
exhaust=dict(id='exhaust_manifold',title='Выпускной коллектор 5E-FE',subtitle='Четыре канала · коллектор · теплозащита',group='exhaust',description='Оригинальная визуальная реконструкция выпускного коллектора с четырьмя полыми каналами и выпускным фланцем, отдельным теплозащитным экраном с вентиляционными отверстиями, прокладкой, кронштейном и крепежом. Артикул 17141-11300 и экран 17167-11310 относятся к EXZ10 до 04/2002. Посадки и размеры визуальные; не заводской чертёж, не температурный или газодинамический расчёт и не регламент ремонта.',sources=[X,M,PHOTO],direction=[1.3,.7,1.5],groups=gs)
gs,g,i=groups()
h=g('housing','Корпус и крепёж')
i(h,'throttle-housing',[0,0,0],[0,0,0],'housing')
i(h,'throttle-gasket',[1,0,0],[54,0,0],'gasket')
for n,(y,z) in enumerate([(y,z) for y in [-30,30] for z in [-30,30]],1):
 if n in [1,4]:
  i(h,'throttle-mount-stud',[0,y,z],[55,y*.7,z*.7],f'throttle_stud_{n}',(0,0,-pi/2))
  i(h,'engine.cooling.pump_nut',[-8,y,z],[-68,y*.7,z*.7],f'throttle_nut_{n}',(0,0,pi/2),'Гайка дроссельного узла')
 else:i(h,'throttle-mount-bolt',[-8,y,z],[-74,y*.7,z*.7],f'throttle_bolt_{n}',(0,0,pi/2))
val=g('butterfly','Заслонка, вал, трос и пружина')
i(val,'butterfly-plate',[-33,0,0],[-70,0,0],'butterfly-plate')
i(val,'butterfly-shaft',[-33,0,0],[0,0,92],'butterfly-shaft')
for n,z in enumerate([-11.4,11.4],1):i(val,'butterfly-screw',[-31,0,z],[-78,0,z*.6],f'plate_screw_{n}',(0,0,-pi/2))
i(val,'throttle-cam',[-33,0,43],[0,0,115],'cam')
i(val,'throttle-return-spring',[-33,0,33],[0,24,83],'spring')
i(val,'throttle-shaft-washer',[-33,0,54],[0,0,147],'shaft-washer')
i(val,'throttle-shaft-nut',[-33,0,55],[0,0,171],'shaft-nut')
tps=g('sensor','Датчик положения дросселя')
i(tps,'throttle-tps',[-33,0,-44],[0,0,-116],'TPS',(pi,0,0))
i(tps,'throttle-tps-rotor',[-33,0,-45],[0,15,-82],'TPS-rotor',(pi,0,0))
for n,x in enumerate([-50,-16],1):i(tps,'tps-screw',[x,0,-56],[0,0,-145],f'TPS_screw_{n}',(pi,0,0))
isc=g('isc','Клапан холостого хода')
i(isc,'isc-gasket',[-28,0,-39],[12,48,-48],'isc-gasket')
i(isc,'isc-housing',[-28,0,-40],[15,55,-83],'isc-housing')
i(isc,'isc-pintle',[-28,0,-54],[15,80,-101],'isc-pintle',(pi,0,0))
i(isc,'isc-coil',[-28,0,-59],[15,98,-130],'isc-coil',(pi,0,0))
i(isc,'isc-cover',[-28,0,-70],[15,115,-159],'isc-cover')
for n,(x,y) in enumerate([(x,y) for x in [-46,-10] for y in [-21,21]],1):
 i(isc,'isc-screw',[x,y,-61],[16,y*.8+55,-160],f'isc_screw_{n}',(pi,0,0))
throttle=dict(id='throttle_body',title='Дроссельный узел 5E-FE',subtitle='Заслонка · привод · датчик положения · клапан холостого хода',group='air',description='Открытый проход дросселя с отдельной латунной заслонкой, валом, винтами, тросовым сектором, возвратной пружиной, крепежом, датчиком положения и компонентами клапана холостого хода. Узел 22210-11600 до 04/2002 EXZ10; состав и форма внутренних механизмов оценочные. Не задаёт углы установки, электрические параметры, регулировку или допуски.',sources=[F,T,EL,PHOTO],direction=[-1.6,.75,1.1],groups=gs)
gs,g,i=groups()
r=g('delivery','Топливная рампа, проставки и крепёж')
i(r,'fuel-rail',[0,0,0],[0,0,52],'rail')
for n,x in enumerate([-115,115],1):
 i(r,'fuel-rail-spacer',[x,26,-7],[0,0,-28],f'spacer_{n}')
 i(r,'fuel-rail-bolt',[x,26,3],[0,0,75],f'rail_bolt_{n}')
inject=g('injectors','Четыре форсунки и уплотнения')
for n,x in enumerate([-132,-44,44,132],1):
 i(inject,'injector-body',[x,0,-41],[x*.16,0,-100],f'injector_{n}')
 i(inject,'injector-oring',[x,0,-17],[x*.16,15,-35],f'injector_oring_{n}')
 i(inject,'injector-insulator',[x,0,-68],[x*.16,0,-135],f'injector_insulator_{n}')
pressure=g('pressure','Регулятор и демпфер пульсаций')
i(pressure,'fuel-regulator',[153,0,0],[140,0,0],'regulator',(0,0,-pi/2))
i(pressure,'fuel-regulator-diaphragm',[162,0,0],[190,0,0],'regulator-diaphragm',(0,0,-pi/2))
i(pressure,'fuel-damper',[-171.2,0,0],[-140,0,0],'damper',(0,0,pi/2))
fuel=dict(id='fuel_delivery',title='Топливная рампа и форсунки 5E-FE',subtitle='Четыре форсунки · уплотнения · регулятор и демпфер',group='fuel',description='Визуальная учебная реконструкция рампы, четырёх одинаковых форсунок, отдельных колец, изоляторов, проставок, крепежа, регулятора давления и демпфера пульсаций. Внутренние детали и проходы, размеры, посадки и исполнение оценочные. Не спецификация давления, производительности или обслуживания топливной системы.',sources=[F,T,PHOTO],direction=[1.1,.8,1.7],groups=gs)
am=P/'assemblies.json';m=json.loads(am.read_text());ids={a['id'] for a in [intake,exhaust,throttle,fuel]};m['assemblies']=[a for a in m['assemblies'] if a['id'] not in ids]+[intake,exhaust,throttle,fuel];am.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
for a in (intake,exhaust,throttle,fuel):
 l=[j for g in a['groups'] for j in g['instances']]
 assert len({j['id'] for j in l})==len(l)
 print(a['id'],len(l),'instances',len({j['partId'] for j in l}),'unique')
print(len(new),'new models')
