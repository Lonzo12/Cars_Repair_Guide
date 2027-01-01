"""Register cover and pads once; alias the existing reconstructed spare and floor."""
import json,copy
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/package-tray-panel-luggage-compartment-mat-05-1997-9705-exz10','https://xparts.kbsr.co.jp/catalog/M/edb/edb73c22adbc273ec4218427c279f02a.png','https://partsouq.com/en/catalog/toyota/diagram/JP/1999/RAUM/EXZ15-AHSSK/catalog/146110/category/3/diagram/6403/illustration/640238A','https://www.monotaro.com/g/02353827/','https://www.monotaro.com/g/03165032/']
cert='Оригинальная учебная реконструкция по EPC 640238-A, вариант с временным запасным колесом EXZ10 PB/SEPA 1998-08+: съёмная крышка 64770-46011 с круглым отверстием для пальца и выемкой, четыре одинаковых протектора 64778-16030. Форма, цвет, материал, толщина, нижние опорные рёбра и положение протекторов оценочные, под существующую учебную компоновку пола и временной запаски. Не заводская CAD; не подменять этой крышкой вариант под штатную запаску 64770-46020. Применимость проверять по VIN.'
data=json.loads((P/'spare_deck_cover_positions.json').read_text())
names={'cover':('Съёмная крышка отсека временного запасного колеса','Temporary spare wheel cover assembly','64770-46011'),'protector':('Защитная противошумная опора запасного колеса','Spare wheel protector pad','64778-16030')}
def pid(n):return 'body.structure.spare_deck_'+n
rp=P/'parts.json';reg=json.loads(rp.read_text());new=[]
for n,(ru,en,ref) in names.items():
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/body-spare-deck-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD; временная запаска; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres, local datum; common body datum',sources=src,geometryCertainty=cert,category='structure',minimumTriangles=24))
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.spare_deck_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={}
def group(k,title):
 return groups.setdefault(k,dict(id=k,title=title,instances=[]))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems')
existing={i['id']:i for g in car['groups'] for i in g['instances']}
canonical={}
for x in data['instances']:
 group(x['g'],{'cover':'Съёмная крышка','protectors':'Четыре защитные опоры'}[x['g']])['instances'].append(dict(id=x['id'],partId=pid(x['asset']),position=x['p'],rotation=x['r'],explode=x['ex']))
for tag,g,title,ids in [('floor','floor-context','Существующий пол и поперечина',['rear-pan','rear-cross-two']),('wheel','wheel-context','Существующее временное запасное колесо',['spare-wheel/tyre','spare-wheel/rim','spare-wheel/valve','spare-wheel/core','spare-wheel/cap']),('clamp','clamp-context','Существующий винт и опора крепления',['spare-clamp-anchor','spare-clamp-screw'])]:
 for source in ids:
  key='body-floor/'+source;i=existing[key];name='existing-'+source.replace('/','-');canonical[name]=key
  group(g,title)['instances'].append(dict(id=name,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
a=dict(id='body_spare_deck_cover',title='Отсек временного запасного колеса Toyota Raum EXZ10',subtitle='Крышка · протекторы · временная запаска · винт · пол',group='structure',description=cert,sources=src,direction=[1.4,1.2,-1.3],groups=list(groups.values()),initialVisible=[i['id'] for g in groups.values() for i in g['instances']])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ad['assemblies']=[v for v in ad['assemblies'] if v['id']!=a['id']]+[a];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-spare-deck'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[g for g in car['sections'] if g['id']!=prefix];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
sec=dict(id=prefix,title=a['title'],sourceAssembly=a['id'],groupIds=[],sharedInstanceIds=list(canonical.values()));car['sections'].append(sec)
for g in a['groups']:
 if g['id'].endswith('-context'):continue
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':[0,.18,-.12]})
  if i['id']=='cover':car['initialVisible'].append(uid)
 car['groups'].append(q)
for k,v in canonical.items():car['physicalAliases'][prefix+'/'+k]=v
car['sources']=list(dict.fromkeys(car['sources']+src))
if ' · отсек запасного колеса' not in car['subtitle']:car['subtitle']+=' · отсек запасного колеса'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
