"""Register front seat side covers and controls.
Existing seat/receiver contexts remain reusable; no physical duplication."""
import json,copy
from pathlib import Path
P=Path(__file__).resolve().parent


src=['https://toyotaepc.com/toyota/raum/JP/rear-seat-seat-track?model_dir=146110',
'https://toyotaepc.com/diagrams/JP_A2/710579P.webp',
'https://www.carjunction.com/car-detail/toyota-raum-2000-25224.html',
'https://toyota.jp/ucar/catalog/brand-TOYOTA/car-RAUM/199908/1006110/']
cert='Оригинальная учебная 3D-реконструкция раздельных задних спинок SEPA Type F EXZ10 (07.1999–04.2002), правая узкая, левая широкая, выбран вариант без заднего подлокотника. EPC 710579P: RH подушка 71651-46010, чехол 71077-46090-B1; LH подушка 71652-46020, чехол 71078-46100-B1. Раздельные каркасы с полыми трубками направляющих подголовников, опорными проволоками, формованные подушки с выемкой и тканые оболочки. Форма, внутренние детали, количество проволок и размеры оценочные. Подголовники, регуляторы и крепления представлены отдельными деталями. Нижние вырезы под регуляторы и отверстия крепёжных ушек оценочные. В нижней части также предусмотрены реальные вырезы для кожухов, наружных рукояток и подтверждённой правой соединительной трубки. Не заводская CAD, не инструкция по ремонту или безопасности сиденья; точный вариант проверять по VIN и руководству Toyota.'
d=json.loads((P/'rear_seat_backs_positions.json').read_text())
def pid(n):return 'body.structure.rear_seat_back_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text())
new=[dict(id=pid(n),nameRu=x['ru'],nameEn=x['en'],asset='public/parts/raum-5efe/body-rear-seat-back-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 X/SEPA Type F; учебная реконструкция',oemReference=x['ref'],dimensionsMm=None,origin='glTF metres, local datum; common body datum',sources=src,geometryCertainty=cert,category='structure',minimumTriangles=24) for n,x in d['assets'].items()]
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.rear_seat_back_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={};titles={'frame':'Каркас спинки','support':'Поперечные опорные проволоки','receivers':'Полые трубки направляющих подголовника','pad':'Формованная подушка спинки','cover':'Серый тканевый чехол спинки'}
for x in d['instances']:
 k=x['side']+'-'+x['group'];g=groups.setdefault(k,dict(id=k,title=('Правая узкая · ' if x['side']=='rh' else 'Левая широкая · ')+titles[x['group']],instances=[]))
 g['instances'].append(dict(id='rear-seat-back-'+x['id'],partId=pid(x['asset']),position=x['p'],rotation=x['r'],explode=x['ex']))
def model(id,title,subset,initial=None,direction=[1.2,1.15,1.5]):
 return dict(id=id,title=title,subtitle='Раздельные спинки · каркасы · подушки · чехлы',group='structure',description=cert,sources=src,direction=direction,groups=copy.deepcopy(subset),initialVisible=[i['id'] for g in subset for i in g['instances']] if initial is None else initial)
a=model('body_rear_seat_backs','Раздельные спинки заднего сиденья SEPA',list(groups.values()),['rear-seat-back-cover-rh','rear-seat-back-cover-lh'])
subs=[a]
for side,ru in [('rh','Правая узкая'),('lh','Левая широкая')]:
 sg=[g for g in a['groups'] if g['id'].startswith(side+'-')]
 subs.append(model('body_rear_seat_back_'+side,ru+' спинка заднего сиденья',sg,['rear-seat-back-cover-'+side]))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(v for v in vd['assemblies'] if v['id']=='vehicle_systems')
prefix='body-rear-seat-back';car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[s for s in car['sections'] if not s['id'].startswith(prefix+'-')];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')]
for side,ru in [('rh','Правая узкая'),('lh','Левая широкая')]:
 sec=dict(id=prefix+'-'+side,title=ru+' спинка заднего сиденья',sourceAssembly=a['id'],groupIds=[]);car['sections'].append(sec)
 for g in a['groups']:
  if not g['id'].startswith(side+'-'):continue
  q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in g['instances']:
   uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':i['explode']})
   if i['id'] in a['initialVisible']:car['initialVisible'].append(uid)
  car['groups'].append(q)
car['sources']=list(dict.fromkeys(car['sources']+src))
ap=P/'assemblies.json';ad=json.loads(ap.read_text());prior={v['id']:v for v in ad['assemblies']}
for id,name,b in [('body_rear_seat_upholstered','Заднее сиденье с раздельными спинками (без подголовников)','body_rear_seat_cushion'),('body_rear_seat_upholstered_mounted','Заднее сиденье с раздельными спинками на полу кузова','body_rear_seat_cushion_mounted')]:
 v=prior[b];subs.append(model(id,name,v['groups']+a['groups'],v['initialVisible']+a['initialVisible']))
ad['assemblies']=[v for v in ad['assemblies'] if v['id'] not in {p['id'] for p in subs}]+subs;ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for v in subs+[car]:
 ii=[i for g in v['groups'] for i in g['instances']];print(v['id'],len(ii),len({i['partId'] for i in ii}),len(v['initialVisible']),len(v.get('sections',[])),len(v.get('physicalAliases',{})))
