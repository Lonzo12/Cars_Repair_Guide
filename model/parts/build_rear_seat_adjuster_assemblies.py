"""Register four rear SEPA adjusters and exact EPC mounting fasteners."""
import json,copy
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://toyotaepc.com/toyota/raum/JP/rear-seat-seat-track?model_dir=146110','https://toyotaepc.com/diagrams/JP_A2/710579P.webp']
cert='Оригинальная учебная 3D-реконструкция четырёх регуляторов раздельной задней спинки Toyota Raum EXZ10 2000 X/SEPA. EPC 710579P подтверждает внутренние 72710-46010 и 72720-46010, наружные 72730-46020 и 72740-46030, по два верхних болта 91515-81025 на регулятор и четыре нижних болта 91511-60816 на спинку. Не PB/FD. Раздельные верхние и нижние опоры с отверстиями, условная осевая заклёпка; геометрия, размеры, способ моделирования внутренних деталей и посадочные места оценочные. Механизм фиксации/силовые характеристики не заявляются. Не заводская CAD, не руководство по ремонту или разборке; проверить действительный вариант по VIN и заводской документации.'
d=json.loads((P/'rear_seat_adjusters_positions.json').read_text())
def pid(n):return 'body.structure.rear_seat_adjuster_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text())
new=[dict(id=pid(n),nameRu=x['ru'],nameEn=x['en'],asset='public/parts/raum-5efe/body-rear-seat-adjuster-'+n+'.glb',variant='Toyota Raum EXZ10 X/SEPA 2000; учебная реконструкция',oemReference=x['ref'],dimensionsMm=None,origin='glTF metres, local datum; common body datum',sources=src,geometryCertainty=cert,category='structure',minimumTriangles=24) for n,x in d['assets'].items()]
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.rear_seat_adjuster_')]+new
for p in reg['parts']:
 if p['id'] in ('body.structure.rear_seat_back_frame_rh','body.structure.rear_seat_back_frame_lh'):
  p['oemReference']='71017-46010' if p['id'].endswith('rh') else '71018-46020'
  p['sources']=list(dict.fromkeys(p['sources']+src))
  detail=' EPC подтверждает артикул этого каркаса SEPA без левого подлокотника; интегральные ушки с двумя монтажными отверстиями на каждой стороне реконструированы для отдельного регулятора.'
  if detail not in p['geometryCertainty']:p['geometryCertainty']+=detail
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={};titles={'upper':'Верхний рычаг с двумя крепёжными отверстиями','lower':'Нижняя опора с монтажной площадкой','pivot':'Осевая заклёпка (условная)','fasteners':'Штатные верхние и нижние болты'}
labels={'rh-inner':'Правый внутренний','rh-outer':'Правый наружный','lh-inner':'Левый внутренний','lh-outer':'Левый наружный'}
for x in d['instances']:
 k=x['group'];n,typ=k.rsplit('-',1);g=groups.setdefault(k,dict(id=k,title=labels[n]+' · '+titles[typ],instances=[]))
 g['instances'].append(dict(id='rear-seat-adjuster-'+x['id'],partId=pid(x['asset']),position=x['p'],rotation=x['r'],explode=x['ex']))
def model(id,title,subset,initial=None):
 return dict(id=id,title=title,subtitle='Регуляторы · опоры · осевые заклёпки · болты',group='structure',description=cert,sources=src,direction=[1.2,1.15,1.5],groups=copy.deepcopy(subset),initialVisible=[i['id'] for g in subset for i in g['instances']] if initial is None else initial)
a=model('body_rear_seat_adjusters','Четыре регулятора раздельных задних спинок Toyota Raum',list(groups.values()));subs=[a]
for n,label in labels.items():
 subs.append(model('body_rear_seat_adjuster_'+n.replace('-','_'),label+' регулятор задней спинки',[g for g in a['groups'] if g['id'].startswith(n+'-')]))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(v for v in vd['assemblies'] if v['id']=='vehicle_systems')
prefix='body-rear-seat-adjusters';car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[s for s in car['sections'] if not s['id'].startswith(prefix+'-')];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')]
for n,label in labels.items():
 sec=dict(id=prefix+'-'+n,title=label+' регулятор задней спинки',sourceAssembly=a['id'],groupIds=[]);car['sections'].append(sec)
 for g in a['groups']:
  if not g['id'].startswith(n+'-'):continue
  q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in g['instances']:
   uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':i['explode']});car['initialVisible'].append(uid)
  car['groups'].append(q)
car['sources']=list(dict.fromkeys(car['sources']+src))
ap=P/'assemblies.json';ad=json.loads(ap.read_text());lookup={v['id']:v for v in ad['assemblies']}
for id,title,prior_id in [('body_rear_seat_with_adjusters','Заднее сиденье с четырьмя регуляторами спинок','body_rear_seat_with_headrests'),('body_rear_seat_with_adjusters_mounted','Заднее сиденье с регуляторами на полу кузова','body_rear_seat_with_headrests_mounted')]:
 prior=lookup[prior_id];local=copy.deepcopy(a['groups'])
 for g in prior['groups']:
  q=copy.deepcopy(g);q['id']='base-seat-'+q['id'];local.append(q)
 subs.append(model(id,title,local,prior['initialVisible']+a['initialVisible']))
# A focused exposed frame/adjuster context showing real interfaces.
frames=[copy.deepcopy(g) for g in lookup['body_rear_seat_backs']['groups'] if g['id'].endswith('-frame')]
subs.append(model('body_rear_seat_adjusters_frames','Каркасы задних спинок и четыре регулятора',frames+a['groups']))
ad['assemblies']=[v for v in ad['assemblies'] if v['id'] not in {p['id'] for p in subs}]+subs;ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for v in subs+[car]:
 ii=[i for g in v['groups'] for i in g['instances']];print(v['id'],len(ii),len({i['partId'] for i in ii}),len(v['initialVisible']),len(v.get('sections',[])),len(v.get('physicalAliases',{})))
