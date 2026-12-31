import copy,json
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/front-door-window-regulator-hinge-05-1997-9705','https://xparts.kbsr.co.jp/chassis/EXZ10/front-door-panel-glass-05-1997-9705','https://toyota.jp/ucar/catalog/brand-TOYOTA/car-RAUM/199908/1006108/']
cert='Оригинальная учебная реконструкция петель и ограничителей передних дверей EXZ10; размеры и внутренние детали оценочные, без проверки хода двери, нагрузки и прочности. Каталожный номер относится к сервисному узлу; его точную версию проверять по кузову. Не заводская CAD и не инструкция ремонта.'
data=json.loads((P/'front_door_hinge_positions.json').read_text());pos=data['assets']
def pid(n):return 'body.structure.door_hinge_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text());new=[]
for n in pos:
 if n.startswith(('pillar-leaf-','door-leaf-')):
  side=n[-2:];lev='верхней' if 'upper' in n else 'нижней';ru=('Кузовная вилка' if n.startswith('pillar') else 'Дверная серьга')+' '+lev+' петли '+('правой' if side=='rh' else 'левой')+' передней двери'
  en=n.replace('-',' ').title();ref=('68710-16060 / 68710-60050' if side=='rh' else '68720-16060')+' (семейство петли)'
 elif n.startswith(('check-bracket-','check-link-','check-stop-','check-housing-','check-cover-')):
  side=n[-2:];ru={'check-bracket':'Кузовной кронштейн ограничителя','check-link':'Тяга ограничителя с проушиной','check-stop':'Эластичный упор тяги ограничителя','check-housing':'Корпус ограничителя с монтажным фланцем','check-cover':'Крышка корпуса ограничителя'}[n[:-3]]+' '+('правой' if side=='rh' else 'левой')+' двери';en=n.replace('-',' ').title();ref=('68610-46010' if side=='rh' else '68620-46010')+' (деталь узла)'
 else:
  ru,en,ref={
   'pillar-bolt':('Болт крепления петли к кузову','Hinge pillar bolt','90105-08077 / 90105-08291'),
   'door-bolt':('Болт крепления петли к двери','Hinge door bolt','90105-08291 (условный вариант)'),
   'hinge-pin':('Палец дверной петли','Door hinge pivot pin','68710 / 68720 (в составе)'),
   'fork-bush':('Втулка вилки дверной петли','Door hinge fork bush','68710 / 68720 (в составе)'),
   'centre-bush':('Центральная втулка серьги петли','Door hinge centre bush','68710 / 68720 (в составе)'),
   'check-roller':('Ролик фиксатора ограничителя','Door check detent roller','68610 / 68620 (в составе)'),
   'check-roller-pin':('Палец ролика ограничителя','Door check roller pin','68610 / 68620 (в составе)'),
   'check-follower':('Опорная пластина пружины ограничителя','Door check spring follower','68610 / 68620 (в составе)'),
   'check-spring':('Пружина фиксатора ограничителя','Door check detent spring','68610 / 68620 (в составе)'),
   'check-pivot':('Палец шарнира тяги ограничителя','Door check pivot pin','68610 / 68620 (в составе)')}[n]
 asset='public/parts/raum-5efe/body-door-hinge-'+n+'.glb';assert (P.parent.parent/asset).exists()
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant='Toyota Raum EXZ10 1999–2002 2WD; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=48))
reg['parts']=[x for x in reg['parts'] if not x['id'].startswith('body.structure.door_hinge_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={}
for x in data['instances']:
 g=x['g'];side=x['side']
 group=groups.setdefault(g,dict(id=g,title=({'lower':'Нижняя петля','upper':'Верхняя петля','check':'Ограничитель открывания'}[g.split('-')[0]]+' '+('правой' if side=='rh' else 'левой')+' двери'),instances=[]))
 group['instances'].append(dict(id=x['id'],partId=pid(x['name']),position=x['p'],rotation=x['rot'],explode=x['ex']))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']}
canonical={}
for side in ('rh','lh'):
 for id in ('body-side/a-pillar-'+side,'body-front-doors/inner-'+side):
  i=existing[id];key='existing-'+id.replace('/','-')
  canonical[key]=id
  g=groups.setdefault('context-'+side,dict(id='context-'+side,title='Существующие монтажные зоны '+('правой' if side=='rh' else 'левой')+' двери',instances=[]))
  g['instances'].append(dict(id=key,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
def local(id,title,pick,direction):
 gg=copy.deepcopy([g for g in groups.values() if pick(g['id'])]);return dict(id=id,title=title,subtitle='Петли · пальцы · втулки · крепёж · ограничители',group='structure',description=cert,sources=src,direction=direction,groups=gg,initialVisible=[i['id'] for g in gg for i in g['instances'] if not i['id'].startswith('existing-')])
a=local('body_front_door_hinges','Петли и ограничители передних дверей Toyota Raum EXZ10',lambda g:True,[1.5,.6,.9])
r=local('body_front_door_hinges_rh','Петли и ограничитель правой передней двери',lambda g:g.endswith('-rh'),[1.3,.9,.8]);l=local('body_front_door_hinges_lh','Петли и ограничитель левой передней двери',lambda g:g.endswith('-lh'),[-1.3,.9,.8])
locals_=[a,r,l]
for side,s in [('rh',1),('lh',-1)]:
 for lev,ru in [('lower','Нижняя петля'),('upper','Верхняя петля'),('check','Ограничитель открывания')]:
  locals_.append(local('body_front_door_'+lev+'_'+side,ru+' '+('правой' if side=='rh' else 'левой')+' двери',lambda g:g==lev+'-'+side,[s*.9,.7,1.3]))
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ids={x['id'] for x in locals_};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+locals_;ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-door-hinge';car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[g for g in car['sections'] if not g['id'].startswith(prefix+'-')];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
for sub,side,s in [(r,'rh',1),(l,'lh',-1)]:
 sec=dict(id=prefix+'-'+side,title=sub['title'],sourceAssembly=sub['id'],groupIds=[],sharedInstanceIds=[v for k,v in canonical.items() if v.endswith('-'+side)]);car['sections'].append(sec)
 for g in sub['groups']:
  if g['id'].startswith('context-'):continue
  q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in g['instances']:
   uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':sub['id'],'sourceInstanceId':i['id'],'sectionExplode':[s*.18,0,.02]});car['initialVisible'].append(uid)
  car['groups'].append(q)
for k,v in canonical.items():car['physicalAliases'][prefix+'/'+k]=v
car['sources']=list(dict.fromkeys(car['sources']+src))
if ' · петли и ограничители дверей' not in car['subtitle']:car['subtitle']+=' · петли и ограничители дверей'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in locals_+[car]:
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
