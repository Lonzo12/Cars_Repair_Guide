"""Register individually inspectable handed front door shell components."""
import copy,json
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/front-door-panel-glass-05-1997-9705','https://toyota.jp/ucar/catalog/brand-TOYOTA/car-RAUM/199908/1006108/','https://www.carjunction.com/car-detail/toyota-raum-2000-25224.html']
cert='Оригинальная учебная реконструкция передней двери EXZ10. Форма, размеры и расположение технологических отверстий оценочные; не заводская CAD, не расчёт бокового удара и не инструкция ремонта. Внутренние детали сварной сборки показаны раздельно в учебных целях; номера и комплектность проверять по номеру кузова.'
rows=[
 ('outer','Наружная штамповка','Outer skin','shell'),
 ('inner','Внутренняя штамповка с сервисными проёмами','Pierced inner pressing','shell'),
 ('belt-reinf','Открытый усилитель подоконной линии','Belt reinforcement','reinforcement'),
 ('intrusion-beam','Полый боковой усилитель','Side intrusion reinforcement','reinforcement'),
 ('window-frame','Рамка окна с открытым проёмом','Window aperture frame','frame'),
 ('front-guide','Передняя нижняя направляющая стекла','Front lower glass guide','guides'),
 ('rear-guide','Задняя нижняя направляющая стекла','Rear lower glass guide','guides')]
def pid(n):return 'body.structure.front_door_'+n.replace('-','_')
def p(o):return json.loads(o.read_text())
pos=p(P/'body_front_door_positions.json');rp=P/'parts.json';reg=p(rp);new=[]
groups=[]
for side,sg,ru in [('rh',1,'правой'),('lh',-1,'левой')]:
 for key,title,en,g in rows:
  n=key+'-'+side; asset='public/parts/raum-5efe/body-front-door-'+n+'.glb';assert (P.parent.parent/asset).exists()
  ref={'front-guide':'67401-46010' if sg>0 else '67402-46010','rear-guide':'67403-46010' if sg>0 else '67404-46010'}.get(key,('67001-46010' if sg>0 else '67002-46010')+' (состав сварной панели)')
  new.append(dict(id=pid(n),nameRu=title+' '+ru+' передней двери',nameEn=en+' '+side.upper(),asset=asset,variant='Toyota Raum EXZ10 1999–2002 2WD; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=48))
 for g,title in [('shell','Наружная и внутренняя штамповки'),('reinforcement','Боковой и подоконный усилители'),('frame','Рамка оконного проёма'),('guides','Нижние направляющие стекла')]:
  group=dict(id=side+'-'+g,title=title+' '+ru+' двери',instances=[])
  for key,_,__,gg in rows:
   if gg!=g:continue
   n=key+'-'+side;ex={'outer':(.19,0,0),'inner':(-.15,0,0),'belt-reinf':(.08,.08,0),'intrusion-beam':(.06,-.08,0),'window-frame':(.07,.18,0),'front-guide':(-.07,-.03,.09),'rear-guide':(-.07,-.03,-.09)}[key]
   group['instances'].append(dict(id=n,partId=pid(n),position=pos[n],rotation=[0,0,0],explode=[sg*ex[0],ex[1],ex[2]]))
  groups.append(group)
reg['parts']=[r for r in reg['parts'] if not r['id'].startswith('body.structure.front_door_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
vp=P/'vehicle_layouts.json';vd=p(vp);car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems')
def local(id,title,pick,dir):
 gg=copy.deepcopy([g for g in groups if pick(g['id'])])
 return dict(id=id,title=title,subtitle='Наружные панели · внутренние штамповки · оконные рамки · усилители',group='structure',description=cert,sources=src,direction=dir,groups=gg,initialVisible=[i['id'] for g in gg for i in g['instances']])
a=local('body_front_doors','Передние двери Toyota Raum EXZ10',lambda g:True,[1.65,.52,.8]);r=local('body_front_door_rh','Правая передняя дверь Toyota Raum EXZ10',lambda g:g.startswith('rh-'),[1.65,.28,.5]);l=local('body_front_door_lh','Левая передняя дверь Toyota Raum EXZ10',lambda g:g.startswith('lh-'),[-1.65,.28,.5])
ap=P/'assemblies.json';ad=p(ap);ids={x['id'] for x in (a,r,l)};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,r,l];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-front-doors'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[g for g in car['sections'] if not g['id'].startswith(prefix+'-')];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')]
for side,sg,sub in [('rh',1,r),('lh',-1,l)]:
 sec=dict(id=prefix+'-'+side,title=sub['title'],sourceAssembly=sub['id'],groupIds=[],sharedInstanceIds=[]);car['sections'].append(sec)
 for g in sub['groups']:
  q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in g['instances']:
   uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':sub['id'],'sourceInstanceId':i['id'],'sectionExplode':[sg*.20,0,0]});car['initialVisible'].append(uid)
  car['groups'].append(q)
car['sources']=list(dict.fromkeys(car['sources']+src))
if ' · передние двери' not in car['subtitle']:car['subtitle']+=' · передние двери'
car['description']=car['description'].replace('задний бампер, двери, внутренние панели и салон ещё не завершены','задний бампер, сдвижные двери, стеклоподъёмники, замки, внутренние панели и салон ещё не завершены')
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,r,l,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
