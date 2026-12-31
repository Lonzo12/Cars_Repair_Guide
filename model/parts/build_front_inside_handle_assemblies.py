import copy,json
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/front-door-lock-handle-05-1997-9705','https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=139','https://auto.drom.ru/novosibirsk/toyota/raum/345248957.html']
cert='Оригинальная учебная реконструкция внутренней ручки EXZ10 по каталогу, руководству и фотографии салона Toyota Raum 2000. Форма, размеры и расположение оценочные, не заводская геометрия. Показаны внешняя рамка, углубление, рычаг, шарнир и отдельный крепёж; работа замка, перемещение и прочность не подтверждены. Цвет и комплектацию проверять по номеру кузова.'
data=json.loads((P/'front_inside_handle_positions.json').read_text())
def pid(n):return 'body.structure.door_inside_'+n.replace('-','_')
names={
 'pivot-pin':('Ось шарнира внутренней ручки','Interior handle pivot pin','69205/69206 (состав узла)'),
 'pivot-washer':('Дистанционная шайба шарнира','Interior handle thrust washer','69205/69206 (состав узла)'),
 'pivot-spring':('Возвратная пружина внутренней ручки','Interior handle return spring','69205/69206 (состав узла)'),
 'mount-screw':('Винт крепления внутренней ручки','Interior handle mounting screw','69205/69206 (крепёж)'),
 'mount-washer':('Опорная шайба крепления','Interior handle mounting washer','69205/69206 (крепёж)'),
 'speed-nut':('Закладная гайка крепления','Interior handle captive nut','69205/69206 (крепёж)'),
 'standoff-short':('Короткая дистанционная втулка ручки','Interior handle short spacer','69205/69206 (состав узла; оценочно)'),
 'standoff-long':('Длинная дистанционная втулка ручки','Interior handle long spacer','69205/69206 (состав узла; оценочно)'),
 'bezel':('Декоративная рамка внутренней ручки','Interior handle trim bezel','69205/69206'),
 'gasket':('Антискрипная прокладка рамки','Interior handle anti-rattle gasket','69205/69206 (состав узла; оценочно)'),
 'bowl':('Углублённый корпус внутренней ручки','Interior handle recessed bowl','69205/69206'),
 'support':('Опорная пластина внутренней ручки','Interior handle backing plate','69205/69206 (состав узла)'),
 'pivot-bracket':('Опорная вилка шарнира внутренней ручки','Interior handle pivot bracket','69205/69206 (состав узла)'),
 'lever':('Подвижный рычаг внутренней ручки','Interior handle release lever','69205/69206')
}
rp=P/'parts.json';reg=json.loads(rp.read_text());new=[]
for n in data['assets']:
 side=n[-2:] if n.endswith(('-rh','-lh')) else '';key=n[:-3] if side else n
 ru,en,ref=names[key]
 if side:ref='69205-46010-B1 (вариант)' if side=='rh' else '69206-46010-B1 (вариант)'
 if side:ru+=' '+('правой двери' if side=='rh' else 'левой двери');en+=' '+side.upper()
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/body-door-inside-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=24))
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.door_inside_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={}
def group(side,g):
 return groups.setdefault(side+'-'+g,dict(id=side+'-'+g,title=({'trim':'Декоративная рамка, корпус и прокладка','mount':'Опорная пластина и крепёж','pivot':'Рычаг, ось, вилка и пружина','context':'Существующая внутренняя панель'}[g]+' '+('правой' if side=='rh' else 'левой')+' двери'),instances=[]))
for x in data['instances']:
 group(x['side'],x['g'])['instances'].append(dict(id=x['id'],partId=pid(x['name']),position=x['p'],rotation=x['rot'],explode=x['ex']))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']}
canonical={}
for side in ('rh','lh'):
 for source,key in [('body-front-doors/inner-'+side,'inner')]:
  i=existing[source];name='existing-'+key+'-'+side;canonical[name]=source
  group(side,'context')['instances'].append(dict(id=name,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
def local(id,title,pick,direction):
 gg=copy.deepcopy([g for g in groups.values() if pick(g['id'])])
 return dict(id=id,title=title,subtitle='Углубление · ручка · ось · крепления',group='structure',description=cert,sources=src,direction=direction,groups=gg,initialVisible=[i['id'] for g in gg for i in g['instances'] if not i['id'].startswith('existing-')])
a=local('body_front_inside_handles','Внутренние ручки передних дверей Toyota Raum EXZ10',lambda g:True,[1.5,.55,.8])
r=local('body_front_inside_handle_rh','Внутренняя ручка правой передней двери',lambda g:g.startswith('rh-'),[-2,.32,.6])
l=local('body_front_inside_handle_lh','Внутренняя ручка левой передней двери',lambda g:g.startswith('lh-'),[2,.32,.6])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ids={x['id'] for x in [a,r,l]};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,r,l];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-door-inside'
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
if ' · внутренние ручки передних дверей' not in car['subtitle']:car['subtitle']+=' · внутренние ручки передних дверей'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,r,l,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
