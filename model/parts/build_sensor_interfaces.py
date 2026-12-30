"""Fit independent sensor parts to earlier illustrative castings/covers.
Only model-to-model placement is claimed; exact Toyota mounting dimensions unmeasured.
"""
from pathlib import Path
import json,math
P=Path(__file__).resolve().parent;pi=math.pi
path=P/'assemblies.json';a=json.loads(path.read_text());by={v['id']:v for v in a['assemblies']}
def m(v):return [round(x/1000,8) for x in v]
def items(q):return [x for g in q['groups'] for x in g['instances']]
bay={i['id']:i for i in items(by['engine_bay'])}
def copy(v,id,off=(0,0,0),exp=None):
 r={k:v[k] for k in ['partId','position','rotation','explode']}
 r['id']=id;r['position']=[round(r['position'][k]+off[k],8) for k in range(3)]
 if exp:r['explode']=exp
 return r
def share(i,id,exp):
 v=copy(bay[i],id,exp=exp);return v
def assembly(id,title,sub,groups,source,extra,group,initial):
 return dict(id=id,title=title,subtitle=sub,group=group,description=source['description']+' '+extra,sources=source['sources'],direction=[1.3,.9,1.45],groups=groups,initialVisible=initial)
def group(id,title,ins):return dict(id=id,title=title,instances=ins)
# Oxygen sensor washer sits on new 184mm high boss. Metal body lower shoulder
# shifted 1.95mm into exact washer top; all related components move together.
oxy=by['oxygen_sensor']
for g in oxy['groups']:
 for v in g['instances']:
  # idempotent: reset from base geometry datum, not last result
  if v['id']=='gasket':continue
  y={'wire-grommet':29,'connector':110}.get(v['id'],0)
  v['position'][1]=round(y/1000-.00195,8)
o=[]
o.append(group('manifold','Тот же выпускной коллектор с открытой посадкой лямбда-зонда',[share('exhaust_manifold/casting','shared-manifold',[0,.12,.22])]))
for g in oxy['groups']:
 o.append(group(g['id'],g['title'],[copy(v,v['id'],(.024,.1851,.225)) for v in g['instances']]))
ov=['shared-manifold','oxygen-body','oxygen-tip','gasket','oxygen-upper-shell','wire-grommet','cable','connector']
oxygen=assembly('oxygen_sensor_interface','Лямбда-зонд на выпускном коллекторе','Реальный проход в учебном коллекторе · датчик · кабель',o,oxy,'Посадка в ранее созданной геометрии коллектора согласована с открытым отверстием и кольцом; маршрут кабеля условный и не заводской. Коллектор переиспользуется из моторного отсека без добавления второго экземпляра.','exhaust',ov)
# PCV valve and grommet sit in a new real cover aperture. Hose has taper and
# physically meets the existing manifold nipple (centre x70 mm, z-198).
pcv=by['crankcase_ventilation']
p=[group('interfaces','Те же крышка ГБЦ и впускной коллектор с посадками',[
 share('engine_core/cylinderhead/engine.oil.head_cover','shared-cover',[.08,.16,0]),
 share('intake_manifold/casting','shared-intake',[0,0,-.18])])]
p.append(group('valve','Клапан PCV и посадочная втулка',[
 copy(v,v['id'],(.160,.389,-.049)) if v['id']!='pcv-grommet' else {**copy(v,v['id']), 'position':[.160,.382,-.049]} for v in pcv['groups'][0]['instances']]))
hose=next(v for v in pcv['groups'][1]['instances'] if v['id']=='hose-two')
clip1=next(v for v in pcv['groups'][1]['instances'] if v['id']=='clip-1')
clip2=next(v for v in pcv['groups'][1]['instances'] if v['id']=='clip-2')
p.append(group('hose','Шланг PCV до имеющегося штуцера впуска',[
 {**copy(hose,'hose-two'), 'position':[.160,.417,-.071]},
 {**copy(clip1,'clip-1'), 'position':[.160,.417,-.073], 'rotation':[pi/2,0,0]},
 {**copy(clip2,'clip-2'), 'position':[.070,.446,-.198], 'rotation':[0,0,0]},
]))
pv=['shared-cover','shared-intake','pcv-body','pcv-elbow','pcv-grommet','hose-two','clip-1','clip-2']
pcvfit=assembly('pcv_intake_interface','Клапан PCV на крышке ГБЦ и впуске','Крышка · клапан · втулка · шланг · коллектор',p,pcv,'Модель посадки втулки в крышке и одного шланга до существующего штуцера впуска. Второй шланг вентиляции остаётся отдельной условной раскладкой до проверки маршрута. Крышка и коллектор не дублируются в моторном отсеке.','air',pv)
# IAT fitted into a new open moulded seat on the previous air cleaner lid.
iat=by['efi_temperature_knock_sensors'];iatg=next(g for g in iat['groups'] if g['id']=='air')
i=[group('lid','Тот же корпус воздушного фильтра: крышка с посадочным отверстием',[share('air_cleaner/cap','shared-cap',[0,-.1,0])])]
isens=[]
for v in iatg['instances']:
 r=copy(v,v['id']);r['position']=[-.432,.409 if v['id']!='air-temp-grommet' else .403,-.252];r['rotation']=[0,pi,0]
 isens.append(r)
i.append(group('sensor','Датчик воздуха и уплотняющая втулка',isens))
iv=['shared-cap','air-temp-body','air-temp-connector','air-temp-grommet']
iatfit=assembly('intake_air_temperature_interface','Датчик температуры воздуха на крышке фильтра','Открытая посадка · датчик · уплотнение',i,iat,'В крышке модели выполнено отдельное открытое посадочное отверстие. Точное положение на серийном корпусе не измерено. Крышка переиспользуется без второго физического экземпляра.','electrical',iv)
# Complete local guide assembly: original air cleaner plus the same four
# IAT assets at local lid coordinates, no new engine-bay copies.
air=by['air_cleaner'];guide_groups=json.loads(json.dumps(air['groups']))
guide_sensors=[]
for v in isens:
 r=copy(v,'iat-'+v['id']);r['position']=[-.060,.060 if v['id']=='air-temp-grommet' else .066,.048];r['rotation']=[0,0,0]
 guide_sensors.append(r)
guide_groups.append(group('iat','Датчик температуры воздуха, установленный на крышке',guide_sensors))
guide_air=dict(id='air_cleaner_with_iat',title='Воздушный фильтр с датчиком температуры воздуха',subtitle='Корпус · фильтр · патрубки · датчик · крепления',group='air',description=air['description']+' На крышке показаны четыре самостоятельные детали датчика температуры воздуха и его новая открытая посадка. Их положение согласовано в учебной модели, не заводской обмер. Разъём и проводка на реальной машине требуют проверки. Датчик переиспользуется из отдельной сборки.',sources=list(dict.fromkeys(air['sources']+iat['sources'])),direction=air['direction'],groups=guide_groups)
new=[oxygen,pcvfit,iatfit,guide_air]
a['assemblies']=[v for v in a['assemblies'] if v['id'] not in {q['id'] for q in new}]+new
path.write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n')
# Source certainty updated only for the modified pre-existing assets.
p=P/'parts.json';m0=json.loads(p.read_text())
for v in m0['parts']:
 if v['id'] in ['engine.exhaust.manifold_exhaust_casting','engine.oil.head_cover','engine.air.cap']:
  note=' Добавлено настоящее посадочное отверстие для ранее созданной учебной модели датчика/втулки; координаты и размеры иллюстративны.'
  if note not in v['geometryCertainty']:v['geometryCertainty']+=note
p.write_text(json.dumps(m0,ensure_ascii=False,indent=2)+'\n')
for q in new:print(q['id'],len(items(q)),len(set(v['partId'] for v in items(q))),len(q.get('initialVisible',[])))
