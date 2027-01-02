"""Register rear outer visual seatbelt ribbons and link canonical prior components."""
from pathlib import Path
import json,copy
P=Path(__file__).resolve().parent
src=['https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=149','https://yoshiparts.com/parts/toyota-7337046010B0','https://www.farpost.ru/zapchasti/%2B/%D1%81%D0%B8%D1%81%D1%82%D0%B5%D0%BC%D0%B0%2B%D0%B1%D0%B5%D0%B7%D0%BE%D0%BF%D0%B0%D1%81%D0%BD%D0%BE%D1%81%D1%82%D0%B8/model/toyota%2Braum/engine/5efe/']
cert='Оригинальная статическая учебная реконструкция задних наружных трёхточечных ремней Toyota Raum EXZ10. Каталожные предложения подтверждают сборки 73360-46020-C0 RH и 73370-46020-C0 LH, более ранние варианты -46010. Руководство, стр. 149, показывает ремень у переднего края задней четверти салона. Модели включают непрерывные ленты, металлические направляющие, полимерные накладки, язычки, нижние проушины, условные опоры и крепёж. Профили, размеры, расположение и трасса лент оценочные, реальные номера отдельных креплений не подтверждены. Работа механизма, допустимые нагрузки, прочность, реальное крепление и ремонт не моделировались. Не заводская CAD, не инструкция по прокладке, установке или ремонту; точное исполнение по VIN и документации Toyota.'
d=json.loads((P/'rear_belt_webbing_positions.json').read_text())
def pid(n):return 'body.structure.rear_belt_webbing_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text())
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.rear_belt_webbing_')]
for n,x in d['assets'].items():
 reg['parts'].append(dict(id=pid(n),nameRu=x['ru'],nameEn=x['en'],asset='public/parts/raum-5efe/body-rear-belt-webbing-'+n+'.glb',variant='Toyota Raum EXZ10 SEPA ранний 2000; учебная реконструкция',oemReference=x['ref'],dimensionsMm=None,origin='glTF metres, local educational belt datum',sources=src,geometryCertainty=cert,category='structure',minimumTriangles=24))
for p in reg['parts']:
 if p['id'] in ('body.structure.floor_center_side_rh','body.structure.floor_center_side_lh','body.structure.roof_side_trim_garnish_rh','body.structure.roof_side_trim_garnish_lh'):
  p['sources']=list(dict.fromkeys(p.get('sources',[])+src))
  extra=' Добавлено условное отверстие для визуальной модели нижней проушины заднего ремня; реальное место не подтверждено.' if 'floor_center' in p['id'] else ' Уточнён верхний проём в передней части облицовки и вырез для условного крепления направляющей; форма и размеры оценочные.'
  if extra not in p['geometryCertainty']:p['geometryCertainty']+=extra
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
titles=dict(ribbon='Текстильная лента',guide='Верхняя направляющая и окантовка',tongue='Язычок и полимерная накладка',lower='Нижняя проушина и болт')
labels=dict(rh='Правая сторона',lh='Левая сторона')
groups={}
for i in d['instances']:
 side,typ=i['group'].split('-',1);g=groups.setdefault(i['group'],dict(id=i['group'],title=labels[side]+' · '+titles[typ],instances=[]))
 g['instances'].append(dict(id='rear-belt-webbing-'+i['id'],partId=pid(i['asset']),position=i['p'],rotation=i['r'],explode=i['ex']))
def model(id,title,gs,show=None,direction=None):
 return dict(id=id,title=title,subtitle='Лента · верхняя направляющая · язычок · нижняя проушина',group='structure',description=cert,sources=src,direction=direction or [1.4,.4,1.1],groups=copy.deepcopy(gs),initialVisible=show if show is not None else [i['id'] for g in gs for i in g['instances']])
a=model('body_rear_belt_webbing','Ленты и проушины задних ремней Toyota Raum',list(groups.values()))
subs=[a]
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(x for x in vd['assemblies'] if x['id']=='vehicle_systems')
prefix='body-rear-belt-webbing'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[s for s in car['sections'] if not s['id'].startswith(prefix+'-')];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
existing={i['id']:i for g in car['groups'] for i in g['instances']}
ap=P/'assemblies.json';ad=json.loads(ap.read_text());lookup={v['id']:v for v in ad['assemblies']}
mounted=[];full=[]
for side,sg in [('rh',1),('lh',-1)]:
 gg=[g for g in a['groups'] if g['id'].startswith(side+'-')]
 subs.append(model('body_rear_belt_webbing_'+side,labels[side]+': лента, язычок и нижняя проушина',gg,direction=[-sg*1.4,.45,1.15]))
 aliases={};priorgroups=[]
 for asm,pf in [('body_rear_belt_retractor_'+side,'body-rear-belt-retractors')]:
  for g in lookup[asm]['groups']:
   q=copy.deepcopy(g);q['id']=pf+'-'+g['id'];priorgroups.append(q)
   for i in q['instances']:aliases[i['id']]=pf+'/'+i['id']
 whole=model('body_rear_belt_outer_'+side,labels[side]+': наружный задний ремень в сборе',gg+priorgroups,direction=[-sg*1.4,.35,1.1])
 subs.append(whole);full.append(whole)
 contexts=[]
 for n,uid in [('quarter','body-quarter/panel-'+side),('upper-trim','body-roof-side-trim/garnish-'+side),('lower-trim','body-deck-side/board-'+side),('floor','body-floor/center-side-'+side)]:
  i=existing[uid];key='existing-'+n+'-'+side;aliases[key]=uid
  contexts.append(dict(id=key,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=[sg*.15 if n in ('quarter','floor') else -sg*.18,0,0]))
 context=dict(id=side+'-context',title=labels[side]+': задняя четверть, облицовки и боковая панель пола',instances=contexts)
 show=[i['id'] for g in gg for i in g['instances'] if '-guide-support' not in i['id']]+[i['id'] for i in contexts]
 m=model('body_rear_belt_outer_mounted_'+side,labels[side]+': наружный ремень в кузове',gg+priorgroups+[context],show,[-sg*1.4,.25,1.1]);subs.append(m);mounted.append(m)
 sec=dict(id=prefix+'-'+side,title=labels[side]+': наружный задний ремень',sourceAssembly=m['id'],groupIds=[],sharedInstanceIds=list(aliases.values()));car['sections'].append(sec)
 for g in gg:
  q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in g['instances']:
   uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':m['id'],'sourceInstanceId':i['id'],'sectionExplode':i['explode']});
   if '-guide-support' not in i['id']:car['initialVisible'].append(uid)
  car['groups'].append(q)
 for k,v in aliases.items():assert v in existing;car['physicalAliases'][prefix+'/'+k]=v
subs.extend([model('body_rear_belts_outer','Наружные передние ремни в сборе',[g for m in full for g in m['groups']]),model('body_rear_belts_outer_mounted','Два наружных передних ремня в кузове',[g for m in mounted for g in m['groups']],[i for m in mounted for i in m['initialVisible']])])
ad['assemblies']=[v for v in ad['assemblies'] if v['id'] not in {x['id'] for x in subs}]+subs;ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
car['sources']=list(dict.fromkeys(car['sources']+src));vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for a in subs+[car]:
 ii=[i for g in a['groups'] for i in g['instances']];print(a['id'],len(ii),len({i['partId'] for i in ii}),len(a['initialVisible']),len(a.get('sections',[])),len(a.get('physicalAliases',{})))
