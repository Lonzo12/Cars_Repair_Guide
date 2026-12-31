"""EXZ10 bonnet hinges and latch exploded educational subcomponents."""
import json,math,copy
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/hood-lock-hinge-05-1997-9705','https://xparts.kbsr.co.jp/catalog/M/1fd/1fd75a7ad71f7ae7415164d72356f200.png']
cert='Оригинальная учебная реконструкция по каталожной схеме EXZ10. Геометрия, количество и размеры внутренних компонентов оценочные; не заводская CAD, не функциональная проверка замка. Точную применяемость вариантов проверять по номеру кузова.'
rows=[]
for side,ru,oem in [('rh','Правой','53410-46010'),('lh','Левой','53420-46010')]:
 rows.extend([('lower-'+side,'Нижний кронштейн '+ru.lower()+' петли капота','Lower bonnet hinge leaf '+side.upper(),oem+' (состав)','hinges'),('upper-'+side,'Верхний рычаг '+ru.lower()+' петли капота','Upper bonnet hinge leaf '+side.upper(),oem+' (состав)','hinges')])
rows += [
 ('hinge-pin','Шарнирная ось петли капота','Bonnet hinge pivot pin','53410/53420 (состав)','hinges'),
 ('hinge-bush','Втулка шарнира петли капота','Bonnet hinge bushing','53410/53420 (состав)','hinges'),
 ('hinge-pad','Регулировочная шайба петли капота, условный тип A','Bonnet hinge pad type A','53497 (вариант)','hardware'),
 ('upper-bolt','Болт крепления капота к петле','Hood-to-hinge bolt','90105-08087','hardware'),
 ('lower-bolt','Болт крепления петли к кузову','Hinge-to-body bolt','90119-08716','hardware'),
 ('latch-base','Штампованная монтажная пластина замка капота','Bonnet latch base plate','53510-16260 (состав)','latch'),
 ('latch-cage','Боковые стойки корпуса замка капота','Bonnet latch cage','53510-16260 (состав)','latch'),
 ('latch-primary','Основная защёлка замка капота','Primary bonnet latch pawl','53510-16260 (состав)','latch'),
 ('latch-secondary','Предохранительная защёлка капота','Secondary safety hook','53510-16260 (состав)','latch'),
 ('latch-release-lever','Рычаг освобождения замка капота','Bonnet latch release lever','53510-16260 (состав)','latch'),
 ('latch-pin','Ось рычага замка капота','Bonnet latch pivot pin','53510-16260 (состав)','latch'),
 ('latch-side-pin','Короткая ось боковой защёлки замка капота','Bonnet latch short side pivot','53510-16260 (состав)','latch'),
 ('spring-one','Первая возвратная пружина замка капота','Bonnet latch tension spring','90506-09055','springs'),
 ('spring-two','Вторая возвратная пружина замка капота','Bonnet latch tension spring','90506-12067','springs'),
 ('spring-three','Третья возвратная пружина замка капота','Bonnet latch tension spring','90506-20066','springs'),
 ('striker','Ответная скоба с площадкой капота','Hood striker loop (illustrative subcomponent)','53301-46010 (состав)','latch'),
 ('latch-bolt','Болт крепления замка капота','Bonnet latch attachment bolt','90119-06246 / 90119-06423','hardware')]
def pid(n):return 'body.structure.hinge_'+n.replace('-','_')
pos=json.loads((P/'body_hinge_positions.json').read_text());assert set(pos)=={n for n,*_ in rows}
rp=P/'parts.json';reg=json.loads(rp.read_text());new=[]
for n,ru,en,oem,g in rows:
 asset='public/parts/raum-5efe/body-hinge-'+n+'.glb';assert (P.parent.parent/asset).is_file()
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant='Toyota Raum EXZ10 2000 2WD; учебная реконструкция',oemReference=oem,dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=48))
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.hinge_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={i:dict(id=i,title=t,instances=[]) for i,t in [('hinges','Правая и левая петли капота'),('latch','Корпус и защёлки замка, ответная скоба'),('springs','Три отдельные пружины'),('hardware','Оси, втулки и крепёж'),('existing','Существующий капот и монтажные опоры')]}
visible=[];whole_visible=[]
def put(g,id,n,p,rot=(0,0,0),ex=(0,.12,0),whole=True,vis=True):
 groups[g]['instances'].append(dict(id=id,partId=pid(n),position=[round(x,9) for x in p],rotation=[round(x,9) for x in rot],explode=list(ex)))
 if vis:visible.append(id)
 if whole:whole_visible.append(id)
for n,_,__,___,g in rows:
 if n in ('hinge-pin','hinge-bush','hinge-pad','upper-bolt','lower-bolt','latch-pin','latch-side-pin','latch-bolt'):continue
 exp=(0,.13,.03) if n.startswith('upper-') else (0,-.10,-.04) if n.startswith('lower-') else ((.07 if n=='latch-secondary' else -.06 if n=='latch-release-lever' else 0),.09,.06)
 if n=='striker':exp=(0,.14,0)
 if n.startswith('spring'):exp=(.10 if n=='spring-two' else -.10,.04,.07)
 put(g,n,n,pos[n],ex=exp)
def mm(p):return tuple(x/1000 for x in p)
CX=-103.45
for side,sg in [('rh',1),('lh',-1)]:
 x=CX+sg*630
 put('hinges','hinge-pin-'+side,'hinge-pin',mm((x,565,-105)),ex=(sg*.10,0,0))
 put('hinges','hinge-bush-'+side,'hinge-bush',mm((x,565,-105)),ex=(sg*.07,.06,0))
 for j,dx in enumerate((-14,14),1):
  put('hardware',f'pad-{side}-{j}','hinge-pad',mm((x+(-22 if j==1 else 22),448.6,-305)),ex=(sg*.08,-.09,-.04))
  put('hardware',f'upper-bolt-{side}-{j}','upper-bolt',mm((x+dx,582,-80)),(math.pi,0,0),(sg*.06,-.12,.03))
  put('hardware',f'lower-bolt-{side}-{j}','lower-bolt',mm((x+(-22 if j==1 else 22),452.6,-305)),ex=(sg*.05,.10,-.03))
for j,(y,z) in enumerate([(420,454),(428,484),(416,488)],1):
 put('latch','latch-pin-'+str(j),'latch-pin' if j==1 else 'latch-side-pin',mm((0 if j==1 else 14 if j==2 else -14,y,z)),ex=(.12 if j<3 else -.12,0,0))
for j,(x,z) in enumerate([(-40,470),(40,470),(0,500)],1):
 put('hardware','latch-bolt-'+str(j),'latch-bolt',mm((x,411,z)),ex=(0,.13,0))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(x for x in vd['assemblies'] if x['id']=='vehicle_systems');old={i['id']:i for g in car['groups'] for i in g['instances']}
canonical=['body-hood/panel','body-front/hood-lock-mount','body-front/radiator-upper-support','body-front/apron-main-lh','body-front/apron-main-rh']
for k in canonical:
 q={j:copy.deepcopy(v) for j,v in old[k].items() if j in ('partId','position','rotation','explode')};q['id']='existing-'+k.replace('/','-');groups['existing']['instances'].append(q)
 if k!='body-hood/panel':visible.append(q['id'])
a=dict(id='body_hood_hinges_latch',title='Петли и замок капота Toyota Raum EXZ10',subtitle='Две петли · оси и втулки · защёлки · пружины · крепёж',group='structure',description=cert+' Капот можно включить для просмотра соединений; трос, салонная ручка и упор капота добавляются отдельно.',sources=src,direction=[1.25,.85,1.5],groups=list(groups.values()),initialVisible=visible)
# Bounded standalone views let the user inspect one small mechanism at
# a time while preserving the exact world transforms of the car.
def local(id,title,subtitle,pick,direction):
 gg=[]
 for g in groups.values():
  ii=[copy.deepcopy(i) for i in g['instances'] if pick(i['id'])]
  if ii:gg.append(dict(id=g['id'],title=g['title'],instances=ii))
 return dict(id=id,title=title,subtitle=subtitle,group='structure',description=cert,sources=src,direction=direction,groups=gg,initialVisible=[i['id'] for g in gg for i in g['instances']])
latch=local('body_hood_latch_detail','Замок капота Toyota Raum EXZ10 — детали','Корпус · защёлки · оси · пружины · ответная скоба',lambda x:x.startswith(('latch-','spring-')) or x in ('striker','existing-body-front-hood-lock-mount'),[1.2,.9,1.45])
pair=[]
for side,ru in [('rh','Правая'),('lh','Левая')]:
 pair.append(local('body_hood_hinge_'+side,ru+' петля капота Toyota Raum EXZ10 — детали','Монтажные кронштейны · ось · втулка · шайбы · болты',lambda x,side=side:(x.endswith('-'+side) and x.startswith(('upper-','lower-','hinge-'))) or ('-'+side+'-' in x and x.startswith(('pad-','upper-bolt-','lower-bolt-'))),[1.15,.80,1.5]))
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ids={x['id'] for x in [a,latch,*pair]};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,latch,*pair];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-hinge';car['groups']=[q for q in car['groups'] if not q['id'].startswith(prefix+'-')];car['sections']=[q for q in car['sections'] if not q['id'].startswith(prefix+'-')];car['initialVisible']=[x for x in car['initialVisible'] if not x.startswith(prefix+'/')]
sec=dict(id=prefix+'-main',title=a['title'],sourceAssembly=a['id'],groupIds=[],sharedInstanceIds=canonical);car['sections'].append(sec)
for g in groups.values():
 if g['id']=='existing':continue
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':[0,.15,.11]});car['initialVisible'].append(uid)
 car['groups'].append(q)
car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
for k in canonical:car['physicalAliases'][prefix+'/existing-'+k.replace('/','-')]=k
car['sources']=list(dict.fromkeys(car['sources']+src))
if ' · петли и замок капота' not in car['subtitle']:car['subtitle']+=' · петли и замок капота'
car['description']=car['description'].replace('капот и передние крылья созданы','капот, передние крылья, петли и замок созданы')
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
