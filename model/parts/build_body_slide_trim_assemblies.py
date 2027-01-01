"""Register original rear rear sliding door trim with canonical door context aliases."""
import json,copy
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/rear-door-panel-glass-05-1997-08-2002-9705-0208','https://partsouq.com/en/catalog/toyota/diagram/JP/1999/RAUM/EXZ15-AHSSK/catalog/146110/category/3/diagram/6705/illustration/670682B','https://baza.drom.ru/g18551550331.html','https://xparts.kbsr.co.jp/chassis/EXZ10/switch-relay-computer-05-1997-front-rear-door-roof-9705']
cert='Оригинальная учебная реконструкция карт задних сдвижных дверей EXZ10. Каталог подтверждает 67630/67640-46030-B2 и фиксаторы 67771-12050; фотографии комплекта FC10 автомобиля EXZ15 2000 года показывают тёмно-серые карты с цельной асимметричной тканевой вставкой, круглым отверстием внутренней рукояти и малым прямоугольным проёмом кнопки. Текстура ткани создана заново, без копирования фотографии; размеры, контуры, мягкая подложка, расположение и форма креплений оценочные. Шесть условных креплений на существующих отверстиях. Нет вымышленных подлокотника, кармана или динамика передней двери. Не заводская CAD и не руководство по монтажу; вариант отделки проверять по номеру кузова.'
data=json.loads((P/'body_slide_trim_positions.json').read_text())
def pid(n):return 'body.structure.slide_trim_'+n.replace('-','_')
names={
 'card':('Формованная карта задней сдвижной двери','Contoured rear sliding door trim card'),
 'foam':('Мягкая подложка тканевой вставки','Resilient upholstery backing'),
 'cloth':('Тканевая вставка карты с оригинальной текстурой','Woven fabric trim insert'),
 'retainer':('Пластиковый фиксатор дверной карты','Rear trim push retainer'),
 'felt-pad':('Противодребезговая прокладка фиксатора','Trim retainer anti-rattle felt pad'),
}
rp=P/'parts.json';reg=json.loads(rp.read_text());new=[]
for n in data['assets']:
 side=n[-2:] if n.endswith(('-rh','-lh')) else '';key=n[:-3] if side else n
 ru,en=names[key]
 ref=('67630-46030-B2' if side=='rh' else '67640-46030-B2' if side=='lh' else '67771-12050')+' (состав узла; реконструкция)'
 if side:ru+=' '+('правой' if side=='rh' else 'левой')+' сдвижной двери';en+=' '+side.upper()
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/body-slide-trim-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=24))
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.slide_trim_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={}
def group(side,g):
 return groups.setdefault(side+'-'+g,dict(id=side+'-'+g,title=({'panel':'Формованная дверная карта и верхний бортик','upholstery':'Тканевая вставка и подложка','mount':'Фиксаторы и противодребезговые прокладки','context':'Существующая внутренняя панель и уплотнитель','handle':'Существующая внутренняя рукоять с опорами'}[g]+' '+('правой' if side=='rh' else 'левой')+' сдвижной двери'),instances=[]))
for x in data['instances']:
 group(x['side'],x['g'])['instances'].append(dict(id=x['id'],partId=pid(x['name']),position=x['p'],rotation=x['rot'],explode=x['ex']))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']}
canonical={}
for side in ('rh','lh'):
 for source,key in [('body-rear-slide-doors/inner-'+side,'inner'),('body-slide-glass/inner-belt-'+side,'inner-belt')]:
  i=existing[source];name='existing-'+key+'-'+side;canonical[name]=source
  group(side,'context')['instances'].append(dict(id=name,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
 for source,i in existing.items():
  if source.startswith('body-slide-inside/') and source.endswith('-'+side):
   name='existing-'+source.split('/')[1];canonical[name]=source
   group(side,'handle')['instances'].append(dict(id=name,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
def local(id,title,pick,direction):
 gg=copy.deepcopy([g for g in groups.values() if pick(g['id'])])
 return dict(id=id,title=title,subtitle='Формованная карта · тканевая вставка · подложка · крепёж',group='structure',description=cert,sources=src,direction=direction,groups=gg,initialVisible=[i['id'] for g in gg for i in g['instances'] if not g['id'].endswith('-context')])
a=local('body_slide_trims','Карты задних сдвижных дверей Toyota Raum EXZ10',lambda g:True,[1.5,.45,.65])
r=local('body_slide_trim_rh','Карта правой сдвижной двери',lambda g:g.startswith('rh-'),[-1.5,.35,.65])
l=local('body_slide_trim_lh','Карта левой сдвижной двери',lambda g:g.startswith('lh-'),[1.5,.35,.65])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ids={x['id'] for x in [a,r,l]};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,r,l];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-slide-trim'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[g for g in car['sections'] if not g['id'].startswith(prefix+'-')];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
for sub,side,s in [(r,'rh',1),(l,'lh',-1)]:
 sec=dict(id=prefix+'-'+side,title=sub['title'],sourceAssembly=sub['id'],groupIds=[],sharedInstanceIds=[v for k,v in canonical.items() if k.endswith('-'+side)]);car['sections'].append(sec)
 for g in sub['groups']:
  if g['id'].endswith(('-context','-handle')):continue
  q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in g['instances']:
   uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':sub['id'],'sourceInstanceId':i['id'],'sectionExplode':[s*.12,.06,0]});car['initialVisible'].append(uid)
  car['groups'].append(q)
for k,v in canonical.items():car['physicalAliases'][prefix+'/'+k]=v
car['sources']=list(dict.fromkeys(car['sources']+src))
if ' · карты сдвижных дверей' not in car['subtitle']:car['subtitle']+=' · карты сдвижных дверей'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,r,l,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
