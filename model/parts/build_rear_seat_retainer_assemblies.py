"""Register the rear SEPA trim clips and silencer pad."""
import json,copy
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://toyotaepc.com/toyota/raum/JP/rear-seat-seat-track?model_dir=146110','https://toyotaepc.com/diagrams/JP_A2/710579P.webp']
cert='Оригинальная статическая учебная реконструкция креплений обивки заднего сиденья Toyota Raum EXZ10 2000 SEPA тип F. EPC 710579P: 11 клипс 90467-07049-B7 для SEPA 07.1999–04.2003; 90467-08198-B3 (справа 2, слева 2 по заголовку схемы; точное число слева и позиции уточнить по VIN), противошумная прокладка B 71672-46010 для PB/SEPA. Геометрия, размеры, распределение клипс, отверстия, штампованные язычки каркаса и характеристики прокладки оценочные. Не заводская CAD, не инструкция по ремонту.'
d=json.loads((P/'rear_seat_retainers_positions.json').read_text())
def pid(n):return 'body.structure.rear_seat_retainer_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text())
new=[dict(id=pid(n),nameRu=x['ru'],nameEn=x['en'],asset='public/parts/raum-5efe/body-rear-seat-retainer-'+n+'.glb',variant='Toyota Raum EXZ10 X/SEPA 2000 Type F; учебная реконструкция',oemReference=x['ref'],dimensionsMm=None,origin='glTF metres, local datum; common body datum',sources=src,geometryCertainty=cert,category='structure',minimumTriangles=24) for n,x in d['assets'].items()]
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.rear_seat_retainer_')]+new
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={};titles={'cover-clip':'Клипсы обивки','lower-clip':'Нижние клипсы','silencer':'Противошумная прокладка'}
labels={'rh':'Правая спинка','lh':'Левая спинка'}
for x in d['instances']:
 k=x['group'];n,typ=k.split('-',1);g=groups.setdefault(k,dict(id=k,title=labels[n]+' · '+titles[typ],instances=[]))
 g['instances'].append(dict(id='rear-seat-retainer-'+x['id'],partId=pid(x['asset']),position=x['p'],rotation=x['r'],explode=x['ex']))
def model(id,title,subset,initial=None):
 return dict(id=id,title=title,subtitle='Клипсы обивки · прорезь · противошумная прокладка',group='structure',description=cert,sources=src,direction=[1.2,1.15,-1.5],groups=copy.deepcopy(subset),initialVisible=[i['id'] for g in subset for i in g['instances']] if initial is None else initial)
a=model('body_rear_seat_retainers','Крепления обивки и противошумная прокладка заднего сиденья',list(groups.values()));subs=[a]
for n,label in labels.items():
 subs.append(model('body_rear_seat_retainers_'+n,label+' · клипсы и крепления',[g for g in a['groups'] if g['id'].startswith(n+'-')]))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(v for v in vd['assemblies'] if v['id']=='vehicle_systems')
prefix='body-rear-seat-retainers';car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[s for s in car['sections'] if not s['id'].startswith(prefix+'-')];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')]
for side,ru in [('rh','Правой'),('lh','Левой')]:
 sec=dict(id=prefix+'-'+side,title=ru+' спинки: клипсы и прокладка',sourceAssembly=a['id'],groupIds=[]);car['sections'].append(sec)
 for g in a['groups']:
  if not g['id'].startswith(side+'-'):continue
  q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in g['instances']:
   uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':i['explode']});
   if not i['id'].endswith('silencer'):car['initialVisible'].append(uid)
  car['groups'].append(q)
car['sources']=list(dict.fromkeys(car['sources']+src))
ap=P/'assemblies.json';ad=json.loads(ap.read_text());lookup={v['id']:v for v in ad['assemblies']}
for id,title,prior_id in [('body_rear_seat_finished','Заднее сиденье с обивкой, клипсами и шумоизоляцией','body_rear_seat_complete'),('body_rear_seat_finished_mounted','Заднее сиденье в кузове с полным комплектом обивки','body_rear_seat_complete_mounted'),('body_rear_seat_retainer_frames','Крепления обивки на каркасах задних спинок','body_rear_seat_controls_frames')]:
 prior=lookup[prior_id];local=copy.deepcopy(a['groups'])
 for g in prior['groups']:
  q=copy.deepcopy(g);q['id']='base-rear-'+q['id'];local.append(q)
 initial=prior['initialVisible']+[i for i in a['initialVisible'] if not i.endswith('silencer') or id.endswith('frames')]
 subs.append(model(id,title,local,initial))
# Point out what was changed in the original frame and cloth asset records.
for p in reg['parts']:
 if p['id'].startswith('body.structure.rear_seat_back_') and ('_frame_' in p['id'] or '_cover_' in p['id']):
  if 'клипс' not in p['geometryCertainty']:p['geometryCertainty']+=' Добавлены условные станции клипс, реальные отверстия в ткани и отдельные штампованные язычки в составе каркаса; места по VIN уточнить.'
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
ad['assemblies']=[v for v in ad['assemblies'] if v['id'] not in {p['id'] for p in subs}]+subs;ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for v in subs+[car]:
 ii=[i for g in v['groups'] for i in g['instances']];print(v['id'],len(ii),len({i['partId'] for i in ii}),len(v['initialVisible']),len(v.get('sections',[])),len(v.get('physicalAliases',{})))
