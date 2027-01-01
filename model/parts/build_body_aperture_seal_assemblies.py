"""Register individually selectable body-aperture weatherstrips."""
import json,copy
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/inside-trim-board-door-opening-trim-moulding-05-1997-9705','https://xparts.kbsr.co.jp/catalog/M/980/980946e8e8832304fd98ded9faa3558f.png']
cert='Оригинальная учебная реконструкция по иллюстрации EPC 640244-E: отдельные кузовные уплотнители переднего и заднего дверных проёмов 62311/62312 и 62331/62332, отдельный наружный уплотнитель боковой балки крыши 62381/62382. Контур, сечение, полая камера, открытый паз и принятые размеры оценочные. Не уплотнители на самих дверях. Не заводская CAD; форма посадочной отбортовки, герметичность, реальная посадка и применимость не подтверждены, уточнять по VIN.'
data=json.loads((P/'body_aperture_seal_positions.json').read_text())
def pid(n):return 'body.structure.aperture_seal_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text());reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.aperture_seal_')]
names={'front':('Полый уплотнитель кузовного переднего дверного проёма','Front door opening trim weatherstrip','62311','62312'),'rear':('Полый уплотнитель кузовного заднего дверного проёма','Rear door opening trim weatherstrip','62331','62332'),'roof':('Профильный уплотнитель боковой балки крыши','Roof side rail weatherstrip','62381','62382')}
groups={};aliases={}
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']}
for side,s in [('rh',1),('lh',-1)]:
 for key,(ru,en,r,l) in names.items():
  n=key+'-'+side
  ru+=' ('+('правый' if s==1 else 'левый')+')'
  reg['parts'].append(dict(id=pid(n),nameRu=ru,nameEn=en+' '+side.upper(),asset='public/parts/raum-5efe/body-aperture-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD; учебная реконструкция',oemReference=(r if s==1 else l)+'-46010',dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=48))
  g=groups.setdefault(side+'-seals',dict(id=side+'-seals',title='Уплотнители кузовных проёмов, '+side.upper(),instances=[]))
  g['instances'].append(dict(id=n,partId=pid(n),position=data[n]['position'],rotation=[0,0,0],explode=[s*(.17 if key=='front' else .24 if key=='rear' else .30),.06 if key=='roof' else 0,.06 if key=='front' else -.06 if key=='rear' else 0]))
 g=groups.setdefault(side+'-context',dict(id=side+'-context',title='Стойки, порог, боковая балка, задняя четверть, '+side.upper(),instances=[]))
 for key,source in [('a-pillar','body-side/a-pillar-'),('b-pillar','body-side/b-pillar-'),('rocker','body-side/rocker-'),('roof-rail','body-side/roof-rail-'),('quarter','body-quarter/panel-')]:
  i=existing[source+side];n='existing-'+key+'-'+side;aliases[n]=source+side
  g['instances'].append(dict(id=n,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
def local(id,title,pick,direction):
 gg=copy.deepcopy([g for g in groups.values() if pick(g['id'])])
 return dict(id=id,title=title,subtitle='Передний и задний кузовные контуры · уплотнитель боковой балки крыши',group='structure',description=cert,sources=src,direction=direction,groups=gg,initialVisible=[i['id'] for g in gg for i in g['instances'] if not g['id'].endswith('-context')])
a=local('body_aperture_seals','Уплотнители дверных проёмов Toyota Raum EXZ10',lambda g:True,[1.3,.45,.75])
r=local('body_aperture_seals_rh','Уплотнители правых дверных проёмов',lambda g:g.startswith('rh-'),[-1.4,.35,.65])
l=local('body_aperture_seals_lh','Уплотнители левых дверных проёмов',lambda g:g.startswith('lh-'),[1.4,.35,.65])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ids={x['id'] for x in [a,r,l]};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,r,l];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-aperture-seal'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[g for g in car['sections'] if not g['id'].startswith(prefix+'-')];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
for sub,side,s in [(r,'rh',1),(l,'lh',-1)]:
 sec=dict(id=prefix+'-'+side,title=sub['title'],sourceAssembly=sub['id'],groupIds=[],sharedInstanceIds=[v for k,v in aliases.items() if k.endswith('-'+side)]);car['sections'].append(sec)
 for g in sub['groups']:
  if g['id'].endswith('-context'):continue
  q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in g['instances']:
   uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':sub['id'],'sourceInstanceId':i['id'],'sectionExplode':[s*.16,.05,0]});car['initialVisible'].append(uid)
  car['groups'].append(q)
for k,v in aliases.items():car['physicalAliases'][prefix+'/'+k]=v
car['sources']=list(dict.fromkeys(car['sources']+src))
if ' · уплотнители проёмов' not in car['subtitle']:car['subtitle']+=' · уплотнители проёмов'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,r,l,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
