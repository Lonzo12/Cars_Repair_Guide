"""Register front seat side covers and controls.
Existing seat/receiver contexts remain reusable; no physical duplication."""
import json,copy
from pathlib import Path
P=Path(__file__).resolve().parent

src=['https://toyotaepc.com/toyota/raum/JP/rear-seat-seat-track?model_dir=146110',
'https://xparts.kbsr.co.jp/catalog/M/f70/f7028958657e5f4d02a99ec92ca39557.png',
'https://autoparts.toyota.com/products/product/hook-rr-seat-cushio-7269320040',
'https://toyota.jp/ucar/catalog/brand-TOYOTA/car-RAUM/199908/1006110/']
cert='Оригинальная учебная 3D-реконструкция сплошной нижней подушки заднего сиденья X/SEPA Type F EXZ10 (07.1999–04.2002). EPC 710579P: сборка 71460-46140-B0, чехол 71075-46140-B0, подушка 71503-46011, два фиксатора 72693-20040. Не PB или FD. Каркас, опорные проволоки и П-образные скобы выделены как отдельные условные внутренние элементы; точное количество опорных проволок и конструкция креплений не подтверждены. Серый тканый материал, контуры и размеры оценочные. Крепления подогнаны к существующей учебной компоновке пола, не к измеренному кузову. Не заводская CAD, не спецификация прочности или инструкция по ремонту. Проверить модификацию и крепления по VIN и руководству Toyota.'
d=json.loads((P/'rear_seat_cushion_positions.json').read_text())
def pid(n):return 'body.structure.rear_seat_cushion_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text())
new=[dict(id=pid(n),nameRu=x['ru'],nameEn=x['en'],asset='public/parts/raum-5efe/body-rear-seat-cushion-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 X/SEPA Type F; учебная реконструкция',oemReference=x['ref'],dimensionsMm=None,origin='glTF metres, local datum; common body datum',sources=src,geometryCertainty=cert,category='structure',minimumTriangles=24) for n,x in d['assets'].items()]
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.rear_seat_cushion_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={};titles={'frame':'Проволочный каркас','support':'Опорные проволоки','loops':'П-образные скобы каркаса','hooks':'Два фиксатора в поперечине пола','pad':'Формованная сплошная подушка','cover':'Серый тканевый чехол'}
for x in d['instances']:
 k=x['group'];g=groups.setdefault(k,dict(id=k,title=titles[k],instances=[]))
 g['instances'].append(dict(id='rear-seat-cushion-'+x['id'],partId=pid(x['asset']),position=x['p'],rotation=x['r'],explode=x['ex']))
def model(id,title,subset,initial=None,direction=[1.2,1.15,1.5]):
 return dict(id=id,title=title,subtitle='Сплошная подушка · чехол · каркас · крепления',group='structure',description=cert,sources=src,direction=direction,groups=copy.deepcopy(subset),initialVisible=[i['id'] for g in subset for i in g['instances']] if initial is None else initial)
a=model('body_rear_seat_cushion','Сплошная подушка заднего сиденья SEPA',list(groups.values()),['rear-seat-cushion-cover','rear-seat-cushion-lock-hook-lh','rear-seat-cushion-lock-hook-rh'])
b=model('body_rear_seat_cushion_frame','Каркас и фиксаторы задней подушки',[g for g in a['groups'] if g['id'] not in ('pad','cover')])
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(v for v in vd['assemblies'] if v['id']=='vehicle_systems')
prefix='body-rear-seat-cushion';car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[s for s in car['sections'] if s['id']!=prefix];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')]
sec=dict(id=prefix,title='Сплошная подушка заднего сиденья',sourceAssembly=a['id'],groupIds=[]);car['sections'].append(sec)
for g in a['groups']:
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':i['explode']})
  if i['id'] in a['initialVisible']:car['initialVisible'].append(uid)
 car['groups'].append(q)
car['sources']=list(dict.fromkeys(car['sources']+src))
ap=P/'assemblies.json';ad=json.loads(ap.read_text())
floor_ids=['body-floor/center-pan','body-floor/rear-seat-mount-reinforcement','body-floor/rear-cross-front','body-floor/rear-seat-hinge-bracket-one','body-floor/rear-seat-hinge-bracket-two']
floor=[copy.deepcopy(i) for g in car['groups'] for i in g['instances'] if i['id'] in floor_ids]
assert len(floor)==5
for i in floor:
 i['explode']=[0,-.42,0]
c=model('body_rear_seat_cushion_mounted','Подушка заднего сиденья на полу кузова',a['groups']+[dict(id='floor',title='Поперечины и крепления пола кузова',instances=floor)],a['initialVisible']+floor_ids)
subs=[a,b,c]
ad['assemblies']=[v for v in ad['assemblies'] if v['id'] not in {p['id'] for p in subs}]+subs;ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for v in subs+[car]:
 ii=[i for g in v['groups'] for i in g['instances']];print(v['id'],len(ii),len({i['partId'] for i in ii}),len(v['initialVisible']),len(v.get('sections',[])),len(v.get('physicalAliases',{})))
