"""Register separately selectable regulator parts and canonical door aliases."""
import json,copy
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=141','https://xparts.kbsr.co.jp/chassis/EXZ10/rear-door-window-regulator-hinge-05-1997-9705']
cert='Оригинальная учебная реконструкция заднего стеклоподъёмника EXZ10. Руководство (стр. 141) показывает одну вертикальную направляющую, центральную опору стекла и отдельный электродвигатель. Профиль, крепёж, габариты, каретка, корпус привода и расположение деталей оценочные. Тип внутренней передачи, реальный ход, электрическая схема и монтажные размеры не подтверждены; это статическая визуальная сборка, не заводская CAD. Применимость уточнять по VIN.'
data=json.loads((P/'body_slide_regulator_positions.json').read_text());pos=data['assets']
def pid(n):return 'body.structure.slide_regulator_'+n.replace('-','_')
rows=[
('guide','Одинарная вертикальная С-образная направляющая','Single upright C guide','guide',(.1,.08,0)),
('carrier','Переходная каретка стекла с проушиной','Offset glass carrier','guide',(-.075,.11,.035)),
('mount-1','Верхняя опора направляющей','Upper guide mount','guide',(-.075,.065,.04)),
('mount-2','Нижняя опора направляющей','Lower guide mount','guide',(-.09,-.055,.02)),
('mount-3','Средняя опора направляющей','Intermediate guide mount','guide',(-.075,-.045,-.04)),
('motor-case','Литой корпус редуктора','Reduction housing','motor',(-.09,-.065,-.10)),
('motor-output-bearing','Опорная втулка выхода редуктора','Output bearing sleeve','motor',(.09,.035,-.075)),
('motor-output-stub','Выходная ось редуктора','Output shaft stub','motor',(.15,.045,-.06)),
('motor-cover','Отдельная крышка корпуса редуктора','Separate gear housing cover','motor',(-.15,-.06,-.04)),
('motor-can','Стальной корпус электродвигателя','Stamped motor can','motor',(-.04,-.15,-.08)),
('motor-endcap','Торцевая крышка электродвигателя','Motor end cap','motor',(-.04,-.19,-.08)),
('motor-connector','Корпус разъёма двигателя','Motor connector shell','motor',(-.08,-.18,.025)),
('motor-lead','Гибкий провод электродвигателя','Motor pigtail','motor',(-.12,-.18,.08)),
('motor-mount','Опора электродвигателя','Motor support','guide',(-.07,-.035,-.07))]
rp=P/'parts.json';reg=json.loads(rp.read_text());new=[];groups={}
def group(side,g):
 return groups.setdefault(side+'-'+g,dict(id=side+'-'+g,title=({'guide':'Вертикальная направляющая, каретка и опоры','motor':'Электродвигатель и корпус редуктора','hardware':'Ролик, ось, ограничители, крепёж','context':'Существующее стекло, башмак и дверные панели'}[g]+' '+('правой' if side=='rh' else 'левой')+' двери'),instances=[]))
def part(n,ru,en,ref):
 asset='public/parts/raum-5efe/body-slide-reg-'+n+'.glb';assert (P.parent.parent/asset).exists(),n
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant='Toyota Raum EXZ10 1999–2002 2WD; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=24))
for side,s,ru in [('rh',1,'правой'),('lh',-1,'левой')]:
 for key,title,en,g,ex in rows:
  n=key+'-'+side;ref=('69803-46010 / 69830-46010' if s>0 else '69804-46010 / 69840-46010')+' (состав узла, реконструкция)'
  part(n,title+' '+ru+' сдвижной двери',en+' '+side.upper(),ref)
  group(side,g)['instances'].append(dict(id=n,partId=pid(n),position=pos[n],rotation=[0,0,0],explode=[s*ex[0],ex[1],ex[2]]))
for n,ru,en,ref in [('roller','Направляющий ролик каретки','Guide carriage roller','Состав регулятора (реконструкция)'),('pin','Ось ролика каретки','Guide roller pin','69868-46010 (каталог; форма оценочная)'),('stop','Эластичный ограничитель направляющей','Elastomer guide stop','Состав регулятора (реконструкция)'),('bolt','Болт крепления стеклоподъёмника','Regulator mounting bolt','Крепёж (оценочная форма)'),('washer','Шайба крепления стеклоподъёмника','Regulator mounting washer','Крепёж (оценочная форма)'),('nut','Гайка крепления стеклоподъёмника','Regulator mounting nut','Крепёж (оценочная форма)')]:part(n,ru,en,ref)
for x in data['shared']:group(x['side'],'hardware')['instances'].append(dict(id=x['id'],partId=pid(x['name']),position=x['p'],rotation=x['rot'],explode=x['ex']))
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.slide_regulator_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']};canonical={}
for side in ('rh','lh'):
 for source,key in [('body-rear-slide-doors','outer'),('body-rear-slide-doors','inner'),('body-rear-slide-doors','belt-reinf'),('body-rear-slide-doors','front-guide'),('body-rear-slide-doors','rear-guide'),('body-slide-glass','moving'),('body-slide-glass','shoe'),('body-slide-glass','shoe-pad')]:
  id=source+'/'+key+'-'+side+('-2' if key in ('shoe','shoe-pad') else '');i=existing[id];name='existing-'+key+'-'+side;canonical[name]=id
  group(side,'context')['instances'].append(dict(id=name,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
def local(id,title,pick,direction):
 gg=copy.deepcopy([g for g in groups.values() if pick(g['id'])])
 return dict(id=id,title=title,subtitle='Одинарная направляющая · каретка · электродвигатель · крепления',group='structure',description=cert,sources=src,direction=direction,groups=gg,initialVisible=[i['id'] for g in gg for i in g['instances'] if not i['id'].startswith('existing-') or any(k in i['id'] for k in ('moving','shoe'))])
a=local('body_slide_regulator','Стеклоподъёмники сдвижных дверей Toyota Raum EXZ10',lambda g:True,[1.5,.5,.8])
r=local('body_slide_regulator_rh','Стеклоподъёмник правой сдвижной двери Toyota Raum EXZ10',lambda g:g.startswith('rh-'),[-1.5,.35,.55]);l=local('body_slide_regulator_lh','Стеклоподъёмник левой сдвижной двери Toyota Raum EXZ10',lambda g:g.startswith('lh-'),[1.5,.35,.55])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ids={x['id'] for x in [a,r,l]};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,r,l];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-slide-reg';car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[g for g in car['sections'] if not g['id'].startswith(prefix+'-')];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
for sub,side,s in [(r,'rh',1),(l,'lh',-1)]:
 sec=dict(id=prefix+'-'+side,title=sub['title'],sourceAssembly=sub['id'],groupIds=[],sharedInstanceIds=[v for k,v in canonical.items() if k.endswith('-'+side)]);car['sections'].append(sec)
 for g in sub['groups']:
  if g['id'].endswith('-context'):continue
  q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in g['instances']:
   uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':sub['id'],'sourceInstanceId':i['id'],'sectionExplode':[s*.16,.08,0]});car['initialVisible'].append(uid)
  car['groups'].append(q)
for k,v in canonical.items():car['physicalAliases'][prefix+'/'+k]=v
car['sources']=list(dict.fromkeys(car['sources']+src))
if ' · стеклоподъёмники сдвижных дверей' not in car['subtitle']:car['subtitle']+=' · стеклоподъёмники сдвижных дверей'
car['description']=car['description'].replace('стеклоподъёмники сдвижных дверей, ','')
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,r,l,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
