"""Educational original water pump and thermostat assembly data.

No externally supplied CAD or confirmed VIN. Kit subparts carry kit reference
rather than an invented separate OEM number. Coordinates are visually estimated.
"""
import json,math
from math import cos,sin
from pathlib import Path
P=Path(__file__).resolve().parent
W='https://xparts.kbsr.co.jp/chassis/EXZ10/water-pump-05-1997-9705'
T='https://xparts.kbsr.co.jp/chassis/EXZ10/radiator-water-outlet-05-1997-9705'
M='https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=51'
E='https://ecom.eraspares.com/ec/print.asp?referenza=350119A'
rows=[
 ('pump-coupling','Задний корпус водяного насоса','Water pump rear coupling and volute','16100-19226',W,'отливка насоса в сборе'),
 ('pump-front','Передний корпус водяного насоса','Water pump front bearing casting','16110-19107',W,'отливка узла насоса без муфты'),
 ('pump-gasket','Прокладка корпуса водяного насоса','Water pump body gasket','16124-10013',W,''),
 ('pump-impeller','Крыльчатка водяного насоса','Water pump impeller','16131-10013',W,'число и форма лопастей оценочные'),
 ('pump-shaft','Вал водяного насоса','Water pump shaft','90029-36850',W,'физическая часть подшипника, не отдельная каталожная позиция'),
 ('pump-bearing-race','Наружная обойма подшипника помпы','Water pump outer bearing race','90029-36850',W,'физическая часть подшипника, не отдельная каталожная позиция'),
 ('pump-bearing-inner','Внутренняя обойма подшипника помпы','Water pump inner bearing race','90029-36850',W,'физическая часть подшипника, не отдельная каталожная позиция'),
 ('pump-bearing-ball','Шарик подшипника помпы','Water pump bearing ball','90029-36850',W,'физическая часть подшипника, число шариков условное'),
 ('pump-bearing-seal','Защитное кольцо подшипника помпы','Water pump bearing sealing ring','90029-36850',W,'физическая часть подшипника'),
 ('pump-seal-ceramic','Керамическое кольцо уплотнения помпы','Water pump ceramic seal seat','16104-46060',W,'физическая часть комплекта уплотнения'),
 ('pump-seal-carbon','Графитовое кольцо уплотнения помпы','Water pump carbon seal runner','16104-46060',W,'физическая часть комплекта уплотнения'),
 ('pump-seal-cup','Эластичная манжета уплотнения помпы','Water pump mechanical seal cup','16104-46060',W,'физическая часть комплекта уплотнения'),
 ('pump-seal-spring','Пружина торцевого уплотнения помпы','Water pump mechanical seal spring','16104-46060',W,'физическая часть комплекта уплотнения'),
 ('pump-hub','Ступица шкива водяного насоса','Water pump pulley hub','16110-19107',W,'физическая часть узла, отдельный артикул не утверждается'),
 ('pump-pulley','Шкив водяного насоса','Water pump pulley','16173-10013',W,''),
 ('pump-stud','Шпилька водяного насоса','Water pump stud','90116-08199',W,'визуальный вариант крепления'),
 ('pump-mount-bolt','Болт крепления корпуса помпы','Water pump body mounting bolt',None,W,'точный вариант крепежа не подтверждён'),
 ('pump-cover-bolt','Болт переднего корпуса помпы','Water pump cover bolt',None,W,'точный вариант крепежа не подтверждён'),
 ('pump-nut','Гайка шкива водяного насоса','Water pump pulley nut','90179-08054',W,''),
 ('thermostat-housing','Корпус термостата','Thermostat housing','16333-11121',T,''),
 ('thermostat-inlet','Входной патрубок термостата','Water inlet','16321-11011',T,''),
 ('thermostat-gasket','Прокладка крышки термостата','Thermostat housing gasket','16325-63011',T,''),
 ('thermostat-frame','Рамка термостата','Thermostat frame and bridge','90916-03046',T,'физическая часть узла; 48 мм номинальный наружный диаметр фланца аналога ERA 350119A'),
 ('thermostat-poppet','Тарелка клапана термостата','Thermostat valve poppet','90916-03046',T,'физическая часть узла'),
 ('thermostat-wax-capsule','Восковой термоэлемент','Thermostat wax capsule','90916-03046',T,'физическая часть узла'),
 ('thermostat-pin','Шток термостата','Thermostat actuator pin','90916-03046',T,'физическая часть узла'),
 ('thermostat-spring','Возвратная пружина термостата','Thermostat return spring','90916-03046',T,'физическая часть узла'),
 ('thermostat-seal','Уплотнение фланца термостата','Thermostat perimeter seal',None,T,'точный отдельный артикул не подтверждён'),
 ('thermostat-bolt','Болт крышки термостата','Thermostat cover bolt',None,T,'точный вариант крепежа не подтверждён'),
 ('inlet-pipe','Входная трубка охлаждающей жидкости','Coolant inlet pipe','16322-11162',T,'форма изгибов и крепёжного уха условные'),
 ('inlet-pipe-oring','Уплотнительное кольцо входной трубки','Coolant inlet pipe O-ring','96761-35028',T,''),
 ('inlet-pipe-bolt','Болт крепления входной трубки','Coolant inlet pipe bolt',None,T,'точный вариант крепежа не подтверждён'),
 ('bypass-hose','Перепускной шланг охлаждения','Coolant bypass hose','99555-00200',T,'трасса условная; не смонтирован в двигателе'),
 ('bypass-clamp','Пружинный хомут перепускного шланга','Coolant bypass hose spring clamp','90467-11009',T,''),
 ('inlet-pipe-clamp','Хомут патрубка охлаждения','Coolant inlet hose spring clamp',None,T,'точный вариант не подтверждён'),
]
def pid(s):return 'engine.cooling.'+s.replace('-','_')
path=P/'parts.json';m=json.loads(path.read_text());parts=[]
for name,ru,en,oem,source,detail in rows:
 variant='EXZ10 5E-FE; визуальная реконструкция'+('; '+detail if detail else '')
 source_list=[source,M]
 dims=None
 if name=='thermostat-frame':
  source_list.append(E);dims={'equivalentNominalFlangeDiameter':48}
 parts.append(dict(id=pid(name),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/cooling-'+name+'.glb',variant=variant,oemReference=oem,dimensionsMm=dims,origin='local datum; glTF Y-up, metres',sources=source_list,geometryCertainty='Original educational geometry. Only thermostat reference equivalent flange diameter sourced; other dimensions, vane/ball counts, material choices, routing, flange patterns, mating positions and fasteners illustrative. No hydraulic, thermal or repair specification.'))
# Inspect the real vane face first, not the back of the impeller.
for p in parts:
 if p['id']==pid('pump-impeller'):p['viewDirection']=[-1.6,.8,1.1]
 if p['id']==pid('pump-coupling'):p['viewDirection']=[1.8,.7,1.2]
assert all((P.parent.parent/p['asset']).is_file() for p in parts)
m['parts']=[p for p in m['parts'] if p['id'] not in {item['id'] for item in parts}]+parts
path.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
def newgroups():
 gs=[]
 def g(id,title):
  v=dict(id=id,title=title,instances=[]);gs.append(v);return v['instances']
 def i(group,part,pos,exp,id=None,r=(0,0,0)):
  # native millimetres, in Blender basis converted to glTF Y-up
  def conv(v):return [round(v[0]/1000,8),round(v[2]/1000,8),round(-v[1]/1000,8)]
  group.append(dict(id=id or part,partId=pid(part),position=conv(pos),rotation=r,explode=conv(exp)))
 return gs,g,i
pi=math.pi
# Pump on one shaft axis. Interior parts share exact visual axis.
gs,g,i=newgroups()
body=g('castings','Корпуса, камера и прокладка')
i(body,'pump-coupling',[0,0,0],[-115,0,0])
i(body,'pump-gasket',[-.2,0,0],[-66,0,0])
i(body,'pump-front',[0,0,0],[60,0,0])
mounts=[(-48,-25),(-47,30),(12,47),(48,15),(35,-38)]
for n,(y,z) in enumerate(mounts,1):
 i(body,'pump-cover-bolt',[6.6,y,z],[105,y*.55,z*.55],f'front_bolt_{n}',(0,0,-pi/2))
for n,(y,z) in enumerate(mounts[:3],1):
 i(body,'pump-mount-bolt',[-40,y,z],[-151,y*.55,z*.55],f'body_bolt_{n}',(0,0,pi/2))
rot=g('rotor','Крыльчатка и вал')
i(rot,'pump-impeller',[-18,0,0],[-77,0,0])
i(rot,'pump-shaft',[0,0,0],[165,0,0])
seal=g('seal','Торцевое уплотнение')
i(seal,'pump-seal-cup',[-6,0,0],[-40,42,0])
i(seal,'pump-seal-ceramic',[-3,0,0],[-18,42,0])
i(seal,'pump-seal-carbon',[-12,0,0],[-68,42,0])
i(seal,'pump-seal-spring',[-20,0,0],[-88,42,0])
bearing=g('bearing','Валовый подшипник — обоймы и шарики')
i(bearing,'pump-bearing-race',[7,0,0],[100,-50,0])
i(bearing,'pump-bearing-inner',[7,0,0],[100,-85,0])
for row,x in enumerate([15,27],1):
 for n in range(10):
  a=n*math.tau/10; y,z=11.35*cos(a),11.35*sin(a)
  i(bearing,'pump-bearing-ball',[x,y,z],[100,-65+16*cos(a),16*sin(a)],f'bearing_ball_{row}_{n+1}')
for n,x in enumerate([8,34],1):i(bearing,'pump-bearing-seal',[x,0,0],[80+n*28,-50,0],f'bearing_seal_{n}')
drive=g('pulley','Ступица, шкив и крепёж')
i(drive,'pump-hub',[53,0,0],[178,0,0])
i(drive,'pump-pulley',[66,0,0],[225,0,0])
for n in range(3):
 a=math.tau*n/3;y,z=21*cos(a),21*sin(a)
 i(drive,'pump-stud',[61,y,z],[195,y*.5,z*.5],f'pulley_stud_{n+1}',(0,0,-pi/2))
 i(drive,'pump-nut',[72,y,z],[255,y*.5,z*.5],f'pulley_nut_{n+1}',(0,0,-pi/2))
pump=dict(id='water_pump',title='Водяной насос 5E-FE',subtitle='Корпус · крыльчатка · вал · торцевое уплотнение',group='cooling',description='Визуальная разборная реконструкция водяного насоса: открытая камера и каналы, отдельные крыльчатка, вал, обоймы и шарики подшипника, торцевое уплотнение, ступица, шкив и крепёж. Компоненты подшипника и уплотнения представлены физически по отдельности, хотя в EPC указаны комплектом. Число лопастей и шариков, размеры и взаимные посадки оценочные. Не заводской CAD, не модель потока и не регламент ремонта.',sources=[W,M],direction=[1.4,.8,1.3],groups=gs)
gs,g,i=newgroups()
housing=g('housing','Корпус, патрубок, прокладка и крепёж')
i(housing,'thermostat-housing',[0,0,0],[-70,0,0])
i(housing,'thermostat-inlet',[0,0,0],[105,0,0])
i(housing,'thermostat-gasket',[-.5,0,0],[64,0,0])
for n,y in enumerate([-33,33],1):i(housing,'thermostat-bolt',[7,y,0],[135,y*.7,0],f'cover_bolt_{n}',(0,0,-pi/2))
valve=g('valve','Термостат — рамка, клапан, шток и пружина')
i(valve,'thermostat-frame',[-2,0,0],[15,0,0])
i(valve,'thermostat-poppet',[-1,0,0],[40,0,0])
i(valve,'thermostat-wax-capsule',[-5,0,0],[-26,35,0])
i(valve,'thermostat-pin',[0,0,0],[50,35,0])
i(valve,'thermostat-spring',[-27,0,0],[-38,-35,0])
i(valve,'thermostat-seal',[-2,0,0],[68,0,0])
# The separate inlet pipe connects to the rear visual port; its actual
# route across the engine will be revisited at full engine integration.
pipe=g('pipe','Входная трубка и отдельные крепления')
i(pipe,'inlet-pipe',[-36,0,0],[-95,0,0],r=(0,pi,0))
i(pipe,'inlet-pipe-oring',[-38,0,0],[-54,0,0])
i(pipe,'inlet-pipe-bolt',[-125,0,-116],[-105,30,20])
i(pipe,'inlet-pipe-clamp',[-193,0,-94],[-110,0,50],r=(0,pi,0))
thermo=dict(id='thermostat_inlet',title='Термостат и входная трубка 5E-FE',subtitle='Термоэлемент · клапан · пружина · патрубки',group='cooling',description='Визуальная разборная реконструкция корпуса и входного патрубка, рамки, тарелки, воскового термоэлемента, штока и пружины. Номинальный диаметр фланца 48 мм по каталогу аналога ERA 350119A. Трасса входной трубки и взаимные посадки условные. Перепускной шланг и его хомут доступны в каталоге отдельно до общей компоновки охлаждения. Геометрия не моделирует температуру, открытие клапана или давление и не заменяет заводское руководство.',sources=[T,M,E],direction=[1.4,.7,1.1],groups=gs)
path=P/'assemblies.json';m=json.loads(path.read_text());m['assemblies']=[a for a in m['assemblies'] if a['id'] not in ('water_pump','thermostat_inlet')]+[pump,thermo]
path.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
for a in [pump,thermo]:
 instances=[i for g in a['groups'] for i in g['instances']]
 print(a['id'],len(instances),'instances',len({i['partId'] for i in instances}),'unique')
print(len(parts),'new catalog models')
