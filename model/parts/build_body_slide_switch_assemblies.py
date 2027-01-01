"""Register rear sliding switch group and canonical reused trim contexts."""
import json,copy
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/switch-relay-computer-05-1997-front-rear-door-roof-9705','https://autoparts.sparkstoyota.com/products/product/switch-assy-power-window-regulator-8481010020b7','https://www.farpost.ru/vladivostok/zapchasti/blok-upravlenija-steklopodjemnikami-toyota-raum-8481010020b4-exz10-zadnij-levyj-g18055320584.html']
cert='Оригинальная учебная реконструкция отдельной задней кнопки EXZ10: каталог подтверждает блок 84810-10020-B7, фотографии снятой кнопки семейства B4 показывают полукруглый тёмно-серый ободок, утопленную качающуюся клавишу, светлый корпус, пружинные металлические фиксаторы и боковой разъём. Внутренние контакты, штифт, пружины и размеры оценочные, для визуального изучения; пять условных контактов без заводской распиновки, схемы, номиналов или воспроизведения работы. Не заводская CAD и не руководство по ремонту.'
data=json.loads((P/'body_slide_switch_positions.json').read_text())
def pid(n):return 'body.structure.slide_switch_'+n.replace('-','_')
names={
'bezel':('Скруглённая рамка задней кнопки','Rounded rear switch bezel'),
'rocker':('Утопленная качающаяся клавиша','Recessed rocker paddle'),
'pivot':('Поперечная ось качающейся клавиши','Rocker pivot'),
'case':('Полый светлый корпус задней кнопки','Hollow ivory switch case'),
'spring-clip':('Штампованный пружинный фиксатор корпуса','Stamped spring retention clip'),
'carrier':('Перфорированная направляющая толкателей','Actuator guide plate'),
'base':('Изолирующая контактная подложка','Insulating contact base'),
'plunger':('Полимерный толкатель с буртиком','Polymer plunger'),
'return-spring':('Витая возвратная пружина','Helical return spring'),
'contact-bridge':('Условная подвижная контактная перемычка','Illustrative moving contact bridge'),
'fixed-contact':('Условный неподвижный контакт','Illustrative fixed contact'),
'connector':('Полый боковой корпус разъёма','Lateral connector shroud'),
'terminal':('Условный клеммный лепесток, без распиновки','Unassigned terminal blade'),
'plug':('Ответная колодка с отдельными гнёздами','Mating plug with individual cavities'),
}
rp=P/'parts.json';reg=json.loads(rp.read_text())
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.slide_switch_')]
for n in data['assets']:
 ru,en=names[n]
 reg['parts'].append(dict(id=pid(n),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/body-slide-switch-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD; учебная реконструкция',oemReference='84810-10020-B7 (в составе блока; реконструкция)',dimensionsMm=None,origin='glTF metres, local switch datum',sources=src,geometryCertainty=cert,minimumTriangles=24))
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={}
def group(side,g):
 return groups.setdefault(side+'-'+g,dict(id=side+'-'+g,title=({'outer':'Рамка, качающаяся клавиша и ось','housing':'Корпус, основание и штампованные пружинные фиксаторы','mechanism':'Направляющая, толкатели и возвратные пружины','contacts':'Условные раздельные контакты','connector':'Боковой корпус, клеммы и ответная колодка','context':'Существующая карта и внутренняя панель'}[g]+' '+('правой' if side=='rh' else 'левой')+' двери'),instances=[]))
for x in data['instances']:
 group(x['side'],x['g'])['instances'].append(dict(id=x['id'],partId=pid(x['name']),position=x['p'],rotation=x['rot'],explode=x['ex']))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']}
canonical={}
for side in ('rh','lh'):
 for source,key in [('body-slide-trim/card-'+side,'card'),('body-rear-slide-doors/inner-'+side,'inner')]:
  i=existing[source];name='existing-'+key+'-'+side;canonical[name]=source
  group(side,'context')['instances'].append(dict(id=name,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
def local(id,title,pick,direction):
 gg=copy.deepcopy([g for g in groups.values() if pick(g['id'])])
 return dict(id=id,title=title,subtitle='Утопленная клавиша · рамка · корпус · фиксаторы · условные контакты',group='structure',description=cert,sources=src,direction=direction,groups=gg,initialVisible=[i['id'] for g in gg for i in g['instances'] if i['id'].startswith(('bezel-','rocker-','case-','clip-','base-','carrier-','connector-','plug-'))])
a=local('body_slide_switches','Кнопки стеклоподъёмников задних сдвижных дверей Toyota Raum EXZ10',lambda g:True,[1.4,.55,.9])
r=local('body_slide_switch_rh','Кнопка стеклоподъёмника правой сдвижной двери',lambda g:g.startswith('rh-'),[-1.4,.55,.9])
l=local('body_slide_switch_lh','Кнопка стеклоподъёмника левой сдвижной двери',lambda g:g.startswith('lh-'),[1.4,.55,.9])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ids={x['id'] for x in [a,r,l]};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,r,l]
prefix='body-slide-switch'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[g for g in car['sections'] if not g['id'].startswith(prefix+'-')];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/') and not k.startswith('body-slide-trim/existing-switch-')}
for sub,side,s in [(r,'rh',1),(l,'lh',-1)]:
 sec=dict(id=prefix+'-'+side,title=sub['title'],sourceAssembly=sub['id'],groupIds=[],sharedInstanceIds=[v for k,v in canonical.items() if k.endswith('-'+side)]);car['sections'].append(sec)
 for g in sub['groups']:
  if g['id'].endswith('-context'):continue
  q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in g['instances']:
   uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':sub['id'],'sourceInstanceId':i['id'],'sectionExplode':[s*.10,.04,0]})
   if i['id'].startswith(('bezel-','rocker-','case-','carrier-')):car['initialVisible'].append(uid)
  car['groups'].append(q)
for k,v in canonical.items():car['physicalAliases'][prefix+'/'+k]=v
# Make the completed trim assembly show the same physical bezel/rocker/case/carrier; no
# duplicate meshes or instances added in full vehicle.
sw={i['id']:i for g in a['groups'] for i in g['instances']}
for trim in ad['assemblies']:
 if trim['id'] not in ('body_slide_trims','body_slide_trim_rh','body_slide_trim_lh'):continue
 trim['groups']=[g for g in trim['groups'] if not g['id'].endswith('-switch-context')]
 trim['initialVisible']=[i for i in trim['initialVisible'] if not i.startswith('existing-switch-')]
 for side in ('rh','lh'):
  if trim['id'] not in ('body_slide_trims','body_slide_trim_'+side):continue
  g=dict(id=side+'-switch-context',title='Каноническая задняя кнопка стеклоподъёмника '+('правой' if side=='rh' else 'левой')+' сдвижной двери',instances=[])
  for key in ('bezel','rocker','case','carrier'):
   i=sw[key+'-'+side];name='existing-switch-'+key+'-'+side
   g['instances'].append(dict(id=name,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
   trim['initialVisible'].append(name);car['physicalAliases']['body-slide-trim/'+name]=prefix+'/'+i['id']
  trim['groups'].append(g)
for sec in car['sections']:
 if sec['id'] in ('body-slide-trim-rh','body-slide-trim-lh'):
  side=sec['id'][-2:];sec['sharedInstanceIds']=[i for i in sec['sharedInstanceIds'] if not i.startswith(prefix+'/')]+[prefix+'/'+k+'-'+side for k in ('bezel','rocker','case','carrier')]
ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
car['sources']=list(dict.fromkeys(car['sources']+src))
if ' · задние кнопки' not in car['subtitle']:car['subtitle']+=' · задние кнопки'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,r,l,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
