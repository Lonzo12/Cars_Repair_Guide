import copy,json
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/front-door-panel-glass-05-1997-9705','https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=139','https://auto.drom.ru/novosibirsk/toyota/raum/345248957.html']
cert='Оригинальная учебная реконструкция облицовки передних дверей EXZ10 по каталогу, руководству и фотографии салона Toyota Raum 2000. Форма и размеры контуров, креплений и фактуры оценочные, не заводская CAD. Узор ткани создан самостоятельно. Отдельные слои и элементы показаны для изучения; в заводском каталоге часть из них относится к единой карте двери. Подлокотники, органы управления и динамики добавляются отдельно. Цвет/комплектацию уточнять по номеру кузова.'
data=json.loads((P/'front_door_trim_positions.json').read_text())
def pid(n):return 'body.structure.door_trim_'+n.replace('-','_')
names={
 'retainer-clip':('Пластиковая клипса дверной карты','Door trim molded panel clip','67771-16170 / 90467-10161 (варианты; оценочно)'),
 'retainer-felt':('Мягкая антискрипная шайба клипсы','Door trim clip anti-rattle washer','67601/67602 (оценочно)'),
 'card':('Формованная основа дверной карты с опорами','Molded front door trim board and molded mounting towers','67601/67602'),
 'upper':('Верхняя тёмная облицовка и отворот у стекла','Front door upper belt trim skin','67601/67602 (элемент карты)'),
 'fabric-foam':('Мягкая подложка тканевой вставки','Door trim upholstery foam backing','67601/67602 (элемент карты)'),
 'fabric':('Тканевая вставка дверной карты','Door trim woven fabric insert','67601/67602 (элемент карты)'),
 'pocket':('Формованный карман двери','Door trim molded storage pocket','67601/67602 (элемент карты)'),
 'grille':('Перфорированная решётка динамика','Door trim perforated speaker grille','67601/67602 (элемент карты)')
}
rp=P/'parts.json';reg=json.loads(rp.read_text());new=[]
for n in data['assets']:
 side=n[-2:] if n.endswith(('-rh','-lh')) else '';key=n[:-3] if side else n
 ru,en,ref=names[key]
 if side:ref='67610-46030-B2 / 67610-46080-B0 (варианты)' if side=='rh' else '67620-46030-B2 / 67620-46080-B0 (варианты)'
 if side:ru+=' '+('правой двери' if side=='rh' else 'левой двери');en+=' '+side.upper()
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/body-door-trim-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=24))
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.door_trim_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={}
def group(side,g):
 return groups.setdefault(side+'-'+g,dict(id=side+'-'+g,title=({'panel':'Основа карты и верхняя облицовка','mount':'Клипсы и антискрипные прокладки','upholstery':'Ткань и мягкая подложка','pocket':'Вещевой карман','speaker':'Перфорированная решётка динамика','context':'Существующая внутренняя панель','handle-context':'Существующая внутренняя ручка'}[g]+' '+('правой' if side=='rh' else 'левой')+' двери'),instances=[]))
for x in data['instances']:
 group(x['side'],x['g'])['instances'].append(dict(id=x['id'],partId=pid(x['name']),position=x['p'],rotation=x['rot'],explode=x['ex']))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']}
canonical={}
for side in ('rh','lh'):
 for source,key,g in [('body-front-doors/inner-'+side,'inner','context')]+[('body-door-inside/'+x+'-'+side,x,'handle-context') for x in ('bezel','bowl','lever','mount-screw0','mount-screw1')]:
  i=existing[source];name='existing-'+key+'-'+side;canonical[name]=source
  group(side,g)['instances'].append(dict(id=name,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
def local(id,title,pick,direction):
 gg=copy.deepcopy([g for g in groups.values() if pick(g['id'])])
 return dict(id=id,title=title,subtitle='Основа · верхняя отделка · ткань · карман · решётка',group='structure',description=cert,sources=src,direction=direction,groups=gg,initialVisible=[i['id'] for g in gg for i in g['instances'] if not i['id'].startswith('existing-inner-')])
a=local('body_front_door_trims','Дверные карты передних дверей Toyota Raum EXZ10',lambda g:True,[1.5,.55,.8])
r=local('body_front_door_trim_rh','Дверная карта правой передней двери',lambda g:g.startswith('rh-'),[-2,.32,.6])
l=local('body_front_door_trim_lh','Дверная карта левой передней двери',lambda g:g.startswith('lh-'),[2,.32,.6])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ids={x['id'] for x in [a,r,l]};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,r,l];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-door-trim'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[g for g in car['sections'] if not g['id'].startswith(prefix+'-')];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
for sub,side,s in [(r,'rh',1),(l,'lh',-1)]:
 sec=dict(id=prefix+'-'+side,title=sub['title'],sourceAssembly=sub['id'],groupIds=[],sharedInstanceIds=[v for k,v in canonical.items() if k.endswith('-'+side)]);car['sections'].append(sec)
 for g in sub['groups']:
  if g['id'].endswith('-context'):continue
  q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in g['instances']:
   uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':sub['id'],'sourceInstanceId':i['id'],'sectionExplode':[s*.16,.08,0]});car['initialVisible'].append(uid)
  car['groups'].append(q)
for k,v in canonical.items():car['physicalAliases'][prefix+'/'+k]=v
car['sources']=list(dict.fromkeys(car['sources']+src))
if ' · облицовки передних дверей' not in car['subtitle']:car['subtitle']+=' · облицовки передних дверей'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,r,l,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
