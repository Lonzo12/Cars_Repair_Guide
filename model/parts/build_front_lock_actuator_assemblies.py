import copy,json
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/front-door-lock-handle-05-1997-9705','https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=139','https://partsworld.co.nz/parts/toyota/raum/1745_exz10/21_rhf%20door%20%26%20components']
cert='Оригинальная учебная реконструкция внешних электроприводов замков EXZ10 по каталогу и фотографии переднего правого узла. Форма, размеры, размещение, крепления и разъём оценочные, не заводская CAD. Корпус непрозрачный; не воспроизводятся внутреннее устройство замка, функциональная кинематика, электрическая распиновка и подключения. Форма левого корпуса условно зеркальная. Комплектацию проверять по номеру кузова.'
data=json.loads((P/'front_lock_actuator_positions.json').read_text())
def pid(n):return 'body.structure.door_actuator_'+n.replace('-','_')
names={
 'mount-screw':('Винт крепления кронштейна электропривода','Door actuator mounting screw','69110/69120 (крепёж)'),
 'case-screw':('Винт наружной крышки электропривода','Door actuator cover screw','69110/69120 (элемент узла)'),
 'mount-washer':('Опорная шайба кронштейна','Door actuator mounting washer','69110/69120 (крепёж)'),
 'captive-nut':('Закладная гайка кронштейна','Door actuator captive nut','69110/69120 (крепёж)'),
 'spacer-short':('Короткая дистанционная втулка крепления','Actuator short mounting spacer','69110/69120 (оценочно)'),
 'spacer-medium':('Средняя дистанционная втулка крепления','Actuator medium mounting spacer','69110/69120 (оценочно)'),
 'spacer-long':('Длинная дистанционная втулка крепления','Actuator long mounting spacer','69110/69120 (оценочно)'),
 'outlet-boot':('Резиновый вывод жгута электропривода','Actuator pigtail rubber boot','69110/69120 (элемент узла)'),
 'cable-clip':('Фиксатор жгута электропривода','Actuator harness clip','69110/69120 (элемент узла)'),
 'connector-terminal':('Условный контакт разъёма без назначения','Illustrative connector contact','69110/69120 (оценочно; не распиновка)'),
 'support':('Штампованный кронштейн электропривода','Door actuator support bracket','69110/69120'),
 'housing':('Непрозрачный наружный корпус электропривода','Opaque door actuator housing','69110/69120'),
 'gasket':('Уплотнение наружной крышки','Actuator cover gasket','69110/69120 (оценочно)'),
 'cover':('Съёмная наружная крышка электропривода','Door actuator exterior cover','69110/69120'),
 'pigtail':('Наружная оболочка короткого жгута','Actuator external pigtail sheath','69110/69120'),
 'connector-shell':('Наружный корпус разъёма жгута','Actuator pigtail connector shell','69110/69120 (оценочно)'),
 'connector-retainer':('Задняя вставка разъёма','Actuator connector rear retainer','69110/69120 (оценочно)'),
 'wire0':('Условный провод жгута, красная оболочка','Illustrative harness wire red','69110/69120 (не распиновка)'),
 'wire1':('Условный провод жгута, зелёная оболочка','Illustrative harness wire green','69110/69120 (не распиновка)'),
 'wire2':('Условный провод жгута, светлая оболочка','Illustrative harness wire cream','69110/69120 (не распиновка)'),
 'wire3':('Условный провод жгута, чёрная оболочка','Illustrative harness wire black','69110/69120 (не распиновка)')
}
rp=P/'parts.json';reg=json.loads(rp.read_text());new=[]
for n in data['assets']:
 side=n[-2:] if n.endswith(('-rh','-lh')) else '';key=n[:-3] if side else n
 ru,en,ref=names[key]
 if side:ref='69110-46020 (узел)' if side=='rh' else '69120-46011 (узел)'
 if side:ru+=' '+('правой двери' if side=='rh' else 'левой двери');en+=' '+side.upper()
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/body-door-actuator-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=24))
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.door_actuator_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={}
def group(side,g):
 return groups.setdefault(side+'-'+g,dict(id=side+'-'+g,title=({'case':'Наружный корпус, крышка и уплотнение','mount':'Кронштейн и отдельный крепёж','harness':'Жгут, гофра и фиксатор','connector':'Разъём и условные контакты','context':'Существующая внутренняя панель и защёлка'}[g]+' '+('правой' if side=='rh' else 'левой')+' двери'),instances=[]))
for x in data['instances']:
 group(x['side'],x['g'])['instances'].append(dict(id=x['id'],partId=pid(x['name']),position=x['p'],rotation=x['rot'],explode=x['ex']))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']}
canonical={}
for side in ('rh','lh'):
 for source,key in [('body-front-doors/inner-'+side,'inner'),('body-door-latch/housing-'+side,'latch')]:
  i=existing[source];name='existing-'+key+'-'+side;canonical[name]=source
  group(side,'context')['instances'].append(dict(id=name,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
def local(id,title,pick,direction):
 gg=copy.deepcopy([g for g in groups.values() if pick(g['id'])])
 return dict(id=id,title=title,subtitle='Внешний корпус · кронштейн · жгут · разъём',group='structure',description=cert,sources=src,direction=direction,groups=gg,initialVisible=[i['id'] for g in gg for i in g['instances'] if not i['id'].startswith('existing-')])
a=local('body_front_lock_actuators','Электроприводы замков передних дверей Toyota Raum EXZ10',lambda g:True,[1.5,.55,.8])
r=local('body_front_lock_actuator_rh','Электропривод правой передней двери',lambda g:g.startswith('rh-'),[-2,.32,.6])
l=local('body_front_lock_actuator_lh','Электропривод левой передней двери',lambda g:g.startswith('lh-'),[2,.32,.6])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ids={x['id'] for x in [a,r,l]};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,r,l];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-door-actuator'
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
if ' · электроприводы передних дверей' not in car['subtitle']:car['subtitle']+=' · электроприводы передних дверей'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,r,l,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
