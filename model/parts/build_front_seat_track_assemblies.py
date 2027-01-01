"""Register one representative X/SEPA front seat-track layout. No extra
physical copy of rail, rollers or original floor members in full vehicle."""
import json,copy
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://toyotaepc.com/toyota/raum/JP/front-seat-seat-track?model_dir=146110',
'https://xparts.kbsr.co.jp/chassis/EXZ10/front-seat-seat-track-05-1997-9705',
'https://xparts.kbsr.co.jp/chassis/EXZ10/front-seat-seat-track-07-1999-9907',
'https://xparts.kbsr.co.jp/catalog/M/d9b/d9bfb9640fe7b5071d7c086594acd8a2.png',
'https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=4',
'https://www.toyota.co.jp/jpn/company/history/75years/vehicle_lineage/car/id60012598/news/60012598.pdf#page=2']
cert='Оригинальная учебная 3D-реконструкция направляющих раздельных передних сидений Toyota Raum EXZ10 2000 (представительный вариант X/SEPA, не PB и не поворотный пассажирский вариант). EPC 7101 подтверждает четыре узла регулировки 72011/72012/72021/72022, верхнюю заднюю крышку 72125-16020 и защиту нижней салазки 72129-16020; рисунок 711446H использован только как аналогичная конструкция. Сечение, количество и устройство роликов, окна фиксации, крепёж и положения посадки оценочные. Рельсы, гнёзда и крепления разделены для самостоятельного изучения, не являются отдельными подтверждёнными OEM позициями. Точный вариант правых узлов, наличие регулировок и размеры проверять по VIN и заводскому руководству. Не заводская CAD, не проверка прочности или инструкция по ремонту креплений сиденья.'
d=json.loads((P/'front_seat_tracks_positions.json').read_text())
def pid(n):return 'body.structure.front_seat_track_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text())
new=[dict(id=pid(n),nameRu=x['ru'],nameEn=x['en'],asset='public/parts/raum-5efe/body-seat-track-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD X/SEPA; учебная реконструкция',oemReference=x['ref'],dimensionsMm=None,origin='glTF metres, local datum; common body datum',sources=src,geometryCertainty=cert,category='structure',minimumTriangles=24) for n,x in d['assets'].items()]
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.front_seat_track_')]+new
for p in reg['parts']:
 if p['id'] in ('body.structure.floor_front_cross_one','body.structure.floor_front_cross_two'):
  add=' Для условной 3D-посадки раздельных передних сидений добавлены отверстия под салазки; заводские размеры и точная геометрия не подтверждены.'
  if add not in p['geometryCertainty']:p['geometryCertainty']+=add
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={}
titles={'outer':'Наружная направляющая','inner':'Внутренняя направляющая','rolling':'Ролики и обоймы (учебное сечение)','covers':'Крышки и защитные наконечники','fasteners':'Фланцевые болты и закладные гайки'}
for x in d['instances']:
 k=x['side']+'-'+x['group'];g=groups.setdefault(k,dict(id=k,title=('Правое сиденье · ' if x['side']=='rh' else 'Левое сиденье · ')+titles[x['group']],instances=[]))
 g['instances'].append(dict(id=x['id'],partId=pid(x['asset']),position=x['p'],rotation=x['r'],explode=x['ex']))
def model(id,title,subset,initial=None):
 return dict(id=id,title=title,subtitle='Нижние и верхние рельсы · ролики · наконечники · крепёж',group='structure',description=cert,sources=src,direction=[1.15,1.25,1.4],groups=copy.deepcopy(subset),initialVisible=[i['id'] for g in subset for i in g['instances']] if initial is None else initial)
a=model('body_front_seat_tracks','Салазки передних сидений Toyota Raum EXZ10 (раздельные)',list(groups.values()))
subs=[a]
for side,ru in [('rh','правого'),('lh','левого')]:
 sg=[g for g in a['groups'] if g['id'].startswith(side)]
 subs.append(model('body_front_seat_tracks_'+side,f'Салазки {ru} переднего сиденья (раздельный вариант)',sg))
 for typ,r in [('outer','Наружная'),('inner','Внутренняя')]:
  # Each physical rail is also available alone. IDs and transforms
  # remain canonical even for opposite side and local inspection.
  local=[]
  for g in sg:
   q=copy.deepcopy(g);q['instances']=[i for i in g['instances'] if side+'-'+typ in i['id']]
   if q['instances']:local.append(q)
  subs.append(model('body_front_seat_track_'+side+'_'+typ,f'{r} салазка {ru} переднего сиденья',local))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems')
prefix='body-seat-tracks';car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[s for s in car['sections'] if not s['id'].startswith(prefix+'-')];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')]
for side,ru in [('rh','правого'),('lh','левого')]:
 sec=dict(id=prefix+'-'+side,title=f'Салазки {ru} переднего сиденья',sourceAssembly=a['id'],groupIds=[]);car['sections'].append(sec)
 for g in a['groups']:
  if not g['id'].startswith(side):continue
  q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in g['instances']:
   uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':i['explode']})
   if g['id'].endswith(('outer','inner','covers')):car['initialVisible'].append(uid)
  car['groups'].append(q)
car['sources']=list(dict.fromkeys(car['sources']+src))
# Mounted context uses original, unchanged IDs for existing floor
# members in local assembly only; never copies them into the vehicle.
floorids=['body-floor/front-pan','body-floor/front-cross-one','body-floor/front-cross-two','body-floor/front-seat-outside-bracket-rh','body-floor/front-seat-outside-bracket-lh']
lookup={i['id']:i for g in car['groups'] for i in g['instances']}
fgrp=dict(id='original-floor',title='Канонический пол, поперечины и кронштейны',instances=[])
for uid in floorids:
 q=copy.deepcopy(lookup[uid]);q['id']=uid.split('/',1)[1];q['explode']=[0,-.075,0];fgrp['instances'].append(q)
local=copy.deepcopy(a['groups'])+[fgrp]
init=[i['id'] for g in local if g['id'].endswith(('outer','inner','covers','fasteners')) or g['id']=='original-floor' for i in g['instances']]
subs.append(model('body_front_seat_track_mounts','Салазки передних сидений на полу кузова',local,init))
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in {p['id'] for p in subs}]+subs;ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for v in subs+[car]:
 ii=[i for g in v['groups'] for i in g['instances']];print(v['id'],len(ii),len({i['partId'] for i in ii}),len(v['initialVisible']),len(v.get('sections',[])),len(v.get('physicalAliases',{})))
