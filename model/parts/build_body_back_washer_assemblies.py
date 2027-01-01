"""Register rear washer door-side components and actual canonical contexts."""
import json
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/rear-washer-05-1997-9705','https://xparts.kbsr.co.jp/catalog/M/122/122eeb92558af41c51bb8ba8d234f210.png','https://www.picknbuy24.com/detail/?refno=0120109877','https://www.beforward.jp/toyota/raum/bf19777/id/13229/','https://www.toyotapartsdeal.com/oem/toyota~nozzle~rr~washer~a~85395-46010.html']
cert='Оригинальная учебная реконструкция заднего омывателя EXZ10 по каталогу 850244-F и фото Toyota Raum 2000. Центральная верхняя форсунка 85395-46010, шланг вдоль левой рамки и нижней части распашной двери к правому краю, соединители, корпус клапана, клипсы и защитные обкладки. Сечения и длины, точные места клипс, форма жиклёра и уплотнения оценочные; не заводская CAD, не проверенные параметры струи, давления, гидравлики или схема установки. Путь от бачка до двери представлен отдельной сборкой длинной магистрали; сверять детали и маршруты с VIN и руководством.'
data=json.loads((P/'body_back_washer_positions.json').read_text())
def pid(n):return 'body.structure.back_washer_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text());reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.back_washer_')]
for n,info in data['assets'].items():
 reg['parts'].append(dict(id=pid(n),nameRu=info['ru'],nameEn=info['en'],asset='public/parts/raum-5efe/body-back-washer-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD; задняя распашная дверь; учебная реконструкция',oemReference=info['ref'],dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=24))
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']}
groups={k:dict(id=k,title=t,instances=[]) for k,t in [('nozzle','Форсунка, уплотнение и концевой шланг'),('nozzle-detail','Жиклёр форсунки (условное устройство)'),('route','Ветви шлангов задней двери и соединения'),('mounts','Защитные обкладки и клипсы'),('body-context','Существующая задняя дверь и стекло')]}
for i in data['instances']:groups[i['group']]['instances'].append(dict(id=i['id'],partId=pid(i['asset']),position=i['p'],rotation=i['r'],explode=i['ex']))
aliases={}
for j,source in enumerate(['body-back-door/outer-panel','body-back-door/inner-panel','body-back-door/upper-reinforcement','body-back-glazing/pane','body-back-hinges/door-leaf-lower','body-back-glazing/upper-moulding']):
 i=existing[source];n='existing-'+str(j);aliases[n]=source;groups['body-context']['instances'].append(dict(id=n,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
a=dict(id='body_back_washer',title='Омыватель стекла задней двери Toyota Raum EXZ10',subtitle='Верхняя форсунка · внутренние шланги · соединители · клапан · крепления',group='structure',description=cert,sources=src,direction=[.35,.27,1.3],groups=list(groups.values()),initialVisible=[i['id'] for g in groups.values() if not g['id'].endswith('-context') for i in g['instances']])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ad['assemblies']=[x for x in ad['assemblies'] if x['id']!=a['id']]+[a];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-back-washer'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[g for g in car['sections'] if g['id']!=prefix];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
sec=dict(id=prefix,title=a['title'],sourceAssembly=a['id'],groupIds=[],sharedInstanceIds=list(aliases.values()));car['sections'].append(sec)
for g in a['groups']:
 if g['id'].endswith('-context'):continue
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':[0,.02,.16]})
  if i['id'] in ['nozzle','nozzle-seal','jet-insert','nozzle-hose','upper-door-hose','lower-door-hose','hinge-hose','upper-joint','left-joint','check-valve']:car['initialVisible'].append(uid)
 car['groups'].append(q)
for k,v in aliases.items():car['physicalAliases'][prefix+'/'+k]=v
car['sources']=list(dict.fromkeys(car['sources']+src))
if ' · шланги омывателя задней двери' not in car['subtitle']:car['subtitle']+=' · шланги омывателя задней двери'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for u in (a,car):
 ii=[i for g in u['groups'] for i in g['instances']];print(u['id'],len(ii),len({i['partId'] for i in ii}),len(u['initialVisible']),len(u.get('sections',[])),len(u.get('physicalAliases',{})))
