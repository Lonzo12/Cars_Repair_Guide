"""Register HVAC distribution case, rear fork and prior duct aliases."""
from pathlib import Path
import json,copy
P=Path(__file__).resolve().parent
src=['https://www.megazip.ru/zapchasti-dlya-avtomobilej/toyota/raum-38358/exz10-55275/exz10-ahsxk-912729/heating-air-conditioning-control-air-duct-17761886','https://storage.megazip.ru/catalog/M/dd0/dd0f54840f906060b11716881b94f09b.png','https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=155','https://toyota.jp/ucar/catalog/brand-TOYOTA/car-RAUM/','https://gazoo.com/catalog/maker/TOYOTA/RAUM/199705/']
cert='Оригинальная учебная реконструкция по EPC 871273-D и рисунку разборки отопителя руководства Toyota Raum 1997–2003 (с.155, деталь центрального воздуховода). Для условного базового SEPA EXZ10 2000 выбрана ручная климатическая установка: 87220-16051 с 12.1997; 87220-46010 относится к автоматическому кондиционеру, не второй установленный корпус. Toyota описывает C-пакет с автоматическим кондиционером; точная комплектация машины не установлена. 87220 — единый полый корпус с тремя открытыми выводами к прежним передним воздуховодам, верхним интерфейсом, нижним выходом к отдельному 87215-46010 и свободным соединением будущего блока отопителя. 87215 — отдельный полый разветвитель с двумя свободными нижними выходами для будущих продольных воздуховодов 87212/87213. Форма, число и назначение отдельных проёмов, направление потока, сечения, положение, размеры и сопряжение оценочные, не заводская CAD. Заслонки, уплотнения, приводы, радиатор и блок кондиционера не приписаны этому узлу, добавляются отдельно по EPC. Не инструкция установки; сверять по VIN.'
d=json.loads((P/'hvac_distributor_positions.json').read_text());pid=lambda n:'body.structure.hvac_distributor_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text());reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.hvac_distributor_')]
for n,x in d['assets'].items():
 reg['parts'].append(dict(id=pid(n),nameRu=x['ru'],nameEn=x['en'],asset='public/parts/raum-5efe/body-hvac-distributor-'+n+'.glb',variant='Toyota Raum EXZ10 RHD 2000, базовый SEPA, ручной кондиционер (условно); учебная реконструкция',oemReference=x['ref'],dimensionsMm=None,origin='glTF metres, common body datum',sources=src,geometryCertainty=cert,category='structure',minimumTriangles=48))
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
titles={'distributor':'Полый распределитель с открытыми выходами','rear':'Отдельный задний разветвитель'}
groups={}
for i in d['instances']:
 g=groups.setdefault(i['group'],dict(id=i['group'],title=titles[i['group']],instances=[]));g['instances'].append(dict(id=i['id'],partId=pid(i['asset']),position=i['p'],rotation=i['r'],explode=i['ex']))
def make(id,title,gs,show,desc=cert,direction=[.65,1.45,-2.2]):
 return dict(id=id,title=title,subtitle='Распределитель воздуха · открытые патрубки · задний разветвитель',group='structure',description=desc,sources=src,direction=direction,groups=copy.deepcopy(gs),initialVisible=show)
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(x for x in vd['assemblies'] if x['id']=='vehicle_systems');prefix='body-hvac-distributor'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[s for s in car['sections'] if s['id']!=prefix];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
existing={i['id']:i for g in car['groups'] for i in g['instances']};aliases={}
def context(gid,title,uids,ex):
 items=[]
 for uid in uids:
  i=existing[uid];key='existing-'+uid.replace('/','-');aliases[key]=uid
  items.append(dict(id=key,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=ex))
 return dict(id=gid,title=title,instances=items)
ducts=context('ducts','Четыре прежних передних воздуховода',['body-front-air-ducts/center','body-front-air-ducts/rh-adaptor','body-front-air-ducts/rh-branch','body-front-air-ducts/lh-branch'],[0,.16,-.12])
rein=context('rein','Прежний каркас торпедо',['body-instrument-reinforcement/beam','body-instrument-reinforcement/brace-two','body-instrument-reinforcement/brace-one'],[0,.18,.12])
dash=context('dash','Прежняя основная панель',['body-instrument-panel/main'],[0,.28,-.12])
gs=list(groups.values());allvis=[i['id'] for g in gs for i in g['instances']]
a=make('body_hvac_distributor','Распределитель воздуха отопителя Toyota Raum EXZ10',gs,allvis)
b=make('body_hvac_distributor_mounted','Распределитель и воздуховоды за торпедо',gs+[ducts,rein,dash],allvis+[i['id'] for g in (ducts,rein) for i in g['instances']])
sec=dict(id=prefix,title='Распределитель отопителя и задний разветвитель',sourceAssembly=b['id'],groupIds=[],sharedInstanceIds=list(aliases.values()));car['sections'].append(sec)
for g in gs:
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':b['id'],'sourceInstanceId':i['id'],'sectionExplode':i['explode']});car['initialVisible'].append(uid)
 car['groups'].append(q)
for k,v in aliases.items():car['physicalAliases'][prefix+'/'+k]=v
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ad['assemblies']=[v for v in ad['assemblies'] if v['id'] not in {a['id'],b['id']}]+[a,b];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
car['sources']=list(dict.fromkeys(car['sources']+src));vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for a in [a,b,car]:
 ii=[i for g in a['groups'] for i in g['instances']];print(a['id'],len(ii),len({i['partId'] for i in ii}),len(a['initialVisible']),len(a.get('sections',[])),len(a.get('physicalAliases',{})))
