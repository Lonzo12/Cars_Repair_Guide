"""Parking brake cable cover, cap and clip. Shared original carpet and floor."""
from pathlib import Path
import json,copy
P=Path(__file__).resolve().parent
src=['https://www.megazip.ru/zapchasti-dlya-avtomobilej/toyota/raum-38358/exz10-55275/exz10-ahsxk-912729/mat-carpet-17761778','https://storage.megazip.ru/catalog/M/f7b/f7b120d01edca5857568c0141f95b859.png','https://xparts.kbsr.co.jp/chassis/EXZ10/mat-carpet-05-1997-9705-pb-sepa','https://yoshiparts.com/parts/toyota-5894146010B2','https://www.monotaro.com/g/03147224/']
cert='Оригинальная учебная реконструкция кожуха троса стояночного тормоза Toyota Raum EXZ10 SEPA. EPC 5804, рисунок 580379A подтверждает три отдельные позиции: тёмно-серый кожух 58269-46010-B2 после 07.1999, съёмную крышку 58941-46010-B2 и клипсу 90467-08144; точный цвет клипсы и применяемость уточнить по VIN. Форма, размеры, положение, профиль клипсы и крепление оценочны по каталожной схеме и виртуальному полу; съёмная крышка и отверстие клипсы смоделированы отдельно. Кожух накрывает условный проём над пластиной; передний проход троса оставлен свободным. Не заводская CAD, не руководство по установке или ремонту тормозов.'
d=json.loads((P/'parking_cable_cover_positions.json').read_text())
def pid(n):return 'body.structure.parking_cable_cover_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text());reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.parking_cable_cover_')]
for n,x in d['assets'].items():
 reg['parts'].append(dict(id=pid(n),nameRu=x['ru'],nameEn=x['en'],asset='public/parts/raum-5efe/body-parking-cable-cover-'+n+'.glb',variant='Toyota Raum EXZ10 SEPA 07.1999–2002 тип F; учебная реконструкция',oemReference=x['ref'],dimensionsMm=None,origin='glTF metres, original vehicle body datum',sources=src,geometryCertainty=cert,category='structure',minimumTriangles=24))
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
titles={'shell':'Полый формованный кожух','hardware':'Съёмная заглушка и клипса'}
groups={}
for i in d['instances']:
 g=groups.setdefault(i['group'],dict(id=i['group'],title=titles[i['group']],instances=[]));g['instances'].append(dict(id='parking-cable-cover-'+i['id'],partId=pid(i['asset']),position=i['p'],rotation=i['r'],explode=i['ex']))
def model(id,title,gs,show=None):
 return dict(id=id,title=title,subtitle='Кожух · сервисная заглушка · клипса',group='structure',description=cert,sources=src,direction=[1.15,1.10,1.40],groups=copy.deepcopy(gs),initialVisible=show if show is not None else [i['id'] for g in gs for i in g['instances']])
a=model('body_parking_cable_cover','Кожух троса стояночного тормоза Toyota Raum',list(groups.values()));subs=[a]
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(x for x in vd['assemblies'] if x['id']=='vehicle_systems');prefix='body-parking-cable-cover'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[s for s in car['sections'] if s['id']!=prefix];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
existing={i['id']:i for g in car['groups'] for i in g['instances']};aliases={}
def makecontext(gid,title,uids,ex):
 items=[]
 for uid in uids:
  i=existing[uid];key='existing-'+uid.replace('/','-');aliases[key]=uid;items.append(dict(id=key,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=ex))
 return dict(id=gid,title=title,instances=items)
floor=makecontext('floor-context','Пол и пластина крепления',['body-floor/'+n for n in ('front-pan','parking-brake-mount-plate','parking-brake-base-reinforcement')],[0,-.13,0])
carpet=makecontext('carpet-context','Формованный передний ковёр',['body-front-floor-carpet/front-floor-carpet-pile','body-front-floor-carpet/front-floor-carpet-felt-rh'],[0,-.05,0])
cable=makecontext('cable-context','Оригинальный трос стояночного тормоза',['control-cables/parking/primary/parking-one-sheath','control-cables/parking/primary/parking-one-core'],[0,-.24,0])
m=model('body_parking_cable_cover_mounted','Кожух троса на переднем ковре',a['groups']+[floor,carpet,cable],[i['id'] for g in a['groups']+[floor,carpet,cable] for i in g['instances'] if not i['id'].endswith(('felt-rh','-core'))]);subs.append(m)
sec=dict(id=prefix,title='Кожух троса стояночного тормоза',sourceAssembly=m['id'],groupIds=[],sharedInstanceIds=list(aliases.values()));car['sections'].append(sec)
for g in a['groups']:
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':m['id'],'sourceInstanceId':i['id'],'sectionExplode':i['explode']})
  car['initialVisible'].append(uid)
 car['groups'].append(q)
for k,v in aliases.items():car['physicalAliases'][prefix+'/'+k]=v
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ad['assemblies']=[v for v in ad['assemblies'] if v['id'] not in {x['id'] for x in subs}]+subs;ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
car['sources']=list(dict.fromkeys(car['sources']+src));vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for a in subs+[car]:
 ii=[i for g in a['groups'] for i in g['instances']];print(a['id'],len(ii),len({i['partId'] for i in ii}),len(a['initialVisible']),len(a.get('sections',[])),len(a.get('physicalAliases',{})))
