"""Register the 1999–2003 rear combination lamp models with canonical body contexts."""
from pathlib import Path
import json,copy
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/rear-combination-lamp-05-1997-9705','https://www.stanley-electric.com/en/products/search-by-car/toyota/t0622.html','https://www.picknbuy24.com/detail/?refno=0120109877','https://commons.wikimedia.org/wiki/File:1999-2003_Toyota_Raum_rear.jpg','https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=167']
cert='Оригинальная учебная реконструкция задних фонарей Toyota Raum EXZ10 рестайлинг 1999–2003 по EPC, каталогу Stanley и фото 2000 года: красный стоп/габарит, прозрачный поворот с янтарной T20, прозрачный задний ход. Точные размеры, оптические поверхности, геометрия корпуса, крепёж, патроны и проводка оценочные; не заводская CAD и не расчёт света. Сверять с VIN/номером кузова и руководством.'
d=json.loads((P/'body_rear_lamps_positions.json').read_text())
def pid(n):return 'body.structure.rear_lamp_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text());reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.rear_lamp_')]
for n,k in d['assets'].items():
 ref=k['ref']
 if 'lens' in n or 'bezel' in n:ref=('81551-46020' if n.endswith('rh') else '81561-46020')+' (в составе рассеивателя)'
 reg['parts'].append(dict(id=pid(n),nameRu=k['ru'],nameEn=k['en'],asset='public/parts/raum-5efe/body-rear-lamp-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2003 2WD; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres; common body datum',category='electrical',sources=src,geometryCertainty=cert,minimumTriangles=24))
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']}
groups={k:dict(id=k,title=t,instances=[]) for k,t in [('rh','Правый задний фонарь: корпус, оптика, патроны и лампы'),('lh','Левый задний фонарь: корпус, оптика, патроны и лампы'),('rh-context','Правая существующая боковина и форточка'),('lh-context','Левая существующая боковина и форточка'),('body-context','Существующая задняя дверь и стекло')]}
for i in d['instances']:groups[i['group']]['instances'].append(dict(id=i['id'],partId=pid(i['asset']),position=i['p'],rotation=i['r'],explode=i['ex']))
aliases={}
for k,items in [('rh-context',['body-quarter/panel-rh','body-quarter/glass-rh']),('lh-context',['body-quarter/panel-lh','body-quarter/glass-lh']),('body-context',['body-back-door/outer-panel','body-back-glazing/pane'])]:
 for j,source in enumerate(items):
  i=existing[source];n=k+'-'+str(j);aliases[n]=source;groups[k]['instances'].append(dict(id=n,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
visible={i['id'] for i in d['instances'] if i['visible']}
def local(id,title,subset):
 gg=[copy.deepcopy(g) for g in groups.values() if g['id'] in subset];return dict(id=id,title=title,subtitle='Красный стоп/габарит · бесцветные поворот и задний ход · T20',group='electrical',description=cert,sources=src,direction=[0,.35,-1.5],groups=gg,initialVisible=[i['id'] for g in gg for i in g['instances'] if i['id'] in visible])
a=local('body_rear_lamps','Задние комбинированные фонари Toyota Raum EXZ10',list(groups));pair=[local('body_rear_lamp_'+s,t+' задний фонарь Toyota Raum EXZ10',[s,s+'-context']) for s,t in [('rh','Правый'),('lh','Левый')]]
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ids={x['id'] for x in [a,*pair]};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,*pair];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-rear-lamp';car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[g for g in car['sections'] if not g['id'].startswith(prefix+'-')];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
for s,t in [('rh','Правый'),('lh','Левый')]:
 sec=dict(id=prefix+'-'+s,title=t+' задний фонарь',sourceAssembly=a['id'],groupIds=[],sharedInstanceIds=[v for k,v in aliases.items() if k.startswith(s+'-context') or k.startswith('body-context')]);car['sections'].append(sec)
 g=groups[s];q=dict(id=prefix+'-'+s,title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':[0,.04,-.12]})
  if i['id'] in visible:car['initialVisible'].append(uid)
 car['groups'].append(q)
for k,v in aliases.items():car['physicalAliases'][prefix+'/'+k]=v
car['sources']=list(dict.fromkeys(car['sources']+src))
if ' · задние фонари' not in car['subtitle']:car['subtitle']+=' · задние фонари'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for u in (a,*pair,car):
 ii=[i for g in u['groups'] for i in g['instances']];print(u['id'],len(ii),len({i['partId'] for i in ii}),len(u['initialVisible']),len(u.get('sections',[])),len(u.get('physicalAliases',{})))
