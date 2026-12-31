import copy,json
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/front-door-lock-handle-05-1997-9705','https://xparts.kbsr.co.jp/chassis/EXZ10/lock-cylinder-set-05-1997-9705','https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=139','https://sp.beforward.jp/toyota/raum/bf30976/id/24556/']
cert='Оригинальная учебная реконструкция наружных частей защёлки и ответной скобы по каталогу EXZ10 и руководству, стр. 139. Форма, размеры, отверстия и крепления оценочные. Корпус непрозрачный, без воспроизведения функциональной внутренней геометрии замка; положение скобы и сопряжение условные. Не руководство по регулировке или ремонту. Исполнение проверять по номеру кузова.'
data=json.loads((P/'front_door_latch_positions.json').read_text())
def pid(n):return 'body.structure.door_latch_'+n.replace('-','_')
names={
 'striker-screw':('Винт крепления ответной скобы','Striker mounting screw','69410 (крепёж узла)'),
 'latch-screw':('Винт крепления корпуса защёлки','Latch mounting screw','69310/69320 (крепёж узла)'),
 'striker-washer':('Шайба крепления ответной скобы','Striker washer','69410 (крепёж узла)'),
 'latch-washer':('Шайба крепления защёлки','Latch washer','69310/69320 (крепёж узла)'),
 'striker-bar':('П-образная ответная скоба','Exterior striker loop','69410-20070 (элемент узла)'),
 'striker-plate':('Опорная пластина ответной скобы','Striker mounting plate','69410-20070'),
 'striker-shim':('Прокладка ответной скобы','Striker shim','69410 (состав узла; оценочно)'),
 'edge-flange':('Задняя монтажная отбортовка двери','Door rear edge mounting flange','67001/67002 (элемент панели)'),
 'case-gasket':('Прокладка крепления защёлки','Latch housing gasket','69310/69320 (состав узла; оценочно)'),
 'latch-face':('Наружная монтажная пластина защёлки','Latch exterior mounting plate','69310/69320 (состав узла)'),
 'housing':('Непрозрачный корпус защёлки двери','Opaque latch housing','69310/69320')
}
rp=P/'parts.json';reg=json.loads(rp.read_text());new=[]
for n in data['assets']:
 side=n[-2:] if n.endswith(('-rh','-lh')) else '';key=n[:-3] if side else n
 ru,en,ref=names[key]
 if key in ('case-gasket','latch-face','housing'):ref='69310-46020' if side=='rh' else '69320-46021'
 if side:ru+=' '+('правой двери' if side=='rh' else 'левой двери');en+=' '+side.upper()
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/body-door-latch-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=24))
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.door_latch_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={}
def group(side,g):
 return groups.setdefault(side+'-'+g,dict(id=side+'-'+g,title=({'striker':'Ответная скоба и крепёж','mount':'Монтажная отбортовка и винты','latch':'Корпус защёлки и уплотнение','context':'Существующие панели двери и средняя стойка'}[g]+' '+('правой' if side=='rh' else 'левой')+' двери'),instances=[]))
for x in data['instances']:
 group(x['side'],x['g'])['instances'].append(dict(id=x['id'],partId=pid(x['name']),position=x['p'],rotation=x['rot'],explode=x['ex']))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']}
canonical={}
for side in ('rh','lh'):
 for source,key in [('body-front-doors/outer-'+side,'outer'),('body-front-doors/inner-'+side,'inner'),('body-side/b-pillar-'+side,'pillar')]:
  i=existing[source];name='existing-'+key+'-'+side;canonical[name]=source
  group(side,'context')['instances'].append(dict(id=name,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
def local(id,title,pick,direction):
 gg=copy.deepcopy([g for g in groups.values() if pick(g['id'])])
 return dict(id=id,title=title,subtitle='Защёлка · ответная скоба · крепления · средняя стойка',group='structure',description=cert,sources=src,direction=direction,groups=gg,initialVisible=[i['id'] for g in gg for i in g['instances'] if not i['id'].startswith('existing-')])
a=local('body_front_door_latches','Защёлки и ответные скобы передних дверей Toyota Raum EXZ10',lambda g:True,[1.5,.55,.8])
r=local('body_front_door_latch_rh','Защёлка и скоба правой передней двери',lambda g:g.startswith('rh-'),[1.5,.45,.8])
l=local('body_front_door_latch_lh','Защёлка и скоба левой передней двери',lambda g:g.startswith('lh-'),[-1.5,.45,.8])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ids={x['id'] for x in [a,r,l]};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,r,l];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-door-latch'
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
if ' · защёлки передних дверей' not in car['subtitle']:car['subtitle']+=' · защёлки передних дверей'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,r,l,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
