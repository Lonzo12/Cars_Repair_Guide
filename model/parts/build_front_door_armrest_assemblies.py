import copy,json
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/armrest-visor-05-1997-9705','https://xparts.kbsr.co.jp/chassis/EXZ10/front-door-panel-glass-05-1997-9705','https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=139','https://auto.drom.ru/novosibirsk/toyota/raum/345248957.html']
cert='Оригинальная учебная реконструкция подлокотников передних дверей Toyota Raum EXZ10 по каталогу и фотографии салона 2000 года. Каталог подтверждает подлокотник и верхнюю панель; форма, внутренний каркас, ниша, отверстия и крепёж оценочные, не заводская CAD. Электрические переключатели добавляются отдельно. Вариант, функции и точные размеры уточнять по номеру кузова.'
data=json.loads((P/'front_door_armrest_positions.json').read_text())
def pid(n):return 'body.structure.door_armrest_'+n.replace('-','_')
names={'backing-plate': ('Крепёжная опорная пластина', 'Mount backing plate', '74210/74220 (элемент реконструкции)'), 'captive-nut': ('Закладная гайка подлокотника', 'Captive nut', '74210/74220 (элемент реконструкции)'), 'spacer0': ('Передняя опорная проставка', 'Front mounting spacer', '74210/74220 (элемент реконструкции)'), 'spacer1': ('Задняя опорная проставка', 'Rear mounting spacer', '74210/74220 (элемент реконструкции)'), 'mount-screw0': ('Передний винт подлокотника', 'Front mounting screw', '74210/74220 (элемент реконструкции)'), 'mount-screw1': ('Задний винт подлокотника', 'Rear mounting screw', '74210/74220 (элемент реконструкции)'), 'cup-liner': ('Мягкая вставка дна ниши', 'Pull cup liner', '74210/74220 (элемент реконструкции)'), 'base': ('Полый корпус подлокотника', 'Hollow front armrest body', '74210/74220 (элемент реконструкции)'), 'upper': ('Верхняя крышка подлокотника', 'Upper armrest cover', '74210/74220 (элемент реконструкции)'), 'switch-bezel': ('Панель с проёмами переключателей', 'Pierced switch carrier panel', '74210/74220 (элемент реконструкции)'), 'pull-cup': ('Формованная ниша дверного поручня', 'Molded recessed door pull', '74210/74220 (элемент реконструкции)')}
rp=P/'parts.json';reg=json.loads(rp.read_text());new=[]
for n in data['assets']:
 side=n[-2:] if n.endswith(('-rh','-lh')) else '';key=n[:-3] if side else n
 ru,en,ref=names[key]
 if key in ('base','pull-cup') and side:ref='74210-46010-B1 / -B2' if side=='rh' else '74220-46010-B1 / -B2'
 if key in ('upper','switch-bezel') and side:ref='74231-46010-B1 / -B2 (варианты)' if side=='rh' else '74232-46010-B1 / -B2 (варианты)'
 if side:ru+=' '+('правой двери' if side=='rh' else 'левой двери');en+=' '+side.upper()
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/body-door-armrest-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=24))
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.door_armrest_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={}
def group(side,g):
 return groups.setdefault(side+'-'+g,dict(id=side+'-'+g,title=({'body':'Корпус и верхняя крышка','switch':'Гнёзда переключателей','grip':'Ниша поручня и вставка','mount':'Винты, проставки и закладные детали','context':'Существующая основа дверной карты','fabric-context':'Существующая обивка и подложка'}[g]+' '+('правой' if side=='rh' else 'левой')+' двери'),instances=[]))
for x in data['instances']:
 group(x['side'],x['g'])['instances'].append(dict(id=x['id'],partId=pid(x['name']),position=x['p'],rotation=x['rot'],explode=x['ex']))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']}
canonical={}
for side in ('rh','lh'):
 for source,key,g in [('body-door-trim/card-'+side,'card','context'),('body-door-trim/fabric-'+side,'fabric','fabric-context'),('body-door-trim/fabric-foam-'+side,'fabric-foam','fabric-context')]:
  i=existing[source];name='existing-'+key+'-'+side;canonical[name]=source
  group(side,g)['instances'].append(dict(id=name,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
def local(id,title,pick,direction):
 gg=copy.deepcopy([g for g in groups.values() if pick(g['id'])])
 return dict(id=id,title=title,subtitle='Корпус · крышка · гнёзда переключателей · ниша · крепления',group='structure',description=cert,sources=src,direction=direction,groups=gg,initialVisible=[i['id'] for g in gg for i in g['instances'] if not i['id'].startswith('existing-')])
a=local('body_front_door_armrests','Подлокотники передних дверей Toyota Raum EXZ10',lambda g:True,[1.5,.55,.8])
r=local('body_front_door_armrest_rh','Подлокотник правой передней двери',lambda g:g.startswith('rh-'),[-1.25,.45,1.8])
l=local('body_front_door_armrest_lh','Подлокотник левой передней двери',lambda g:g.startswith('lh-'),[1.25,.45,1.8])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ids={x['id'] for x in [a,r,l]};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,r,l];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-door-armrest'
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
if ' · подлокотники передних дверей' not in car['subtitle']:car['subtitle']+=' · подлокотники передних дверей'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,r,l,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
