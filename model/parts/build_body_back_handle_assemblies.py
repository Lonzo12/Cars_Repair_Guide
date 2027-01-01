"""Register the rear swing door outside handle."""
import json
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/back-door-lock-handle-05-1997-9705','https://xparts.kbsr.co.jp/catalog/M/42b/42b014b48c6031325f8fab22705845c3.png','https://baza.drom.ru/g16365777315.html','https://static.baza.drom.ru/drom/1785433774543_bulletin','https://static.baza.drom.ru/drom/1785433774553_bulletin','https://baza.drom.ru/oem/6909046010/']
cert='Оригинальная учебная реконструкция наружной ручки задней распашной двери EXZ10 по EPC 6709 и двум фото снятой детали 69090-46010: вытянутый чёрный корпус, отдельная подъёмная рукоятка, неподвижный каркас с проушинами, ось и витая пружина, крепёж, непрозрачная круглая крышка цилиндра, прокладки и видимая штампованная пластина. Клипса 69293-12050 переиспользована как физический экземпляр. Размеры, материалы, контуры, посадка и расположение оценочные; окрашенные варианты 46020 не подтверждены для конкретного VIN. Не воспроизведены внутренние механизмы запирания, ключевой профиль, рабочая кинематика и регулировки; модель не заводская CAD и не руководство по ремонту.'
data=json.loads((P/'body_back_handle_positions.json').read_text())
def pid(n):return ('body.structure.door_handle_'+n.removeprefix('reuse:').replace('-','_')) if n.startswith('reuse:') else 'body.structure.back_handle_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text());reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.back_handle_')]
for n,info in data['assets'].items():
 reg['parts'].append(dict(id=pid(n),nameRu=info['ru'],nameEn=info['en'],asset='public/parts/raum-5efe/body-back-handle-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD; задняя распашная дверь; учебная реконструкция',oemReference=info['ref'],dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=24))
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']}
groups={k:dict(id=k,title=t,instances=[]) for k,t in [('outer','Наружная рукоятка и прокладка'),('inner','Каркас, ось и пружина'),('cylinder','Наружная крышка цилиндра и опора'),('body-context','Существующие кузовные панели и корпус замка')]}
for i in data['instances']:
 groups[i['group']]['instances'].append(dict(id=i['id'],partId=pid(i['asset']),position=i['p'],rotation=i['r'],explode=i['ex']))
aliases={}
# Match existing canonical parts by verified ID.
for j,source in enumerate(['body-back-door/outer-panel','body-back-door/inner-panel','body-back-latch/case','body-back-latch/mounting-face']):
 i=existing[source];n='existing-'+str(j);aliases[n]=source;groups['body-context']['instances'].append(dict(id=n,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
a=dict(id='body_back_handle',title='Наружная ручка задней двери Toyota Raum EXZ10',subtitle='Рукоятка · окантовка · ось · пружина · крепёж',group='structure',description=cert,sources=src,direction=[.25,.15,-1.4],groups=list(groups.values()),initialVisible=[i['id'] for g in groups.values() if not g['id'].endswith('-context') for i in g['instances']])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ad['assemblies']=[x for x in ad['assemblies'] if x['id']!=a['id']]+[a];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-back-handle'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[g for g in car['sections'] if g['id']!=prefix];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
sec=dict(id=prefix,title=a['title'],sourceAssembly=a['id'],groupIds=[],sharedInstanceIds=list(aliases.values()));car['sections'].append(sec)
for g in a['groups']:
 if g['id'].endswith('-context'):continue
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':[0,0,-.21]})
  if i['id'] in ['bezel','paddle','carrier','cylinder','support-plate','cylinder-support']:car['initialVisible'].append(uid)
 car['groups'].append(q)
for k,v in aliases.items():car['physicalAliases'][prefix+'/'+k]=v
car['sources']=list(dict.fromkeys(car['sources']+src))
if ' · ручка задней двери' not in car['subtitle']:car['subtitle']+=' · ручка задней двери'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
