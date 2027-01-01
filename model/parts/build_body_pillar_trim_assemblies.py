"""Register pillar and cowl side trim, retaining canonical physical body."""
import json,copy
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/inside-trim-board-door-opening-trim-moulding-05-1997-9705','https://xparts.kbsr.co.jp/catalog/M/980/980946e8e8832304fd98ded9faa3558f.png','https://static.baza.farpost.ru/v/1770200329527_block','https://static.baza.farpost.ru/v/1773268358263_block','https://static.baza.farpost.ru/v/1798703635888_block','https://static.baza.farpost.ru/v/1619537104915_block','https://static.baza.farpost.ru/v/1738730802736_block','https://www.toyotapartsdeal.com/oem/toyota~clip~for~rear~floor~finish~plate~90467-10161.html','https://partsouq.com/en/catalog/toyota/diagram/JP/1999/RAUM/EXZ15-AHSSK/catalog/146110/category/3/diagram/6401/illustration/640244F']
cert='Оригинальная учебная реконструкция по EPC 640244-E и фотографиям снятой облицовки EXZ10: светлые верхние облицовки передних и средних стоек, тёмные нижние облицовки средних стоек и боковины в ногах, реальный прямоугольный проём в верхней средней стойке и круглые отверстия, открытая обратная сторона и рёбра. Форма, размеры, посадка, цвет, число и расположение отверстий и фиксаторов оценочные. Варианты 62210/62220-46020-B1 для некоторых комплектаций отличаются; не заводская CAD, не инструкция по ремонту ремней безопасности, применимость уточнять по VIN.'
data=json.loads((P/'body_pillar_trim_positions.json').read_text())
def pid(n):return 'body.structure.pillar_trim_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text());reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.pillar_trim_')]
# The old door card model was a generic triple-barb reconstruction, not
# a verified 90467-10161. Keep its geometry and references separate.
for p in reg['parts']:
 if p['id']=='body.structure.door_trim_retainer_clip':
  p['oemReference']='67771-16170 (условная геометрия дверной клипсы)'
  if 'Фото 90467-10161' not in p['geometryCertainty']:p['geometryCertainty']+=' Фото 90467-10161 показывает отдельный двухфланцевый фиксатор с продольными рёбрами; он реконструирован отдельно в сборке облицовки стоек.'
names={'a':('Облицовка передней стойки','Front pillar garnish','62210','62220'),'b-upper':('Верхняя облицовка средней стойки с проёмом','Upper center pillar garnish','62410','62420'),'b-lower':('Нижняя облицовка средней стойки','Lower center pillar garnish','62413','62414'),'cowl':('Боковая облицовка передней части салона','Cowl side trim board','62111','62112')}
groups={};aliases={}
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']}
def part(n,ru,en,ref):
 reg['parts'].append(dict(id=pid(n),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/body-pillar-trim-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=24))
part('clip','Двухфланцевая клипса облицовки стойки с продольными рёбрами','Ribbed double-flange pillar trim clip','90467-10161')
for side,s in [('rh',1),('lh',-1)]:
 for key,(ru,en,r,l) in names.items():
  n=key+'-'+side;part(n,ru+' ('+('правая' if s==1 else 'левая')+')',en+' '+side.upper(),(r if s==1 else l)+'-46010-B1')
  g=groups.setdefault(side+'-panels',dict(id=side+'-panels',title='Внутренние облицовки стоек и боковин, '+side.upper(),instances=[]))
  g['instances'].append(dict(id=n,partId=pid(n),position=data['assets'][n],rotation=[0,0,0],explode=[-s*(.16 if key=='a' else .20 if key=='b-upper' else .23 if key=='b-lower' else .18),.09 if key=='b-upper' else -.06 if key=='b-lower' else .04,.05 if key in ('a','cowl') else -.04]))
 g=groups.setdefault(side+'-hardware',dict(id=side+'-hardware',title='Фиксаторы передней облицовки, '+side.upper(),instances=[]))
 for i in data['instances']:
  if i['side']==side:g['instances'].append(dict(id=i['id'],partId=pid(i['name']),position=i['p'],rotation=i['rot'],explode=i['ex']))
 g=groups.setdefault(side+'-context',dict(id=side+'-context',title='Существующие стойки, уплотнители и порог, '+side.upper(),instances=[]))
 for key,source in [('a-pillar','body-side/a-pillar-'),('b-pillar','body-side/b-pillar-'),('front-seal','body-aperture-seal/front-'),('rear-seal','body-aperture-seal/rear-'),('scuff','body-scuff/front-inner-'),('roof-rail','body-side/roof-rail-')]:
  i=existing[source+side];n='existing-'+key+'-'+side;aliases[n]=source+side
  g['instances'].append(dict(id=n,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
def local(id,title,pick,direction):
 gg=copy.deepcopy([g for g in groups.values() if pick(g['id'])])
 return dict(id=id,title=title,subtitle='Передние стойки · средние стойки · боковая отделка салона · фиксаторы',group='structure',description=cert,sources=src,direction=direction,groups=gg,initialVisible=[i['id'] for g in gg for i in g['instances'] if not g['id'].endswith('-context')])
a=local('body_pillar_trim','Облицовки стоек Toyota Raum EXZ10',lambda g:True,[1.3,.5,.85])
r=local('body_pillar_trim_rh','Облицовки правых стоек',lambda g:g.startswith('rh-'),[1.3,.4,.65])
l=local('body_pillar_trim_lh','Облицовки левых стоек',lambda g:g.startswith('lh-'),[-1.3,.4,.65])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ids={x['id'] for x in [a,r,l]};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,r,l];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-pillar-trim'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[g for g in car['sections'] if not g['id'].startswith(prefix+'-')];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
for sub,side,s in [(r,'rh',1),(l,'lh',-1)]:
 sec=dict(id=prefix+'-'+side,title=sub['title'],sourceAssembly=sub['id'],groupIds=[],sharedInstanceIds=[v for k,v in aliases.items() if k.endswith('-'+side)]);car['sections'].append(sec)
 for g in sub['groups']:
  if g['id'].endswith('-context'):continue
  q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in g['instances']:
   uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':sub['id'],'sourceInstanceId':i['id'],'sectionExplode':[-s*.15,.08,0]})
   if g['id'].endswith('-panels'):car['initialVisible'].append(uid)
  car['groups'].append(q)
for k,v in aliases.items():car['physicalAliases'][prefix+'/'+k]=v
car['sources']=list(dict.fromkeys(car['sources']+src))
if ' · облицовки стоек' not in car['subtitle']:car['subtitle']+=' · облицовки стоек'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,r,l,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
