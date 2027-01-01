"""Register the rear wiper motor assembly."""
import json
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/rear-wiper-05-1997-9705','https://xparts.kbsr.co.jp/catalog/M/503/503fda3b270b23d352e2f9a802e3a3f6.png','https://www.farpost.ru/sankt-peterburg/zapchasti/motorchik-stekloochistitelja-zadnij-toyota-raum-2002-8513046010-5e-fe-g18293587660.html','https://static.baza.farpost.ru/v/1778709258655_bulletin','https://static.baza.farpost.ru/v/1778709258641_bulletin','https://static.baza.farpost.ru/v/1778709258684_bulletin','https://static.baza.farpost.ru/v/1778709258677_bulletin','https://xparts.kbsr.co.jp/chassis/EXZ10/switch-relay-computer-05-1997-front-rear-door-roof-9705']
cert='Оригинальная учебная реконструкция Denso 85130-46010 (159200-2841) заднего стеклоочистителя EXZ10 по EPC 8502 и фотографиям снятого узла: трёхточечный штампованный кронштейн, резиновые опоры, металлический полый корпус, литой редуктор, овальная крышка, вал, чехол и шайба, реле и короткий жгут. Внутренние червяк, колесо, якорь, обмотки и магниты показывают условную типовую геометрию; их число зубьев, размеры, положение, схема, распиновка, движение и передаточное отношение не подтверждены. Размеры, конструкция, материалы и посадка оценочные; не заводская CAD и не инструкция по ремонту. Сверять с VIN, руководством и реальными деталями.'
data=json.loads((P/'body_back_wiper_motor_positions.json').read_text())
def pid(n):return 'body.structure.back_wiper_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text());reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.back_wiper_')]
for n,info in data['assets'].items():
 reg['parts'].append(dict(id=pid(n),nameRu=info['ru'],nameEn=info['en'],asset='public/parts/raum-5efe/body-back-wiper-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD; задняя распашная дверь; учебная реконструкция',oemReference=info['ref'],dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=24))
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']}
groups={k:dict(id=k,title=t,instances=[]) for k,t in [('mount','Кузовной кронштейн и опоры'),('reducer','Корпус редуктора и выходной вал'),('motor','Корпус электродвигателя'),('motor-internal','Учебное устройство электродвигателя'),('reducer-internal','Учебная червячная передача'),('electrical','Корпус реле и условный жгут'),('body-context','Существующие панели и стекло')]}
for i in data['instances']:
 groups[i['group']]['instances'].append(dict(id=i['id'],partId=pid(i['asset']),position=i['p'],rotation=i['r'],explode=i['ex']))
aliases={}
# Match existing canonical parts by verified ID.
for j,source in enumerate(['body-back-door/outer-panel','body-back-door/inner-panel','body-back-glazing/pane']):
 i=existing[source];n='existing-'+str(j);aliases[n]=source;groups['body-context']['instances'].append(dict(id=n,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
a=dict(id='body_back_wiper_motor',title='Мотор заднего стеклоочистителя Toyota Raum EXZ10',subtitle='Мотор · редуктор · выходной вал · опоры · реле',group='structure',description=cert,sources=src,direction=[.35,.27,-1.3],groups=list(groups.values()),initialVisible=[i['id'] for g in groups.values() if not g['id'].endswith('-context') and not g['id'].endswith('-internal') for i in g['instances']])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ad['assemblies']=[x for x in ad['assemblies'] if x['id']!=a['id']]+[a];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-back-wiper'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[g for g in car['sections'] if g['id']!=prefix];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
sec=dict(id=prefix,title=a['title'],sourceAssembly=a['id'],groupIds=[],sharedInstanceIds=list(aliases.values()));car['sections'].append(sec)
for g in a['groups']:
 if g['id'].endswith('-context'):continue
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':[0,0,-.21]})
  if i['id'] in ['mounting-plate','reducer-case','gear-cover','output-spindle','spindle-boot','pivot-washer','motor-cup','motor-end-plate','relay-case','relay-base','pigtail']:car['initialVisible'].append(uid)
 car['groups'].append(q)
for k,v in aliases.items():car['physicalAliases'][prefix+'/'+k]=v
car['sources']=list(dict.fromkeys(car['sources']+src))
if ' · мотор заднего стеклоочистителя' not in car['subtitle']:car['subtitle']+=' · мотор заднего стеклоочистителя'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
