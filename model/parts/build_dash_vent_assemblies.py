"""Register original dash registers and independently inspectable internals."""
from pathlib import Path
import json,copy
P=Path(__file__).resolve().parent
src=['https://www.megazip.ru/zapchasti-dlya-avtomobilej/toyota/raum-38358/exz10-55275/exz10-ahsxk-912729/instrument-panel-glove-compartment-17761773','https://storage.megazip.ru/catalog/M/b60/b600c04f137af7d679fc21d3e3d5fcf4.png','https://static.baza.drom.ru/drom/1786824481574_bulletin','https://static.baza.farpost.ru/v/1778521292499_block','https://static.baza.farpost.ru/v/1784454814887_block','https://static.baza.farpost.ru/v/1695037833034_block','https://www.megazip.ru/zapchasti-dlya-avtomobilej/toyota/raum-38358/exz10-55275/exz10-ahsxk-912729/heating-air-conditioning-control-air-duct-17761886','https://storage.megazip.ru/catalog/M/dd0/dd0f54840f906060b11716881b94f09b.png']
cert='Оригинальная учебная реконструкция по EPC 550247-A и 871273-D и фотографиям снятых дефлекторов EXZ10. Вариант с 07.1999 DK.GRAY, 55650-46010-B1 (правый), 55660-46010-B1 (центральный), 55670-46010-B1 (левый); 8 винтов 93568-15014 по рисунку (4 центр, по 2 боковые). Номера узлов присвоены неповторяющимся корпусам; отдельные внутренние ламели/ручки/колёсики условные, заводских номеров для них не заявлено. Центральная рамка имеет два сквозных воздушных канала и два проёма для переключателей (добавятся отдельно); задние полые патрубки оставлены для отдельных воздуховодов 55835/55843/55844/55845. Размеры и асимметрия боковых отверстий следуют условному существующему торпедо и не являются заводской геометрией. Число, форма и положение ламелей, рычагов и крепежа приблизительные. Механика полного хода, зацепление, герметичность и реальная установка не проверены. Не заводская CAD, сверять по VIN.'
d=json.loads((P/'dash_vent_positions.json').read_text());pid=lambda n:'body.structure.dash_vent_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text());reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.dash_vent_')]
for n,x in d['assets'].items():
 reg['parts'].append(dict(id=pid(n),nameRu=x['ru'],nameEn=x['en'],asset='public/parts/raum-5efe/body-dash-vent-'+n+'.glb',variant='Toyota Raum EXZ10 RHD 07.1999–04.2002 DK.GRAY (оценка); учебная реконструкция',oemReference=x['ref'],dimensionsMm=None,origin='glTF metres, common body datum',sources=src,geometryCertainty=cert,category='structure',minimumTriangles=48))
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
titles={'housing':'Три корпуса с открытыми тыльными патрубками','slats':'Передние и задние ламели','controls':'Рукоятки направления потока и колёсики','fasteners':'Восемь винтов крепления'}
groups={}
for i in d['instances']:
 g=groups.setdefault(i['group'],dict(id=i['group'],title=titles[i['group']],instances=[]))
 g['instances'].append(dict(id=i['id'],partId=pid(i['asset']),position=i['p'],rotation=i['r'],explode=i['ex']))
def make(id,title,gs,show,desc=cert,direction=[.7,1.3,-2.3]):
 return dict(id=id,title=title,subtitle='Дефлекторы воздуха · полые каналы · отдельные ламели · ручки и крепёж',group='structure',description=desc,sources=src,direction=direction,groups=copy.deepcopy(gs),initialVisible=show)
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(x for x in vd['assemblies'] if x['id']=='vehicle_systems');prefix='body-dash-vents'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[s for s in car['sections'] if s['id']!=prefix];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
existing={i['id']:i for g in car['groups'] for i in g['instances']};aliases={}
def context(gid,title,uids,ex):
 items=[]
 for uid in uids:
  i=existing[uid];key='existing-'+uid.replace('/','-');aliases[key]=uid
  items.append(dict(id=key,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=ex))
 return dict(id=gid,title=title,instances=items)
dash=context('dash','Прежняя панель и рамки',['body-instrument-panel/main','body-instrument-panel/meter-bezel','body-instrument-panel/radio-bezel','body-lower-instrument-trim/panel'],[0,-.23,.14])
gs=list(groups.values());allvis=[i['id'] for g in gs for i in g['instances']]
visible=[i['id'] for g in gs if g['id']!='fasteners' for i in g['instances']]
overview=[i['id'] for g in gs if g['id']!='fasteners' for i in g['instances'] if '-v-' not in i['id']]
a=make('body_dash_vents','Дефлекторы панели приборов Toyota Raum EXZ10',gs,allvis)
b=make('body_dash_vents_mounted','Дефлекторы в панели приборов с правым рулём',gs+[dash],visible+[i['id'] for i in dash['instances']])
loc=[]
for side,name in [('center','Центральный двойной'),('lh','Левый пассажирский'),('rh','Правый водительский')]:
 g=copy.deepcopy(gs)
 for q in g:q['instances']=[i for i in q['instances'] if i['id'].startswith(side+'-')]
 g=[q for q in g if q['instances']]
 for q in g:
  if q['id']=='housing':q['title']='Открытый корпус дефлектора'
  elif q['id']=='fasteners':q['title']='Винты крепления'
  elif q['id']=='controls':q['title']='Рукоятки направления потока' if side=='center' else 'Рукоятка и колёсико'
 loc.append(make('body_dash_vent_'+side,name+' дефлектор',g,[i['id'] for q in g for i in q['instances']],direction=[.65,1.4,-2.1]))
sec=dict(id=prefix,title='Дефлекторы панели приборов',sourceAssembly=b['id'],groupIds=[],sharedInstanceIds=list(aliases.values()));car['sections'].append(sec)
for g in gs:
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':b['id'],'sourceInstanceId':i['id'],'sectionExplode':i['explode']})
  if i['id'] in overview:car['initialVisible'].append(uid)
 car['groups'].append(q)
for k,v in aliases.items():car['physicalAliases'][prefix+'/'+k]=v
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ad['assemblies']=[v for v in ad['assemblies'] if v['id'] not in {i['id'] for i in [a,b,*loc]}]+[a,b,*loc];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
car['sources']=list(dict.fromkeys(car['sources']+src));vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for a in [a,b,*loc,car]:
 ii=[i for g in a['groups'] for i in g['instances']];print(a['id'],len(ii),len({i['partId'] for i in ii}),len(a['initialVisible']),len(a.get('sections',[])),len(a.get('physicalAliases',{})))
