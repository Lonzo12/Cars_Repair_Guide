"""Register the common SEPA Type F head restraint and two guide variants.
Existing seat/receiver contexts remain reusable; no physical duplication."""
import json,copy
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://toyotaepc.com/toyota/raum/JP/front-seat-seat-track?model_dir=146110',
'https://toyotaepc.com/diagrams/JP_A2/710577K.webp',
'https://autoparts.toyota.com/products/product/support-fr-seat-hea-7193112040p6',
'https://xparts.kbsr.co.jp/chassis/EXZ10/front-seat-seat-track-05-1997-9705',
'https://toyota.jp/ucar/catalog/brand-TOYOTA/car-RAUM/199908/1006110/',
'https://gazoo.com/catalog/car_img/10102028/10102028_199908op.jpg']
cert='Оригинальная учебная 3D-реконструкция переднего подголовника Toyota Raum EXZ10 2000, раздельные сиденья X/SEPA, серый тип F. EPC подтверждает общий подголовник 71910-46010-B4 и две направляющие цвета BLUE GRAY: с фиксатором 71930-46010-B1, без фиксатора 71931-12040-P6. Две физические сборки используют одни и те же модели. Форма мягкого подголовника по фото Toyota: скруглённая тканевая подушка, раздельные пеноматериал и полый тканевый чехол, П-образная металлическая опора с двумя стержнями и условными насечками, настоящие каналы в пене и отверстия ткани, полые направляющие и отдельная условная кнопка. Габариты, глубина установки, конструкция внутренних деталей и расположение кнопки оценочные; точные ход, тип замка, насечки, прочность и функционирование фиксатора не подтверждены. Это не заводская CAD, не руководство по ремонту или обеспечению безопасности подголовника; проверять по VIN и руководству Toyota.'
d=json.loads((P/'front_headrests_positions.json').read_text())
def pid(n):return 'body.structure.front_headrest_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text())
new=[dict(id=pid(n),nameRu=x['ru'],nameEn=x['en'],asset='public/parts/raum-5efe/body-headrest-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 X/SEPA Type F blue gray; учебная реконструкция',oemReference=x['ref'],dimensionsMm=None,origin='glTF metres, local datum; common body datum',sources=src,geometryCertainty=cert,category='structure',minimumTriangles=24) for n,x in d['assets'].items()]
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.front_headrest_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={};titles={'guides':'Штатные направляющие: с фиксатором и без','control':'Кнопка (внутренняя деталь направляющей)','stay':'П-образная опора и два стержня','pad':'Мягкая подушка с каналом опоры','cover':'Полый тканевый чехол'}
for x in d['instances']:
 k=x['side']+'-'+x['group'];g=groups.setdefault(k,dict(id=k,title=('Правое сиденье · ' if x['side']=='rh' else 'Левое сиденье · ')+titles[x['group']],instances=[]))
 g['instances'].append(dict(id='headrest-'+x['id'],partId=pid(x['asset']),position=x['p'],rotation=x['r'],explode=x['ex']))
def model(id,title,subset,initial=None,direction=[1.2,1.15,1.5]):
 return dict(id=id,title=title,subtitle='Подголовник · стержни · направляющие · кнопка · ткань',group='structure',description=cert,sources=src,direction=direction,groups=copy.deepcopy(subset),initialVisible=[i['id'] for g in subset for i in g['instances']] if initial is None else initial)
a=model('body_front_headrests','Передние подголовники Toyota Raum EXZ10 (серый тип F)',list(groups.values()))
subs=[a]
overview=lambda g:not g['id'].endswith('pad')
for side,ru in [('rh','правого'),('lh','левого')]:
 sg=[g for g in a['groups'] if g['id'].startswith(side)]
 subs.append(model('body_front_headrest_'+side,f'Подголовник {ru} переднего сиденья',sg))
 local=[g for g in sg if g['id'].endswith(('guides','control','stay'))]
 subs.append(model('body_front_headrest_support_'+side,f'Опора и направляющие подголовника {ru} сиденья',local))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(v for v in vd['assemblies'] if v['id']=='vehicle_systems')
prefix='body-headrests';car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[s for s in car['sections'] if not s['id'].startswith(prefix+'-')];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')]
for side,ru in [('rh','правого'),('lh','левого')]:
 sec=dict(id=prefix+'-'+side,title=f'Подголовник {ru} переднего сиденья',sourceAssembly=a['id'],groupIds=[]);car['sections'].append(sec)
 for g in a['groups']:
  if not g['id'].startswith(side):continue
  q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in g['instances']:
   uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':i['explode']})
   if overview(g):car['initialVisible'].append(uid)
  car['groups'].append(q)
car['sources']=list(dict.fromkeys(car['sources']+src))
ap=P/'assemblies.json';ad=json.loads(ap.read_text())
lookup={v['id']:v for v in ad['assemblies']}
# Prior contexts without headrests remain useful in disassembly steps.
prior=lookup['body_front_seats_mounted']
local=copy.deepcopy(a['groups'])
for g in prior['groups']:
 q=copy.deepcopy(g);q['id']='old-seat-'+q['id'];local.append(q)
init=prior['initialVisible']+[i['id'] for g in a['groups'] if overview(g) for i in g['instances']]
subs.append(model('body_front_seats_complete','Передние сиденья с подголовниками на салазках и полу кузова',local,init))
for side,ru in [('rh','Правое'),('lh','Левое')]:
 local=[copy.deepcopy(g) for g in a['groups'] if g['id'].startswith(side)]
 init=[i['id'] for g in local if overview(g) for i in g['instances']]
 prior=lookup['body_front_seat_'+side]
 for g in prior['groups']:
  q=copy.deepcopy(g);q['id']='old-seat-'+q['id'];local.append(q)
 init+=prior['initialVisible']
 subs.append(model('body_front_seat_complete_'+side,f'{ru} переднее сиденье с подголовником',local,init))
ad['assemblies']=[v for v in ad['assemblies'] if v['id'] not in {p['id'] for p in subs}]+subs;ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for v in subs+[car]:
 ii=[i for g in v['groups'] for i in g['instances']];print(v['id'],len(ii),len({i['partId'] for i in ii}),len(v['initialVisible']),len(v.get('sections',[])),len(v.get('physicalAliases',{})))
