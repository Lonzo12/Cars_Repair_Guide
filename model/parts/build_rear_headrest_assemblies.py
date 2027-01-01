"""Register the common SEPA Type F head restraint and two guide variants.
Existing seat/receiver contexts remain reusable; no physical duplication."""
import json,copy
from pathlib import Path
P=Path(__file__).resolve().parent

src=['https://toyotaepc.com/toyota/raum/JP/rear-seat-seat-track?model_dir=146110',
'https://xparts.kbsr.co.jp/catalog/M/f70/f7028958657e5f4d02a99ec92ca39557.png',
'https://autoparts.toyota.com/products/product/support-fr-seat-hea-7193112040p6',
'https://www.carjunction.com/car-detail/toyota-raum-2000-25224.html']
cert='Оригинальная учебная 3D-реконструкция двух низких задних подголовников Toyota Raum EXZ10 2000, раздельные сиденья X/SEPA, серый тип F. EPC подтверждает задний подголовник 71940-46010-B2 и те же две направляющие BLUE GRAY, что спереди: с фиксатором 71930-46010-B1, без фиксатора 71931-12040-P6. Направляющие и отдельная условная кнопка повторно используют ранее созданные модели, без дублирования артикулов. Три новые модели: цельная П-образная опора с двумя стержнями, формованная мягкая подушка с каналом и низкий полый тканевый чехол. Габариты, глубина установки, насечки и внутренняя конструкция оценочные. Не заводская CAD, не инструкция по регулировке, ремонту или безопасности подголовника; точные параметры по VIN и руководству Toyota.'
d=json.loads((P/'rear_headrests_positions.json').read_text())
def pid(n):return 'body.structure.rear_headrest_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text())
new=[dict(id=pid(n),nameRu=x['ru'],nameEn=x['en'],asset='public/parts/raum-5efe/body-rear-headrest-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 X/SEPA Type F blue gray; учебная реконструкция',oemReference=x['ref'],dimensionsMm=None,origin='glTF metres, local datum; common body datum',sources=src,geometryCertainty=cert,category='structure',minimumTriangles=24) for n,x in d['assets'].items()]
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.rear_headrest_')]+new
for p in reg['parts']:
 if p['id'] in {x['existing'] for x in d['instances'] if 'existing' in x}:
  p['sources']=list(dict.fromkeys(p['sources']+[src[0],src[1]]))
  detail=' EPC задних сидений подтверждает тот же артикул для Type F SEPA; модель повторно используется также в заднем сиденье.'
  if not p['geometryCertainty'].endswith(detail):p['geometryCertainty']+=detail
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={};titles={'guides':'Штатные направляющие: с фиксатором и без','control':'Кнопка (внутренняя деталь направляющей)','stay':'П-образная опора и два стержня','pad':'Мягкая подушка с каналом опоры','cover':'Полый тканевый чехол'}
for x in d['instances']:
 k=x['side']+'-'+x['group'];g=groups.setdefault(k,dict(id=k,title=('Правый подголовник · ' if x['side']=='rh' else 'Левый подголовник · ')+titles[x['group']],instances=[]))
 g['instances'].append(dict(id='rear-headrest-'+x['id'],partId=x['existing'] if 'existing' in x else pid(x['asset']),position=x['p'],rotation=x['r'],explode=x['ex']))
def model(id,title,subset,initial=None,direction=[1.2,1.15,1.5]):
 return dict(id=id,title=title,subtitle='Задний подголовник · стержни · направляющие · кнопка · ткань',group='structure',description=cert,sources=src,direction=direction,groups=copy.deepcopy(subset),initialVisible=[i['id'] for g in subset for i in g['instances']] if initial is None else initial)
a=model('body_rear_headrests','Задние подголовники Toyota Raum EXZ10 (серый тип F)',list(groups.values()))
subs=[a]
overview=lambda g:not g['id'].endswith('pad')
for side,ru in [('rh','правого'),('lh','левого')]:
 sg=[g for g in a['groups'] if g['id'].startswith(side)]
 subs.append(model('body_rear_headrest_'+side,f'Задний подголовник {ru} места',sg))
 local=[g for g in sg if g['id'].endswith(('guides','control','stay'))]
 subs.append(model('body_rear_headrest_support_'+side,f'Опора и направляющие заднего подголовника {ru} места',local))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(v for v in vd['assemblies'] if v['id']=='vehicle_systems')
prefix='body-rear-headrests';car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[s for s in car['sections'] if not s['id'].startswith(prefix+'-')];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')]
for side,ru in [('rh','правого'),('lh','левого')]:
 sec=dict(id=prefix+'-'+side,title=f'Подголовник {ru} заднего места',sourceAssembly=a['id'],groupIds=[]);car['sections'].append(sec)
 for g in a['groups']:
  if not g['id'].startswith(side):continue
  q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in g['instances']:
   uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':i['explode']})
   if overview(g):car['initialVisible'].append(uid)
  car['groups'].append(q)
car['sources']=list(dict.fromkeys(car['sources']+src))
ap=P/'assemblies.json';ad=json.loads(ap.read_text());lookup={v['id']:v for v in ad['assemblies']}
for id,title,prior_id in [('body_rear_seat_with_headrests','Заднее сиденье с раздельными спинками и подголовниками','body_rear_seat_upholstered'),('body_rear_seat_with_headrests_mounted','Заднее сиденье с подголовниками на полу кузова','body_rear_seat_upholstered_mounted')]:
 prior=lookup[prior_id];local=copy.deepcopy(a['groups'])
 for g in prior['groups']:
  q=copy.deepcopy(g);q['id']='base-seat-'+q['id'];local.append(q)
 init=prior['initialVisible']+[i['id'] for g in a['groups'] if overview(g) for i in g['instances']]
 subs.append(model(id,title,local,init))
ad['assemblies']=[v for v in ad['assemblies'] if v['id'] not in {p['id'] for p in subs}]+subs;ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for v in subs+[car]:
 ii=[i for g in v['groups'] for i in g['instances']];print(v['id'],len(ii),len({i['partId'] for i in ii}),len(v['initialVisible']),len(v.get('sections',[])),len(v.get('physicalAliases',{})))
