"""Register the EXZ10 rear door protection package and correct seal references."""
import json,copy
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/rear-door-panel-glass-05-1997-9705','https://xparts.kbsr.co.jp/catalog/M/98d/98d3a3da9b688c34a73038e477271da3.png','https://xparts.kbsr.co.jp/part/67841-46010','https://xparts.kbsr.co.jp/part/67871-46010','https://xparts.kbsr.co.jp/part/58743-46010']
cert='Оригинальная учебная реконструкция защиты сдвижных дверей EXZ10 по иллюстрации EPC 670673-G: цельная защитная крышка сервисных отверстий 67841/67842-46010, отдельно нижний уплотнитель 67871/67872-46010, длинная защитная накладка 58743/58744-46010 и узкий дополнительный вертикальный уплотнитель. Форма, материалы, отверстия, уплотнительная лента, места и число креплений оценочные. Иллюстрация относит 67871/67872 к нижней полосе, а не к полому общему контуру; существующий условный контур сохранён отдельно. Не заводская CAD, герметичность и реальную посадку не подтверждали; вариант уточнять по VIN.'
data=json.loads((P/'body_slide_protection_positions.json').read_text())
def pid(n):return 'body.structure.slide_protect_'+n.replace('-','_')
names={
 'cover':('Формованная влагозащитная крышка сервисных отверстий','Contoured service opening barrier'),
 'bead':('Гибкая уплотнительная лента по контуру крышки','Flexible perimeter barrier sealing bead'),
 'lower-seal':('Нижний профильный уплотнитель с отверстиями фиксаторов','Lower profiled weatherstrip'),
 'panel-protector':('Узкая защитная накладка нижней кромки панели','Lower panel edge protector'),
 'secondary-seal':('Дополнительный вертикальный уплотнитель передней кромки','Secondary front edge weatherstrip'),
 'clip':('Пластиковый фиксатор нижнего уплотнителя','Lower weatherstrip retainer'),
}
rp=P/'parts.json';reg=json.loads(rp.read_text());reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.slide_protect_')]
for p in reg['parts']:
 if p['id'] in ('body.structure.slide_glazing_door_seal_rh','body.structure.slide_glazing_door_seal_lh'):
  p['oemReference']='Условный контурный уплотнитель; точный OEM не подтверждён'
  p['nameRu']=p['nameRu'].replace('Полый контурный уплотнитель','Условный полый контурный уплотнитель')
  p['nameRu']='Условный полый контурный уплотнитель '+('правой' if p['id'].endswith('_rh') else 'левой')+' сдвижной двери'
  p['geometryCertainty']=p['geometryCertainty'].split(' Отдельно:')[0]+' Отдельно: EPC 670673-G показывает 67871/67872-46010 как нижнюю полосу; условный полный контур сохраняется без присвоения этого номера.'
  p['sources']=list(dict.fromkeys(p['sources']+src[:2]))
for n in data['assets']:
 side=n[-2:] if n.endswith(('-rh','-lh')) else '';key=n[:-3] if side else n;ru,en=names[key];tag='правой' if side=='rh' else 'левой'
 if side:ru+=' '+tag+' сдвижной двери';en+=' '+side.upper()
 ref={'cover':('67841-46010' if side=='rh' else '67842-46010'),'bead':'Условная уплотнительная лента; номер не подтверждён','lower-seal':('67871-46010' if side=='rh' else '67872-46010'),'panel-protector':('58743-46010' if side=='rh' else '58744-46010'),'secondary-seal':'67887D / 67888B (PNC по EPC; номер и сторона варианта уточняются)','clip':'90467-08011 (форма оценочная)'}[key]
 reg['parts'].append(dict(id=pid(n),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/body-slide-protect-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=24))
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={}
def group(side,g):
 return groups.setdefault(side+'-'+g,dict(id=side+'-'+g,title=({'barrier':'Влагозащитная крышка сервисных отверстий и лента','lower':'Нижние защитные накладки, уплотнители и фиксаторы','context':'Существующие панели, оконная рамка и контурный уплотнитель'}[g]+' '+('правой' if side=='rh' else 'левой')+' двери'),instances=[]))
for x in data['instances']:
 group(x['side'],x['g'])['instances'].append(dict(id=x['id'],partId=pid(x['name']),position=x['p'],rotation=x['rot'],explode=x['ex']))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']}
canonical={}
for side in ('rh','lh'):
 for source,key in [('body-rear-slide-doors/inner-'+side,'inner'),('body-rear-slide-doors/outer-'+side,'outer'),('body-slide-glass/door-seal-'+side,'perimeter'),('body-rear-slide-doors/window-frame-'+side,'window-frame')]:
  i=existing[source];name='existing-'+key+'-'+side;canonical[name]=source
  group(side,'context')['instances'].append(dict(id=name,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
def local(id,title,pick,direction):
 gg=copy.deepcopy([g for g in groups.values() if pick(g['id'])])
 return dict(id=id,title=title,subtitle='Крышка сервисных отверстий · уплотнительная лента · нижняя защита · фиксаторы',group='structure',description=cert,sources=src,direction=direction,groups=gg,initialVisible=[i['id'] for g in gg for i in g['instances'] if not g['id'].endswith('-context')])
a=local('body_slide_protection','Защита сдвижных дверей Toyota Raum EXZ10',lambda g:True,[1.3,.45,.75])
r=local('body_slide_protection_rh','Защита правой сдвижной двери',lambda g:g.startswith('rh-'),[-1.4,.35,.65])
l=local('body_slide_protection_lh','Защита левой сдвижной двери',lambda g:g.startswith('lh-'),[1.4,.35,.65])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ids={x['id'] for x in [a,r,l]};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,r,l];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-slide-protect'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[g for g in car['sections'] if not g['id'].startswith(prefix+'-')];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
for sub,side,s in [(r,'rh',1),(l,'lh',-1)]:
 sec=dict(id=prefix+'-'+side,title=sub['title'],sourceAssembly=sub['id'],groupIds=[],sharedInstanceIds=[v for k,v in canonical.items() if k.endswith('-'+side)]);car['sections'].append(sec)
 for g in sub['groups']:
  if g['id'].endswith('-context'):continue
  q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in g['instances']:
   uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':sub['id'],'sourceInstanceId':i['id'],'sectionExplode':[s*.13,.05,0]})
   if i['id'].startswith(('lower-seal-','panel-protector-','secondary-seal-')):car['initialVisible'].append(uid)
  car['groups'].append(q)
for k,v in canonical.items():car['physicalAliases'][prefix+'/'+k]=v
car['sources']=list(dict.fromkeys(car['sources']+src))
if ' · защита сдвижных дверей' not in car['subtitle']:car['subtitle']+=' · защита сдвижных дверей'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,r,l,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
