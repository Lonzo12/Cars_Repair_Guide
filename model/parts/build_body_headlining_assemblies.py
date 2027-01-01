"""Register standard solid roof headlining and its discrete fasteners."""
import json,copy
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/roof-headlining-silencer-pad-05-1997-9705','https://xparts.kbsr.co.jp/catalog/M/9a5/9a510d25979055a94de5df811ab5a67a.png','https://static.baza.drom.ru/drom/1663135195615_bulletin','https://static.baza.drom.ru/drom/1691653613964_bulletin','https://partsouq.com/en/catalog/toyota/diagram/JP/1999/RAUM/EXZ15-AHSSK/catalog/146110/category/3/diagram/6402/illustration/640243B','https://www.monotaro.com/p/7943/3138/','https://www.toyotapartsdeal.com/oem/toyota~screw~tapping~93560-15012.html']
cert='Оригинальная учебная реконструкция потолка стандартной крыши EXZ10 по EPC 640243-B и фото снятой обивки. Два сквозных проёма для плафонов и крепёжные отверстия, отдельные накладки и прокладки, решётчатые боковые проставки, клипса и саморез. Геометрия, размеры, число клипс, положения отверстий, цвет и посадка оценочные; точный номер прокладки позиции 63342 не подтверждён. Вариант с двумя люками не включён; не заводская CAD, применимость уточнять по VIN.'
data=json.loads((P/'body_headlining_positions.json').read_text())
def pid(n):return 'body.structure.headlining_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text());reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.headlining_')]
names={
'shell':('Обивка потолка без люков','Solid roof headlining','63310-46010-B2'),
'silencer-one':('Шумоизоляционная прокладка крыши №1','Roof silencer pad No.1','63341-46010'),
'silencer-two':('Поперечная прокладка потолка №2','Roof silencer strip No.2','63342 (позиция EPC, точный номер не подтверждён)'),
'front-pad':('Передняя прокладка обивки потолка','Roof headlining pad','63351-46010'),
'clip':('Клипса обивки потолка','Roof headlining clip','90467-05129-B3'),
'screw':('Крестовой саморез боковой проставки потолка','Tapping screw of roof rail spacer','93560-15012')}
for side,ru,en in [('rh','правая','RH'),('lh','левая','LH')]:
 for key,term,eng,ref in [('front','Передняя','Front','66413' if side=='rh' else '66423'),('rear','Задняя','Rear','66414' if side=='rh' else '66424')]:
  names['spacer-'+key+'-'+side]=(term+' '+ru+' решётчатая проставка боковой балки крыши',eng+' '+en+' roof rail spacer',ref+'-46010')
for n,(ru,en,ref) in names.items():
 reg['parts'].append(dict(id=pid(n),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/body-headlining-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=24))
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']}
groups={k:dict(id=k,title=t,instances=[]) for k,t in [('shell','Формованная обивка потолка'),('pads','Шумоизоляция и прокладки'),('spacers','Решётчатые боковые проставки'),('hardware','Клипсы и саморезы'),('roof-context','Существующие крыша, балки и облицовки стоек')]}
for i in data['instances']:groups[i['group']]['instances'].append(dict(id=i['id'],partId=pid(i['asset']),position=i['p'],rotation=i['r'],explode=i['ex']))
keys=['body-roof/panel','body-roof/windshield-header','body-roof/back-opening-header','body-roof/brace-one','body-roof/brace-two','body-roof/brace-three','body-roof/brace-four','body-roof/center-silencer']
for side in ['rh','lh']:
 keys+=['body-side/roof-rail-'+side,'body-pillar-trim/a-'+side,'body-pillar-trim/b-upper-'+side,'body-roof-side-trim/garnish-'+side]
aliases={}
for j,key in enumerate(keys):
 i=existing[key];n='existing-'+key.replace('/','-');aliases[n]=key
 groups['roof-context']['instances'].append(dict(id=n,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
a=dict(id='body_headlining',title='Обивка потолка Toyota Raum EXZ10',subtitle='Стандартная крыша · прокладки · проставки · крепления',group='structure',description=cert,sources=src,direction=[1.2,-1.4,.75],groups=list(groups.values()),initialVisible=[i['id'] for g in groups.values() if not g['id'].endswith('-context') for i in g['instances']])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ad['assemblies']=[x for x in ad['assemblies'] if x['id']!=a['id']]+[a];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-headlining'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[g for g in car['sections'] if g['id']!=prefix];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
sec=dict(id=prefix,title=a['title'],sourceAssembly=a['id'],groupIds=[],sharedInstanceIds=list(aliases.values()));car['sections'].append(sec)
for g in a['groups']:
 if g['id'].endswith('-context'):continue
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':[0,-.16,0]})
  if g['id']=='shell':car['initialVisible'].append(uid)
 car['groups'].append(q)
for k,v in aliases.items():car['physicalAliases'][prefix+'/'+k]=v
car['sources']=list(dict.fromkeys(car['sources']+src))
if ' · обивка потолка' not in car['subtitle']:car['subtitle']+=' · обивка потолка'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
