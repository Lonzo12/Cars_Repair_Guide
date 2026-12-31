import copy,json
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/front-door-window-regulator-hinge-05-1997-9705','https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=139','https://autoparts.toyotadirect.com/products/product/cover-door-window-r-6985520010','https://hokkaido24.ru/toyota/raum/steklopodemnik/']
cert='Оригинальная учебная реконструкция электрического стеклоподъёмника EXZ10. Компоновка мотор-редуктора по каталогу и внешнему виду узла; внутренние детали, размеры, число зубьев, магнитов, секций обмотки и контактов оценочные. Не подтверждены заводские размеры, распиновка и работа под нагрузкой. Точную комплектацию проверять по номеру кузова.'
data=json.loads((P/'front_regulator_motor_positions.json').read_text())
def pid(n):return 'body.structure.door_motor_'+n.replace('-','_')
names={
 'reducer-case':('Корпус червячного редуктора с креплениями','Cast worm reducer housing'),
 'reducer-cover':('Съёмная крышка редуктора','Reducer cover'),
 'pinion':('Выходная шестерня стеклоподъёмника','Output pinion'),
 'gear-guard':('Защитный кожух шестерни стеклоподъёмника','Regulator gear protective cap'),
 'motor-cup':('Стальной полый корпус электромотора','Steel DC motor can'),
 'brush-plate':('Изоляционная щёточная пластина','Brush carrier plate'),
 'connector':('Корпус электрического разъёма','Electrical connector housing'),
 'terminal':('Контакт разъёма питания','Illustrative supply contact'),
 'brush-guide':('Направляющая угольной щётки','Brush guide'),
 'reduction-wheel':('Полимерное зубчатое колесо червячного редуктора','Polymer reduction wheel'),
 'output-shaft':('Выходной вал редуктора','Reducer output shaft'),
 'output-bushing':('Опорная втулка выходного вала','Output shaft bushing'),
 'output-washer':('Упорная шайба выходного вала','Output thrust washer'),
 'case-seal':('Кольцевое уплотнение крышки','Reducer cover gasket'),
 'motor-bolt':('Болт крепления мотор-редуктора','Regulator motor mounting bolt'),
 'cover-bolt':('Винт крышки редуктора','Reducer cover screw'),
 'shaft-bearing':('Втулка опоры вала якоря','Armature shaft sleeve'),
 'armature-shaft':('Вал якоря электродвигателя','Armature shaft'),
 'worm':('Червяк с объёмными винтовыми витками','Worm with physical helical turns'),
 'rotor-core':('Пакет пластин якоря с пазами','Slotted armature lamination'),
 'winding':('Секция медной обмотки якоря','Copper armature winding loop'),
 'commutator-hub':('Изоляционная основа коллектора','Commutator insulating hub'),
 'commutator-segment':('Медная пластина коллектора','Copper commutator segment'),
 'magnet':('Дуговой ферритовый магнит статора','Ferrite stator magnet'),
 'brush':('Угольная щётка электромотора','Motor carbon brush'),
 'brush-spring':('Прижимная пружина щётки','Brush spring'),
 'armature-washer':('Упорная шайба вала якоря','Armature thrust washer')
}
rp=P/'parts.json';reg=json.loads(rp.read_text());new=[]
for n in data['assets']:
 side=n[-2:] if n.endswith(('-rh','-lh')) else '';key=n[:-3] if side else n
 ru,en=names[key];ref='85710-46020' if side=='rh' else '85720-46020' if side=='lh' else '85710/85720 (внутренний элемент, отдельный номер не подтверждён)'
 if key=='gear-guard':ref='69855-20010'
 if side:ru+=' '+('правой двери' if side=='rh' else 'левой двери');en+=' '+side.upper()
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/body-door-motor-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=12))
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.door_motor_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={}
def group(side,g):
 return groups.setdefault(side+'-'+g,dict(id=side+'-'+g,title=({'mounts':'Защитный кожух и монтажные болты','reducer':'Червячный редуктор и выходной вал','stator':'Корпус электромотора и магниты','rotor':'Якорь с обмотками и подшипниками','electrical':'Щётки, коллектор и разъём','context':'Существующий регулятор и внутренняя панель'}[g]+' '+('правой' if side=='rh' else 'левой')+' двери'),instances=[]))
for x in data['instances']:
 group(x['side'],x['g'])['instances'].append(dict(id=x['id'],partId=pid(x['name']),position=x['p'],rotation=x['rot'],explode=x['ex']))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']}
canonical={}
for side in ('rh','lh'):
 for key,source in [('inner','body-front-doors/inner-'+side),('sector','body-door-regulator/sector-'+side),('plate','body-door-regulator/drive-plate-'+side),('arm','body-door-regulator/drive-arm-'+side)]:
  i=existing[source];name='existing-'+key+'-'+side;canonical[name]=source
  group(side,'context')['instances'].append(dict(id=name,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
def exterior(i):
 return any(i['id'].startswith(k) for k in ('reducer-case-','reducer-cover-','motor-cup-','connector-','gear-guard-','motor-bolt','cover-screw'))
def local(id,title,pick,direction):
 gg=copy.deepcopy([g for g in groups.values() if pick(g['id'])])
 return dict(id=id,title=title,subtitle='Двигатель · якорь · щётки · червячный редуктор · шестерня',group='structure',description=cert,sources=src,direction=direction,groups=gg,initialVisible=[i['id'] for g in gg for i in g['instances'] if exterior(i) or (i['id'].startswith(('existing-sector-','existing-plate-')))])
a=local('body_front_regulator_motors','Мотор-редукторы передних стеклоподъёмников Toyota Raum EXZ10',lambda g:True,[1.5,.5,.8])
r=local('body_front_regulator_motor_rh','Правый мотор стеклоподъёмника',lambda g:g.startswith('rh-'),[-1.5,.35,.55])
l=local('body_front_regulator_motor_lh','Левый мотор стеклоподъёмника',lambda g:g.startswith('lh-'),[1.5,.35,.55])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ids={x['id'] for x in [a,r,l]};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,r,l];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-door-motor'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[g for g in car['sections'] if not g['id'].startswith(prefix+'-')];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
for sub,side,s in [(r,'rh',1),(l,'lh',-1)]:
 sec=dict(id=prefix+'-'+side,title=sub['title'],sourceAssembly=sub['id'],groupIds=[],sharedInstanceIds=[v for k,v in canonical.items() if k.endswith('-'+side)]);car['sections'].append(sec)
 for g in sub['groups']:
  if g['id'].endswith('-context'):continue
  q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in g['instances']:
   uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':sub['id'],'sourceInstanceId':i['id'],'sectionExplode':[s*.16,.08,0]})
   if exterior(i):car['initialVisible'].append(uid)
  car['groups'].append(q)
for k,v in canonical.items():car['physicalAliases'][prefix+'/'+k]=v
car['sources']=list(dict.fromkeys(car['sources']+src))
if ' · моторы стеклоподъёмников' not in car['subtitle']:car['subtitle']+=' · моторы стеклоподъёмников'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,r,l,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
