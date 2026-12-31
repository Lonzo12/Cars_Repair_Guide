"""Register EXZ10 centre rail details with canonical quarter and door contexts."""
import json,copy,math
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/rear-door-window-regulator-hinge-05-1997-9705','https://www.drom.ru/reviews/toyota/raum/37879/','https://www.carjunction.com/car-detail/toyota-raum-2000-57229.html']
cert='Оригинальная учебная реконструкция центральной направляющей сдвижной двери EXZ10 по каталогу и фотографиям. Контур, профиль, зазоры, размеры, крепёж и положение осей оценочные, не заводская CAD. Агрегатные номера каталога не являются номерами внутренних деталей. Статическая компоновка без проверенной кинематики, расчёта нагрузок и ремонтных размеров; применимость уточнять по VIN.'
rows=[
 ('channel','Центральный рельс с открытым профилем','Open centre rail','rail',(.10,0,-.04)),
 ('protector','Защитная накладка центрального рельса','Rail protector','rail',(.12,.065,0)),
 ('buffer','Задний эластомерный буфер рельса','Rail end buffer','rail',(.09,0,-.13)),
 ('mount','Монтажная пластина центрального шарнира','Centre hinge mounting plate','hinge',(-.11,-.04,.10)),
 ('arm','Формованный рычаг центрального шарнира','Offset centre hinge arm','hinge',(-.07,.08,.04)),
 ('carrier','Каретка центрального шарнира','Centre hinge carrier','hinge',(.04,-.08,0)),
 ('load-wheel','Полимерное колесо несущего ролика','Load roller tread','rollers',(-.10,.10,-.04)),
 ('load-hub','Втулка несущего ролика','Load roller hub','rollers',(-.075,.10,-.04)),
 ('load-pin','Ось несущего ролика','Load roller shaft','rollers',(.09,.10,-.04)),
 ('load-washer','Упорная шайба несущего ролика','Load roller washer','rollers',(.13,.10,-.04)),
 ('guide-wheel','Боковой направляющий ролик','Guide roller tread','rollers',(-.09,.09,.06)),
 ('guide-pin','Вертикальная ось направляющего ролика','Guide roller pin','rollers',(-.05,.14,.06)),
 ('guide-support','Пластина опоры направляющего ролика','Guide roller support','rollers',(.02,-.09,.06))]
def pid(n):return 'body.structure.slide_rail_'+n.replace('-','_')
def p(o):return json.loads(o.read_text())
data=p(P/'body_slide_rail_positions.json');pos=data['assets'];rp=P/'parts.json';reg=p(rp);new=[];groups=[]
def part(n,title,en,ref):
 asset='public/parts/raum-5efe/body-slide-rail-'+n+'.glb';assert (P.parent.parent/asset).exists()
 new.append(dict(id=pid(n),nameRu=title,nameEn=en,asset=asset,variant='Toyota Raum EXZ10 1999–2002 2WD; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres, local centre, common body datum',sources=src,geometryCertainty=cert,minimumTriangles=48))
for n,title,en in [('protector-screw','Винт защитной накладки центрального рельса','Centre rail protector screw'),('hinge-bolt','Болт центрального шарнира сдвижной двери','Centre hinge mounting bolt')]:part(n,title,en,'Типовой крепёж, оценочная форма')
for side,sg,ru in [('rh',1,'правой'),('lh',-1,'левой')]:
 for key,title,en,g,ex in rows:
  ref={'channel':'68303-46010' if sg>0 else '68304-46010','protector':'67857-46010' if sg>0 else '67858-46010','buffer':'Состав центрального рельса, учебная реконструкция'}.get(key,('68380-46010' if sg>0 else '68390-46010')+' (состав узла, не отдельный номер)')
  part(key+'-'+side,title+' '+ru+' двери',en+' '+side.upper(),ref)
 for g,title in [('rail','Центральная направляющая и защитная накладка'),('hinge','Кронштейн, рычаг и каретка'),('rollers','Несущий и направляющий ролики'),('fasteners','Крепёж рельса и шарнира')]:
  gr=dict(id=side+'-'+g,title=title+' '+ru+' двери',instances=[])
  for key,_,__,gg,ex in rows:
   if gg==g:
    n=key+'-'+side;gr['instances'].append(dict(id=n,partId=pid(n),position=pos[n],rotation=[0,0,0],explode=[sg*ex[0],ex[1],ex[2]]))
  if g=='fasteners':
   for n,samples,ex in [('protector-screw',data['datum'][side]['holeSamples'],[sg*.14,.11,0]),('hinge-bolt',data['datum'][side]['boltSamples'],[-sg*.12,0,.10])]:
    for j,x in enumerate(samples):
     gr['instances'].append(dict(id=f'{n}-{side}-{j}',partId=pid(n),position=[v*.001 for v in x],rotation=[0,0 if sg>0 else math.pi,0],explode=ex))
  groups.append(gr)
reg['parts']=[r for r in reg['parts'] if not r['id'].startswith('body.structure.slide_rail_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
vp=P/'vehicle_layouts.json';vd=p(vp);car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems')
existing={i['id']:i for g in car['groups'] for i in g['instances']};canonical={}
for side in ('rh','lh'):
 gr=dict(id=side+'-context',title='Существующий кузов, дверь и кронштейн ('+('правая' if side=='rh' else 'левая')+' сторона)',instances=[])
 for pref,k in [('body-quarter/panel-','quarter'),('body-rear-slide-doors/outer-','door-outer'),('body-rear-slide-doors/inner-','door-inner'),('body-rear-slide-doors/bracket-','door-bracket')]:
  old=existing[pref+side];n='existing-'+k+'-'+side;canonical[n]=old['id'];gr['instances'].append({k:old[k] for k in ['partId','position','rotation','explode']}|{'id':n})
 groups.append(gr)
def local(id,title,pick,dir):
 gg=copy.deepcopy([g for g in groups if pick(g['id'])])
 return dict(id=id,title=title,subtitle='Открытые рельсы · каретки · ролики · защитные накладки · крепёж',group='structure',description=cert,sources=src,direction=dir,groups=gg,initialVisible=[i['id'] for g in gg for i in g['instances'] if not i['id'].startswith('existing-')])
a=local('body_slide_rails','Центральные рельсы сдвижных дверей Toyota Raum EXZ10',lambda g:True,[1.65,.52,.8]);r=local('body_slide_rail_rh','Центральный рельс правой сдвижной двери Toyota Raum EXZ10',lambda g:g.startswith('rh-'),[1.65,.28,.5]);l=local('body_slide_rail_lh','Центральный рельс левой сдвижной двери Toyota Raum EXZ10',lambda g:g.startswith('lh-'),[-1.65,.28,.5])
rr=local('body_slide_carrier_rh','Каретка правой сдвижной двери Toyota Raum EXZ10',lambda g:g in ('rh-hinge','rh-rollers'),[1.25,.8,.85])
ll=local('body_slide_carrier_lh','Каретка левой сдвижной двери Toyota Raum EXZ10',lambda g:g in ('lh-hinge','lh-rollers'),[-1.25,.8,.85])
for d in (rr,ll):d['subtitle']='Монтажная пластина · рычаг · каретка · отдельные ролики, втулки и оси'
ap=P/'assemblies.json';ad=p(ap);ids={x['id'] for x in (a,r,l,rr,ll)};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,r,l,rr,ll];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-slide-rails'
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
if ' · центральные рельсы' not in car['subtitle']:car['subtitle']+=' · центральные рельсы'
car['description']=car['description'].replace('ролики и стеклоподъёмники сдвижных дверей','верхние и нижние ролики, стеклоподъёмники сдвижных дверей')
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,r,l,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
