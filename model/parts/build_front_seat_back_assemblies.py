"""Register a shared SEPA Type F front seatback and representative mounts.
Both seats use identical frame, pad and cover OEM parts without duplicate
catalog models. Existing cushion and rail instances are mounted aliases."""
import json,copy
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://toyotaepc.com/toyota/raum/JP/front-seat-seat-track?model_dir=146110',
'https://toyotaepc.com/diagrams/JP_A2/710577K.webp',
'https://xparts.kbsr.co.jp/chassis/EXZ10/front-seat-seat-track-05-1997-9705',
'https://toyota.jp/ucar/catalog/brand-TOYOTA/car-RAUM/199908/1006110/',
'https://gazoo.com/catalog/car_img/10102028/10102028_199908op.jpg']
cert='Оригинальная учебная 3D-реконструкция спинок раздельных передних сидений Toyota Raum EXZ10 2000, вариант X/SEPA, серый тип F 07.1999–04.2002. Одинаковые каталожные позиции сторон по EPC 710577K: каркас 71013-46010 без подлокотника, пеноматериал 71551-46010, тканевый чехол 71073-46120-B1. Две физические спинки используют общие модели. Форма по фото Toyota: боковые валики, верхняя и нижняя центральные вставки, оригинальное плетение ткани; полый чехол с открытым нижним швом, выемка под каркас, пустые трубки под будущие направляющие подголовника. Положение и размеры, внутренние проволоки, опорные пластины и пальцы шарнира оценочные; точные устройство, число деталей и кинематика механизма наклона не подтверждены. Это не заводская CAD, не проверка прочности или инструкция по регулировке и ремонту сиденья. Проверять комплектность по VIN.'
d=json.loads((P/'front_seat_backs_positions.json').read_text())
def pid(n):return 'body.structure.front_seat_back_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text())
new=[dict(id=pid(n),nameRu=x['ru'],nameEn=x['en'],asset='public/parts/raum-5efe/body-seat-back-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD X/SEPA Type F; учебная реконструкция',oemReference=x['ref'],dimensionsMm=None,origin='glTF metres, local datum; common body datum',sources=src,geometryCertainty=cert,category='structure',minimumTriangles=24) for n,x in d['assets'].items()]
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.front_seat_back_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={};titles={'frame':'Трубчатый каркас с нижними опорами','support':'Поперечные упругие проволоки (схема)','receivers':'Трубки опор подголовника','pad':'Формованная спинка с выемкой под каркас','cover':'Тканевый чехол с открытым нижним швом','hinges':'Опорные пластины и пальцы шарнира (схема)','hardware':'Крепёж нижних опор'}
for x in d['instances']:
 k=x['side']+'-'+x['group'];g=groups.setdefault(k,dict(id=k,title=('Правое сиденье · ' if x['side']=='rh' else 'Левое сиденье · ')+titles[x['group']],instances=[]))
 g['instances'].append(dict(id='back-'+x['id'],partId=x['existing'] if 'existing' in x else pid(x['asset']),position=x['p'],rotation=x['r'],explode=x['ex']))
def model(id,title,subset,initial=None,direction=[1.2,1.15,1.5]):
 return dict(id=id,title=title,subtitle='Спинка · каркас · пеноматериал · ткань · опоры',group='structure',description=cert,sources=src,direction=direction,groups=copy.deepcopy(subset),initialVisible=[i['id'] for g in subset for i in g['instances']] if initial is None else initial)
a=model('body_front_seat_backs','Спинки передних сидений Toyota Raum EXZ10 (раздельные)',list(groups.values()))
subs=[a]
overview=lambda g:g['id'].endswith(('frame','cover','hinges','receivers'))
for side,ru in [('rh','правого'),('lh','левого')]:
 sg=[g for g in a['groups'] if g['id'].startswith(side)]
 subs.append(model('body_front_seat_back_'+side,f'Спинка {ru} переднего сиденья',sg))
 local=[g for g in sg if g['id'].endswith(('frame','support','receivers','hinges','hardware'))]
 subs.append(model('body_front_seat_back_frame_'+side,f'Каркас и нижние опоры спинки {ru} сиденья',local))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(v for v in vd['assemblies'] if v['id']=='vehicle_systems')
prefix='body-seat-backs';car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[s for s in car['sections'] if not s['id'].startswith(prefix+'-')];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')]
for side,ru in [('rh','правого'),('lh','левого')]:
 sec=dict(id=prefix+'-'+side,title=f'Спинка {ru} переднего сиденья',sourceAssembly=a['id'],groupIds=[]);car['sections'].append(sec)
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
prior=lookup['body_front_seat_cushions_mounted']
local=copy.deepcopy(a['groups'])
for g in prior['groups']:
 q=copy.deepcopy(g);q['id']='prior-seat-'+q['id'];local.append(q)
init=prior['initialVisible']+[i['id'] for g in a['groups'] if overview(g) for i in g['instances']]
subs.append(model('body_front_seats_mounted','Оба передних сиденья на салазках и полу кузова (без подголовников)',local,init))
for side,ru in [('rh','Правое'),('lh','Левое')]:
 local=[copy.deepcopy(g) for g in a['groups'] if g['id'].startswith(side)]
 initial=[i['id'] for g in local if overview(g) for i in g['instances']]
 for priorid in ['body_front_seat_cushion_'+side,'body_front_seat_tracks_'+side]:
  for g in lookup[priorid]['groups']:
   q=copy.deepcopy(g);q['id']='prior-'+priorid+'-'+q['id'];local.append(q)
   if g['id'].endswith(('frame','cover','outer','inner','covers')):initial.extend(i['id'] for i in g['instances'])
 subs.append(model('body_front_seat_'+side,f'{ru} переднее сиденье на салазках (без подголовника)',local,initial))
ad['assemblies']=[v for v in ad['assemblies'] if v['id'] not in {p['id'] for p in subs}]+subs;ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for v in subs+[car]:
 ii=[i for g in v['groups'] for i in g['instances']];print(v['id'],len(ii),len({i['partId'] for i in ii}),len(v['initialVisible']),len(v.get('sections',[])),len(v.get('physicalAliases',{})))
