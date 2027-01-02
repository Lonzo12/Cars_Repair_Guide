"""Register rear inner buckle visual models; canonical contexts share parts."""
from pathlib import Path
import json,copy
P=Path(__file__).resolve().parent
src=['https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=10','https://www.farpost.ru/zapchasti/%2B/%D1%81%D0%B8%D1%81%D1%82%D0%B5%D0%BC%D0%B0%2B%D0%B1%D0%B5%D0%B7%D0%BE%D0%BF%D0%B0%D1%81%D0%BD%D0%BE%D1%81%D1%82%D0%B8/model/toyota%2Braum/engine/5efe/?query=%D1%81%D0%B8%D1%81%D1%82%D0%B5%D0%BC%D0%B0+%D0%B1%D0%B5%D0%B7%D0%BE%D0%BF%D0%B0%D1%81%D0%BD%D0%BE%D1%81%D1%82%D0%B8%2C+%D0%B4%D0%B2%D0%B8%D0%B3%D0%B0%D1%82%D0%B5%D0%BB%D1%8C%2B%D0%B2%2B%D1%81%D0%B1%D0%BE%D1%80%D0%B5','https://xparts.kbsr.co.jp/chassis/EXZ10/rear-seat-seat-track-05-1997-9705']
cert='Оригинальная статическая учебная реконструкция видимых внутренних замков задних наружных ремней Toyota Raum EXZ10. Каталожное предложение указывает внутреннюю сборку 73380-46010-B0; точные номера правого и левого исполнения и период применимости не подтверждены. Чёрный корпус, красная кнопка, верхняя накладка, нижняя окантовка, мягкая текстильная стойка и условная металлическая проушина показаны оценочно. Общий условный болт переиспользован из наружного заднего ремня; оригинальная форма, размер и место крепления не измерены. Рабочие механизмы, прочность, удержание, электроника и ремонт не моделировались. Не заводская CAD и не руководство по установке или ремонту; точное исполнение проверяется по VIN и руководству Toyota.'
d=json.loads((P/'rear_belt_buckle_positions.json').read_text())
def pid(n):return 'body.structure.rear_belt_buckle_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text())
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.rear_belt_buckle_')]
for n,x in d['assets'].items():
 reg['parts'].append(dict(id=pid(n),nameRu=x['ru'],nameEn=x['en'],asset='public/parts/raum-5efe/body-rear-belt-buckle-'+n+'.glb',variant='Toyota Raum EXZ10 SEPA ранний 2000; учебная реконструкция',oemReference=x['ref'],dimensionsMm=None,origin='glTF metres, local visual datum',sources=src,geometryCertainty=cert,category='structure',minimumTriangles=24))
for p in reg['parts']:
 if p['id'] in ('body.structure.floor_center_pan','body.structure.rear_seat_cushion_pad','body.structure.rear_seat_cushion_cover'):
  p['sources']=list(dict.fromkeys(p.get('sources',[])+src))
  extra=' Добавлены два условных отверстия для визуальных проушин внутренних задних замков; реальное место не подтверждено.' if 'floor' in p['id'] else ' Добавлены два сквозных проёма для визуальных текстильных стоек задних замков; реальные размеры оценочные.'
  if extra not in p['geometryCertainty']:p['geometryCertainty']+=extra
 if p['id']=='body.structure.rear_belt_webbing_lower_bolt':
  p['nameRu']='Условный болт нижней проушины и внутреннего замка заднего ремня';p['nameEn']='Illustrative rear belt lower anchor and inner buckle bolt'
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
titles=dict(stalk='Мягкая текстильная стойка',eye='Металлическая проушина',housing='Корпус, накладки и красная кнопка',fasteners='Условный крепёж')
labels=dict(rh='Правая сторона',lh='Левая сторона');groups={}
for i in d['instances']:
 side,typ=i['group'].split('-',1);g=groups.setdefault(i['group'],dict(id=i['group'],title=labels[side]+' · '+titles[typ],instances=[]))
 partId='body.structure.rear_belt_webbing_lower_bolt' if i['asset']=='existing-visual-bolt' else pid(i['asset'])
 g['instances'].append(dict(id='rear-belt-buckle-'+i['id'],partId=partId,position=i['p'],rotation=i['r'],explode=i['ex']))
def model(id,title,gs,show=None,direction=None):
 return dict(id=id,title=title,subtitle='Корпус · кнопка · текстильная стойка · проушина',group='structure',description=cert,sources=src,direction=direction or [1.4,.7,1.1],groups=copy.deepcopy(gs),initialVisible=show if show is not None else [i['id'] for g in gs for i in g['instances']])
a=model('body_rear_belt_buckles','Внутренние замки задних наружных ремней Toyota Raum',list(groups.values()));subs=[a]
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(x for x in vd['assemblies'] if x['id']=='vehicle_systems')
prefix='body-rear-belt-buckles'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[s for s in car['sections'] if not s['id'].startswith(prefix+'-')];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
existing={i['id']:i for g in car['groups'] for i in g['instances']}
ap=P/'assemblies.json';ad=json.loads(ap.read_text());lookup={v['id']:v for v in ad['assemblies']}
contextmap=[('frame','body-rear-seat-cushion/rear-seat-cushion-frame'),('pad','body-rear-seat-cushion/rear-seat-cushion-pad'),('cover','body-rear-seat-cushion/rear-seat-cushion-cover'),('floor','body-floor/center-pan')]
def context(suffix):
 items=[];alias={}
 for n,uid in contextmap:
  i=existing[uid];key='existing-seat-'+n+suffix;alias[key]=uid
  items.append(dict(id=key,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=[0,-.16 if n in ('floor','frame') else .20,.05]))
 return dict(id='seat-context'+suffix,title='Подушка, каркас, тканевый чехол и пол',instances=items),alias
complete=[]
for side,sg in [('rh',1),('lh',-1)]:
 gg=[g for g in a['groups'] if g['id'].startswith(side+'-')]
 subs.append(model('body_rear_belt_buckle_'+side,labels[side]+': внутренний замок заднего ремня',gg,direction=[-sg*1.4,1.,1.1]))
 c,aliases=context('-'+side);show=[i['id'] for g in gg for i in g['instances']]+[i['id'] for i in c['instances'] if ('-pad-' in i['id'] or '-cover-' in i['id'])]
 m=model('body_rear_belt_buckle_mounted_'+side,labels[side]+': внутренний замок у задней подушки',gg+[c],show,[-sg*1.4,1.0,1.2]);subs.append(m)
 sec=dict(id=prefix+'-'+side,title=labels[side]+': внутренний замок заднего ремня',sourceAssembly=m['id'],groupIds=[],sharedInstanceIds=list(aliases.values()));car['sections'].append(sec)
 for g in gg:
  q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in g['instances']:
   uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':m['id'],'sourceInstanceId':i['id'],'sectionExplode':i['explode']});car['initialVisible'].append(uid)
  car['groups'].append(q)
 for k,v in aliases.items():car['physicalAliases'][prefix+'/'+k]=v
 old=lookup['body_rear_belt_outer_'+side];oldgroups=copy.deepcopy(old['groups'])
 for g in oldgroups:g['id']='prior-belt-'+g['id']
 b=model('body_rear_outer_with_buckle_'+side,labels[side]+': наружный ремень с внутренним замком',gg+oldgroups,direction=[-sg*1.4,.45,1.1]);subs.append(b);complete.append(b)
c,_=context('');show=[i['id'] for g in a['groups'] for i in g['instances']]+['existing-seat-pad','existing-seat-cover']
subs.append(model('body_rear_belt_buckles_mounted','Два внутренних замка в задней подушке',a['groups']+[c],show,[1.2,1.1,1.4]))
old=lookup['body_rear_seat_finished'];oldgroups=copy.deepcopy(old['groups'])
for g in oldgroups:g['id']='prior-seat-'+g['id']
subs.append(model('body_rear_seat_with_buckles','Задний диван с внутренними замками наружных ремней',a['groups']+oldgroups,[i['id'] for g in a['groups'] for i in g['instances']]+old['initialVisible'],[1.2,1.0,1.6]))
subs.append(model('body_rear_outer_with_buckles','Два наружных задних ремня с внутренними замками',[g for m in complete for g in m['groups']]))
ad['assemblies']=[v for v in ad['assemblies'] if v['id'] not in {x['id'] for x in subs}]+subs;ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
car['sources']=list(dict.fromkeys(car['sources']+src));vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for a in subs+[car]:
 ii=[i for g in a['groups'] for i in g['instances']];print(a['id'],len(ii),len({i['partId'] for i in ii}),len(a['initialVisible']),len(a.get('sections',[])),len(a.get('physicalAliases',{})))
