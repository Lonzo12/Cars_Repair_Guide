"""Register the exact SEPA Type F rear recliner covers and controls."""
import json,copy
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://toyotaepc.com/toyota/raum/JP/rear-seat-seat-track?model_dir=146110','https://toyotaepc.com/diagrams/JP_A2/710579P.webp']
cert='Оригинальная статическая учебная реконструкция накладок и рычагов задних раздельных сидений Toyota Raum EXZ10 2000 X/SEPA тип F. EPC 710579P: одинаковая рукоятка 72507-28011-B5 справа и слева, наружные кожухи 71833-46010-B5, 71834-46010-B3, правый внутренний кожух 72551-46010-B3, гайка 90179-06299, винт 90167-40044 и правая соединительная трубка 72345-46010. Артикул левой трубки для 2000 SEPA не подтверждён; модели PB/FD не смешиваются. Полые кожухи, отверстия, отдельные крепёжные и внутренние элементы. Размеры, форма, внутреннее устройство и места установки оценочные. Не заводская CAD, не подтверждённая рабочая кинематика или инструкция по ремонту/безопасности. Проверить вариант по VIN и заводскому руководству.'
d=json.loads((P/'rear_seat_controls_positions.json').read_text())
def pid(n):return 'body.structure.rear_seat_control_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text())
new=[dict(id=pid(n),nameRu=x['ru'],nameEn=x['en'],asset='public/parts/raum-5efe/body-rear-seat-control-'+n+'.glb',variant='Toyota Raum EXZ10 X/SEPA 2000 Type F; учебная реконструкция',oemReference=x['ref'],dimensionsMm=None,origin='glTF metres, local datum; common body datum',sources=src,geometryCertainty=cert,category='structure',minimumTriangles=24) for n,x in d['assets'].items()]
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.rear_seat_control_')]+new
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={};titles={'cover':'Полый пластиковый кожух','controls':'Рукоятка, ось, гайка','fasteners':'Винты кожуха','pipe':'Соединительная трубка'}
labels={'rh-inner':'Правый внутренний','rh-outer':'Правый наружный','lh-outer':'Левый наружный','rh':'Правая спинка'}
for x in d['instances']:
 k=x['group'];n,typ=k.rsplit('-',1);g=groups.setdefault(k,dict(id=k,title=labels[n]+' · '+titles[typ],instances=[]))
 g['instances'].append(dict(id='rear-seat-control-'+x['id'],partId=pid(x['asset']),position=x['p'],rotation=x['r'],explode=x['ex']))
def model(id,title,subset,initial=None):
 return dict(id=id,title=title,subtitle='Ручки · кожухи · винты · соединительная трубка',group='structure',description=cert,sources=src,direction=[1.2,1.15,1.5],groups=copy.deepcopy(subset),initialVisible=[i['id'] for g in subset for i in g['instances']] if initial is None else initial)
a=model('body_rear_seat_controls','Рукоятки и защитные кожухи задних спинок Toyota Raum',list(groups.values()));subs=[a]
for n,label in labels.items():
 if n=='rh':continue
 subs.append(model('body_rear_seat_control_'+n.replace('-','_'),label+' кожух и крепления регулятора',[g for g in a['groups'] if g['id'].startswith(n+'-')]))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(v for v in vd['assemblies'] if v['id']=='vehicle_systems')
prefix='body-rear-seat-controls';car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[s for s in car['sections'] if not s['id'].startswith(prefix+'-')];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')]
for side,ru in [('rh','Правой'),('lh','Левой')]:
 sec=dict(id=prefix+'-'+side,title=ru+' спинки: кожухи и управление',sourceAssembly=a['id'],groupIds=[]);car['sections'].append(sec)
 for g in a['groups']:
  if not g['id'].startswith(side+'-'):continue
  q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in g['instances']:
   uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':i['explode']});car['initialVisible'].append(uid)
  car['groups'].append(q)
car['sources']=list(dict.fromkeys(car['sources']+src))
ap=P/'assemblies.json';ad=json.loads(ap.read_text());lookup={v['id']:v for v in ad['assemblies']}
for id,title,prior_id in [('body_rear_seat_complete','Заднее сиденье с подголовниками и регуляторами','body_rear_seat_with_adjusters'),('body_rear_seat_complete_mounted','Заднее сиденье со штатными кожухами на полу кузова','body_rear_seat_with_adjusters_mounted'),('body_rear_seat_controls_frames','Каркасы спинок с регуляторами и защитными кожухами','body_rear_seat_adjusters_frames')]:
 prior=lookup[prior_id];local=copy.deepcopy(a['groups'])
 for g in prior['groups']:
  q=copy.deepcopy(g);q['id']='base-seat-'+q['id'];local.append(q)
 subs.append(model(id,title,local,prior['initialVisible']+a['initialVisible']))
ad['assemblies']=[v for v in ad['assemblies'] if v['id'] not in {p['id'] for p in subs}]+subs;ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for v in subs+[car]:
 ii=[i for g in v['groups'] for i in g['instances']];print(v['id'],len(ii),len({i['partId'] for i in ii}),len(v['initialVisible']),len(v.get('sections',[])),len(v.get('physicalAliases',{})))
