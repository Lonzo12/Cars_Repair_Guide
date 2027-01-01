"""Register rear quarter window garnish and covers, canonical body context."""
import json,copy
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/inside-trim-board-door-opening-trim-moulding-05-1997-9705','https://xparts.kbsr.co.jp/catalog/M/980/980946e8e8832304fd98ded9faa3558f.png','https://static.baza.farpost.ru/v/1715725278700_block','https://static.baza.farpost.ru/v/1761334666812_block','https://partsouq.com/en/catalog/toyota/diagram/JP/1999/RAUM/EXZ15-AHSSK/catalog/146110/category/3/diagram/6401/illustration/640244F']
cert='Оригинальная учебная реконструкция EXZ10 по EPC и фото снятых правой и левой облицовок: широкий контур бокового стекла, полая обратная сторона, узкий проход и отдельная крышка, крепёжные гнёзда. Размеры, цвет, форма отверстий, число и посадка фиксаторов оценочные, не заводская CAD; механизм ремня не реконструирован. Варианты крышек 46020-B1 применимы не ко всем комплектациям; уточнять по VIN.'
data=json.loads((P/'body_roof_side_trim_positions.json').read_text())
def pid(n):return 'body.structure.roof_side_trim_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text());reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.roof_side_trim_')]
names={'garnish':('Окантовка заднего бокового стекла','Roof side inner garnish','62471','62472'),'cover':('Съёмная крышка задней верхней облицовки','Roof side garnish cover','62476','62477')}
groups={};aliases={}
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']}
def part(n,ru,en,ref):
 reg['parts'].append(dict(id=pid(n),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/body-roof-side-trim-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=24))
for side,s in [('rh',1),('lh',-1)]:
 for key,(ru,en,r,l) in names.items():
  n=key+'-'+side;part(n,ru+' ('+('правая' if s==1 else 'левая')+')',en+' '+side.upper(),(r if s==1 else l)+'-46010-B1')
  g=groups.setdefault(side+'-panels',dict(id=side+'-panels',title='Окантовки и крышки, '+side.upper(),instances=[]))
  g['instances'].append(dict(id=n,partId=pid(n),position=data['assets'][n],rotation=[0,0,0],explode=[-s*(.14 if key=='garnish' else .24),.06 if key=='garnish' else .02,0]))
 g=groups.setdefault(side+'-hardware',dict(id=side+'-hardware',title='Фиксаторы облицовки, '+side.upper(),instances=[]))
 for i in data['instances']:
  if i['side']==side:g['instances'].append(dict(id=i['id'],partId='body.structure.pillar_trim_clip',position=i['p'],rotation=i['rot'],explode=i['ex']))
 g=groups.setdefault(side+'-context',dict(id=side+'-context',title='Существующие боковина, стекло и боковая балка крыши, '+side.upper(),instances=[]))
 for key,source in [('quarter','body-quarter/panel-'),('glass','body-quarter/glass-'),('dam','body-quarter/glass-dam-'),('roof-rail','body-side/roof-rail-'),('rear-seal','body-aperture-seal/rear-')]:
  i=existing[source+side];n='existing-'+key+'-'+side;aliases[n]=source+side
  g['instances'].append(dict(id=n,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
def local(id,title,pick,direction):
 gg=copy.deepcopy([g for g in groups.values() if pick(g['id'])])
 return dict(id=id,title=title,subtitle='Окантовки боковых стёкол · съёмные крышки · фиксаторы',group='structure',description=cert,sources=src,direction=direction,groups=gg,initialVisible=[i['id'] for g in gg for i in g['instances'] if not g['id'].endswith('-context')])
a=local('body_roof_side_trim','Задняя верхняя отделка салона Toyota Raum EXZ10',lambda g:True,[1.3,.5,.85])
r=local('body_roof_side_trim_rh','Правая окантовка заднего бокового окна',lambda g:g.startswith('rh-'),[1.3,.4,.65])
l=local('body_roof_side_trim_lh','Левая окантовка заднего бокового окна',lambda g:g.startswith('lh-'),[-1.3,.4,.65])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ids={x['id'] for x in [a,r,l]};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,r,l];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-roof-side-trim'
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
if ' · задние окантовки окон' not in car['subtitle']:car['subtitle']+=' · задние окантовки окон'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,r,l,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
