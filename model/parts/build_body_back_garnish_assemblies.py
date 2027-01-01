"""Register exterior garnish and both T10 rear licence lights."""
from pathlib import Path
import json,copy
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/rear-moulding-05-1997-9705','https://xparts.kbsr.co.jp/catalog/M/a1e/a1e4a6f9a28886c4cbbc16acfde31acc.png','https://xparts.kbsr.co.jp/chassis/EXZ10/rear-license-plate-lamp-05-1997-9705','https://xparts.kbsr.co.jp/catalog/M/ec5/ec5fc033a4c66e24a8e8e9c34d43d825.png','https://www.stanley-electric.com/en/products/search-by-car/toyota/t0622.html','https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=167','https://www.picknbuy24.com/detail/?refno=0120109877']
cert='Оригинальная учебная реконструкция наружной накладки и двух фонарей номера EXZ10 по EPC 750204-A/810437-A, каталогу Stanley и фото рестайлинга 2000. Две физические лампы T10 12В 5Вт используют существующую модель передней габаритной лампы с теми же каталожными номерами (без копии модели). Одна центральная гайка и две боковые клипсы соответствуют рисункам снятия в руководстве. Контуры, патроны, оптические поверхности, цвета условных проводов, форма и резьба крепежа оценочные; не заводская CAD, не фотометрия, не схема проводки. Номерной знак не добавлен; воспроизведены его подушки. Проверять номера деталей и применяемость по VIN/номеру кузова.'
d=json.loads((P/'body_back_garnish_positions.json').read_text())
def pid(n):return 'electric.headlamp.position_bulb' if n=='reuse:T10' else 'body.structure.back_garnish_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text());reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.back_garnish_')]
for n,k in d['assets'].items():
 reg['parts'].append(dict(id=pid(n),nameRu=k['ru'],nameEn=k['en'],asset='public/parts/raum-5efe/body-back-garnish-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2003 2WD; учебная реконструкция',oemReference=k['ref'],dimensionsMm=None,origin='glTF metres; common body datum',category='electrical' if n.startswith('lamp-') else 'structure',sources=src,geometryCertainty=cert,minimumTriangles=24))
# This physical T10 type serves two different circuits; preserve the
# canonical shared asset and ID while making the catalogue label accurate.
shared=next(p for p in reg['parts'] if p['id']=='electric.headlamp.position_bulb')
shared['nameRu']='Лампа T10 12 В 5 Вт (габарит и подсветка номера)'
shared['nameEn']='T10 12V 5W front position and rear license plate bulb'
shared['sources']=list(dict.fromkeys(shared['sources']+[src[2],src[4]]))
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');old={i['id']:i for g in car['groups'] for i in g['instances']}
groups={k:dict(id=k,title=t,instances=[]) for k,t in [('garnish','Наружная накладка и две подушки номера'),('lights-rh','Правый фонарь номера: лампа, патрон, рассеиватель'),('lights-lh','Левый фонарь номера: лампа, патрон, рассеиватель'),('hardware','Болты, гайки, кольца и клипса накладки'),('body-context','Существующая задняя дверь и ручка')]}
for i in d['instances']:
 g=i['group']
 if g=='lights':g='lights-'+i['id'].split('-')[-1] if not i['id'].startswith('lamp-terminal-') else 'lights-'+i['id'].split('-')[-2]
 groups[g]['instances'].append(dict(id=i['id'],partId=pid(i['asset']),position=i['p'],rotation=i['r'],explode=i['ex']))
aliases={}
for j,source in enumerate(['body-back-door/outer-panel','body-back-door/inner-panel','body-back-handle/bezel','body-back-handle/paddle','body-back-glazing/pane']):
 i=old[source];n='existing-'+str(j);aliases[n]=source;groups['body-context']['instances'].append(dict(id=n,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
visible={i['id'] for i in d['instances'] if i['visible']}
def local(id,title,subtitle,keys,group='structure'):
 gg=[copy.deepcopy(groups[k]) for k in keys]
 return dict(id=id,title=title,subtitle=subtitle,group=group,description=cert,sources=src,direction=[.4,.25,-1.6],groups=gg,initialVisible=[i['id'] for g in gg for i in g['instances'] if i['id'] in visible])
a=local('body_back_garnish','Наружная накладка и подсветка номера Toyota Raum EXZ10','Накладка · два T10 · рассеиватели · крепёж · подушки',list(groups))
b=local('body_license_lamps','Фонари подсветки номера Toyota Raum EXZ10','Две лампы T10 · патроны · прозрачные рассеиватели',['lights-rh','lights-lh'],'electrical')
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ids={x['id'] for x in (a,b)};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,b];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-back-garnish';car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[g for g in car['sections'] if g['id']!=prefix];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
sec=dict(id=prefix,title=a['title'],sourceAssembly=a['id'],groupIds=[],sharedInstanceIds=list(aliases.values()));car['sections'].append(sec)
for g in a['groups']:
 if g['id'].endswith('-context'):continue
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':[0,.025,-.12]})
  if i['id'] in visible:car['initialVisible'].append(uid)
 car['groups'].append(q)
for k,v in aliases.items():car['physicalAliases'][prefix+'/'+k]=v
car['sources']=list(dict.fromkeys(car['sources']+src))
if ' · накладка номера и подсветка' not in car['subtitle']:car['subtitle']+=' · накладка номера и подсветка'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,b,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
