"""Register separate EXZ10 scuff plates and illustrative clip/clamps."""
import json,copy
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/inside-trim-board-door-opening-trim-moulding-05-1997-9705','https://xparts.kbsr.co.jp/catalog/M/980/980946e8e8832304fd98ded9faa3558f.png','https://baza.drom.ru/kemerovo/sell_spare_parts/nakladka-na-porog-toyota-raum-1999-pravaja-perednjaja-g10183343948.html','https://baza.drom.ru/kemerovo/sell_spare_parts/nakladka-na-porog-toyota-raum-1999-levaja-perednjaja-g10183343950.html','https://baza.drom.ru/kemerovo/sell_spare_parts/nakladka-na-porog-toyota-raum-1999-pravaja-zadnjaja-g10183343949.html']
cert='Оригинальная учебная реконструкция по EPC 640244-E и фотографиям снятых накладок EXZ10. Передние наружная и внутренняя накладки различны; цельная задняя накладка имеет расширенный фигурный конец и круглое отверстие. Полый литьевой профиль, нижние рёбра, форма, размеры, цвет B1, зазоры и количество/форма фиксирующих элементов оценочные. Не заводская CAD, реальную посадку и применимость не подтверждали; уточнять по VIN.'
data=json.loads((P/'body_scuff_positions.json').read_text())
def pid(n):return 'body.structure.scuff_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text());reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.scuff_')]
names={'front-outer':('Наружная передняя накладка порога','Front outside scuff plate','67911','67912'),'front-inner':('Внутренняя передняя накладка порога','Front inside scuff plate','67913','67914'),'rear':('Фигурная задняя накладка порога','Rear scuff plate','67917','67918')}
groups={};aliases={}
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']}
def part(n,ru,en,ref):
 reg['parts'].append(dict(id=pid(n),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/body-scuff-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=24))
for n,ru,en,ref in [('clip','Пистон задней накладки порога','Rear scuff plate push clip','90467-07043-C0 (цвет/вариант уточняется)'),('clamp-one','Фиксатор накладки порога №1','Door scuff plate clamp No.1','67923-46010'),('clamp-two','Фиксатор накладки порога №2','Door scuff plate clamp No.2','67924-46010')]:part(n,ru,en,ref)
for side,s in [('rh',1),('lh',-1)]:
 for key,(ru,en,r,l) in names.items():
  n=key+'-'+side;part(n,ru+' ('+('правая' if s==1 else 'левая')+')',en+' '+side.upper(),(r if s==1 else l)+'-46010-B1')
  g=groups.setdefault(side+'-plates',dict(id=side+'-plates',title='Передние и задняя накладки порогов, '+side.upper(),instances=[]))
  g['instances'].append(dict(id=n,partId=pid(n),position=data['assets'][n],rotation=[0,0,0],explode=[s*(.21 if key=='front-outer' else .10 if key=='front-inner' else .16),.10,.03 if key!='rear' else -.10]))
 g=groups.setdefault(side+'-hardware',dict(id=side+'-hardware',title='Пистоны и фиксаторы, '+side.upper(),instances=[]))
 for i in data['instances']:
  if i['side']==side:g['instances'].append(dict(id=i['id'],partId=pid(i['name']),position=i['p'],rotation=[0,0,0],explode=i['ex']))
 g=groups.setdefault(side+'-context',dict(id=side+'-context',title='Существующие пороги, уплотнители, нижняя направляющая, '+side.upper(),instances=[]))
 for key,source in [('rocker','body-side/rocker-'),('inner-rocker','body-floor/inner-side-member-'),('front-seal','body-aperture-seal/front-'),('rear-seal','body-aperture-seal/rear-'),('rear-guide','body-slide-ul/lower-rail-')]:
  i=existing[source+side];n='existing-'+key+'-'+side;aliases[n]=source+side
  g['instances'].append(dict(id=n,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
def local(id,title,pick,direction):
 gg=copy.deepcopy([g for g in groups.values() if pick(g['id'])])
 return dict(id=id,title=title,subtitle='Передние наружные и внутренние накладки · задние накладки · крепления',group='structure',description=cert,sources=src,direction=direction,groups=gg,initialVisible=[i['id'] for g in gg for i in g['instances'] if not g['id'].endswith('-context')])
a=local('body_scuff_plates','Накладки порогов Toyota Raum EXZ10',lambda g:True,[1.3,.75,.75])
r=local('body_scuff_plates_rh','Накладки правых порогов',lambda g:g.startswith('rh-'),[-1.4,.75,.65])
l=local('body_scuff_plates_lh','Накладки левых порогов',lambda g:g.startswith('lh-'),[1.4,.75,.65])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ids={x['id'] for x in [a,r,l]};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,r,l];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-scuff'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[g for g in car['sections'] if not g['id'].startswith(prefix+'-')];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
for sub,side,s in [(r,'rh',1),(l,'lh',-1)]:
 sec=dict(id=prefix+'-'+side,title=sub['title'],sourceAssembly=sub['id'],groupIds=[],sharedInstanceIds=[v for k,v in aliases.items() if k.endswith('-'+side)]);car['sections'].append(sec)
 for g in sub['groups']:
  if g['id'].endswith('-context'):continue
  q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in g['instances']:
   uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':sub['id'],'sourceInstanceId':i['id'],'sectionExplode':[s*.15,.08,0]})
   if g['id'].endswith('-plates') or i['id'].startswith('clip-'):car['initialVisible'].append(uid)
  car['groups'].append(q)
for k,v in aliases.items():car['physicalAliases'][prefix+'/'+k]=v
car['sources']=list(dict.fromkeys(car['sources']+src))
if ' · накладки порогов' not in car['subtitle']:car['subtitle']+=' · накладки порогов'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,r,l,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
