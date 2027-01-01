"""Register cover and pads once; alias the existing reconstructed spare and floor."""
import json,copy
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/package-tray-panel-luggage-compartment-mat-05-1997-9705-exz10','https://xparts.kbsr.co.jp/catalog/M/edb/edb73c22adbc273ec4218427c279f02a.png','https://partsouq.com/en/catalog/toyota/diagram/JP/1999/RAUM/EXZ15-AHSSK/catalog/146110/category/3/diagram/6403/illustration/640238A','https://www.monotaro.com/g/02353827/','https://www.monotaro.com/g/03165032/']
cert='Оригинальная учебная реконструкция по EPC 640238-A, вариант с временным запасным колесом EXZ10 PB/SEPA 1998-08+: съёмная крышка 64770-46011 с круглым отверстием для пальца и выемкой, четыре одинаковых протектора 64778-16030. Форма, цвет, материал, толщина, нижние опорные рёбра и положение протекторов оценочные, под существующую учебную компоновку пола и временной запаски. Не заводская CAD; не подменять этой крышкой вариант под штатную запаску 64770-46020. Применимость проверять по VIN.'
data=json.loads((P/'spare_deck_cover_positions.json').read_text())
carrier_src=['https://xparts.kbsr.co.jp/chassis/EXZ10/spare-wheel-carrier-05-1997-9705','https://xparts.kbsr.co.jp/catalog/M/6f6/6f64fede53da50d2643c1cada6095a19.png','https://partsouq.com/en/catalog/toyota/diagram/JP/1999/RAUM/EXZ15-AHSSK/catalog/146110/category/3/diagram/5104/illustration/510121','https://www.toyotapartsnow.com/oem/toyota~clamp-spare-wheel-cover~64777-32030','https://www.toyotapartsnow.com/resources/encry/actual-picture/tpn/large/eb9b8a6e6f667412f6f1aecbdbd2a869/e687589980f259be164d4a035d08aef4.jpg','https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=16']
carrier_cert='Оригинальная учебная реконструкция по EPC 510121: отдельный прижим крышки 64777-32030 с двумя округлыми выступами и открытой металлической гайкой и прижим докатки 51900-18010 с штампованной чашкой, крыльями и верхней шпилькой. Форма фиксатора по фото, размеры, профиль резьбы и посадка оценочные. Геометрия верхней шпильки адаптирована к существующему учебному отсеку; не заводская CAD, не чертёж для изготовления и не инструкция по моменту затяжки. Сверять VIN и заводское руководство.'
carrier_pos=json.loads((P/'spare_carrier_positions.json').read_text())
data['instances'].insert(1,dict(id='cover_clamp',asset='cover_clamp',p=carrier_pos['spare-cover-clamp'],r=[0,0,0],g='retainer',ex=[0,1.12,0],visible=True))
names={'cover':('Съёмная крышка отсека временного запасного колеса','Temporary spare wheel cover assembly','64770-46011'),'protector':('Защитная противошумная опора запасного колеса','Spare wheel protector pad','64778-16030')}
names['cover_clamp']=('Штатный круглый фиксатор крышки запасного колеса','Spare wheel cover clamp with captured nut','64777-32030')
def pid(n):return 'body.structure.spare_deck_'+n
rp=P/'parts.json';reg=json.loads(rp.read_text());new=[]
for n,(ru,en,ref) in names.items():
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset=('public/parts/raum-5efe/body-floor-spare-cover-clamp.glb' if n=='cover_clamp' else 'public/parts/raum-5efe/body-spare-deck-'+n+'.glb'),variant='Toyota Raum EXZ10 1999–2002 2WD; временная запаска; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres, local datum; common body datum',sources=carrier_src if n=='cover_clamp' else src,geometryCertainty=carrier_cert if n=='cover_clamp' else cert,category='structure',minimumTriangles=24))
# Do not create a duplicate wheel carrier: refit the existing catalogue ID.
for p in reg['parts']:
 if p['id']=='body.structure.floor_spare_clamp_screw':
  p.update(nameRu='Прижимной винт временного запасного колеса со ступицей и верхней резьбой',nameEn='Temporary spare wheel carrier assembly',oemReference='51900-18010',sources=list(dict.fromkeys(p['sources']+carrier_src[:3])),geometryCertainty=carrier_cert)
old=reg['parts'];indices=[i for i,p in enumerate(old) if p['id'].startswith('body.structure.spare_deck_')]
pin=indices[0] if indices else len(old)
reg['parts']=[p for p in old if not p['id'].startswith('body.structure.spare_deck_')]
reg['parts'][pin:pin]=new
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={}
def group(k,title):
 return groups.setdefault(k,dict(id=k,title=title,instances=[]))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems')
existing={i['id']:i for g in car['groups'] for i in g['instances']}
canonical={}
for x in data['instances']:
 group(x['g'],{'cover':'Съёмная крышка','retainer':'Отдельный фиксатор крышки','protectors':'Четыре защитные опоры'}[x['g']])['instances'].append(dict(id=x['id'],partId=pid(x['asset']),position=x['p'],rotation=x['r'],explode=x['ex']))
for tag,g,title,ids in [('floor','floor-context','Существующий пол и поперечина',['rear-pan','rear-cross-two']),('wheel','wheel-context','Существующее временное запасное колесо',['spare-wheel/tyre','spare-wheel/rim','spare-wheel/valve','spare-wheel/core','spare-wheel/cap']),('clamp','clamp-context','Существующий винт и опора крепления',['spare-clamp-anchor','spare-clamp-screw'])]:
 for source in ids:
  key='body-floor/'+source;i=existing[key];name='existing-'+source.replace('/','-');canonical[name]=key
  group(g,title)['instances'].append(dict(id=name,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
a=dict(id='body_spare_deck_cover',title='Отсек временного запасного колеса Toyota Raum EXZ10',subtitle='Крышка · протекторы · временная запаска · винт · пол',group='structure',description=cert+' '+carrier_cert,sources=src+carrier_src,direction=[1.4,1.2,-1.3],groups=list(groups.values()),initialVisible=[i['id'] for g in groups.values() for i in g['instances']])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());old=ad['assemblies'];ix=next((i for i,v in enumerate(old) if v['id']==a['id']),len(old))
ad['assemblies']=[v for v in old if v['id']!=a['id']]
ad['assemblies'][ix:ix]=[a];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-spare-deck'
gi=next((i for i,g in enumerate(car['groups']) if g['id'].startswith(prefix+'-')),len(car['groups']))
si=next((i for i,g in enumerate(car['sections']) if g['id']==prefix),len(car['sections']))
vi=next((i for i,g in enumerate(car['initialVisible']) if g.startswith(prefix+'/')),len(car['initialVisible']))
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[g for g in car['sections'] if g['id']!=prefix];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
sec=dict(id=prefix,title=a['title'],sourceAssembly=a['id'],groupIds=[],sharedInstanceIds=list(canonical.values()));car['sections'].insert(si,sec)
for g in a['groups']:
 if g['id'].endswith('-context'):continue
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':[0,.18,-.12]})
  if i['id'] in ('cover','cover_clamp'):
   car['initialVisible'].insert(vi,uid);vi+=1
 car['groups'].insert(gi,q);gi+=1
for k,v in canonical.items():car['physicalAliases'][prefix+'/'+k]=v
car['sources']=list(dict.fromkeys(car['sources']+src+carrier_src))
if ' · отсек запасного колеса' not in car['subtitle']:car['subtitle']+=' · отсек запасного колеса'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
