"""Register original handed rear sliding door shell parts; context aliases
reuse existing B pillar, rocker, roof rail and quarter, never duplicate."""
import copy,json
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/rear-door-panel-glass-05-1997-9705','https://www.drom.ru/reviews/toyota/raum/37879/','https://www.carjunction.com/car-detail/toyota-raum-2000-57229.html','https://xparts.kbsr.co.jp/chassis/EXZ10/rear-door-window-regulator-hinge-05-1997-9705']
cert='Оригинальная учебная реконструкция задних сдвижных дверей Toyota Raum EXZ10 по каталогу и фотографиям первого поколения. Форма, размеры, профиль, проёмы и взаимное положение оценочные, не заводская CAD; не расчёт прочности или бокового удара. Сварные детали показаны раздельно для изучения. Положение роликов, кинематика, стекло, замки и отделка уточняются отдельно.'
rows=[
 ('outer','Наружная штамповка','Outer stamped skin','shell',(.16,0,0)),
 ('inner','Внутренняя штамповка с сервисными проёмами','Pierced inner pressing','shell',(-.145,0,0)),
 ('belt-reinf','Открытый подоконный усилитель','Belt reinforcement','reinforcement',(.08,.085,0)),
 ('intrusion-beam','Полый боковой усилитель','Side intrusion reinforcement','reinforcement',(.055,-.07,0)),
 ('window-frame','Рамка окна с открытым проёмом','Window aperture frame','frame',(.07,.18,0)),
 ('division','Разделительная направляющая заднего окна','Window division guide','frame',(.035,.12,-.08)),
 ('front-guide','Передняя нижняя направляющая стекла','Front lower glass guide','guides',(-.065,-.05,.085)),
 ('rear-guide','Задняя нижняя направляющая стекла','Rear lower glass guide','guides',(-.065,-.05,-.085)),
 ('bracket','Внутренний кронштейн №3','Inside panel bracket No. 3','reinforcement',(-.085,.045,-.07))]
def pid(n):return 'body.structure.rear_slide_door_'+n.replace('-','_')
def p(o):return json.loads(o.read_text())
data=p(P/'rear_slide_door_positions.json');pos=data['assets'];rp=P/'parts.json';reg=p(rp);new=[]
groups=[]
for side,sg,ru in [('rh',1,'правой'),('lh',-1,'левой')]:
 for key,title,en,g,_ in rows:
  n=key+'-'+side; asset='public/parts/raum-5efe/body-slide-door-'+n+'.glb';assert (P.parent.parent/asset).exists()
  ref={'front-guide':'67405-46010' if sg>0 else '67406-46010','division':'67407-46010' if sg>0 else '67408-46010','rear-guide':'67407/67408 (элемент реконструкции)','bracket':'67385-46010' if sg>0 else '67386-46010'}.get(key,('67003-46010' if sg>0 else '67004-46010')+' (состав сварной панели)')
  new.append(dict(id=pid(n),nameRu=title+' '+ru+' сдвижной двери',nameEn=en+' '+side.upper(),asset=asset,variant='Toyota Raum EXZ10 1999–2002 2WD; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=48))
 for g,title in [('shell','Наружная и внутренняя штамповки'),('reinforcement','Боковой и подоконный усилители и кронштейн'),('frame','Оконная рамка и разделительная планка'),('guides','Нижние направляющие стекла')]:
  group=dict(id=side+'-'+g,title=title+' '+ru+' двери',instances=[])
  for key,_,__,gg,ex in rows:
   if gg!=g:continue
   n=key+'-'+side;group['instances'].append(dict(id=n,partId=pid(n),position=pos[n],rotation=[0,0,0],explode=[sg*ex[0],ex[1],ex[2]]))
  groups.append(group)
reg['parts']=[r for r in reg['parts'] if not r['id'].startswith('body.structure.rear_slide_door_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
vp=P/'vehicle_layouts.json';vd=p(vp);car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems')
existing={i['id']:i for g in car['groups'] for i in g['instances']};canonical={}
for side in ('rh','lh'):
 q=dict(id=side+'-context',title='Существующий проём кузова ('+('правая' if side=='rh' else 'левая')+' сторона)',instances=[])
 for pref,k in [('body-side/b-pillar-','b-pillar'),('body-side/rocker-','rocker'),('body-side/roof-rail-','roof-rail'),('body-quarter/panel-','quarter')]:
  old=existing[pref+side];name='existing-'+k+'-'+side;canonical[name]=old['id'];q['instances'].append({k:old[k] for k in ['partId','position','rotation','explode']}|{'id':name})
 groups.append(q)
def local(id,title,pick,dir):
 gg=copy.deepcopy([g for g in groups if pick(g['id'])])
 return dict(id=id,title=title,subtitle='Наружные панели · внутренние штамповки · оконные рамки · усилители',group='structure',description=cert,sources=src,direction=dir,groups=gg,initialVisible=[i['id'] for g in gg for i in g['instances'] if not i['id'].startswith('existing-')])
a=local('body_rear_slide_doors','Задние сдвижные двери Toyota Raum EXZ10',lambda g:True,[1.65,.52,.8]);r=local('body_rear_slide_door_rh','Правая задняя сдвижная дверь Toyota Raum EXZ10',lambda g:g.startswith('rh-'),[1.65,.28,.5]);l=local('body_rear_slide_door_lh','Левая задняя сдвижная дверь Toyota Raum EXZ10',lambda g:g.startswith('lh-'),[-1.65,.28,.5])
ap=P/'assemblies.json';ad=p(ap);ids={x['id'] for x in (a,r,l)};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,r,l];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-rear-slide-doors'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[g for g in car['sections'] if not g['id'].startswith(prefix+'-')];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
for side,sg,sub in [('rh',1,r),('lh',-1,l)]:
 sec=dict(id=prefix+'-'+side,title=sub['title'],sourceAssembly=sub['id'],groupIds=[],sharedInstanceIds=[v for k,v in canonical.items() if k.endswith('-'+side)]);car['sections'].append(sec)
 for g in sub['groups']:
  if g['id'].endswith('-context'):continue
  q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in g['instances']:
   uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':sub['id'],'sourceInstanceId':i['id'],'sectionExplode':[sg*.20,0,0]});car['initialVisible'].append(uid)
  car['groups'].append(q)
for k,v in canonical.items():car['physicalAliases'][prefix+'/'+k]=v
car['sources']=list(dict.fromkeys(car['sources']+src))
if ' · сдвижные двери (каркасы)' not in car['subtitle']:car['subtitle']+=' · сдвижные двери (каркасы)'
car['description']=car['description'].replace('задний бампер, сдвижные двери, стеклоподъёмники, замки, внутренние панели и салон ещё не завершены','задний бампер, ролики и стеклоподъёмники сдвижных дверей, замки, внутренние панели и салон ещё не завершены')
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,r,l,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
