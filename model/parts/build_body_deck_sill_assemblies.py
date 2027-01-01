"""Register the rear door weatherstrip and handed rainwater troughs."""
from pathlib import Path
import json,copy
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/deck-board-deck-trim-cover-05-1997-9705','https://xparts.kbsr.co.jp/catalog/M/861/8617384708f0722565c9ed0b7cc377fe.png','https://partsouq.com/en/catalog/toyota/diagram/JP/1999/RAUM/EXZ15-AHSSK/catalog/146110/category/3/diagram/6404/illustration/640245B','https://www.farpost.ru/vladivostok/zapchasti/nakladka-zamka-bagazhnika-toyota-raum-2000-6471646010b1-exz10-5e-fe-g12484737175.html']
cert='Оригинальная учебная реконструкция задней накладки порога багажника по EPC 640245-B и фото снятой детали Toyota Raum 2000 EXZ10: длинная тёмно-серая формованная оболочка с верхней полкой, нижним загибом и обратными рёбрами, без центрального отверстия замка (замок сбоку). Пять клипс 64716E согласно каталогу для 07.1999+, настоящие отверстия и посадочный отгиб нижней задней кузовной панели. Размеры, фактура, радиусы, точные позиции и форма клипс оценочные; не заводская CAD, не инструкция натурного монтажа. Сверять с VIN.'
d=json.loads((P/'body_deck_sill_positions.json').read_text())
def pid(n):return 'body.structure.deck_sill_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text());reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.deck_sill_')]
for n,k in d['assets'].items():
 reg['parts'].append(dict(id=pid(n),nameRu=k['ru'],nameEn=k['en'],asset='public/parts/raum-5efe/body-deck-sill-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2003 2WD; учебная реконструкция',oemReference=k['ref'],dimensionsMm=None,origin='glTF metres; common body datum',category='structure',sources=src,geometryCertainty=cert,minimumTriangles=24))
p0=next(p for p in reg['parts'] if p['id']=='body.structure.floor_lower_back_panel')
tail=' Дополнена условная верхняя внутренняя полка с пятью настоящими отверстиями для клипс задней облицовки; исходная штамповка и её положение сохранены.'
if tail.strip() not in p0['geometryCertainty']:p0['geometryCertainty']+=tail
p0['sources']=list(dict.fromkeys(p0['sources']+src))
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');old={i['id']:i for g in car['groups'] for i in g['instances']}
groups={k:dict(id=k,title=t,instances=[]) for k,t in [('trim','Формованная задняя накладка'),('clips','Пять съёмных клипс'),('body-context','Существующие элементы кузова и задней двери')]}
for i in d['instances']:groups[i['group']]['instances'].append(dict(id=i['id'],partId=pid(i['asset']),position=i['p'],rotation=i['r'],explode=i['ex']))
aliases={}
for j,source in enumerate(['body-floor/lower-back-panel','body-floor/rear-pan','body-floor/rear-extension-rh','body-floor/rear-extension-lh','body-back-seal/weatherstrip','body-back-seal/trough-rh','body-back-seal/trough-lh','body-back-door/inner-panel']):
 i=old[source];n='existing-'+str(j);aliases[n]=source;groups['body-context']['instances'].append(dict(id=n,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
visible={i['id'] for i in d['instances'] if i['visible']}
a=dict(id='body_deck_sill',title='Задняя накладка порога багажника Toyota Raum EXZ10',subtitle='Формованная накладка · пять клипс · общий кузовной отгиб',group='structure',description=cert,sources=src,direction=[.25,.40,1.5],groups=list(groups.values()),initialVisible=[i['id'] for g in groups.values() for i in g['instances'] if i['id'] in visible])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ad['assemblies']=[x for x in ad['assemblies'] if x['id']!=a['id']]+[a];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-deck-sill';car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[g for g in car['sections'] if g['id']!=prefix];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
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
if ' · накладка порога багажника' not in car['subtitle']:car['subtitle']+=' · накладка порога багажника'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
