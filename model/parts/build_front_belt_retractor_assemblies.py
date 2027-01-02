"""Register static external front belt retractor models and body contexts."""
from pathlib import Path
import json,copy
P=Path(__file__).resolve().parent
src=['https://toyotaepc.com/toyota/raum/JP/seat-belt-child-restraint-seat?model_dir=146110','https://toyotaepc.com/diagrams/JP_A2/710567.webp','https://static.baza.drom.ru/drom/1797837644971_bulletin','https://static.baza.drom.ru/drom/1797837645019_bulletin','https://static.baza.drom.ru/drom/1792740972432_bulletin']
cert='Оригинальная статическая учебная реконструкция внешнего вида катушек передних ремней Toyota Raum EXZ10 раннего 2000 года. EPC 710567: правая сборка 73210-46020-C0, левая 73220-46030-C0, гайка 90176-06043; с 08.2000 применялись 73210-46030-C0 и 73220-46040-C0. Фото снятых узлов подтверждают металлические каркасы, видимую намотанную чёрную ленту, светлый кожух, закрытый внешний корпус модуля и разъём. Геометрия, цвета, размеры, точки крепления и отдельное представление компонентов оценочные. Механизм блокировки, пиротехническое устройство, распиновка и рабочие характеристики не моделировались. Не заводская CAD и не инструкция по ремонту; реальное исполнение проверять по VIN и руководству Toyota.'
d=json.loads((P/'front_belt_retractor_positions.json').read_text())
def pid(n):return 'body.structure.front_belt_retractor_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text())
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.front_belt_retractor_')]
for n,x in d['assets'].items():
 reg['parts'].append(dict(id=pid(n),nameRu=x['ru'],nameEn=x['en'],asset='public/parts/raum-5efe/body-front-belt-retractor-'+n+'.glb',variant='Toyota Raum EXZ10 SEPA ранний 2000; учебная реконструкция',oemReference=x['ref'],dimensionsMm=None,origin='glTF metres, static local retractor datum',sources=src,geometryCertainty=cert,category='structure',minimumTriangles=24))
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
titles=dict(frame='Штампованный каркас',reel='Намотанная лента катушки',guards='Наружные защитные кожухи',module='Закрытый внешний корпус и разъём',fasteners='Видимый крепёж')
labels=dict(rh='Правая сторона',lh='Левая сторона')
groups={}
for i in d['instances']:
 side,typ=i['group'].split('-',1);g=groups.setdefault(i['group'],dict(id=i['group'],title=labels[side]+' · '+titles[typ],instances=[]))
 g['instances'].append(dict(id='front-belt-retractor-'+i['id'],partId=pid(i['asset']),position=i['p'],rotation=i['r'],explode=i['ex']))
def model(id,title,gs,show=None,direction=None):
 return dict(id=id,title=title,subtitle='Каркасы · лента катушки · наружные кожухи · крепёж',group='structure',description=cert,sources=src,direction=direction or [1.4,.4,1.1],groups=copy.deepcopy(gs),initialVisible=show if show is not None else [i['id'] for g in gs for i in g['instances']])
a=model('body_front_belt_retractors','Катушки передних ремней безопасности Toyota Raum',list(groups.values()))
subs=[a]
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(x for x in vd['assemblies'] if x['id']=='vehicle_systems')
prefix='body-front-belt-retractors'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[s for s in car['sections'] if not s['id'].startswith(prefix+'-')];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
existing={i['id']:i for g in car['groups'] for i in g['instances']}
mounted=[]
for side,sg in [('rh',1),('lh',-1)]:
 gg=[g for g in a['groups'] if g['id'].startswith(side+'-')]
 subs.append(model('body_front_belt_retractor_'+side,labels[side]+': катушка переднего ремня',gg,direction=[-sg*1.4,.45,1.15]))
 contexts=[];aliases={}
 for n,uid in [('pillar','body-side/b-pillar-'+side),('trim','body-pillar-trim/b-lower-'+side)]:
  i=existing[uid];key='existing-'+n+'-'+side;aliases[key]=uid
  contexts.append(dict(id=key,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=[sg*.15 if n=='pillar' else -sg*.18,0,0]))
 context=dict(id=side+'-context',title=labels[side]+': средняя стойка и нижняя облицовка',instances=contexts)
 show=[i['id'] for g in gg for i in g['instances']]+[contexts[0]['id']]
 m=model('body_front_belt_retractor_mounted_'+side,labels[side]+': катушка в средней стойке',gg+[context],show,[-sg*1.4,.30,1.1]);subs.append(m);mounted.append(m)
 sec=dict(id=prefix+'-'+side,title=labels[side]+': катушка переднего ремня',sourceAssembly=m['id'],groupIds=[],sharedInstanceIds=list(aliases.values()));car['sections'].append(sec)
 for g in gg:
  q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in g['instances']:
   uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':m['id'],'sourceInstanceId':i['id'],'sectionExplode':i['explode']})
  car['groups'].append(q)
 for k,v in aliases.items():car['physicalAliases'][prefix+'/'+k]=v
subs.append(model('body_front_belt_retractors_mounted','Две катушки передних ремней в средних стойках кузова',[g for m in mounted for g in m['groups']],[i for m in mounted for i in m['initialVisible']]))
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ad['assemblies']=[v for v in ad['assemblies'] if v['id'] not in {x['id'] for x in subs}]+subs;ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
car['sources']=list(dict.fromkeys(car['sources']+src));vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for a in subs+[car]:
 ii=[i for g in a['groups'] for i in g['instances']];print(a['id'],len(ii),len({i['partId'] for i in ii}),len(a['initialVisible']),len(a.get('sections',[])),len(a.get('physicalAliases',{})))
