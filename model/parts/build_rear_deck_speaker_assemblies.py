import copy,json
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/speaker-05-1997-9705','https://xparts.kbsr.co.jp/catalog/M/c4a/c4af51d6f15d0ef2c81fc3041c1073e8.png','https://partsouq.com/en/catalog/toyota/diagram/JP/1999/RAUM/EXZ15-AHSSK/catalog/146110/category/4/diagram/8602/illustration/860370','https://www.toyotapartsdeal.com/oem/toyota~rivet~90269-05035.html']
cert='Оригинальная учебная реконструкция задних динамиков Toyota Raum EXZ10 по EPC 860370: 86160-46020 RH и 86160-46030 LH с тремя монтажными ушками и тремя заклёпками 90269-05035 на сторону. Внутренняя конструкция подвижной катушки, диффузора и магнита иллюстративная; форма, размеры, точные посадочные места и заклёпки оценочные, не заводская CAD. Каталог подтверждает узлы в сборе, но не внутреннюю геометрию, мощность, сопротивление или монтажные размеры. Проверять VIN.'
data=json.loads((P/'rear_deck_speaker_positions.json').read_text())
def pid(n):return 'body.structure.rear_speaker_'+n.replace('-','_')
names={'surround': ('Гибкий подвес диффузора', 'Surround', '86160-46020 / 86160-46030 (элемент реконструкции)'), 'cone': ('Конический диффузор', 'Cone diaphragm', '86160-46020 / 86160-46030 (элемент реконструкции)'), 'dust-cap': ('Пылезащитный колпачок', 'Dust cap', '86160-46020 / 86160-46030 (элемент реконструкции)'), 'basket': ('Вентилируемая корзина динамика', 'Vented basket', '86160-46020 / 86160-46030 (элемент реконструкции)'), 'spider': ('Гофрированная центрирующая шайба', 'Suspension spider', '86160-46020 / 86160-46030 (элемент реконструкции)'), 'bobbin': ('Каркас звуковой катушки', 'Voice coil former', '86160-46020 / 86160-46030 (элемент реконструкции)'), 'voice-coil': ('Медная звуковая катушка', 'Voice coil', '86160-46020 / 86160-46030 (элемент реконструкции)'), 'top-plate': ('Верхняя полюсная шайба', 'Top plate', '86160-46020 / 86160-46030 (элемент реконструкции)'), 'magnet': ('Кольцевой ферритовый магнит', 'Ring magnet', '86160-46020 / 86160-46030 (элемент реконструкции)'), 'back-plate': ('Задняя стальная шайба', 'Back plate', '86160-46020 / 86160-46030 (элемент реконструкции)'), 'pole-piece': ('Центральный полюсный сердечник', 'Pole piece', '86160-46020 / 86160-46030 (элемент реконструкции)'), 'terminal-block': ('Изолирующая колодка контактов', 'Terminal block', '86160-46020 / 86160-46030 (элемент реконструкции)'), 'terminal-contact': ('Контакт динамика', 'Speaker contact', '86160-46020 / 86160-46030 (элемент реконструкции)'), 'gasket': ('Уплотнение посадочного фланца', 'Mounting gasket', '86160-46020 / 86160-46030 (элемент реконструкции)'), 'flange': ('Фланец корзины с крепёжными отверстиями', 'Pierced basket flange', '86160-46020 / 86160-46030 (элемент реконструкции)'), 'adapter': ('Переходное кольцо с монтажными опорами', 'Mounting adapter', '86160-46020 / 86160-46030 (элемент реконструкции)'), 'screw0': ('Крепёжный винт динамика №1', 'Speaker mounting screw No. 1', '86160-46020 / 86160-46030 (элемент реконструкции)'), 'screw1': ('Крепёжный винт динамика №2', 'Speaker mounting screw No. 2', '86160-46020 / 86160-46030 (элемент реконструкции)'), 'screw2': ('Крепёжный винт динамика №3', 'Speaker mounting screw No. 3', '86160-46020 / 86160-46030 (элемент реконструкции)')}
names['rivet']=('Вытяжная заклёпка заднего динамика','Installed blind rivet','90269-05035')
rp=P/'parts.json';reg=json.loads(rp.read_text());new=[]
for n in data['assets']:
 side=n[-2:] if n.endswith(('-rh','-lh')) else '';key=n[:-3] if side else n
 ru,en,ref=names[key]
 if side:ru+=' '+('правого заднего динамика' if side=='rh' else 'левого заднего динамика');en+=' '+side.upper();ref=('86160-46020' if side=='rh' else '86160-46030')+' (элемент реконструкции)'
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/body-rear-speaker-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,category='structure',minimumTriangles=24))
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.rear_speaker_')]+new
for i in reg['parts']:
 if i['asset'].endswith(('body-quarter-panel-rh.glb','body-quarter-panel-lh.glb')):
  tail=' Дополнена условными тремя посадочными опорами заднего динамика и отверстиями заклёпок, без изменения существующей геометрии.'
  if tail.strip() not in i['geometryCertainty']:i['geometryCertainty']+=tail
  i['sources']=list(dict.fromkeys(i['sources']+src))
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={}
def group(side,g):
 return groups.setdefault(side+'-'+g,dict(id=side+'-'+g,title=({'diaphragm':'Диффузор и подвесы','frame':'Корзина и фланец','motor':'Магнитная система и катушка','terminal':'Контакты','mount':'Прокладки и заклёпки','context':'Существующая кузовная панель','grille-context':'Боковая облицовка с решёткой динамика'}[g]+' '+('правой' if side=='rh' else 'левой')+' стороны'),instances=[]))
for x in data['instances']:
 group(x['side'],x['g'])['instances'].append(dict(id=x['id'],partId=pid(x['name']),position=x['p'],rotation=x['rot'],explode=x['ex']))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']}
canonical={}
for side in ('rh','lh'):
 for source,key,g in [('body-quarter/panel-'+side,'inner','context'),('body-deck-side/board-'+side,'grille','grille-context')]:
  i=existing[source];name='existing-'+key+'-'+side;canonical[name]=source
  group(side,g)['instances'].append(dict(id=name,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
def local(id,title,pick,direction):
 gg=copy.deepcopy([g for g in groups.values() if pick(g['id'])])
 return dict(id=id,title=title,subtitle='Диффузор · подвес · корзина · катушка · магнит · крепления',group='structure',description=cert,sources=src,direction=direction,groups=gg,initialVisible=[i['id'] for g in gg for i in g['instances'] if not i['id'].startswith('existing-')])
a=local('body_rear_deck_speakers','Задние динамики Toyota Raum EXZ10',lambda g:True,[1.5,.55,.8])
r=local('body_rear_deck_speaker_rh','Правый задний динамик',lambda g:g.startswith('rh-'),[-1.25,.45,1.8])
l=local('body_rear_deck_speaker_lh','Левый задний динамик',lambda g:g.startswith('lh-'),[1.25,.45,1.8])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ids={x['id'] for x in [a,r,l]};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,r,l];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-rear-speaker'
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
if ' · задние динамики' not in car['subtitle']:car['subtitle']+=' · задние динамики'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,r,l,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
