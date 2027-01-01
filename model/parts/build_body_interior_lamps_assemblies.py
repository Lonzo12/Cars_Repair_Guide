"""Register standard roof lamp parts and canonical existing headlining."""
import json,copy
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/interior-lamp-05-1997-9705','https://xparts.kbsr.co.jp/catalog/M/404/404669ab8e83d3340b7be9f8edfedf26.png','https://toyotaepc.com/toyota/raum/JP/interior-lamp?model_dir=146110','https://cdn2.ap25.ru/productphoto/A125/6/7/931-%D0%A6000376_0.jpg','https://cdn2.ap25.ru/productphoto/A125/6/7/931-%D0%A6000376_1.jpg','https://cdn2.ap25.ru/productphoto/A125/0/3/931-%D0%A6000130_0.jpg','https://cdn2.ap25.ru/productphoto/A125/0/3/931-%D0%A6000130_1.jpg']
cert='Оригинальная учебная реконструкция стандартных переднего и центрального плафонов EXZ10 по EPC 810491-A и фотографиям снятых деталей. Реальные проёмы рассеивателей и гнёзда, объёмная оптическая микрогеометрия, отдельно корпус, лампа с нитью накала, ползунок, контакты, разъём, короткие провода и крепление. Геометрия, размеры, оттенки, профиль резьбы, положение контактов и проводов оценочные, не заводская CAD; распиновка и электрическая работоспособность не подтверждаются. Вариант двух люков не включён; применимость уточнять по VIN.'
data=json.loads((P/'body_interior_lamps_positions.json').read_text())
def pid(n):return 'body.structure.interior_lamp_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text());reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.interior_lamp_')]
names={'housing':('Корпус','Housing'),'lens':('Рассеиватель с оптическими призмами','Prismatic lens'),'slider':('Ползунок переключателя','Switch slider'),'switch-contact':('Контактная планка переключателя','Switch contact strip'),'bulb':('Лампа накаливания 12 В 8 Вт','12 V 8 W festoon bulb'),'terminal-one':('Пружинный контакт лампы №1','Bulb spring contact No.1'),'terminal-two':('Пружинный контакт лампы №2','Bulb spring contact No.2'),'connector':('Разъём с контактами','Connector housing and pins'),'wire-1':('Короткий провод №1','Short insulated lead No.1'),'wire-2':('Короткий провод №2','Short insulated lead No.2'),'screw':('Крестовой крепёжный винт','Mounting screw'),'access-cover':('Вставка рассеивателя','Lens insert')}
for n,info in data['assets'].items():
 key,kind=n.split('-',1);ru,en=names[kind];suffix='переднего плафона' if key=='map' else 'центрального плафона'
 ref=info['ref'] or ('учебная деталь в составе '+('81260-46010-B2' if key=='map' else '81240-46010-B2'))
 if kind=='housing':ref+=' (корпус в составе)'
 reg['parts'].append(dict(id=pid(n),nameRu=ru+' '+suffix,nameEn=en+' of '+('map lamp' if key=='map' else 'room lamp'),asset='public/parts/raum-5efe/body-interior-lamp-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD; стандартная крыша; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=24))
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']}
groups={}
titles={'housing':'Корпус','optics':'Рассеиватель и лампа','switch':'Переключатель','electrical':'Контакты и разъём','hardware':'Крепёж'}
for i in data['instances']:
 key,kind=i['group'].split('-',1);g=groups.setdefault(i['group'],dict(id=i['group'],title=('Передний: ' if key=='map' else 'Центральный: ')+titles[kind],instances=[]))
 g['instances'].append(dict(id=i['id'],partId=pid(i['asset']),position=i['p'],rotation=i['r'],explode=i['ex']))
aliases={}
for key,beam in [('map','body-roof/windshield-header'),('room','body-roof/brace-three')]:
 g=groups.setdefault(key+'-context',dict(id=key+'-context',title='Существующая обивка и балка крыши',instances=[]))
 for label,source in [('shell','body-headlining/shell'),('beam',beam)]:
  i=existing[source];n=key+'-existing-'+label;aliases[n]=source;g['instances'].append(dict(id=n,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
def local(id,title,gg,direction):
 gg=copy.deepcopy(gg)
 return dict(id=id,title=title,subtitle='Корпус · рассеиватель · лампа · контакты · крепёж',group='structure',description=cert,sources=src,direction=direction,groups=gg,initialVisible=[i['id'] for g in gg if not g['id'].endswith('-context') for i in g['instances']])
a=local('body_interior_lamps','Плафоны салона Toyota Raum EXZ10',[g for g in groups.values()],[1,-1.5,1.3])
# Paired context refers to the same headlining once, not two instances.
a['groups']=[g for g in a['groups'] if g['instances']]
for g in a['groups']:
 if g['id']=='room-context':g['instances']=[i for i in g['instances'] if i['id']!='room-existing-shell']
m=local('body_map_lamp','Передний плафон Toyota Raum EXZ10',[g for g in groups.values() if g['id'].startswith('map-')],[1,-1.25,1])
r=local('body_room_lamp','Центральный плафон Toyota Raum EXZ10',[g for g in groups.values() if g['id'].startswith('room-')],[1,-1.25,1])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ids={x['id'] for x in (a,m,r)};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,m,r];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-interior-lamp'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[g for g in car['sections'] if not g['id'].startswith(prefix+'-')];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
for sub,key in [(m,'map'),(r,'room')]:
 sec=dict(id=prefix+'-'+key,title=sub['title'],sourceAssembly=sub['id'],groupIds=[],sharedInstanceIds=[v for k,v in aliases.items() if k.startswith(key+'-')]);car['sections'].append(sec)
 for g in sub['groups']:
  if g['id'].endswith('-context'):continue
  q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in g['instances']:
   uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':sub['id'],'sourceInstanceId':i['id'],'sectionExplode':[0,-.14,0]})
   if any(i['id'].startswith(key+'-'+t) for t in ['housing','lens','slider','access-cover']):car['initialVisible'].append(uid)
  car['groups'].append(q)
for k,v in aliases.items():car['physicalAliases'][prefix+'/'+k]=v
car['sources']=list(dict.fromkeys(car['sources']+src))
if ' · плафоны салона' not in car['subtitle']:car['subtitle']+=' · плафоны салона'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,m,r,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
