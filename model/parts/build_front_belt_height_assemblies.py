"""Register front shoulder-height guide parts, shared mirrored instances."""
from pathlib import Path
import json,copy
P=Path(__file__).resolve().parent
src=['https://toyotaepc.com/toyota/raum/JP/seat-belt-child-restraint-seat?model_dir=146110','https://toyotaepc.com/diagrams/JP_A2/710567.webp']
cert='Оригинальная статическая учебная реконструкция верхних креплений передних ремней Toyota Raum EXZ10 SEPA раннего 2000 года. EPC 710567: 73200-12050-B6 (две сборки регулировки высоты), 73135-12030-B9 (две накладки), 73178-33010-B4 (два колпачка до 08.2000; поздний 73178-33020-B3), 90105-10162 (четыре болта), 90109-11027 (два болта направляющего ушка). Места, размеры, профиль внутренних компонентов, отверстия и цвета оценочные; фактическая кинематика и несущая способность не моделировались. Не заводская CAD, не инструкция по ремонту ремней или их креплений; применимость по VIN и руководству Toyota.'
d=json.loads((P/'front_belt_height_positions.json').read_text())
def pid(n):return 'body.structure.front_belt_height_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text())
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.front_belt_height_')]
for n,x in d['assets'].items():
 reg['parts'].append(dict(id=pid(n),nameRu=x['ru'],nameEn=x['en'],asset='public/parts/raum-5efe/body-front-belt-height-'+n+'.glb',variant='Toyota Raum EXZ10 SEPA ранний 2000; учебная реконструкция',oemReference=x['ref'],dimensionsMm=None,origin='glTF metres, local shoulder datum; shared RH/LH with side rotation',sources=src,geometryCertainty=cert,category='structure',minimumTriangles=24))
for p in reg['parts']:
 if p['id'] in ('body.structure.side_b_pillar_rh','body.structure.side_b_pillar_lh','body.structure.pillar_trim_b_upper_rh','body.structure.pillar_trim_b_upper_lh'):
  p['sources']=list(dict.fromkeys(p.get('sources',[])+src))
  if 'направляющей регулятора высоты' not in p['geometryCertainty']:p['geometryCertainty']+=' Добавлены условные отверстия под отдельную модель направляющей регулятора высоты (EPC 710567); не подтверждённые места реальных креплений.'
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
titles=dict(rail='Перфорированная направляющая',carrier='Каретка и втулка',trim='Накладка, ползунок и колпачок',fasteners='Крепёж')
labels=dict(rh='Правая сторона',lh='Левая сторона')
groups={}
for i in d['instances']:
 side,typ=i['group'].split('-',1);g=groups.setdefault(i['group'],dict(id=i['group'],title=labels[side]+' · '+titles[typ],instances=[]))
 g['instances'].append(dict(id='front-belt-height-'+i['id'],partId=pid(i['asset']),position=i['p'],rotation=i['r'],explode=i['ex']))
def model(id,title,gs,show=None,direction=None):
 return dict(id=id,title=title,subtitle='Направляющие высоты · накладки · колпачки · крепёж',group='structure',description=cert,sources=src,direction=direction or [1.4,.35,1.1],groups=copy.deepcopy(gs),initialVisible=show if show is not None else [i['id'] for g in gs for i in g['instances']])
a=model('body_front_belt_height','Верхние регуляторы передних ремней безопасности Toyota Raum',list(groups.values()))
subs=[a]
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(x for x in vd['assemblies'] if x['id']=='vehicle_systems')
prefix='body-front-belt-height'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[s for s in car['sections'] if not s['id'].startswith(prefix+'-')];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
existing={i['id']:i for g in car['groups'] for i in g['instances']}
mounted=[]
for side,sg in [('rh',1),('lh',-1)]:
 gg=[g for g in a['groups'] if g['id'].startswith(side+'-')]
 subs.append(model('body_front_belt_height_'+side,labels[side]+': верхнее крепление ремня',gg,direction=[-sg*1.4,.35,1.1]))
 contexts=[];aliases={}
 for n,uid in [('pillar','body-side/b-pillar-'+side),('trim','body-pillar-trim/b-upper-'+side)]:
  i=existing[uid];key='existing-'+n+'-'+side;aliases[key]=uid
  contexts.append(dict(id=key,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=[sg*.15 if n=='pillar' else -sg*.18,0,0]))
 context=dict(id=side+'-context',title=labels[side]+': существующая средняя стойка и облицовка',instances=contexts)
 # Assembled context shows only externally visible components by default.
 show=[i['id'] for g in gg if g['id'].endswith('-trim') for i in g['instances']]+[i['id'] for i in contexts]
 m=model('body_front_belt_height_mounted_'+side,labels[side]+': регулятор в средней стойке',gg+[context],show,[-sg*1.4,.25,1.1]);subs.append(m);mounted.append(m)
 sec=dict(id=prefix+'-'+side,title=labels[side]+': верхний регулятор ремня',sourceAssembly=m['id'],groupIds=[],sharedInstanceIds=list(aliases.values()));car['sections'].append(sec)
 for g in gg:
  q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in g['instances']:
   uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':m['id'],'sourceInstanceId':i['id'],'sectionExplode':i['explode']})
   if g['id'].endswith('-trim'):car['initialVisible'].append(uid)
  car['groups'].append(q)
 for k,v in aliases.items():car['physicalAliases'][prefix+'/'+k]=v
subs.append(model('body_front_belt_height_mounted','Два регулятора высоты в средних стойках кузова',[g for m in mounted for g in m['groups']],[i for m in mounted for i in m['initialVisible']]))
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ad['assemblies']=[v for v in ad['assemblies'] if v['id'] not in {x['id'] for x in subs}]+subs;ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
car['sources']=list(dict.fromkeys(car['sources']+src));vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for a in subs+[car]:
 ii=[i for g in a['groups'] for i in g['instances']];print(a['id'],len(ii),len({i['partId'] for i in ii}),len(a['initialVisible']),len(a.get('sections',[])),len(a.get('physicalAliases',{})))
