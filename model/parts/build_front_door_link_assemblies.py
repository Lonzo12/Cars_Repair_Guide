import copy,json
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/front-door-lock-handle-05-1997-9705','https://parts.longotoyota.com/oem-parts/toyota-lock-knob-6974190k00c0','https://xparts.kbsr.co.jp/chassis/EXZ10/front-door-panel-glass-05-1997-9705']
cert='Оригинальная статическая учебная реконструкция наружных тяг управления передних дверей Toyota Raum EXZ10. Каталог подтверждает отдельные тяги, направляющую, фиксаторы, глушитель дребезга и ручку. Форма, маршрут, размеры, крепления и комплектация оценочные, не заводская CAD. Закрытые механизмы замка и привода намеренно не реконструированы; связи не предназначены для реальной работы или регулировки замка.'
data=json.loads((P/'front_door_link_positions.json').read_text())
def pid(n):return 'body.structure.door_link_'+n.replace('-','_')
names={'control-knob': ('Ручка управления блокировкой двери', 'Door lock control knob', '69741-90K00-B9 / -C0'), 'knob-belt-guide': ('Верхняя направляющая ручки', 'Knob belt guide', '69736-16040 (вариант)'), 'silencer': ('Полая антидребезговая втулка тяги', 'Hollow linkage silencer', '69759-14010'), 'rod-snap': ('Разрезной фиксатор тяги', 'Slotted linkage snap', '69759-22040/22050 (варианты)'), 'guide-screw': ('Винт фиксатора направляющей', 'Guide mount screw', '93530-55020 (оценочно)'), 'guide-washer': ('Шайба направляющей', 'Guide mount washer', '69736 (элемент реконструкции)'), 'guide-nut': ('Закладная гайка направляющей', 'Guide captive nut', '69736 (элемент реконструкции)'), 'remote-link': ('Длинная тяга дистанционного управления', 'Remote control link', '69711/69712'), 'outer-link': ('Короткая наружная тяга (учебная форма)', 'Outer link illustrative sample', '69293 / 69759 (элемент реконструкции)'), 'knob-stem': ('Вертикальная тяга ручки', 'Vertical control knob link', '69741 (элемент реконструкции)'), 'support0': ('Передняя продольная направляющая', 'Front longitudinal linkage guide', '69736-16040 (оценочно)'), 'support1': ('Задняя продольная направляющая', 'Rear longitudinal linkage guide', '69736-16040 (оценочно)'), 'support2': ('Вертикальная направляющая тяги', 'Vertical knob linkage guide', '69736-16040 (оценочно)')}
rp=P/'parts.json';reg=json.loads(rp.read_text());new=[]
for n in data['assets']:
 side=n[-2:] if n.endswith(('-rh','-lh')) else '';key=n[:-3] if side else n
 ru,en,ref=names[key]
 if key=='remote-link' and side:ref='69711-46010' if side=='rh' else '69712-46010'
 if side:ru+=' '+('правой двери' if side=='rh' else 'левой двери');en+=' '+side.upper()
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/body-door-link-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=24))
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.door_link_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={}
def group(side,g):
 return groups.setdefault(side+'-'+g,dict(id=side+'-'+g,title=({'links':'Внешние тяги','knob':'Ручка, вертикальная тяга и верхняя направляющая','mount':'Проходные направляющие и крепёж','retain':'Антидребезговые втулки и фиксаторы','panel-context':'Существующая внутренняя панель и верхняя облицовка','handle-context':'Существующие ручки и наружный фиксатор','lock-context':'Существующие закрытые замок и привод'}[g]+' '+('правой' if side=='rh' else 'левой')+' двери'),instances=[]))
for x in data['instances']:
 group(x['side'],x['g'])['instances'].append(dict(id=x['id'],partId=pid(x['name']),position=x['p'],rotation=x['rot'],explode=x['ex']))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']}
canonical={}
for side in ('rh','lh'):
 for source,key,g in [('body-front-doors/inner-'+side,'inner','panel-context'),('body-door-trim/upper-'+side,'upper','panel-context'),('body-door-handle/link-arm-'+side,'outer-arm','handle-context'),('body-door-handle/rod-clip-'+side,'clip','handle-context'),('body-door-inside/bowl-'+side,'bowl','handle-context'),('body-door-latch/housing-'+side,'latch','lock-context'),('body-door-actuator/cover-'+side,'actuator','lock-context')]:
  i=existing[source];name='existing-'+key+'-'+side;canonical[name]=source
  group(side,g)['instances'].append(dict(id=name,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
def local(id,title,pick,direction):
 gg=copy.deepcopy([g for g in groups.values() if pick(g['id'])])
 return dict(id=id,title=title,subtitle='Тяги · ручка · проходные направляющие · фиксаторы · крепёж',group='structure',description=cert,sources=src,direction=direction,groups=gg,initialVisible=[i['id'] for g in gg for i in g['instances'] if not i['id'].startswith('existing-')])
a=local('body_front_door_links','Тяги и направляющие передних дверей Toyota Raum EXZ10',lambda g:True,[1.5,.55,.8])
r=local('body_front_door_link_rh','Тяги правой передней двери',lambda g:g.startswith('rh-'),[-1.25,.45,1.8])
l=local('body_front_door_link_lh','Тяги левой передней двери',lambda g:g.startswith('lh-'),[1.25,.45,1.8])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ids={x['id'] for x in [a,r,l]};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,r,l];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-door-link'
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
if ' · внешние тяги передних дверей' not in car['subtitle']:car['subtitle']+=' · внешние тяги передних дверей'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,r,l,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
