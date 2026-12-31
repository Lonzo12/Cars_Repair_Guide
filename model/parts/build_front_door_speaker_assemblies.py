import copy,json
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/speaker-05-1997-9705','https://xparts.kbsr.co.jp/chassis/EXZ10/front-door-panel-glass-05-1997-9705','https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=139','https://auto.drom.ru/novosibirsk/toyota/raum/345248957.html']
cert='Оригинальная учебная реконструкция динамика передней двери Toyota Raum EXZ10 (каталожный узел 86160-46010). Конструкция подвижной катушки, диффузора и крепления иллюстративная: форма, размеры и посадочные места оценочные, не заводская CAD. Каталог подтверждает динамик в сборе, но не его внутреннюю геометрию, сопротивление, мощность или монтажные размеры. Уточнять по номеру кузова.'
data=json.loads((P/'front_door_speaker_positions.json').read_text())
def pid(n):return 'body.structure.door_speaker_'+n.replace('-','_')
names={'surround': ('Гибкий подвес диффузора', 'Surround', '86160-46010 (элемент реконструкции)'), 'cone': ('Конический диффузор', 'Cone diaphragm', '86160-46010 (элемент реконструкции)'), 'dust-cap': ('Пылезащитный колпачок', 'Dust cap', '86160-46010 (элемент реконструкции)'), 'basket': ('Вентилируемая корзина динамика', 'Vented basket', '86160-46010 (элемент реконструкции)'), 'spider': ('Гофрированная центрирующая шайба', 'Suspension spider', '86160-46010 (элемент реконструкции)'), 'bobbin': ('Каркас звуковой катушки', 'Voice coil former', '86160-46010 (элемент реконструкции)'), 'voice-coil': ('Медная звуковая катушка', 'Voice coil', '86160-46010 (элемент реконструкции)'), 'top-plate': ('Верхняя полюсная шайба', 'Top plate', '86160-46010 (элемент реконструкции)'), 'magnet': ('Кольцевой ферритовый магнит', 'Ring magnet', '86160-46010 (элемент реконструкции)'), 'back-plate': ('Задняя стальная шайба', 'Back plate', '86160-46010 (элемент реконструкции)'), 'pole-piece': ('Центральный полюсный сердечник', 'Pole piece', '86160-46010 (элемент реконструкции)'), 'terminal-block': ('Изолирующая колодка контактов', 'Terminal block', '86160-46010 (элемент реконструкции)'), 'terminal-contact': ('Контакт динамика', 'Speaker contact', '86160-46010 (элемент реконструкции)'), 'gasket': ('Уплотнение посадочного фланца', 'Mounting gasket', '86160-46010 (элемент реконструкции)'), 'flange': ('Фланец корзины с крепёжными отверстиями', 'Pierced basket flange', '86160-46010 (элемент реконструкции)'), 'adapter': ('Переходное кольцо с монтажными опорами', 'Mounting adapter', '86160-46010 (элемент реконструкции)'), 'screw0': ('Крепёжный винт динамика №1', 'Speaker mounting screw No. 1', '86160-46010 (элемент реконструкции)'), 'screw1': ('Крепёжный винт динамика №2', 'Speaker mounting screw No. 2', '86160-46010 (элемент реконструкции)'), 'screw2': ('Крепёжный винт динамика №3', 'Speaker mounting screw No. 3', '86160-46010 (элемент реконструкции)')}
rp=P/'parts.json';reg=json.loads(rp.read_text());new=[]
for n in data['assets']:
 side=n[-2:] if n.endswith(('-rh','-lh')) else '';key=n[:-3] if side else n
 ru,en,ref=names[key]
 if side:ru+=' '+('правой двери' if side=='rh' else 'левой двери');en+=' '+side.upper()
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/body-door-speaker-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=24))
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.door_speaker_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={}
def group(side,g):
 return groups.setdefault(side+'-'+g,dict(id=side+'-'+g,title=({'diaphragm':'Диффузор и подвесы','frame':'Корзина и фланец','motor':'Магнитная система и катушка','terminal':'Контакты','mount':'Адаптер, прокладка, крепёж','context':'Существующая внутренняя панель','grille-context':'Существующая решётка динамика'}[g]+' '+('правой' if side=='rh' else 'левой')+' двери'),instances=[]))
for x in data['instances']:
 group(x['side'],x['g'])['instances'].append(dict(id=x['id'],partId=pid(x['name']),position=x['p'],rotation=x['rot'],explode=x['ex']))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']}
canonical={}
for side in ('rh','lh'):
 for source,key,g in [('body-front-doors/inner-'+side,'inner','context'),('body-door-trim/grille-'+side,'grille','grille-context')]:
  i=existing[source];name='existing-'+key+'-'+side;canonical[name]=source
  group(side,g)['instances'].append(dict(id=name,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
def local(id,title,pick,direction):
 gg=copy.deepcopy([g for g in groups.values() if pick(g['id'])])
 return dict(id=id,title=title,subtitle='Диффузор · подвес · корзина · катушка · магнит · крепления',group='structure',description=cert,sources=src,direction=direction,groups=gg,initialVisible=[i['id'] for g in gg for i in g['instances'] if not i['id'].startswith('existing-')])
a=local('body_front_door_speakers','Динамики передних дверей Toyota Raum EXZ10',lambda g:True,[1.5,.55,.8])
r=local('body_front_door_speaker_rh','Динамик правой передней двери',lambda g:g.startswith('rh-'),[-1.25,.45,1.8])
l=local('body_front_door_speaker_lh','Динамик левой передней двери',lambda g:g.startswith('lh-'),[1.25,.45,1.8])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ids={x['id'] for x in [a,r,l]};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,r,l];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-door-speaker'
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
if ' · динамики передних дверей' not in car['subtitle']:car['subtitle']+=' · динамики передних дверей'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,r,l,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
