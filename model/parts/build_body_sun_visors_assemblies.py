"""Register handed sun visors and three OEM-pattern fixed assist grips."""
import json,copy
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/armrest-visor-05-1997-9705','https://xparts.kbsr.co.jp/catalog/M/723/723720c7128c23e3202ade190c77653b.png','https://partsouq.com/en/catalog/toyota/diagram/JP/1999/RAUM/EXZ15-AHSSK/catalog/146110/category/3/diagram/7401/illustration/740217A','https://cdn2.ap25.ru/productphoto/A125/7/3/875-%D0%A6000737_0.jpg','https://cdn2.ap25.ru/productphoto/A125/7/3/875-%D0%A6000737_1.jpg','https://3fb394a7-cdc0-4e09-a75f-727196cc50fd.selcdn.net/rsz/preview/pub/c1214/productphoto/0003/40/0003_40_138.jpg','https://3fb394a7-cdc0-4e09-a75f-727196cc50fd.selcdn.net/rsz/preview/pub/c1214/productphoto/0003/40/0003_40_139_v1.jpg','https://minkara.carview.co.jp/userid/3605467/car/3540321/13402182/parts.aspx']
cert='Оригинальная учебная реконструкция по EPC 740217-A и фотографиям снятых козырьков Raum EXZ10, а также ручки Toyota 74611-20030-B8. Правый и левый козырьки с раздельными зеркалами, крышками, осями, кронштейнами и защёлками, три потолочные ручки (передний пассажир слева и оба задних места), крышки и винты. Геометрия, размеры, резьба, цвет, число винтов и посадка оценочные, не заводская CAD; номера перечислены как ссылки EPC и могут отличаться по комплектации, проверять VIN. Движение шарниров, несущая способность и фактическая взаимозаменяемость не подтверждены.'
data=json.loads((P/'body_sun_visor_positions.json').read_text())
def pid(n):return 'body.structure.sun_visor_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text());reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.sun_visor_')]
for n,info in data['assets'].items():
 reg['parts'].append(dict(id=pid(n),nameRu=info['ru'],nameEn=info['en'],asset='public/parts/raum-5efe/body-sun-visor-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD; стандартная крыша; учебная реконструкция',oemReference=info['ref'],dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=24))
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']}
groups={}
for i in data['instances']:
 key=('rh' if i['id'].startswith('visor-rh') else 'lh') if i['group']=='visors' else ('front-lh' if 'front-lh' in i['id'] else 'rear-rh' if 'rear-rh' in i['id'] else 'rear-lh')
 g=groups.setdefault(i['group']+'-'+key,dict(id=i['group']+'-'+key,title={'rh':'Правый козырёк','lh':'Левый козырёк','front-lh':'Передняя левая ручка','rear-rh':'Задняя правая ручка','rear-lh':'Задняя левая ручка'}[key],instances=[]))
 g['instances'].append(dict(id=i['id'],partId=pid(i['asset']),position=i['p'],rotation=i['r'],explode=i['ex']))
aliases={}
for key,sources in [('visors',['body-headlining/shell','body-roof/windshield-header','body-interior-lamp/map-housing']),('grips',['body-headlining/shell','body-roof/brace-one','body-roof/brace-three'])]:
 g=groups.setdefault(key+'-context',dict(id=key+'-context',title='Существующая обивка и балки крыши',instances=[]))
 for label,source in enumerate(sources):
  i=existing[source];n=key+'-existing-'+str(label);aliases[n]=source;g['instances'].append(dict(id=n,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
def local(id,title,gg,direction):
 gg=copy.deepcopy(gg)
 return dict(id=id,title=title,subtitle='Козырьки с зеркалами · держатели · потолочные ручки · крепления',group='structure',description=cert,sources=src,direction=direction,groups=gg,initialVisible=[i['id'] for g in gg if not g['id'].endswith('-context') for i in g['instances']])
a=local('body_sun_visors_and_grips','Козырьки и потолочные ручки Toyota Raum EXZ10',list(groups.values()),[1,-1.6,1.3])
for g in a['groups']:
 if g['id']=='grips-context':g['instances']=[i for i in g['instances'] if i['id']!='grips-existing-0']
v=local('body_sun_visors','Солнцезащитные козырьки Toyota Raum EXZ10',[g for g in groups.values() if g['id'].startswith('visors-')],[1,-1.5,1])
h=local('body_assist_grips','Три потолочные ручки Toyota Raum EXZ10',[g for g in groups.values() if g['id'].startswith('grips-')],[1,-1.5,1])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ids={x['id'] for x in (a,v,h)};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,v,h];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-sun-visor'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[g for g in car['sections'] if not g['id'].startswith(prefix+'-')];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
for sub,key in [(v,'visors'),(h,'grips')]:
 sec=dict(id=prefix+'-'+key,title=sub['title'],sourceAssembly=sub['id'],groupIds=[],sharedInstanceIds=[v for k,v in aliases.items() if k.startswith(key+'-')]);car['sections'].append(sec)
 for g in sub['groups']:
  if g['id'].endswith('-context'):continue
  q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in g['instances']:
   uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':sub['id'],'sourceInstanceId':i['id'],'sectionExplode':[0,-.14,0]})
   if not any(t in i['id'] for t in ['screw','mirror-glass','retaining-pin','pivot-shaft']):car['initialVisible'].append(uid)
  car['groups'].append(q)
for k,alias in aliases.items():car['physicalAliases'][prefix+'/'+k]=alias
car['sources']=list(dict.fromkeys(car['sources']+src))
if ' · козырьки и ручки потолка' not in car['subtitle']:car['subtitle']+=' · козырьки и ручки потолка'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,v,h,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
