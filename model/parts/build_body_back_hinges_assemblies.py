"""Register the rear right swing door hinges and check."""
import json
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/back-door-panel-glass-05-1997-9705','https://xparts.kbsr.co.jp/chassis/EXZ10/back-door-lock-handle-05-1997-9705','https://xparts.kbsr.co.jp/catalog/M/42b/42b014b48c6031325f8fab22705845c3.png','https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=142','https://img5.lalafo.com/i/posters/original/68/0f/d8/ac10af51ba5e7707838736f709.jpeg','https://static.baza.drom.ru/drom/1739797924529_bulletin','https://static.baza.drom.ru/drom/1739797925692_bulletin','https://static.baza.drom.ru/drom/1739797928010_bulletin','https://static.baza.drom.ru/drom/1739797929165_bulletin']
src+=['https://static.baza.drom.ru/drom/1634656385055_bulletin','https://baza.drom.ru/ulan-ude/sell_spare_parts/petlja-sharnir-dveri-bagazhnika-toyota-raum-ezx10-96202560.html']
cert='Оригинальная учебная реконструкция правых петель задней распашной двери EXZ10 и ограничителя по EPC 6708/6709 и фотографии снятой двери: два крепёжных отверстия со стороны двери и три на трёхлепестковой кузовной части; две соосные петли, оси, втулки, регулировочные проставки, болты и ограничитель. Внутренние втулки, упорные кольца, опоры кузова и форма ограничителя условные, не отдельные подтверждённые OEM-номера. Размеры, крепёж, места установки, материал и посадка оценочные; не заводская CAD, не проверены прочность, движение, износ и моменты затяжки. Применимость проверять по VIN и руководству.'
data=json.loads((P/'body_back_hinges_positions.json').read_text())
def pid(n):return 'body.structure.back_hinges_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text());reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.back_hinges_')]
for n,info in data['assets'].items():
 reg['parts'].append(dict(id=pid(n),nameRu=info['ru'],nameEn=info['en'],asset='public/parts/raum-5efe/body-back-hinges-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD; задняя распашная дверь; учебная реконструкция',oemReference=info['ref'],dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=24))
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']}
groups={k:dict(id=k,title=t,instances=[]) for k,t in [('upper','Верхняя правая петля'),('lower','Нижняя правая петля'),('check','Ограничитель открывания'),('body-context','Существующие кузовные панели и усилители')]}
for i in data['instances']:
 groups[i['group']]['instances'].append(dict(id=i['id'],partId=pid(i['asset']),position=i['p'],rotation=i['r'],explode=i['ex']))
aliases={}
# Match existing canonical parts by verified ID.
for j,source in enumerate(['body-back-door/outer-panel','body-back-door/inner-panel','body-back-door/hinge-reinforcement-upper','body-back-door/hinge-reinforcement-lower','body-quarter/panel-rh']):
 i=existing[source];n='existing-'+str(j);aliases[n]=source;groups['body-context']['instances'].append(dict(id=n,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
a=dict(id='body_back_hinges',title='Петли и ограничитель задней двери Toyota Raum EXZ10',subtitle='Правые верхняя и нижняя петли · оси · втулки · ограничитель',group='structure',description=cert,sources=src,direction=[1.2,.25,1.4],groups=list(groups.values()),initialVisible=[i['id'] for g in groups.values() if not g['id'].endswith('-context') for i in g['instances']])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ad['assemblies']=[x for x in ad['assemblies'] if x['id']!=a['id']]+[a];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-back-hinges'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[g for g in car['sections'] if g['id']!=prefix];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
sec=dict(id=prefix,title=a['title'],sourceAssembly=a['id'],groupIds=[],sharedInstanceIds=list(aliases.values()));car['sections'].append(sec)
for g in a['groups']:
 if g['id'].endswith('-context'):continue
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':[0,0,-.21]})
  if i['id'] in ['door-leaf-upper','body-leaf-upper','door-leaf-lower','body-leaf-lower','jamb-upper','jamb-lower','check-housing','check-bracket','check-link']:car['initialVisible'].append(uid)
 car['groups'].append(q)
for k,v in aliases.items():car['physicalAliases'][prefix+'/'+k]=v
car['sources']=list(dict.fromkeys(car['sources']+src))
if ' · петли задней двери' not in car['subtitle']:car['subtitle']+=' · петли задней двери'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
