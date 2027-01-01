"""Register canonical full body-side rear washer line and existing supply/door."""
from pathlib import Path
import json
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/rear-washer-05-1997-9705','https://xparts.kbsr.co.jp/catalog/M/122/122eeb92558af41c51bb8ba8d234f210.png','https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=168','https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=171','https://www.toyotapartsdeal.com/oem/toyota~grommet~wiring~harn~82819-16190.html']
cert='Оригинальная учебная реконструкция длинной магистрали заднего омывателя EXZ10 по EPC 850244-F: от общего насоса и соединителя у передней перегородки через левую сторону кузова, область левой задней арки, заднюю часть кузова и изгиб у правой петли распашной двери до ранее смоделированных шлангов и задней форсунки. Длины, сечения, точная трасса, места крепления, конфигурация втулки и число клипс оценочные; реальная заводская прокладка, динамический зазор при открывании двери и гидравлика не валидированы. Не заводская CAD, не схема монтажа. Сверять с VIN и руководством.'
data=json.loads((P/'body_washer_rear_line_positions.json').read_text())
def pid(n):return 'body.washer.rear_line_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text());reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.washer.rear_line_')]
for n,info in data['assets'].items():
 reg['parts'].append(dict(id=pid(n),nameRu=info['ru'],nameEn=info['en'],asset='public/parts/raum-5efe/body-washer-rear-line-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD с задней щёткой; учебная реконструкция',oemReference=info['ref'],dimensionsMm=None,origin='glTF metres, local origin; common body datum in assembly',sources=src,geometryCertainty=cert,minimumTriangles=24))
# Existing local supply and door assemblies remain canonical and now link
# conceptually to this completed educational circuit (not duplicated).
def update(s):
 return s.replace('Путь от бачка до двери будет добавлен отдельно;','Путь от бачка до двери представлен отдельной сборкой длинной магистрали;').replace('Длинный задний шланг от передней перегородки к задней двери будет добавлен отдельно.','Длинный задний шланг от передней перегородки к двери представлен отдельной сборкой.')
for p in reg['parts']:
 if p['id'].startswith(('body.structure.back_washer_','body.washer.supply_')) or p['id'] in ('body.washer.pump_dual','body.washer.tank_mount_bolt'):
  if p.get('geometryCertainty'):p['geometryCertainty']=update(p['geometryCertainty'])
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']}
groups={k:dict(id=k,title=t,instances=[]) for k,t in [('hoses','Шесть участков длинной магистрали и гибкая петля'),('joints','Соединители шлангов'),('grommet','Проходная втулка передней перегородки'),('clips','Крепления длинной магистрали'),('supply-context','Общий бачок, насос и передний вывод'),('door-context','Существующая магистраль задней двери и форсунка'),('body-context','Существующие панели кузова и обшивка')]}
for i in data['instances']:groups[i['group']]['instances'].append(dict(id=i['id'],partId=pid(i['asset']),position=i['p'],rotation=i['r'],explode=i['ex']))
aliases={}
ctxs={
 'supply-context':['body-washer-supply/reservoir','body-washer-supply/cap','body-washer-supply/pump','body-washer-supply/rear-feed','body-washer-supply/rear-front-joint'],
 'door-context':['body-back-washer/nozzle','body-back-washer/nozzle-hose','body-back-washer/upper-joint','body-back-washer/upper-door-hose','body-back-washer/left-joint','body-back-washer/lower-door-hose','body-back-washer/check-valve','body-back-washer/hinge-hose'],
 'body-context':['body-dash/panel','body-dash/insulator','body-side/rocker-lh','body-scuff/front-inner-lh','body-scuff/rear-lh','body-quarter/wheelhouse-outer-lh','body-quarter/panel-lh','body-quarter/panel-rh','body-back-door/inner-panel','body-back-hinges/door-leaf-upper','body-back-hinges/door-leaf-lower']}
for k,items in ctxs.items():
 for j,source in enumerate(items):
  i=existing[source];n=k+'-'+str(j);aliases[n]=source;groups[k]['instances'].append(dict(id=n,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
a=dict(id='body_washer_rear_line',title='Полная магистраль заднего омывателя Toyota Raum EXZ10',subtitle='Общий насос · левая сторона кузова · правая петля · задняя форсунка',group='washer',description=cert,sources=src,direction=[-1.0,.8,.85],groups=list(groups.values()),initialVisible=[i['id'] for g in groups.values() if g['id']!='body-context' for i in g['instances']])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ad['assemblies']=[x for x in ad['assemblies'] if x['id']!=a['id']]
for x in ad['assemblies']:
 if x['id'] in ('body_back_washer','body_washer_supply'):x['description']=update(x['description'])
ad['assemblies'].append(a);ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-washer-rear-line'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[g for g in car['sections'] if g['id']!=prefix];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
sec=dict(id=prefix,title=a['title'],sourceAssembly=a['id'],groupIds=[],sharedInstanceIds=list(aliases.values()));car['sections'].append(sec)
for g in a['groups']:
 if g['id'].endswith('-context'):continue
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':[-.12,.05,.1]})
  if g['id']!='clips':car['initialVisible'].append(uid)
 car['groups'].append(q)
for k,v in aliases.items():car['physicalAliases'][prefix+'/'+k]=v
car['sources']=list(dict.fromkeys(car['sources']+src))
if ' · длинная магистраль заднего омывателя' not in car['subtitle']:car['subtitle']+=' · длинная магистраль заднего омывателя'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for u in (a,car):
 ii=[i for g in u['groups'] for i in g['instances']];print(u['id'],len(ii),len({i['partId'] for i in ii}),len(u['initialVisible']),len(u.get('sections',[])),len(u.get('physicalAliases',{})))
