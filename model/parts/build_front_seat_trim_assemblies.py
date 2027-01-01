"""Register front seat side covers and controls.
Existing seat/receiver contexts remain reusable; no physical duplication."""
import json,copy
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/front-seat-seat-track-05-1997-9705',
'https://xparts.kbsr.co.jp/chassis/EXZ10/front-seat-seat-track-07-1999-9907',
'https://xparts.kbsr.co.jp/catalog/M/d9b/d9bfb9640fe7b5071d7c086594acd8a2.png',
'https://toyota.jp/ucar/catalog/brand-TOYOTA/car-RAUM/199908/1006110/',
'https://gazoo.com/catalog/car_img/10102028/10102028_199908op.jpg']
cert='Оригинальная учебная 3D-реконструкция боковых накладок и ручных органов регулировки передних раздельных сидений Toyota Raum EXZ10 2000. EPC подтверждает наружные 71811-20300 / 71812-20270, внутренние 71861/71862-46020, клипсу 90467-07161-B2, ручки освобождения 72525/72526-16010 и продольную П-образную 72201-46010. Подбор серого пластика по интерьеру Type F; точный цветовой суффикс, форма и размеры оценочные. Накладки с настоящими отверстиями, полимерные клипсы, отдельные ручки и металлическая П-образная штанга; форма креплений и приводов условная, работа механизма не моделируется. Не заводская CAD и не инструкция по регулировке, обслуживанию или обеспечению безопасности сиденья; точный вариант проверять по VIN и руководству Toyota.'
d=json.loads((P/'front_seat_trim_positions.json').read_text())
def pid(n):return 'body.structure.front_seat_trim_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text())
new=[dict(id=pid(n),nameRu=x['ru'],nameEn=x['en'],asset='public/parts/raum-5efe/body-seat-trim-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 X/SEPA Type F blue gray; учебная реконструкция',oemReference=x['ref'],dimensionsMm=None,origin='glTF metres, local datum; common body datum',sources=src,geometryCertainty=cert,category='structure',minimumTriangles=24) for n,x in d['assets'].items()]
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.front_seat_trim_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={};titles={'shields':'Наружная и внутренняя накладки','clips':'Клипсы боковых накладок','recline':'Рычаг освобождения наклона спинки','slide':'П-образная ручка продольной регулировки'}
for x in d['instances']:
 k=x['side']+'-'+x['group'];g=groups.setdefault(k,dict(id=k,title=('Правое сиденье · ' if x['side']=='rh' else 'Левое сиденье · ')+titles[x['group']],instances=[]))
 g['instances'].append(dict(id='seat-trim-'+x['id'],partId=pid(x['asset']),position=x['p'],rotation=x['r'],explode=x['ex']))
def model(id,title,subset,initial=None,direction=[1.2,1.15,1.5]):
 return dict(id=id,title=title,subtitle='Накладки · клипсы · рычаг наклона · ручка салазок',group='structure',description=cert,sources=src,direction=direction,groups=copy.deepcopy(subset),initialVisible=[i['id'] for g in subset for i in g['instances']] if initial is None else initial)
a=model('body_front_seat_trims','Боковые накладки и ручные регулировки передних сидений',list(groups.values()))
subs=[a]
overview=lambda g:True
for side,ru in [('rh','правого'),('lh','левого')]:
 sg=[g for g in a['groups'] if g['id'].startswith(side)]
 subs.append(model('body_front_seat_trim_'+side,f'Накладки и ручки {ru} переднего сиденья',sg))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(v for v in vd['assemblies'] if v['id']=='vehicle_systems')
prefix='body-seat-trim';car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[s for s in car['sections'] if not s['id'].startswith(prefix+'-')];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')]
for side,ru in [('rh','правого'),('lh','левого')]:
 sec=dict(id=prefix+'-'+side,title=f'Накладки и регулировка {ru} переднего сиденья',sourceAssembly=a['id'],groupIds=[]);car['sections'].append(sec)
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
# Keep the earlier headrest-only contexts stable for disassembly.
for side,ru in [('', 'Передние сиденья'),('_rh','Правое переднее сиденье'),('_lh','Левое переднее сиденье')]:
 prior=lookup['body_front_seats_complete' if not side else 'body_front_seat_complete'+side]
 if not prior['title'].endswith(' (без боковых накладок)'):prior['title']+=' (без боковых накладок)'
 local=[copy.deepcopy(g) for g in a['groups'] if not side or g['id'].startswith(side[1:])]
 init=[i['id'] for g in local for i in g['instances']]
 for g in prior['groups']:
  q=copy.deepcopy(g);q['id']='base-seat-'+q['id'];local.append(q)
 init+=prior['initialVisible']
 subs.append(model(('body_front_seats_trimmed' if not side else 'body_front_seat_trimmed'+side),ru+' с подголовниками, накладками и ручками',local,init))
ad['assemblies']=[v for v in ad['assemblies'] if v['id'] not in {p['id'] for p in subs}]+subs;ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for v in subs+[car]:
 ii=[i for g in v['groups'] for i in g['instances']];print(v['id'],len(ii),len({i['partId'] for i in ii}),len(v['initialVisible']),len(v.get('sections',[])),len(v.get('physicalAliases',{})))
