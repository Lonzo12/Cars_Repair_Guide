"""Register the rear swing-door interior board, window surrounds and membrane."""
from pathlib import Path
import json,copy
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/back-door-panel-glass-05-1997-9705','https://xparts.kbsr.co.jp/catalog/M/7b4/7b4c888d6af348792742ad88ed76d5e7.png','https://partsouq.com/en/catalog/toyota/diagram/JP/1999/RAUM/EXZ15-AHSSK/catalog/146110/category/3/diagram/6708/illustration/670681B','https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=142','https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=167']
cert='Оригинальная учебная реконструкция внутренней отделки задней распашной двери Toyota Raum EXZ10 по каталогу EPC 670681-B и рисункам руководства: формованная нижняя панель с центральной выемкой и рёбрами, отдельная U-образная нижняя отделка окна, правая и левая боковины, верхняя накладка, крышка технологических отверстий и клеевой контур. Часть одинаковых клипс переиспользует модели передней/сдвижной двери. Точные размеры, форма и количество второстепенного крепежа, тиснение, цвета и уплотнение оценочные; не заводская CAD, не инструкция натурного монтажа. Сверять с VIN и руководством.'
d=json.loads((P/'body_back_trim_positions.json').read_text())
def pid(n):return {'reuse:front':'body.structure.door_trim_retainer_clip','reuse:slide':'body.structure.slide_trim_retainer'}.get(n,'body.structure.back_trim_'+n.replace('-','_'))
rp=P/'parts.json';reg=json.loads(rp.read_text());reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.back_trim_')]
for n,k in d['assets'].items():
 reg['parts'].append(dict(id=pid(n),nameRu=k['ru'],nameEn=k['en'],asset='public/parts/raum-5efe/body-back-trim-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2003 2WD; учебная реконструкция',oemReference=k['ref'],dimensionsMm=None,origin='glTF metres; common body datum',category='structure',sources=src,geometryCertainty=cert,minimumTriangles=24))
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');old={i['id']:i for g in car['groups'] for i in g['instances']}
groups={k:dict(id=k,title=t,instances=[]) for k,t in [('trim','Нижняя внутренняя облицовка'),('window','Отделка окна: нижняя, боковая и верхняя'),('clips','Клипсы и пружинные фиксаторы'),('screen','Влагозащитная крышка и клеевой контур'),('body-context','Существующая задняя дверь, стекло, замок и электрика')]}
for i in d['instances']:groups[i['group']]['instances'].append(dict(id=i['id'],partId=pid(i['asset']),position=i['p'],rotation=i['r'],explode=i['ex']))
aliases={}
for j,source in enumerate(['body-back-door/outer-panel','body-back-door/inner-panel','body-back-glazing/pane','body-back-latch/case','body-back-wiper/mounting-plate','body-back-garnish/lamp-socket-rh','body-back-garnish/lamp-socket-lh','body-back-garnish/garnish']):
 i=old[source];n='existing-'+str(j);aliases[n]=source;groups['body-context']['instances'].append(dict(id=n,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
visible={i['id'] for i in d['instances'] if i['visible']}
a=dict(id='body_back_trim',title='Внутренняя отделка задней двери Toyota Raum EXZ10',subtitle='Нижняя панель · четыре накладки окна · влагозащитный экран · клипсы',group='structure',description=cert,sources=src,direction=[.35,.27,1.5],groups=list(groups.values()),initialVisible=[i['id'] for g in groups.values() for i in g['instances'] if i['id'] in visible])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ad['assemblies']=[x for x in ad['assemblies'] if x['id']!=a['id']]+[a];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-back-trim';car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[g for g in car['sections'] if g['id']!=prefix];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
sec=dict(id=prefix,title=a['title'],sourceAssembly=a['id'],groupIds=[],sharedInstanceIds=list(aliases.values()));car['sections'].append(sec)
for g in a['groups']:
 if g['id'].endswith('-context'):continue
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':[0,.04,.16]})
  if i['id'] in visible:car['initialVisible'].append(uid)
 car['groups'].append(q)
for k,v in aliases.items():car['physicalAliases'][prefix+'/'+k]=v
car['sources']=list(dict.fromkeys(car['sources']+src))
if ' · внутренняя отделка задней двери' not in car['subtitle']:car['subtitle']+=' · внутренняя отделка задней двери'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
