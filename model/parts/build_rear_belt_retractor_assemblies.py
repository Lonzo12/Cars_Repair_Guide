"""Register static external rear belt retractor models and body contexts."""
from pathlib import Path
import json,copy
P=Path(__file__).resolve().parent
src=['https://yoshiparts.com/parts/toyota-7337046010B0','https://www.farpost.ru/zapchasti/%2B/%D1%81%D0%B8%D1%81%D1%82%D0%B5%D0%BC%D0%B0%2B%D0%B1%D0%B5%D0%B7%D0%BE%D0%BF%D0%B0%D1%81%D0%BD%D0%BE%D1%81%D1%82%D0%B8/model/toyota%2Braum/engine/5efe/','https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=149']
cert='Оригинальная статическая учебная реконструкция наружного вида задних катушек Toyota Raum EXZ10. Каталожные и контрактные предложения подтверждают задние наружные трёхточечные сборки 73360-46020-C0 и 73370-46020-C0, более ранние номера 73360-46010/73370-46010; точный период и цвет по VIN не подтверждены. Руководство, стр. 149, показывает задний ремень у переднего края боковой отделки багажника. Каркасы, видимая намотанная лента, непрозрачные кожухи, условные крепления, их внешние формы и положение за облицовкой оценочные; точные конструкции и отдельные номера компонентов не подтверждены. Внутренние механизмы, рабочие характеристики, усилия и обслуживание не моделировались. Не заводская CAD и не инструкция по ремонту.'
d=json.loads((P/'rear_belt_retractor_positions.json').read_text())
def pid(n):return 'body.structure.rear_belt_retractor_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text())
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.rear_belt_retractor_')]
for n,x in d['assets'].items():
 reg['parts'].append(dict(id=pid(n),nameRu=x['ru'],nameEn=x['en'],asset='public/parts/raum-5efe/body-rear-belt-retractor-'+n+'.glb',variant='Toyota Raum EXZ10 SEPA ранний 2000; учебная реконструкция',oemReference=x['ref'],dimensionsMm=None,origin='glTF metres, static local retractor datum',sources=src,geometryCertainty=cert,category='structure',minimumTriangles=24))
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
titles=dict(frame='Штампованный каркас',reel='Намотанная лента катушки',guards='Наружные защитные кожухи',module='Закрытый внешний корпус и разъём',fasteners='Видимый крепёж')
labels=dict(rh='Правая сторона',lh='Левая сторона')
groups={}
for i in d['instances']:
 side,typ=i['group'].split('-',1);g=groups.setdefault(i['group'],dict(id=i['group'],title=labels[side]+' · '+titles[typ],instances=[]))
 g['instances'].append(dict(id='rear-belt-retractor-'+i['id'],partId=pid(i['asset']),position=i['p'],rotation=i['r'],explode=i['ex']))
def model(id,title,gs,show=None,direction=None):
 return dict(id=id,title=title,subtitle='Каркасы · лента катушки · наружные кожухи · крепёж',group='structure',description=cert,sources=src,direction=direction or [1.4,.4,1.1],groups=copy.deepcopy(gs),initialVisible=show if show is not None else [i['id'] for g in gs for i in g['instances']])
a=model('body_rear_belt_retractors','Катушки задних ремней безопасности Toyota Raum',list(groups.values()))
subs=[a]
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(x for x in vd['assemblies'] if x['id']=='vehicle_systems')
prefix='body-rear-belt-retractors'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[s for s in car['sections'] if not s['id'].startswith(prefix+'-')];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
existing={i['id']:i for g in car['groups'] for i in g['instances']}
mounted=[]
for side,sg in [('rh',1),('lh',-1)]:
 gg=[g for g in a['groups'] if g['id'].startswith(side+'-')]
 subs.append(model('body_rear_belt_retractor_'+side,labels[side]+': катушка заднего ремня',gg,direction=[-sg*1.4,.45,1.15]))
 contexts=[];aliases={}
 for n,uid in [('quarter','body-quarter/panel-'+side),('trim','body-deck-side/board-'+side),('garnish','body-roof-side-trim/garnish-'+side)]:
  i=existing[uid];key='existing-'+n+'-'+side;aliases[key]=uid
  contexts.append(dict(id=key,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=[sg*.15 if n=='quarter' else -sg*.18,0,0]))
 context=dict(id=side+'-context',title=labels[side]+': задняя четверть и облицовка',instances=contexts)
 show=[i['id'] for g in gg for i in g['instances']]+[contexts[0]['id']]
 m=model('body_rear_belt_retractor_mounted_'+side,labels[side]+': катушка в задней четверти кузова',gg+[context],show,[-sg*1.4,.30,1.1]);subs.append(m);mounted.append(m)
 sec=dict(id=prefix+'-'+side,title=labels[side]+': катушка заднего ремня',sourceAssembly=m['id'],groupIds=[],sharedInstanceIds=list(aliases.values()));car['sections'].append(sec)
 for g in gg:
  q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in g['instances']:
   uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':m['id'],'sourceInstanceId':i['id'],'sectionExplode':i['explode']})
  car['groups'].append(q)
 for k,v in aliases.items():car['physicalAliases'][prefix+'/'+k]=v
subs.append(model('body_rear_belt_retractors_mounted','Две катушки задних ремней в задних четвертях кузова',[g for m in mounted for g in m['groups']],[i for m in mounted for i in m['initialVisible']]))
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ad['assemblies']=[v for v in ad['assemblies'] if v['id'] not in {x['id'] for x in subs}]+subs;ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
car['sources']=list(dict.fromkeys(car['sources']+src));vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for a in subs+[car]:
 ii=[i for g in a['groups'] for i in g['instances']];print(a['id'],len(ii),len({i['partId'] for i in ii}),len(a['initialVisible']),len(a.get('sections',[])),len(a.get('physicalAliases',{})))
