"""Front molded carpet and illustrative underfelt. Shared original floor."""
from pathlib import Path
import json,copy
P=Path(__file__).resolve().parent
src=['https://www.megazip.ru/zapchasti-dlya-avtomobilej/toyota/raum-38358/exz10-55275/exz10-ahsxk-912729/mat-carpet-17761778','https://storage.megazip.ru/catalog/M/f7b/f7b120d01edca5857568c0141f95b859.png','https://xparts.kbsr.co.jp/chassis/EXZ10/mat-carpet-05-1997-9705-pb-sepa','https://ap25.ru/novosibirsk/zapchasti/product-kover-pola-toyota-raum-exz10-art-a17-563784/']
cert='Оригинальная учебная реконструкция переднего формованного ковра кузова Toyota Raum EXZ10 SEPA. EPC 5804, рисунок 580379A, подтверждает сборку 58510-46011-B1 для EXZ10 PB/SEPA с 07.1999, отделка F/H/J, тёмно-серая (существует вариант 58510-46021-B1 для холодного климата). Точная комплектация, размеры, форма отверстий, слои и материал не измерены; фото снятого оригинального ковра с указанным артикулом показывает сине-серые волокнистые зоны на изнанке. Три условные зоны подслоя выделены для раздельного просмотра; точные границы и состав не подтверждены, это не отдельные подтверждённые OEM-позиции. Ковёр повторяет оценочный рельеф уже созданного пола с проёмами под крепления и трос, свободными краями возле педалей и кронштейнов. Не заводская CAD, не раскрой или руководство по установке. Подтверждать вариант по VIN.'
d=json.loads((P/'front_floor_carpet_positions.json').read_text())
def pid(n):return 'body.structure.front_floor_carpet_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text());reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.front_floor_carpet_')]
for n,x in d['assets'].items():
 reg['parts'].append(dict(id=pid(n),nameRu=x['ru'],nameEn=x['en'],asset='public/parts/raum-5efe/body-front-floor-carpet-'+n+'.glb',variant='Toyota Raum EXZ10 SEPA 07.1999–2002 тип F; учебная реконструкция',oemReference=x['ref'],dimensionsMm=None,origin='glTF metres, original vehicle body datum',sources=src,geometryCertainty=cert,category='structure',minimumTriangles=24))
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
titles={'pile':'Тёмно-серый формованный ковёр','felt':'Волокнистый подслой (схема)'}
groups={}
for i in d['instances']:
 g=groups.setdefault(i['group'],dict(id=i['group'],title=titles[i['group']],instances=[]));g['instances'].append(dict(id='front-floor-carpet-'+i['id'],partId=pid(i['asset']),position=i['p'],rotation=i['r'],explode=i['ex']))
def model(id,title,gs,show=None):
 return dict(id=id,title=title,subtitle='Формованный ковёр · волокнистый подслой · проёмы под крепёж',group='structure',description=cert,sources=src,direction=[1.15,1.10,1.40],groups=copy.deepcopy(gs),initialVisible=show if show is not None else [i['id'] for g in gs for i in g['instances']])
a=model('body_front_floor_carpet','Передний формованный ковёр салона Toyota Raum',list(groups.values()));subs=[a]
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(x for x in vd['assemblies'] if x['id']=='vehicle_systems');prefix='body-front-floor-carpet'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[s for s in car['sections'] if s['id']!=prefix];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
existing={i['id']:i for g in car['groups'] for i in g['instances']};aliases={}
def makecontext(gid,title,uids,ex):
 items=[]
 for uid in uids:
  i=existing[uid];key='existing-'+uid.replace('/','-');aliases[key]=uid;items.append(dict(id=key,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=ex))
 return dict(id=gid,title=title,instances=items)
floor=makecontext('floor-context','Оригинальные панели и поперечины пола', ['body-floor/'+n for n in ('front-pan','front-side-rh','front-side-lh','front-rear-panel','front-rear-side-rh','front-rear-side-lh','center-pan','center-side-rh','center-side-lh','front-cross-one','front-cross-two','front-cross-three','front-seat-outside-bracket-rh','front-seat-outside-bracket-lh','rear-seat-mount-reinforcement')],[0,-.16,0])
rail=makecontext('rail-context','Оригинальные нижние салазки сидений',['body-seat-tracks/lower-'+n for n in ('rh-outer','rh-inner','lh-outer','lh-inner')],[0,.12,0])
m=model('body_front_floor_carpet_mounted','Передний ковёр на полу и возле салазок',a['groups']+[floor,rail],['front-floor-carpet-pile']+[i['id'] for i in floor['instances']+rail['instances']]);subs.append(m)
sec=dict(id=prefix,title='Передний формованный ковёр салона',sourceAssembly=m['id'],groupIds=[],sharedInstanceIds=list(aliases.values()));car['sections'].append(sec)
for g in a['groups']:
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':m['id'],'sourceInstanceId':i['id'],'sectionExplode':i['explode']})
  if i['id']=='front-floor-carpet-pile':car['initialVisible'].append(uid)
 car['groups'].append(q)
for k,v in aliases.items():car['physicalAliases'][prefix+'/'+k]=v
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ad['assemblies']=[v for v in ad['assemblies'] if v['id'] not in {x['id'] for x in subs}]+subs;ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
car['sources']=list(dict.fromkeys(car['sources']+src));vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for a in subs+[car]:
 ii=[i for g in a['groups'] for i in g['instances']];print(a['id'],len(ii),len({i['partId'] for i in ii}),len(a['initialVisible']),len(a.get('sections',[])),len(a.get('physicalAliases',{})))
