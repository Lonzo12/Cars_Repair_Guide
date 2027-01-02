"""Register heater-to-register branches, connection clip and reused hardware."""
from pathlib import Path
import json,copy
P=Path(__file__).resolve().parent
src=['https://www.megazip.ru/zapchasti-dlya-avtomobilej/toyota/raum-38358/exz10-55275/exz10-ahsxk-912729/heating-air-conditioning-control-air-duct-17761886','https://storage.megazip.ru/catalog/M/dd0/dd0f54840f906060b11716881b94f09b.png','https://xparts.kbsr.co.jp/chassis/EXZ10/heating-air-conditioning-control-air-duct-05-1997-air-duct-9705','https://www.toyotapartsdeal.com/oem/toyota~clip~90467-07041-c0.html','https://www.toyotapartsdeal.com/resources/encry/actual-picture/tpd/large/5d1c90e7772b0d55e58465201f73393d/cc25e94323f2539dd6c9320edab53641.jpg']
cert='Оригинальная учебная реконструкция по EPC 871273-D Toyota Raum EXZ10 и фотографии OEM клипсы 90467-07041-C0. 55835-46010 центральный разветвитель с двумя выходами и общим входом; 55843-46010 переходник справа, 55844-46010 правый длинный патрубок (05.1997–04.2002; 46011 более поздний/заменяющий номер, не вторая деталь), 55845-46010 левый длинный патрубок. Открытые патрубки согласованы с условными тыльными гнёздами прежних дефлекторов; центральный разветвитель и боковые каналы заканчиваются свободными входами для будущего распределителя 87220. Размеры, траектория, положение креплений, стыковка, герметичность и расход воздуха оценочные, не заводская CAD и не инструкция установки. Два винта 93567-55016 и четыре 93568-15014 повторно используют уже зарегистрированные модели; клипса с отдельным условным нажимным штифтом. Никогда не считать номер клипсы вторым полным комплектом. Уточнять по VIN.'
d=json.loads((P/'front_air_duct_positions.json').read_text());pid=lambda n:'body.structure.front_air_duct_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text());reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.front_air_duct_')]
for n,x in d['assets'].items():
 reg['parts'].append(dict(id=pid(n),nameRu=x['ru'],nameEn=x['en'],asset='public/parts/raum-5efe/body-front-air-duct-'+n+'.glb',variant='Toyota Raum EXZ10 RHD 07.1999–04.2002 (оценка); учебная реконструкция',oemReference=x['ref'],dimensionsMm=None,origin='glTF metres, common body datum',sources=src,geometryCertainty=cert,category='structure',minimumTriangles=48))
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
titles={'center':'Центральный разветвитель','right':'Два правых патрубка','left':'Левый длинный патрубок','hardware':'Клипса, штифт и шесть винтов'}
reuse={'93567-55016':'body.structure.ash_lighter_receiver_screw','93568-15014':'body.structure.dash_vent_mount_screw'}
groups={}
for i in d['instances']:
 g=groups.setdefault(i['group'],dict(id=i['group'],title=titles[i['group']],instances=[]))
 g['instances'].append(dict(id=i['id'],partId=reuse[i['reuse']] if 'reuse' in i else pid(i['asset']),position=i['p'],rotation=i['r'],explode=i['ex']))
def make(id,title,gs,show,desc=cert,direction=[.65,1.7,-2.1]):
 return dict(id=id,title=title,subtitle='Центральный и боковые воздуховоды · открытые патрубки · крепёж',group='structure',description=desc,sources=src,direction=direction,groups=copy.deepcopy(gs),initialVisible=show)
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(x for x in vd['assemblies'] if x['id']=='vehicle_systems');prefix='body-front-air-ducts'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[s for s in car['sections'] if s['id']!=prefix];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
existing={i['id']:i for g in car['groups'] for i in g['instances']};aliases={}
def context(gid,title,uids,ex):
 items=[]
 for uid in uids:
  i=existing[uid];key='existing-'+uid.replace('/','-');aliases[key]=uid
  items.append(dict(id=key,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=ex))
 return dict(id=gid,title=title,instances=items)
vents=context('vents','Три прежних корпуса дефлекторов',['body-dash-vents/center-shell','body-dash-vents/lh-shell','body-dash-vents/rh-shell'],[0,.12,-.10])
rein=context('rein','Прежняя поперечина торпедо',['body-instrument-reinforcement/beam'],[0,.18,.1])
dash=context('dash','Прежняя главная панель',['body-instrument-panel/main'],[0,.25,-.10])
gs=list(groups.values());allvis=[i['id'] for g in gs for i in g['instances']]
visible=[i['id'] for g in gs if g['id']!='hardware' for i in g['instances']]
a=make('body_front_air_ducts','Воздуховоды к дефлекторам Toyota Raum EXZ10',gs,allvis)
b=make('body_front_air_ducts_mounted','Воздуховоды за панелью приборов',gs+[vents,rein,dash],visible+[i['id'] for g in (vents,rein) for i in g['instances']])
sec=dict(id=prefix,title='Передние воздуховоды к дефлекторам',sourceAssembly=b['id'],groupIds=[],sharedInstanceIds=list(aliases.values()));car['sections'].append(sec)
for g in gs:
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':b['id'],'sourceInstanceId':i['id'],'sectionExplode':i['explode']})
  if i['id'] in visible:car['initialVisible'].append(uid)
 car['groups'].append(q)
for k,v in aliases.items():car['physicalAliases'][prefix+'/'+k]=v
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ad['assemblies']=[v for v in ad['assemblies'] if v['id'] not in {a['id'],b['id']}]+[a,b];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
car['sources']=list(dict.fromkeys(car['sources']+src));vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for a in [a,b,car]:
 ii=[i for g in a['groups'] for i in g['instances']];print(a['id'],len(ii),len({i['partId'] for i in ii}),len(a['initialVisible']),len(a.get('sections',[])),len(a.get('physicalAliases',{})))
