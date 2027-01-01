"""Register rear bumper pieces and canonical installed body/tyre/exhaust context."""
from pathlib import Path
import json,copy
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/rear-bumper-bumper-stay-07-1999-9907','https://xparts.kbsr.co.jp/catalog/M/e64/e64d623434625d4e9f79d1b62db2d510.png','https://xparts.kbsr.co.jp/chassis/EXZ10/reflex-reflector-07-1999-9907','https://xparts.kbsr.co.jp/catalog/M/dce/dce55238ef789b2cdf9c1e0308e90a03.png','https://www.picknbuy24.com/detail/?refno=0120109877','https://www.carjunction.com/car-detail/toyota-raum-2000-25224.html']
cert='Оригинальная учебная реконструкция двухчастного заднего бампера EXZ10 рестайлинг 1999–2003 по EPC 520549B/811188-A и фотографиям 2000 года. Верхняя и нижняя оболочки, проёмы красных катафотов и крепления объёмные. Точные размеры, количество и размещение второстепенного крепежа, профиль и цвета оценочные; не заводская CAD, не расчёт удара, не монтажная инструкция. Отдельный усилитель ударной балки не моделируется без подтверждения EPC. Сверять с VIN/номером кузова и руководством.'
d=json.loads((P/'body_rear_bumper_positions.json').read_text())
def pid(n):return 'body.structure.rear_bumper_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text());reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.rear_bumper_')]
for n,k in d['assets'].items():
 reg['parts'].append(dict(id=pid(n),nameRu=k['ru'],nameEn=k['en'],asset='public/parts/raum-5efe/body-rear-bumper-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2003 2WD; учебная реконструкция',oemReference=k['ref'],dimensionsMm=None,origin='glTF metres; common body datum',category='electrical' if n.startswith('reflector') else 'structure',sources=src,geometryCertainty=cert,minimumTriangles=24))
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');old={i['id']:i for g in car['groups'] for i in g['instances']}
groups={k:dict(id=k,title=t,instances=[]) for k,t in [('covers','Верхняя и нижняя облицовки бампера'),('reflectors','Правый и левый красные катафоты'),('supports','Направляющие, держатели, кронштейны и уплотнения'),('hardware','Болты, шайбы, гайки и винты'),('body-context','Существующая задняя панель, боковины и дверь'),('running-context','Существующие задние колёса и выход глушителя')]}
for i in d['instances']:groups[i['group']]['instances'].append(dict(id=i['id'],partId=pid(i['asset']),position=i['p'],rotation=i['r'],explode=i['ex']))
aliases={}
for k,items in [('body-context',['body-floor/lower-back-panel','body-quarter/panel-rh','body-quarter/panel-lh','body-back-door/outer-panel','body-back-glazing/pane','body-rear-lamp/bezel-rh','body-rear-lamp/bezel-lh','body-rear-lamp/stop-lens-rh','body-rear-lamp/stop-lens-lh','body-rear-lamp/turn-lens-rh','body-rear-lamp/turn-lens-lh','body-rear-lamp/reverse-lens-rh','body-rear-lamp/reverse-lens-lh']),('running-context',['road-wheels/rear/rh/tyre','road-wheels/rear/lh/tyre','exhaust_system/tail-outlet'])]:
 for j,source in enumerate(items):
  i=old[source];n=k+'-'+str(j);aliases[n]=source;groups[k]['instances'].append(dict(id=n,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
visible={i['id'] for i in d['instances'] if i['visible']};all_new={i['id'] for i in d['instances']}
a=dict(id='body_rear_bumper',title='Задний бампер и катафоты Toyota Raum EXZ10',subtitle='Две облицовки · красные отражатели · кронштейны · крепёж',group='structure',description=cert,sources=src,direction=[1.2,.65,-1.6],groups=list(groups.values()),initialVisible=[i['id'] for g in groups.values() for i in g['instances'] if i['id'] in visible])
r=dict(id='body_rear_reflectors',title='Задние катафоты Toyota Raum EXZ10',subtitle='Два красных отражателя · корпуса · винты',group='electrical',description=cert,sources=src,direction=[0,.60,-1.6],groups=[copy.deepcopy(groups['reflectors']),dict(id='hardware',title='Винты крепления катафотов',instances=[copy.deepcopy(i) for i in groups['hardware']['instances'] if i['id'].startswith('reflector-screw')]),dict(id='cover-context',title='Существующая нижняя облицовка',instances=[copy.deepcopy(i) for i in groups['covers']['instances'] if i['id']=='lower-cover'])],initialVisible=[i['id'] for i in groups['reflectors']['instances']])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ids={x['id'] for x in [a,r]};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,r];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-rear-bumper';car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[g for g in car['sections'] if g['id']!=prefix];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
sec=dict(id=prefix,title=a['title'],sourceAssembly=a['id'],groupIds=[],sharedInstanceIds=list(aliases.values()));car['sections'].append(sec)
for g in a['groups']:
 if g['id'].endswith('-context'):continue
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':[0,.04,-.15]})
  if i['id'] in visible:car['initialVisible'].append(uid)
 car['groups'].append(q)
for k,v in aliases.items():car['physicalAliases'][prefix+'/'+k]=v
car['sources']=list(dict.fromkeys(car['sources']+src))
if ' · задний бампер и катафоты' not in car['subtitle']:car['subtitle']+=' · задний бампер и катафоты'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,r,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
