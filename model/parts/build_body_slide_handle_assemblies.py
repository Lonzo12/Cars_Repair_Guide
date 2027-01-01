"""Register original rear outside handles with canonical door context aliases."""
import json,copy
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/rear-door-lock-handle-05-1997-9705','https://partsouq.com/en/catalog/toyota/diagram/JP/1999/RAUM/EXZ15-AHSSK/catalog/146110/category/3/diagram/6706/illustration/670679E','https://www.drom.ru/reviews/toyota/raum/37879/','https://sp.beforward.jp/toyota/raum/bf35969/id/29587/']
cert='Оригинальная учебная реконструкция наружных ручек задних сдвижных дверей EXZ10. Каталог подтверждает отдельные правый и левый узлы, фотографии автомобиля — горизонтальное расположение под линией остекления. Размеры, выемка, опорная пластина, шарниры и крепления оценочные. Чёрное исполнение; существуют цветовые варианты. Не заводская CAD, не проверены ход, нагрузка или монтаж; детали замка и секретного механизма не реконструированы. Уточнять по номеру кузова.'
data=json.loads((P/'body_slide_handle_positions.json').read_text())
def pid(n):return 'body.structure.slide_handle_'+n.replace('-','_')
names={
 'gasket':('Уплотнительная прокладка наружной ручки','Exterior handle weather gasket'),
 'bezel':('Наружная рамка ручки','Exterior handle rounded bezel'),
 'finger-bowl':('Утопленная чашка под пальцы','Recessed finger bowl'),
 'paddle':('Подвижная наружная ручка','Exterior lift paddle'),
 'support':('Штампованная опорная пластина','Stamped support plate'),
 'hinge-fork':('Вилки шарниров наружной ручки','Exterior handle hinge forks'),
 'mount-screw':('Винт крепления наружной ручки','Exterior handle mounting screw'),
 'mount-washer':('Шайба крепления наружной ручки','Exterior handle mounting washer'),
 'long-hinge-pin':('Удлинённая ось возвратной пружины','Long return spring hinge pin'),
 'hinge-pin':('Ось шарнира наружной ручки','Exterior handle hinge pin'),
 'hinge-spacer':('Полимерная дистанционная шайба шарнира','Hinge polymer spacer'),
 'return-spring':('Возвратная пружина наружной ручки','Exterior handle return spring'),
}
rp=P/'parts.json';reg=json.loads(rp.read_text());new=[]
for n in data['assets']:
 side=n[-2:] if n.endswith(('-rh','-lh')) else '';key=n[:-3] if side else n
 ru,en=names[key]
 ref=('69230-46010 / 69230-46020' if side=='rh' else '69240-46010 / 69240-46020' if side=='lh' else '69230 / 69240')+' (состав узла; реконструкция)'
 if side:ru+=' '+('правой' if side=='rh' else 'левой')+' сдвижной двери';en+=' '+side.upper()
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/body-slide-handle-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=24))
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.slide_handle_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={}
def group(side,g):
 return groups.setdefault(side+'-'+g,dict(id=side+'-'+g,title=({'outer':'Рамка, чашка, ручка и прокладка','inner':'Опора, шарниры, пружина и крепёж','context':'Существующая наружная панель'}[g]+' '+('правой' if side=='rh' else 'левой')+' сдвижной двери'),instances=[]))
for x in data['instances']:
 group(x['side'],x['g'])['instances'].append(dict(id=x['id'],partId=pid(x['name']),position=x['p'],rotation=x['rot'],explode=x['ex']))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']}
canonical={}
for side in ('rh','lh'):
 source='body-rear-slide-doors/outer-'+side;i=existing[source];name='existing-outer-'+side;canonical[name]=source
 group(side,'context')['instances'].append(dict(id=name,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
def local(id,title,pick,direction):
 gg=copy.deepcopy([g for g in groups.values() if pick(g['id'])])
 return dict(id=id,title=title,subtitle='Наружная ручка · утопленная чашка · опорная пластина · шарниры и крепёж',group='structure',description=cert,sources=src,direction=direction,groups=gg,initialVisible=[i['id'] for g in gg for i in g['instances'] if not i['id'].startswith('existing-')])
a=local('body_slide_handles','Наружные ручки задних сдвижных дверей Toyota Raum EXZ10',lambda g:True,[1.5,.45,.65])
r=local('body_slide_handle_rh','Наружная ручка правой сдвижной двери',lambda g:g.startswith('rh-'),[1.5,.35,.65])
l=local('body_slide_handle_lh','Наружная ручка левой сдвижной двери',lambda g:g.startswith('lh-'),[-1.5,.35,.65])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ids={x['id'] for x in [a,r,l]};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,r,l];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-slide-handle'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[g for g in car['sections'] if not g['id'].startswith(prefix+'-')];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
for sub,side,s in [(r,'rh',1),(l,'lh',-1)]:
 sec=dict(id=prefix+'-'+side,title=sub['title'],sourceAssembly=sub['id'],groupIds=[],sharedInstanceIds=[v for k,v in canonical.items() if k.endswith('-'+side)]);car['sections'].append(sec)
 for g in sub['groups']:
  if g['id'].endswith('-context'):continue
  q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in g['instances']:
   uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':sub['id'],'sourceInstanceId':i['id'],'sectionExplode':[s*.12,.06,0]});car['initialVisible'].append(uid)
  car['groups'].append(q)
for k,v in canonical.items():car['physicalAliases'][prefix+'/'+k]=v
car['sources']=list(dict.fromkeys(car['sources']+src))
if ' · наружные ручки сдвижных дверей' not in car['subtitle']:car['subtitle']+=' · наружные ручки сдвижных дверей'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,r,l,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
