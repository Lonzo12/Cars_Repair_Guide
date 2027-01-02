"""Register tray, fixed housing, front face, hardware and lighter pieces."""
from pathlib import Path
import json,copy,math
P=Path(__file__).resolve().parent
src=['https://www.megazip.ru/zapchasti-dlya-avtomobilej/toyota/raum-38358/exz10-55275/exz10-ahsxk-912729/ash-receptacle-17761823','https://storage.megazip.ru/catalog/M/bab/bab429c369dc4585d4ef40721e2da1e9.png','https://www.megazip.ru/zapchasti-dlya-avtomobilej/toyota/raum-38358/exz10-55275/exz10-ahsxk-912729/switch-relay-computer-17761858','https://storage.megazip.ru/catalog/M/9cc/9ccc9dfaa3808f3464e19cd32e856715.png','https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=5','https://static.baza.drom.ru/drom/1786824481584_bulletin','https://www.toyotapartsdeal.com/oem/toyota~lighter~assy~cigarette~85500-12240.html']
cert='Оригинальная учебная реконструкция по EPC 740220D и 840978A, рисунку панели руководства Toyota Raum 1997–2003, фото открытой пепельницы EXZ10 1997 г. и фотографиям OEM 85500-12240. Для 2000 г. Type F (MD Gray): 74110-46010-B1, 74102-44010-B4, 74112-44010-B4; 3 винта 93567-55016 и 2 винта 90164-30007 по рисунку. Сборочные номера 74110, 74102, 85500 обозначают лишь неповторяющиеся компоненты соответствующих узлов, а не второй полный комплект. Металлический открытый корпус, лоток, лицевая крышка; прикуриватель — открытое гнездо, защитная деталь 85513-12020, световод 85533-26010, ручка с элементом 85520-28010. Форма, размеры, реальные ходы, цвета, зацепление, электрические характеристики и посадка приблизительные. Отсоединённая поза не штатная анимация открытия. Не заводская CAD, не схема подключения и не инструкция по установке, уточнять по VIN.'
d=json.loads((P/'ash_lighter_positions.json').read_text());pid=lambda n:'body.structure.ash_lighter_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text());reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.ash_lighter_')]
for n,x in d['assets'].items():
 reg['parts'].append(dict(id=pid(n),nameRu=x['ru'],nameEn=x['en'],asset='public/parts/raum-5efe/body-ash-lighter-'+n+'.glb',variant='Toyota Raum EXZ10 RHD 07.1999–04.2002 Type F (оценка); учебная реконструкция',oemReference=x['ref'],dimensionsMm=None,origin='glTF metres, common body datum',sources=src,geometryCertainty=cert,category='structure',minimumTriangles=48))
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
titles={'ashtray':'Корпус, лоток и лицевая крышка пепельницы','lighter':'Гнездо, световод, корпус и съёмная ручка','fasteners':'Пять винтов крепления'}
groups={}
for i in d['instances']:
 g=groups.setdefault(i['group'],dict(id=i['group'],title=titles[i['group']],instances=[]))
 g['instances'].append(dict(id=i['id'],partId=pid(i['asset']),position=i['p'],rotation=i['r'],explode=i['ex']))
def make(id,title,gs,show,desc=cert,direction=[.7,1.5,-2.3]):
 return dict(id=id,title=title,subtitle='Пепельница · корпус · прикуриватель · световод · крепёж',group='structure',description=desc,sources=src,direction=direction,groups=copy.deepcopy(gs),initialVisible=show)
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(x for x in vd['assemblies'] if x['id']=='vehicle_systems');prefix='body-ash-lighter'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[s for s in car['sections'] if s['id']!=prefix];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
existing={i['id']:i for g in car['groups'] for i in g['instances']};aliases={}
def context(gid,title,uids,ex):
 items=[]
 for uid in uids:
  i=existing[uid];key='existing-'+uid.replace('/','-');aliases[key]=uid
  items.append(dict(id=key,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=ex))
 return dict(id=gid,title=title,instances=items)
lower=context('lower','Прежние нижняя облицовка и кольцо',['body-lower-instrument-trim/panel','body-lower-instrument-trim/lighter-bezel','body-lower-instrument-trim/cup-holder'],[.25,0,.1])
dash=context('dash','Прежние основная панель и центральная рамка',['body-instrument-panel/main','body-instrument-panel/radio-bezel'],[0,.24,.15])
gs=list(groups.values());vis=[i['id'] for g in gs for i in g['instances']];visible=[i['id'] for g in gs if g['id']!='fasteners' for i in g['instances']]
a=make('body_ash_lighter','Пепельница и прикуриватель Toyota Raum EXZ10',gs,vis)
b=make('body_ash_lighter_mounted','Пепельница и прикуриватель в торпедо',gs+[lower,dash],visible+[i['id'] for g in (lower,dash) for i in g['instances']])
det=copy.deepcopy(gs)
for g in det:
 for i in g['instances']:
  if i['id'] in {'tray','door','door-screw-1','door-screw-2'}:
   i['position']=[i['position'][0],i['position'][1]+.016,i['position'][2]-.167]
  if i['id']=='element':i['position']=[i['position'][k]+.077*d['lighterAxis'][k] for k in range(3)]
c=make('body_ash_lighter_detached','Пепельница и прикуриватель: отдельный осмотр',det+[lower],visible+[i['id'] for i in lower['instances']],desc=cert+' Поза снятых деталей: лоток с лицевой крышкой и ручка прикуривателя отделены, без утверждения штатного хода.',direction=[.7,2.1,-2.0])
sec=dict(id=prefix,title='Пепельница и прикуриватель',sourceAssembly=b['id'],groupIds=[],sharedInstanceIds=list(aliases.values()));car['sections'].append(sec)
for g in gs:
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':b['id'],'sourceInstanceId':i['id'],'sectionExplode':i['explode']})
  if i['id'] in visible:car['initialVisible'].append(uid)
 car['groups'].append(q)
for k,v in aliases.items():car['physicalAliases'][prefix+'/'+k]=v
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ad['assemblies']=[v for v in ad['assemblies'] if v['id'] not in {a['id'],b['id'],c['id']}]+[a,b,c];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
car['sources']=list(dict.fromkeys(car['sources']+src));vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for a in [a,b,c,car]:
 ii=[i for g in a['groups'] for i in g['instances']];print(a['id'],len(ii),len({i['partId'] for i in ii}),len(a['initialVisible']),len(a.get('sections',[])),len(a.get('physicalAliases',{})))
