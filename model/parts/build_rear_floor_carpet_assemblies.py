"""Rear luggage carpet and two rigid SEPA boards. Shared original deck."""
from pathlib import Path
import json,copy
P=Path(__file__).resolve().parent
src=['https://www.megazip.ru/zapchasti-dlya-avtomobilej/toyota/raum-38358/exz10-55275/exz10-ahsxk-912729/mat-carpet-17761778','https://storage.megazip.ru/catalog/M/f7b/f7b120d01edca5857568c0141f95b859.png','https://xparts.kbsr.co.jp/chassis/EXZ10/mat-carpet-05-1997-9705-pb-sepa','https://www.picknbuy24.com/detail/?refno=0120109877','https://partsouq.com/en/catalog/toyota/diagram/JP/1999/RAUM/EXZ15-AHSSK/catalog/146110/category/3/diagram/5804/illustration/580379A']
cert='Оригинальная учебная реконструкция покрытия багажника Toyota Raum EXZ10 SEPA после 07.1999. EPC 5804, рисунок 580379A подтверждает ковёр 58571-46010-B2 (тёмно-серый, PB/SEPA) и две отдельные панели пола 58415-46010/58416-46010 для SEPA с 08.1998. Фото багажника Raum 2000 показывает непрерывное тёмное покрытие и вырезы вокруг боковых обшивок. Две учебные жёсткие панели имеют сквозные отверстия по мотивам схемы; точные размеры, состав, отверстия, высота и опоры не измерены. Учебное пространственное совмещение с прежними деталями отсека; не подтверждает совместное наличие отдельной круглой крышки типа 1 и двух панелей типа 2. Для типа 2 см. самостоятельную инструкцию по руководству Raum, стр. 16–17. Ковёр показан съёмным, панели отдельно. Подтверждать комплектацию и вариант поддона по VIN. Не заводская CAD, не руководство по установке.'
d=json.loads((P/'rear_floor_carpet_positions.json').read_text())
def pid(n):return 'body.structure.rear_floor_carpet_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text());reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.rear_floor_carpet_')]
for n,x in d['assets'].items():
 reg['parts'].append(dict(id=pid(n),nameRu=x['ru'],nameEn=x['en'],asset='public/parts/raum-5efe/body-rear-floor-carpet-'+n+'.glb',variant='Toyota Raum EXZ10 SEPA 07.1999–2002 тип F; учебная реконструкция',oemReference=x['ref'],dimensionsMm=None,origin='glTF metres, original vehicle body datum',sources=src,geometryCertainty=cert,category='structure',minimumTriangles=24))
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
titles={'boards':'Две жёсткие панели пола','carpet':'Непрерывный съёмный ковёр'}
groups={}
for i in d['instances']:
 g=groups.setdefault(i['group'],dict(id=i['group'],title=titles[i['group']],instances=[]));g['instances'].append(dict(id='rear-floor-carpet-'+i['id'],partId=pid(i['asset']),position=i['p'],rotation=i['r'],explode=i['ex']))
def model(id,title,gs,show=None):
 return dict(id=id,title=title,subtitle='Ковёр багажника · отдельные жёсткие панели',group='structure',description=cert,sources=src,direction=[1.15,1.10,1.40],groups=copy.deepcopy(gs),initialVisible=show if show is not None else [i['id'] for g in gs for i in g['instances']])
a=model('body_rear_floor_carpet','Задний ковёр и панели багажника Toyota Raum',list(groups.values()));subs=[a]
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(x for x in vd['assemblies'] if x['id']=='vehicle_systems');prefix='body-rear-floor-carpet'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[s for s in car['sections'] if s['id']!=prefix];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
existing={i['id']:i for g in car['groups'] for i in g['instances']};aliases={}
def makecontext(gid,title,uids,ex):
 items=[]
 for uid in uids:
  i=existing[uid];key='existing-'+uid.replace('/','-');aliases[key]=uid;items.append(dict(id=key,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=ex))
 return dict(id=gid,title=title,instances=items)
floor=makecontext('floor-context','Оригинальные панели и поперечины пола',['body-floor/'+n for n in ('rear-pan','rear-side-rh','rear-side-lh','rear-extension-rh','rear-extension-lh','rear-cross-one','rear-cross-two','lower-back-panel')],[0,-.19,0])
sides=makecontext('sides-context','Боковая обшивка и порог',['body-deck-side/board-rh','body-deck-side/board-lh','body-deck-sill/cover'],[0,0,-.15])
spare=makecontext('spare-context','Оригинальная крышка запасного колеса и крепёж',['body-spare-deck/cover','body-spare-deck/cover_clamp'],[0,-.1,0])
tools=makecontext('tools-context','Оригинальные домкрат и инструменты',[k for k in existing if k.startswith(('body-standard-jack/','body-standard-tools/'))],[0,-.075,0])
m=model('body_rear_floor_carpet_mounted','Задний ковёр на панелях багажника',a['groups']+[floor,sides,spare,tools],[i['id'] for g in a['groups']+[floor,sides,spare] for i in g['instances']]);subs.append(m)
sec=dict(id=prefix,title='Задний ковёр и панели багажника',sourceAssembly=m['id'],groupIds=[],sharedInstanceIds=list(aliases.values()));car['sections'].append(sec)
for g in a['groups']:
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':m['id'],'sourceInstanceId':i['id'],'sectionExplode':i['explode']})
  if i['id'].endswith('pile'):car['initialVisible'].append(uid)
 car['groups'].append(q)
for k,v in aliases.items():car['physicalAliases'][prefix+'/'+k]=v
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ad['assemblies']=[v for v in ad['assemblies'] if v['id'] not in {x['id'] for x in subs}]+subs;ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
car['sources']=list(dict.fromkeys(car['sources']+src));vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for a in subs+[car]:
 ii=[i for g in a['groups'] for i in g['instances']];print(a['id'],len(ii),len({i['partId'] for i in ii}),len(a['initialVisible']),len(a.get('sections',[])),len(a.get('physicalAliases',{})))
