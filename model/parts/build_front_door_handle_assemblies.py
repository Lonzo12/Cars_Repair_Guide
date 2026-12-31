import copy,json
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/front-door-lock-handle-05-1997-9705','https://xparts.kbsr.co.jp/chassis/EXZ10/lock-cylinder-set-05-1997-9705','https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=139','https://sp.beforward.jp/toyota/raum/bf30976/id/24556/']
cert='Оригинальная учебная реконструкция наружных ручек EXZ10 по каталогу, руководству и фотографиям автомобиля первого поколения. Форма, размеры, исполнение креплений и внутреннего рычага оценочные. Цилиндр показан как непрозрачная сервисная деталь без реальной секретной геометрии. Чёрное исполнение, существуют цветовые варианты. Ход и прочность не подтверждены; точную комплектацию проверять по номеру кузова.'
data=json.loads((P/'front_door_handle_positions.json').read_text())
def pid(n):return 'body.structure.door_handle_'+n.replace('-','_')
names={
 'handle-bolt':('Болт крепления наружной ручки','Exterior handle mounting bolt','69210/69220 (монтажный элемент)'),
 'hinge-pin':('Ось шарнира наружной ручки','Handle hinge pin','69210/69220 (внутренний элемент)'),
 'long-pin':('Удлинённая ось возвратной пружины','Long return spring hinge pin','69210/69220 (внутренний элемент)'),
 'return-spring':('Возвратная винтовая пружина ручки','Exterior handle return spring','69210/69220 (внутренний элемент)'),
 'hinge-washer':('Дистанционная шайба шарнира ручки','Handle hinge spacer washer','69210/69220 (внутренний элемент)'),
 'lock-cylinder':('Цилиндр замка двери, непрозрачный сервисный корпус','Opaque exterior door lock cylinder','69051-46011 / 69052-46011 (вариант уточнять)'),
 'cylinder-clip':('Съёмный С-образный фиксатор цилиндра замка','Door lock cylinder retaining clip','69759-16020 / 69759-16030'),
 'cylinder-seal':('Уплотнение наружного цилиндра замка','Door lock cylinder seal','69051/69052 (состав узла)'),
 'rod-clip':('Пластиковый фиксатор тяги наружной ручки','Exterior handle rod snap','69293-12050 / 69293-12060'),
 'gasket':('Уплотнительная прокладка наружной ручки','Exterior handle gasket','69210/69220 (состав узла)'),
 'bezel':('Наружная рамка ручки с проёмами','Exterior handle bezel','69210/69220 (состав узла)'),
 'paddle':('Подвижная наружная ручка открывания','Exterior door handle paddle','69210/69220'),
 'base':('Внутренняя опорная пластина и шарнирные вилки','Exterior handle base plate','69221/69222'),
 'cylinder-bracket':('Кронштейн наружной ручки и цилиндра','Outside handle lock cylinder support bracket','69221/69222 (состав узла)'),
 'link-arm':('Рычаг соединения наружной ручки с тягой','Handle operation link lever','69210/69220 (внутренний элемент)')
}
rp=P/'parts.json';reg=json.loads(rp.read_text());new=[]
for n in data['assets']:
 side=n[-2:] if n.endswith(('-rh','-lh')) else '';key=n[:-3] if side else n
 ru,en,ref=names[key]
 if key in ('base','cylinder-bracket'):ref='69221-46010' if side=='rh' else '69222-46020'
 if key in ('bezel','paddle','gasket','link-arm'):
  ref='69210-46010 / 69210-46020 (цветовые варианты)' if side=='rh' else '69220-46010 / 69220-46020 (цветовые варианты)'
 if side:ru+=' '+('правой двери' if side=='rh' else 'левой двери');en+=' '+side.upper()
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/body-door-handle-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=24))
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.door_handle_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={}
def group(side,g):
 return groups.setdefault(side+'-'+g,dict(id=side+'-'+g,title=({'outer':'Наружная рамка, ручка и прокладка','inner':'Опорная пластина, шарниры и крепёж','lock':'Корпус цилиндра, кронштейн и фиксатор','context':'Существующая наружная панель двери'}[g]+' '+('правой' if side=='rh' else 'левой')+' двери'),instances=[]))
for x in data['instances']:
 group(x['side'],x['g'])['instances'].append(dict(id=x['id'],partId=pid(x['name']),position=x['p'],rotation=x['rot'],explode=x['ex']))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']}
canonical={}
for side in ('rh','lh'):
 source='body-front-doors/outer-'+side;i=existing[source];name='existing-outer-'+side;canonical[name]=source
 group(side,'context')['instances'].append(dict(id=name,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
def local(id,title,pick,direction):
 gg=copy.deepcopy([g for g in groups.values() if pick(g['id'])])
 return dict(id=id,title=title,subtitle='Наружная ручка · опорная пластина · шарниры · цилиндр замка',group='structure',description=cert,sources=src,direction=direction,groups=gg,initialVisible=[i['id'] for g in gg for i in g['instances'] if not i['id'].startswith('existing-')])
a=local('body_front_door_handles','Наружные ручки и цилиндры передних дверей Toyota Raum EXZ10',lambda g:True,[1.5,.55,.8])
r=local('body_front_door_handle_rh','Наружная ручка правой передней двери',lambda g:g.startswith('rh-'),[1.5,.45,.8])
l=local('body_front_door_handle_lh','Наружная ручка левой передней двери',lambda g:g.startswith('lh-'),[-1.5,.45,.8])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ids={x['id'] for x in [a,r,l]};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,r,l];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-door-handle'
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
if ' · наружные ручки дверей' not in car['subtitle']:car['subtitle']+=' · наружные ручки дверей'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,r,l,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
