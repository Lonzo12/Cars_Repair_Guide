"""Register cabin inner rearview mirror, discrete mounting and optical parts."""
import json
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://www.megazip.ru/zapchasti-dlya-avtomobilej/toyota/raum-38358/exz10-55275/exz10-ahsqk-912731/mirror-17761880','https://storage.megazip.ru/catalog/M/218/2189f15f07d70365b1fc882f6d51ed21.png','https://xparts.kbsr.co.jp/chassis/EXZ10/mirror-05-1997-9705','https://www.farpost.ru/komsomolsk-na-amure/zapchasti/zerkalo-zadnego-vida-salonnoe-toyota-raum-8781012270b3-exz10-5efe-g17499573906.html','https://static.baza.farpost.ru/v/1786897286986_bulletin','https://static.baza.farpost.ru/v/1786897287096_bulletin','https://www.toyotapartsdeal.com/oem/toyota~mirror~assy~inner~rear~view~87810-12270-b1.html']
cert='Оригинальная учебная реконструкция по EPC 871255-A для EXZ10 1999–2002 и фотографиям снятого зеркала 87810-12270-B3. Каталог указывает B7/B0 для светло-серой отделки; вариант B3 использован как визуальный образец. Отдельно выполнены корпус с полостью, призматическое стекло, шарнир, рычажок день/ночь, монтажный кронштейн, пружинная пластина, крышка и два крепёжных винта. Внутренние опорная пластина, шаровая опора и пружина рычажка условные. Размеры, формы, посадка, оттенки и механизм оценочные; оптические характеристики, нагрузка и работа переключения не подтверждаются. Не заводская CAD; применимость уточнять по VIN.'
data=json.loads((P/'body_inner_mirror_positions.json').read_text())
def pid(n):return 'body.structure.inner_mirror_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text());reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.inner_mirror_')]
for n,info in data['assets'].items():
 reg['parts'].append(dict(id=pid(n),nameRu=info['ru'],nameEn=info['en'],asset='public/parts/raum-5efe/body-inner-mirror-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD; стандартное салонное зеркало; учебная реконструкция',oemReference=info['ref'],dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=24))
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']}
groups={g:dict(id=g,title=t,instances=[]) for g,t in [('mirror','Зеркальный элемент и корпус'),('pivot','Шарнир регулировки'),('lever','Переключение день/ночь'),('mount','Кронштейн, пружина, крышка и винты'),('roof-context','Существующая обивка, балка и плафон')]}
for i in data['instances']:
 groups[i['group']]['instances'].append(dict(id=i['id'],partId=pid(i['asset']),position=i['p'],rotation=i['r'],explode=i['ex']))
aliases={}
for j,source in enumerate(['body-headlining/shell','body-roof/windshield-header','body-interior-lamp/map-housing']):
 i=existing[source];n='existing-'+str(j);aliases[n]=source;groups['roof-context']['instances'].append(dict(id=n,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
a=dict(id='body_inner_mirror',title='Салонное зеркало заднего вида Toyota Raum EXZ10',subtitle='Призматическое стекло · шарнир · рычажок · крепление крыши',group='structure',description=cert,sources=src,direction=[.9,-.6,-1.5],groups=list(groups.values()),initialVisible=[i['id'] for g in groups.values() if not g['id'].endswith('-context') for i in g['instances']])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ad['assemblies']=[x for x in ad['assemblies'] if x['id']!=a['id']]+[a];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-inner-mirror'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[g for g in car['sections'] if g['id']!=prefix];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
sec=dict(id=prefix,title=a['title'],sourceAssembly=a['id'],groupIds=[],sharedInstanceIds=list(aliases.values()));car['sections'].append(sec)
for g in a['groups']:
 if g['id'].endswith('-context'):continue
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':[0,-.14,0]})
  if i['id'] in ['housing','glass','glass-edge','day-night-lever','stay','stay-cover']:car['initialVisible'].append(uid)
 car['groups'].append(q)
for k,v in aliases.items():car['physicalAliases'][prefix+'/'+k]=v
car['sources']=list(dict.fromkeys(car['sources']+src))
if ' · салонное зеркало' not in car['subtitle']:car['subtitle']+=' · салонное зеркало'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
