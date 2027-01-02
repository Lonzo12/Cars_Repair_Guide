"""Register the lower fascia, storage box, lighter bezel, cup holder and clips."""
from pathlib import Path
import json,copy
P=Path(__file__).resolve().parent
src=['https://www.megazip.ru/zapchasti-dlya-avtomobilej/toyota/raum-38358/exz10-55275/exz10-ahsxk-912729/instrument-panel-glove-compartment-17761772','https://storage.megazip.ru/catalog/M/226/226757d606a984b755ae28d1bcf269f4.png','https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=5','https://baza.drom.ru/krasnoyarsk/sell_spare_parts/torpedo-toyota-raum-1997-5530146010b0-exz10-5e-fe-perednee-g18399049210.html','https://static.baza.drom.ru/drom/1786824481574_bulletin','https://static.baza.drom.ru/drom/1786824481558_bulletin','https://static.baza.drom.ru/drom/1786824481581_bulletin','https://static.baza.drom.ru/drom/1786824481619_bulletin','https://www.toyotapartsnow.com/oem/toyota~clip~90467-10203','https://www.toyotapartsnow.com/resources/encry/actual-picture/tpn/large/8af2149ffe1e7ba0eef054b320823f4d/de6273a908d94b734fe1f0a0778b62c0.jpg']
cert='Оригинальная учебная реконструкция по EPC 550637-D, рисунку панели из руководства 1997–2003 и фото снятого торпедо EXZ10 1997 года: единая нижняя правая накладка включает центральную часть, U-проём рулевой колонки, углубление прикуривателя, проёмы пепельницы и подстаканника, переключателей и малого вещевого ящика. Для 2000 года SEPA Type F выбраны 55432-46010-B1, 55479-44010-B4, 55620-46010-B1, кольцо 55477-26030, клипсы 90467-10203 (три условные точки крепления; форма по фото OEM). Фото ранней версии использовано для общей формы, не для подтверждения точного рестайлингового цвета и размеров. Размеры, профиль, положение, механизм, крепёж и реальные ходы не измерены. Пепельница, электрические детали и нижний центральный контейнер добавляются отдельно. Не заводская CAD, не инструкция по установке; сверять комплектацию по VIN.'
d=json.loads((P/'lower_instrument_trim_positions.json').read_text())
pid=lambda n:'body.structure.lower_instrument_trim_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text());reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.lower_instrument_trim_')]
for n,x in d['assets'].items():
 reg['parts'].append(dict(id=pid(n),nameRu=x['ru'],nameEn=x['en'],asset='public/parts/raum-5efe/body-lower-instrument-trim-'+n+'.glb',variant='Toyota Raum EXZ10 RHD 07.1999–04.2002 SEPA Type F (оценка); учебная реконструкция',oemReference=x['ref'],dimensionsMm=None,origin='glTF metres, common body datum',sources=src,geometryCertainty=cert,category='structure',minimumTriangles=48))
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
titles={'panel':'Нижняя облицовка с реальными проёмами','inserts':'Малый ящик, подстаканник и кольцо','fasteners':'Три клипсы крепления'}
groups={}
for i in d['instances']:
 g=groups.setdefault(i['group'],dict(id=i['group'],title=titles[i['group']],instances=[]))
 g['instances'].append(dict(id=i['id'],partId=pid(i['asset']),position=i['p'],rotation=i['r'],explode=i['ex']))
def make(id,title,gs,show,desc=cert,direction=[.7,1.5,-2.3]):
 return dict(id=id,title=title,subtitle='Нижняя правая накладка · подстаканник · вещевой ящик · кольцо',group='structure',description=desc,sources=src,direction=direction,groups=copy.deepcopy(gs),initialVisible=show)
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(x for x in vd['assemblies'] if x['id']=='vehicle_systems');prefix='body-lower-instrument-trim'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[s for s in car['sections'] if s['id']!=prefix];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
existing={i['id']:i for g in car['groups'] for i in g['instances']}
aliases={}
def context(gid,title,uids,ex):
 items=[]
 for uid in uids:
  i=existing[uid];key='existing-'+uid.replace('/','-');aliases[key]=uid
  items.append(dict(id=key,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=ex))
 return dict(id=gid,title=title,instances=items)
dash=context('dash','Прежняя основная панель и рамки',['body-instrument-panel/main','body-instrument-panel/meter-bezel','body-instrument-panel/radio-bezel','body-glove-compartment/door'],[0,.18,.14])
wheel=context('steering','Правое рулевое колесо и кожухи',['steering-column/wheel-frame','steering-column/wheel-pad','steering-column/upper-cover','steering-column/lower-cover'],[0,0,-.25])
gs=list(groups.values());vis=[i['id'] for g in gs for i in g['instances']];visible=[i['id'] for g in gs if g['id']!='fasteners' for i in g['instances']]
a=make('body_lower_instrument_trim','Нижняя облицовка торпедо Toyota Raum EXZ10',gs,vis)
b=make('body_lower_instrument_trim_mounted','Нижняя панель в салоне с правым рулём',gs+[dash,wheel],visible+[i['id'] for g in (dash,wheel) for i in g['instances']])
# Separate removed/drawn-out inspection pose, not proven travel. This
# gives an unobscured view of the double holes and the small-bin cavity.
det=copy.deepcopy(gs)
for g in det:
 for i in g['instances']:
  if i['id']=='cup-holder':i['position']=[i['position'][0],i['position'][1]-.04,i['position'][2]-.18]
  if i['id']=='driver-pocket':i['position']=[i['position'][0],i['position'][1]-.06,i['position'][2]-.15];i['rotation']=[-.50,0,0]
c=make('body_lower_instrument_trim_detached','Подстаканник и малый ящик: осмотр снятых деталей',det,visible,desc=cert+' Отдельная условная поза снятых деталей, не анимация штатного открытия.',direction=[.8,2.4,-2.0])
sec=dict(id=prefix,title='Нижняя облицовка торпедо',sourceAssembly=b['id'],groupIds=[],sharedInstanceIds=list(aliases.values()));car['sections'].append(sec)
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
