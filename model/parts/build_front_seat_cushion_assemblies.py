"""Register original SEPA front seat cushion frame/foam/cover assemblies.
Existing rails, floor and fixings are reused in mounting context only."""
import json,copy
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://toyotaepc.com/toyota/raum/JP/front-seat-seat-track?model_dir=146110',
'https://toyotaepc.com/diagrams/JP_A2/710577K.webp',
'https://toyota.jp/ucar/catalog/brand-TOYOTA/car-RAUM/199908/1006110/',
'https://gazoo.com/catalog/car_img/10102028/10102028_199908op.jpg',
'https://www.toyota.co.jp/jpn/company/history/75years/vehicle_lineage/car/id60012598/news/60012598.pdf#page=2']
cert='Оригинальная учебная реконструкция подушки раздельного переднего сиденья Toyota Raum EXZ10 2000, представительный вариант X/SEPA, серый тип F, 07.1999–04.2002. EPC 710577K подтверждает отдельные каркасы 71011-10230 / 71011-10220, пеноматериал 71511-46010 / 71512-46010 и тканевые чехлы 71071-46080-B0 / 71072-46080-B0. Форма подушки и обивки ориентирована на фото Toyota; собственная текстура ткани, скруглённые боковые валики, центральная вставка, полый чехол с открытым низом. Размеры, подштамповки, внутренние пружины, отверстия, положение салазок и крепёж оценочные; точное число и тип внутренних элементов не подтверждены. Не заводская CAD, не проверка прочности, не указание для ремонта креплений или заказа деталей без VIN.'
d=json.loads((P/'front_seat_cushions_positions.json').read_text())
def pid(n):return 'body.structure.front_seat_cushion_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text())
new=[dict(id=pid(n),nameRu=x['ru'],nameEn=x['en'],asset='public/parts/raum-5efe/body-seat-cushion-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD X/SEPA Type F; учебная реконструкция',oemReference=x['ref'],dimensionsMm=None,origin='glTF metres, local datum; common body datum',sources=src,geometryCertainty=cert,category='structure',minimumTriangles=24) for n,x in d['assets'].items()]
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.front_seat_cushion_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={};titles={'frame':'Штампованный каркас подушки','support':'Зигзагообразные опорные пружины (схема)','pad':'Формованная подушка из пеноматериала','cover':'Тканевый чехол с центральной вставкой','fasteners':'Болты и закладные гайки каркаса'}
for x in d['instances']:
 k=x['side']+'-'+x['group'];g=groups.setdefault(k,dict(id=k,title=('Правое сиденье · ' if x['side']=='rh' else 'Левое сиденье · ')+titles[x['group']],instances=[]))
 g['instances'].append(dict(id=x['id'],partId=pid(x['asset']),position=x['p'],rotation=x['r'],explode=x['ex']))
def model(id,title,subset,initial=None):
 return dict(id=id,title=title,subtitle='Каркас · пружины · пеноматериал · ткань · крепёж',group='structure',description=cert,sources=src,direction=[1.0,1.25,1.4],groups=copy.deepcopy(subset),initialVisible=[i['id'] for g in subset for i in g['instances']] if initial is None else initial)
a=model('body_front_seat_cushions','Подушки передних сидений Toyota Raum EXZ10 (раздельный вариант)',list(groups.values()))
subs=[a]
for side,ru in [('rh','правого'),('lh','левого')]:
 sg=[g for g in a['groups'] if g['id'].startswith(side)]
 subs.append(model('body_front_seat_cushion_'+side,f'Подушка {ru} переднего сиденья',sg))
 local=[g for g in sg if g['id'].endswith(('frame','support','fasteners'))]
 subs.append(model('body_front_seat_cushion_frame_'+side,f'Каркас подушки {ru} переднего сиденья',local))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(v for v in vd['assemblies'] if v['id']=='vehicle_systems')
prefix='body-seat-cushions';car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[s for s in car['sections'] if not s['id'].startswith(prefix+'-')];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')]
for side,ru in [('rh','правого'),('lh','левого')]:
 sec=dict(id=prefix+'-'+side,title=f'Подушка {ru} переднего сиденья',sourceAssembly=a['id'],groupIds=[]);car['sections'].append(sec)
 for g in a['groups']:
  if not g['id'].startswith(side):continue
  q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in g['instances']:
   uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':i['explode']})
   if g['id'].endswith(('frame','cover')):car['initialVisible'].append(uid)
  car['groups'].append(q)
car['sources']=list(dict.fromkeys(car['sources']+src))
ap=P/'assemblies.json';ad=json.loads(ap.read_text())
# Mounting context combines the previous floor/track context with these
# new instances; it is an inspection alias, not more physical parts.
prior=next(v for v in ad['assemblies'] if v['id']=='body_front_seat_track_mounts')
local=copy.deepcopy(a['groups'])
for g in prior['groups']:
 q=copy.deepcopy(g);q['id']='original-track-'+q['id'];local.append(q)
init=prior['initialVisible']+[i['id'] for g in a['groups'] if g['id'].endswith(('frame','cover','pad')) for i in g['instances']]
subs.append(model('body_front_seat_cushions_mounted','Подушки передних сидений на салазках и полу кузова',local,init))
ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in {p['id'] for p in subs}]+subs;ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for v in subs+[car]:
 ii=[i for g in v['groups'] for i in g['instances']];print(v['id'],len(ii),len({i['partId'] for i in ii}),len(v['initialVisible']),len(v.get('sections',[])),len(v.get('physicalAliases',{})))
