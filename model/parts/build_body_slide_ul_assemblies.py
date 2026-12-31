"""Register EXZ10 upper and lower slide rollers, original static models."""
import json,copy,math
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/rear-door-window-regulator-hinge-05-1997-9705','https://www.drom.ru/reviews/toyota/raum/37879/','https://www.carjunction.com/car-detail/toyota-raum-2000-57229.html']
cert='Оригинальная учебная реконструкция верхних и нижних опор сдвижных дверей EXZ10 по каталожным агрегатам и фотографиям первого поколения. Размеры, профиль, зазоры, крепёж и положение осей оценочные, не заводская CAD. Номера агрегатов не являются артикулами внутренних деталей. Статическая компоновка без подтверждённой кинематики, расчёта нагрузки и ремонтных размеров; применимость по VIN.'
rows=[
 ('upper-rail','Верхняя открытая направляющая','Upper open track','upper-rail',(-.08,.11,0)),
 ('upper-stop','Верхний задний ограничитель','Upper rail stop','upper-rail',(.05,.06,-.10)),
 ('upper-mount','Монтажная пластина верхнего ролика','Upper mounting plate','upper-unit',(.09,-.07,.06)),
 ('upper-arm','Рычаг верхнего ролика','Upper carrier arm','upper-unit',(-.06,-.05,.04)),
 ('upper-support','Опора оси верхнего ролика','Upper axle support','upper-unit',(-.04,-.07,-.025)),
 ('upper-wheel','Верхний направляющий ролик','Upper guide wheel','upper-unit',(-.05,.06,.04)),
 ('upper-hub','Втулка верхнего ролика','Upper wheel hub','upper-unit',(-.05,.09,.04)),
 ('upper-pin','Вертикальная ось верхнего ролика','Upper vertical axle','upper-unit',(-.05,.13,.04)),
 ('upper-washer','Упорная шайба верхнего ролика','Upper thrust washer','upper-unit',(-.05,-.10,.04)),
 ('lower-rail','Нижняя открытая направляющая','Lower open track','lower-rail',(-.07,-.10,0)),
 ('lower-stop','Нижний эластомерный ограничитель','Lower rail buffer','lower-rail',(-.03,-.06,-.10)),
 ('lower-base','Пластина нижней опоры с отверстиями','Lower mounting plate','lower-unit',(.08,.07,.055)),
 ('lower-arm','Формованный рычаг нижней опоры','Lower support arm','lower-unit',(.04,.08,.015)),
 ('lower-carrier','Каретка нижнего ролика','Lower carrier','lower-unit',(.075,.04,-.025)),
 ('lower-wheel','Несущий нижний ролик','Lower load wheel','lower-unit',(-.07,-.08,-.04)),
 ('lower-hub','Втулка нижнего ролика','Lower load hub','lower-unit',(-.085,-.08,-.04)),
 ('lower-pin','Ось нижнего несущего ролика','Lower load axle','lower-unit',(.11,-.08,-.04)),
 ('lower-washer','Упорная шайба нижнего ролика','Lower thrust washer','lower-unit',(.15,-.08,-.04)),
 ('lower-guide-wheel','Боковой нижний направляющий ролик','Lower lateral guide wheel','lower-unit',(-.09,.09,.04)),
 ('lower-guide-pin','Вертикальная ось бокового ролика','Lower lateral guide axle','lower-unit',(-.08,.14,.04)),
 ('lower-guide-support','Опора оси бокового нижнего ролика','Lower lateral guide bracket','lower-unit',(.05,-.12,.04))]
def pid(n):return 'body.structure.slide_ul_'+n.replace('-','_')
def p(o):return json.loads(o.read_text())
data=p(P/'body_slide_ul_positions.json');pos=data['assets'];rp=P/'parts.json';reg=p(rp);new=[];groups=[]
def part(n,title,en,ref):
 asset='public/parts/raum-5efe/body-slide-ul-'+n+'.glb';assert (P.parent.parent/asset).exists()
 new.append(dict(id=pid(n),nameRu=title,nameEn=en,asset=asset,variant='Toyota Raum EXZ10 1999–2002 2WD; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres, local centre, common body datum',sources=src,geometryCertainty=cert,minimumTriangles=48))
for n,title,en in [('upper-bolt','Болт верхней опоры сдвижной двери','Upper mounting bolt'),('lower-bolt','Болт нижней опоры сдвижной двери','Lower mounting bolt')]:part(n,title,en,'Типовой крепёж, оценочная форма')
for side,sg,ru in [('rh',1,'правой'),('lh',-1,'левой')]:
 for key,title,en,g,ex in rows:
  ref=('68310-46011' if sg>0 else '68320-46011') if g=='upper-unit' else ('68350-46010' if sg>0 else '68360-46010') if g=='lower-unit' else 'Направляющая в проёме, учебная реконструкция'
  if key=='lower-base':ref='68029-46020' if sg>0 else '68039-46020'
  if key=='upper-stop':ref='68317 (варианты; геометрия оценочная)'
  if g.endswith('-unit') and key!='lower-base':ref+=' (состав узла, не отдельный номер)'
  part(key+'-'+side,title+' '+ru+' двери',en+' '+side.upper(),ref)
 for g,title in [('upper-rail','Верхний рельс и ограничитель'),('upper-unit','Верхняя опора, ролик и ось'),('lower-rail','Нижний рельс и буфер'),('lower-unit','Нижняя опора, каретка и ролики'),('fasteners','Болты верхней и нижней опор')]:
  gr=dict(id=side+'-'+g,title=title+' '+ru+' двери',instances=[])
  for key,_,__,gg,ex in rows:
   if gg==g:
    n=key+'-'+side;gr['instances'].append(dict(id=n,partId=pid(n),position=pos[n],rotation=[0,0,0],explode=[sg*ex[0],ex[1],ex[2]]))
  if g=='fasteners':
   for n,samples,ex in [('upper-bolt',data['datum'][side]['upperHoles'],[-sg*.15,.11,0]),('lower-bolt',data['datum'][side]['lowerHoles'],[-sg*.15,-.1,0])]:
    for j,x in enumerate(samples):gr['instances'].append(dict(id=f'{n}-{side}-{j}',partId=pid(n),position=[v*.001 for v in x],rotation=[0,0 if sg>0 else math.pi,0],explode=ex))
  groups.append(gr)
reg['parts']=[r for r in reg['parts'] if not r['id'].startswith('body.structure.slide_ul_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
vp=P/'vehicle_layouts.json';vd=p(vp);car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems')
existing={i['id']:i for g in car['groups'] for i in g['instances']};canonical={}
for side in ('rh','lh'):
 gr=dict(id=side+'-context',title='Существующий проём кузова и дверь ('+('правая' if side=='rh' else 'левая')+' сторона)',instances=[])
 for pref,k in [('body-side/roof-rail-','roof-rail'),('body-side/rocker-','rocker'),('body-rear-slide-doors/window-frame-','window-frame'),('body-rear-slide-doors/inner-','inner-door')]:
  old=existing[pref+side];n='existing-'+k+'-'+side;canonical[n]=old['id'];gr['instances'].append({k:old[k] for k in ['partId','position','rotation','explode']}|{'id':n})
 groups.append(gr)
def local(id,title,pick,dir,subtitle='Верхние и нижние направляющие · каретки · ролики · оси · крепёж'):
 gg=copy.deepcopy([g for g in groups if pick(g['id'])])
 return dict(id=id,title=title,subtitle=subtitle,group='structure',description=cert,sources=src,direction=dir,groups=gg,initialVisible=[i['id'] for g in gg for i in g['instances'] if not i['id'].startswith('existing-')])
a=local('body_slide_ul','Верхние и нижние ролики сдвижных дверей Toyota Raum EXZ10',lambda g:True,[1.65,.52,.8]);r=local('body_slide_ul_rh','Верхние и нижние ролики правой сдвижной двери Toyota Raum EXZ10',lambda g:g.startswith('rh-'),[1.65,.28,.5]);l=local('body_slide_ul_lh','Верхние и нижние ролики левой сдвижной двери Toyota Raum EXZ10',lambda g:g.startswith('lh-'),[-1.65,.28,.5])
details=[]
for side,sg,ru in [('rh',1,'правой'),('lh',-1,'левой')]:
 for key,tag in [('upper','Верхняя опора'),('lower','Нижняя опора')]:
  details.append(local('body_slide_'+key+'_'+side,tag+' '+ru+' сдвижной двери Toyota Raum EXZ10',lambda g:g==side+'-'+key+'-unit',[sg*1.25,.8,.85],'Монтажная пластина · рычаг · ролики · отдельные втулки и оси'))
ap=P/'assemblies.json';ad=p(ap);ids={x['id'] for x in (a,r,l,*details)};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,r,l,*details];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-slide-ul'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[g for g in car['sections'] if not g['id'].startswith(prefix+'-')];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
for side,sg,sub in [('rh',1,r),('lh',-1,l)]:
 sec=dict(id=prefix+'-'+side,title=sub['title'],sourceAssembly=sub['id'],groupIds=[],sharedInstanceIds=[v for k,v in canonical.items() if k.endswith('-'+side)]);car['sections'].append(sec)
 for g in sub['groups']:
  if g['id'].endswith('-context'):continue
  q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in g['instances']:
   uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':sub['id'],'sourceInstanceId':i['id'],'sectionExplode':[sg*.15,0,0]});car['initialVisible'].append(uid)
  car['groups'].append(q)
for k,v in canonical.items():car['physicalAliases'][prefix+'/'+k]=v
car['sources']=list(dict.fromkeys(car['sources']+src))
if ' · верхние и нижние ролики' not in car['subtitle']:car['subtitle']+=' · верхние и нижние ролики'
car['description']=car['description'].replace('верхние и нижние ролики, стеклоподъёмники сдвижных дверей','стекло и стеклоподъёмники сдвижных дверей')
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,r,l,*details,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
