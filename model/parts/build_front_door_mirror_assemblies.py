import copy,json
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/mirror-05-1997-9705','https://sp.beforward.jp/toyota/raum/bf72736/id/66856/','https://www.hy2japan.com/fr/product-page/right-side-mirror-toyota-raum-2000-exz10','https://xparts.kbsr.co.jp/chassis/EXZ10/front-door-panel-glass-05-1997-9705']
cert='Оригинальная учебная реконструкция наружных зеркал Toyota Raum EXZ10 по каталогу и фотографиям кузова 2000 года. Правый агрегат 87910-46010 и левый 87940-46010 (варианты); стекло, опора, форма, размеры и крепления оценочные, не заводская CAD. Оптические характеристики, механизм регулировки и складывания не подтверждены. Уточнять вариант и номер кузова.'
data=json.loads((P/'front_door_mirror_positions.json').read_text())
def pid(n):return 'body.structure.door_mirror_'+n.replace('-','_')
names={'stud': ('Монтажная шпилька зеркала', 'Mirror mounting stud', '87910/87940 (элемент реконструкции)'), 'washer': ('Монтажная шайба зеркала', 'Mirror mounting washer', '87910/87940 (элемент реконструкции)'), 'nut': ('Монтажная гайка зеркала', 'Mirror mounting nut', '87910/87940 (элемент реконструкции)'), 'carrier-clip': ('Фиксатор подложки зеркала', 'Mirror carrier retaining clip', '87910/87940 (элемент реконструкции)'), 'sail': ('Стальная треугольная монтажная панель', 'Pierced mirror sail panel', '87910/87940 (элемент реконструкции)'), 'gasket': ('Треугольная уплотняющая прокладка', 'Triangular mirror gasket', '87910/87940 (элемент реконструкции)'), 'base-triangle': ('Наружное треугольное основание зеркала', 'Mirror exterior triangular mounting foot', '87910/87940 (элемент реконструкции)'), 'inner-garnish': ('Внутренняя декоративная накладка', 'Interior mirror sail garnish', '87910/87940 (элемент реконструкции)'), 'divider': ('Передняя разделительная планка стекла', 'Front glass divider', '87910/87940 (элемент реконструкции)'), 'stalk': ('Полая опора наружного зеркала', 'Hollow mirror stalk', '87910/87940 (элемент реконструкции)'), 'pivot-seat': ('Нижняя опора оси зеркала', 'Mirror pivot seat', '87910/87940 (элемент реконструкции)'), 'pivot-sleeve': ('Полая втулка оси зеркала', 'Hollow mirror pivot sleeve', '87910/87940 (элемент реконструкции)'), 'pivot-washer': ('Фиксирующая шайба оси зеркала', 'Mirror pivot washer', '87910/87940 (элемент реконструкции)'), 'shell': ('Полый окрашенный корпус зеркала', 'Hollow painted mirror housing', '87910/87940 (элемент реконструкции)'), 'bezel': ('Чёрная рамка зеркального элемента', 'Mirror glass bezel', '87910/87940 (элемент реконструкции)'), 'glass': ('Зеркальный элемент', 'Mirror glass', '87910/87940 (элемент реконструкции)'), 'backplate': ('Пластиковая опорная подложка зеркала', 'Mirror glass backplate', '87910/87940 (элемент реконструкции)')}
rp=P/'parts.json';reg=json.loads(rp.read_text());new=[]
for n in data['assets']:
 side=n[-2:] if n.endswith(('-rh','-lh')) else '';key=n[:-3] if side else n
 ru,en,ref=names[key]
 if side:ref='87910-46010 (варианты; элемент реконструкции)' if side=='rh' else '87940-46010 (варианты; элемент реконструкции)'
 if key=='glass' and side:ref='87931-44010 / 87931-46060 (варианты)' if side=='rh' else '87961-44010 / 87961-46060 (варианты)'
 if side:ru+=' '+('правой двери' if side=='rh' else 'левой двери');en+=' '+side.upper()
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/body-door-mirror-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=24))
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.door_mirror_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={}
def group(side,g):
 return groups.setdefault(side+'-'+g,dict(id=side+'-'+g,title=({'mount':'Треугольная панель, уплотнение и крепёж','shell':'Окрашенный корпус','pivot':'Опора, полая ось и шайбы','glass':'Зеркальный элемент, рамка и подложка','context':'Существующая оконная рамка и стекло','run-context':'Существующий направляющий уплотнитель'}[g]+' '+('правой' if side=='rh' else 'левой')+' двери'),instances=[]))
for x in data['instances']:
 group(x['side'],x['g'])['instances'].append(dict(id=x['id'],partId=pid(x['name']),position=x['p'],rotation=x['rot'],explode=x['ex']))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']}
canonical={}
for side in ('rh','lh'):
 for source,key,g in [('body-front-doors/window-frame-'+side,'window-frame','context'),('body-door-glass/pane-'+side,'pane','context'),('body-door-glass/run-'+side,'run','run-context')]:
  i=existing[source];name='existing-'+key+'-'+side;canonical[name]=source
  group(side,g)['instances'].append(dict(id=name,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
def local(id,title,pick,direction):
 gg=copy.deepcopy([g for g in groups.values() if pick(g['id'])])
 return dict(id=id,title=title,subtitle='Стекло · корпус · опора · треугольная панель · крепёж',group='structure',description=cert,sources=src,direction=direction,groups=gg,initialVisible=[i['id'] for g in gg for i in g['instances'] if not i['id'].startswith('existing-')])
a=local('body_front_door_mirrors','Наружные зеркала Toyota Raum EXZ10',lambda g:True,[1.5,.55,.8])
r=local('body_front_door_mirror_rh','Правое наружное зеркало',lambda g:g.startswith('rh-'),[-1.25,.45,1.8])
l=local('body_front_door_mirror_lh','Левое наружное зеркало',lambda g:g.startswith('lh-'),[1.25,.45,1.8])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ids={x['id'] for x in [a,r,l]};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,r,l];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-door-mirror'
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
if ' · наружные зеркала' not in car['subtitle']:car['subtitle']+=' · наружные зеркала'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,r,l,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
