"""Register front lower arms, lower ball joints and stabilizer for EXZ10."""
from pathlib import Path
import json,math
from math import pi,sin,cos,atan2,asin
from front_arm_datum import BALL,LINKS,EYES,BAR_CENTRE_Y,BAR_CENTRE_Z,BX,gl,mat,vec,wheel_targets
P=Path(__file__).resolve().parent
K='https://xparts.kbsr.co.jp/chassis/EXZ10/front-axle-arm-steering-knuckle-05-1997-9705'
KD='https://xparts.kbsr.co.jp/catalog/M/c7f/c7f3d7a075b00919031c04f35dcb85d5.png'
KE='https://toyotaepc.com/toyota/raum/JP/front-axle-arm-steering-knuckle?model_dir=146110'
S='https://xparts.kbsr.co.jp/chassis/EXZ10/front-spring-shock-absorber-05-1997-9705'
SD='https://xparts.kbsr.co.jp/catalog/M/3af/3afbb1f2a9a1fcbabe585ca5271f0c25.png'
SE='https://toyotaepc.com/toyota/raum/JP/front-spring-shock-absorber?model_dir=146110'
src=[K,KD,KE,S,SD,SE]
note='Оригинальная учебная реконструкция EXZ10 FF по EPC. Геометрия штамповок, втулок, шаровой опоры, углы, длины, крепёж, положение рычагов и трасса стабилизатора оценочные. Не заводская CAD, не расчёт прочности или кинематики и не руководство ремонта.'
rows=[
('arm-lh','Левый нижний рычаг передней подвески с открытыми втулочными гнёздами','Left front lower control arm stamped body','48069-46010','рычаг в сборе, сайлентблоки выделены учебно'),
('arm-rh','Правый нижний рычаг передней подвески с открытыми втулочными гнёздами','Right front lower control arm stamped body','48068-46010','рычаг в сборе, сайлентблоки выделены учебно'),
('rear-bracket-lh','Левый кронштейн задней опоры нижнего рычага','Left front lower arm rear bracket','48659-46010',''),
('rear-bracket-rh','Правый кронштейн задней опоры нижнего рычага','Right front lower arm rear bracket','48652-46010',''),
('bushing-front','Резинометаллический передний сайлентблок рычага с открытой внутренней втулкой','Front lower arm front bonded bushing',None,'часть рычага в сборе, отдельный OEM не подтверждён'),
('bushing-rear','Резинометаллический задний сайлентблок рычага с открытой внутренней втулкой','Front lower arm rear bonded bushing',None,'часть рычага/кронштейна, отдельный OEM не подтверждён'),
('ball-housing-lh','Левый полый корпус нижней шаровой опоры с монтажным фланцем','Left front lower ball joint hollow flanged housing','43340-19025','OE узел в сборе, разделён учебно'),
('ball-housing-rh','Правый полый корпус нижней шаровой опоры с монтажным фланцем','Right front lower ball joint hollow flanged housing','43330-19085','OE узел в сборе, разделён учебно'),
('ball-stud','Шаровой палец нижней опоры с интегральной сферой, конусом и отверстием под шплинт','Lower ball joint integral spherical stud',None,'представительная внутренняя деталь узлов 43330-19085/43340-19025'),
('ball-boot','Полый пыльник нижней шаровой опоры','Lower ball joint hollow dust boot',None,'представительная деталь узла'),
('ball-boot-large-ring','Большое разрезное кольцо пыльника шаровой','Lower ball joint large boot retaining ring',None,'представительная деталь узла'),
('ball-boot-small-ring','Малое разрезное кольцо пыльника шаровой','Lower ball joint small boot retaining ring',None,'представительная деталь узла'),
('ball-mount-stud','Интегральная монтажная шпилька фланца нижней шаровой','Lower ball joint flange stud',None,'часть опоры; две на сторону по крепежу EPC'),
('ball-mount-bolt','Болт крепления нижней шаровой опоры к рычагу','Lower ball joint mounting bolt','90119-10785',''),
('ball-mount-nut','Гайка крепления нижней шаровой опоры к рычагу','Lower ball joint mounting nut','90179-10211',''),
('ball-castle-nut','Корончатая гайка пальца нижней шаровой','Lower ball joint castellated stud nut','90171-12007',''),
('ball-cotter','Разрезной шплинт корончатой гайки нижней шаровой','Lower ball joint split retaining pin','90468-16022','каталожный клип; форма учебная'),
('arm-pivot-bolt','Болт передней оси нижнего рычага','Front lower control arm pivot bolt','90119-12099',''),
('bracket-bolt','Болт кронштейна задней опоры нижнего рычага','Lower arm rear bracket mounting bolt','90901-19018',''),
('bracket-small-bolt','Малый болт кронштейна рычага','Lower arm bracket small bolt','90119-10647','число и позиция учебные'),
('arm-plug','Заглушка технологического отверстия нижнего рычага/крепления','Lower arm access hole plug','90950-01269','вариант 90950-01453'),
('arm-cover','Крышка малого технологического отверстия рычага','Lower arm access hole cover','90950-01374',''),
('stabilizer-bar','Цельный изогнутый передний стабилизатор поперечной устойчивости с двумя ушами','Front anti-roll bar with integral end eyes','48811-16251','EXZ10 FF'),
('stabilizer-bracket','Металлическая скоба переднего стабилизатора с двумя монтажными отверстиями','Front anti-roll bar bushing saddle bracket','48824-20040',''),
('stabilizer-bush','Разрезная резиновая опорная втулка переднего стабилизатора','Split front anti-roll bar D-bushing','48815-10090',''),
('stabilizer-bracket-bolt','Болт крепления скобы стабилизатора','Front stabilizer bracket mounting bolt','91611-B0822',''),
('stabilizer-link-bolt','Длинный двусторонний резьбовой болт стойки стабилизатора','Front stabilizer vertical threaded link bolt','48819-10010','не шарнирная стойка; резиновые подушки EPC'),
('stabilizer-link-cushion','Отдельная резиновая подушка стойки стабилизатора','Individual front stabilizer link rubber cushion','48817-10020','8 экземпляров на автомобиль'),
('stabilizer-link-retainer','Чашечная шайба подушки стойки стабилизатора','Individual stabilizer cushion retainer','90948-02032','8 экземпляров на автомобиль'),
('stabilizer-link-nut','Гайка стойки переднего стабилизатора','Front stabilizer link nut','94182-10800',''),
]
def pid(n):return 'engine.suspension.front_arm_'+n.replace('-','_')
p=P/'parts.json';m=json.loads(p.read_text());new=[]
# Correct year selection of the previously registered support dust seal:
# EPC shows -22049 from 05/1997 to 05/2002 and -22002 thereafter.
for q in m['parts']:
 if q['id']=='engine.suspension.front_strut_top_dust_seal':
  q['oemReference']='90303-22049';q['variant']='Toyota Raum EXZ10 2WD 2000; EPC 05/1997–05/2002, поздний вариант 90303-22002'
  q['sources']=list(dict.fromkeys(q.get('sources',[])+[SE]))
for n,ru,en,ref,ex in rows:
 asset='public/parts/raum-5efe/front-arm-'+n+'.glb';assert (P.parent.parent/asset).is_file(),asset
 q=dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant='Toyota Raum EXZ10 2WD 2000; '+ex.rstrip('; '),oemReference=ref,dimensionsMm=None,origin='glTF metres Y up; lower arm wheel-end local datum or common engine datum for stabilizer bar',sources=src,geometryCertainty=note)
 if n.endswith(('nut','ring')) or n=='ball-cotter':q['minimumTriangles']=48
 new.append(q)
ids={q['id'] for q in new};m['parts']=[q for q in m['parts'] if q['id'] not in ids]+new;p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
def rnd(v):return [round(x,9) for x in v]
def mm(v):return rnd([x/1000 for x in v])
def add(a,b):return rnd([x+y for x,y in zip(a,b)])
def mul(v,s):return tuple(x*s for x in v)
def matmul(a,b):return [[sum(a[i][k]*b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def euler(R):
 y=asin(max(-1,min(1,R[0][2])))
 if abs(R[0][2])<.9999999:x,z=atan2(-R[1][2],R[2][2]),atan2(-R[0][1],R[0][0])
 else:x,z=atan2(R[2][1],R[1][1]),0
 return rnd([x,y,z])
def assembly(id,title,subtitle,groups,visible,extra='',**kwargs):
 return dict(id=id,title=title,subtitle=subtitle,group='suspension',description=note+' '+extra,direction=[1.2,.95,1.5],sources=src,groups=groups,initialVisible=visible,**kwargs)
def groups_for():
 gs=[];vis=[]
 def group(id,title):
  q=dict(id=id,title=title,instances=[]);gs.append(q);return q['instances']
 def put(g,id,n,pos=(0,0,0),ex=(0,0,0),rot=(0,0,0),visible=True):
  part=n if n.startswith('engine.') else pid(n)
  q=dict(id=id,partId=part,position=mm(pos),rotation=rnd(rot),explode=mm(ex));g.append(q)
  if visible:vis.append(id)
 return gs,vis,group,put
def one(side):
 gs,vis,group,put=groups_for();sg=1 if side=='rh' else -1
 def at(g,id,n,pos=(0,0,0),ex=(0,0,0),rot=(0,0,0),visible=True):put(g,id,n,gl(pos),gl(ex),rot,visible)
 g=group('arm','Штампованный рычаг, сайлентблоки и передний болт')
 at(g,'arm','arm-'+side,ex=(0,0,-55))
 at(g,'front-bushing','bushing-front',(-235,-sg*65,-84),(-60,-sg*70,-50),(-pi/2,0,0))
 at(g,'rear-bushing','bushing-rear',(-263,sg*100,-84),(-75,sg*40,-55),(0,0,-pi/2))
 at(g,'front-pivot-bolt','arm-pivot-bolt',(-235,-sg*92,-84),(-70,-sg*110,-45),(sg*pi/2,0,0))
 g=group('rear-bracket','Кронштейн заднего сайлентблока и болты')
 at(g,'rear-bracket','rear-bracket-'+side,(-263,sg*100,-84),(-75,sg*70,40))
 for j,k in enumerate((-1,1),1):at(g,f'bracket-bolt-{j}','bracket-bolt',(-263,sg*100+k*36,-110),(-90,sg*(90+k*25),-80),(pi,0,0))
 at(g,'bracket-small-bolt','bracket-small-bolt',(-238,sg*100,-110),(-42,sg*80,-100),(pi,0,0))
 for j,y in enumerate([-42,45],1):at(g,f'arm-plug-{j}','arm-plug',(-166,sg*y,-82),(0,sg*y*.65,45))
 at(g,'arm-cover','arm-cover',(-125,sg*3,-82),(0,45,45))
 g=group('ball-joint','Сферический палец, корпус, пыльник, шпильки и гайки')
 def bp(dx=0,dy=0,dz=0):return (BALL[0]+dx,sg*dy,BALL[2]+dz)
 at(g,'ball-housing','ball-housing-'+side,BALL,(75,0,-75))
 at(g,'ball-stud','ball-stud',BALL,(60,0,80),visible=False)
 at(g,'ball-boot','ball-boot',bp(dz=6),(85,0,27))
 at(g,'boot-large-ring','ball-boot-large-ring',bp(dz=9),(120,0,20))
 at(g,'boot-small-ring','ball-boot-small-ring',bp(dz=25),(130,0,42))
 for j,y in enumerate([-17,17],1):
  at(g,f'ball-mount-stud-{j}','ball-mount-stud',bp(-11.5,y,-6),(120,sg*y*.75,-65))
  at(g,f'ball-mount-nut-{j}','ball-mount-nut',bp(-11.5,y,-22),(135,sg*y*.85,-95))
 at(g,'ball-mount-bolt','ball-mount-bolt',bp(-31.5,0,-22),(75,0,-105),(pi,0,0))
 at(g,'ball-castle-nut','ball-castle-nut',bp(dz=28),(110,0,100))
 at(g,'ball-cotter','ball-cotter',bp(dz=34),(148,25,110))
 g=group('knuckle','Существующий поворотный кулак')
 at(g,'existing-knuckle','engine.suspension.front_hub_knuckle_'+side,ex=(45,0,160))
 return assembly('front_lower_arm_'+side,('Левый' if side=='lh' else 'Правый')+' нижний рычаг и шаровая Toyota Raum','Рычаг · сайлентблоки · нижняя шаровая · кронштейн',gs,vis,'Передний и задний резинометаллические шарниры выделены как физические единицы; их внутренние втулки и резина показаны в одном bonded-GLB. Две шпильки с гайками и один болт фланца на сторону, по количеству крепежа EPC. Кулак переиспользован. Точки крепления к кузову/подрамнику оценочные.')
lh=one('lh');rh=one('rh')
gs,vis,group,put=groups_for()
g=group('bar','Стабилизатор, опорные втулки, скобы и крепёж')
put(g,'bar','stabilizer-bar',ex=(0,-110,-80))
for j,x in enumerate(BX,1):
 # Axis X already in source bushing/bracket asset, GLTF conversion maps
 # its two feet along Z. Both mounts sit on true straight segment.
 pos=(x,BAR_CENTRE_Y,BAR_CENTRE_Z)
 put(g,f'bush-{j}','stabilizer-bush',pos,(0,-35,-100))
 put(g,f'bracket-{j}','stabilizer-bracket',pos,(0,100,-65))
 for k,zdir in enumerate((-26,26),1):
  put(g,f'bracket-bolt-{j}-{k}','stabilizer-bracket-bolt',(x,BAR_CENTRE_Y-12,BAR_CENTRE_Z+zdir),(0,-150,zdir*1.7),(pi,0,0))
for side in ('lh','rh'):
 g=group(side+'-link',('Левая' if side=='lh' else 'Правая')+' резинометаллическая стойка стабилизатора')
 x,y,z=LINKS[side];_,ey,_=EYES[side];s=-1 if side=='lh' else 1
 put(g,side+'-link','stabilizer-link-bolt',(x,(y+ey)/2,z),(s*70,0,50))
 for j,h in enumerate([y-8,y+8,ey-8,ey+8],1):
  put(g,f'{side}-cushion-{j}','stabilizer-link-cushion',(x,h,z),(s*100,(-1 if j in (1,3) else 1)*20,35))
 for j,h in enumerate([y-15,y+15,ey-15,ey+15],1):
  put(g,f'{side}-retainer-{j}','stabilizer-link-retainer',(x,h,z),(s*130,(-1 if j in (1,3) else 1)*32,50),(pi if j in (1,3) else 0,0,0))
 for j,h in enumerate([y-19,ey+19],1):put(g,f'{side}-nut-{j}','stabilizer-link-nut',(x,h,z),(s*160,(-1 if j==1 else 1)*65,70))
stab=assembly('front_stabilizer','Передний стабилизатор Toyota Raum EXZ10','Штанга · втулки · скобы · две резиновые стойки',gs,vis,'Штанга проходит по приблизительной линии под двигателем. Восемь резиновых подушек, восемь чашечных шайб, две стойки-болта и две опорные втулки по EPC. Показаны резиновые стойки, не шарнирные тяги. Отверстия ушей совмещены с оценочными точками рычагов.')
tp=P/'transmission_layouts.json';td=json.loads(tp.read_text());old=wheel_targets()
groups=[];sections=[];vis=[]
for side,a in [('lh',lh),('rh',rh)]:
 kn=old[side];B=mat(kn['rotation']);off=kn['position']
 sec=dict(id=side,title=('Левый нижний рычаг' if side=='lh' else 'Правый нижний рычаг'),sourceAssembly=a['id'],groupIds=[]);sections.append(sec)
 for g in a['groups']:
  q=dict(id=side+'__'+g['id'],title=g['title'],instances=[])
  for i in g['instances']:
   uid=side+'/'+i['id'];j={**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'position':add(off,vec(B,i['position'])),'rotation':euler(matmul(B,mat(i['rotation']))),'explode':add(vec(B,i['explode']),[-.1 if side=='lh' else .1,-.04,0]),'sectionExplode':[-.18 if side=='lh' else .18,-.12,0]}
   if i['id']=='existing-knuckle':j['position']=kn['position'];j['rotation']=kn['rotation']
   q['instances'].append(j)
   if i['id'] in a['initialVisible']:vis.append(uid)
  groups.append(q);sec['groupIds'].append(q['id'])
sec=dict(id='stabilizer',title='Передний стабилизатор и резиновые стойки',sourceAssembly=stab['id'],groupIds=[]);sections.append(sec)
for g in stab['groups']:
 q=dict(id='stab__'+g['id'],title=g['title'],instances=[])
 for i in g['instances']:
  uid='stab/'+i['id'];j={**i,'id':uid,'sourceAssembly':stab['id'],'sourceInstanceId':i['id'],'sectionExplode':[0,-.25,-.09]};q['instances'].append(j)
  if i['id'] in stab['initialVisible']:vis.append(uid)
 groups.append(q);sec['groupIds'].append(q['id'])
pair=assembly('front_lower_suspension','Нижняя передняя подвеска EXZ10 — общая компоновка','Два рычага · две шаровые · стабилизатор · сайлентблоки',groups,vis,'Шаровые ориентированы по прежним кулакам; стабилизатор соединён с условными отверстиями рычагов. Подрамник и фактические точки крепления пока не созданы; не измеренная кинематика.',sections=sections,physicalAliases={})
td['assemblies']=[a for a in td['assemblies'] if a['id'] not in (lh['id'],rh['id'],stab['id'],pair['id'])]+[lh,rh,stab,pair];tp.write_text(json.dumps(td,ensure_ascii=False,separators=(',',':'))+'\n')
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());v=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems')
v['groups']=[g for g in v['groups'] if not g['id'].startswith('frontarms-')];v['sections']=[s for s in v['sections'] if not s['id'].startswith('frontarms-')];v['initialVisible']=[i for i in v['initialVisible'] if not i.startswith('frontarms/')];v['physicalAliases']={k:q for k,q in v['physicalAliases'].items() if not k.startswith('frontarms/')}
oc={i['id']:i for g in v['groups'] for i in g['instances']}
for sec in pair['sections']:
 side=sec['id'];ng=['frontarms-'+x for x in sec['groupIds'] if not x.endswith('__knuckle')]
 ns={**sec,'id':'frontarms-'+side,'groupIds':ng}
 if side in ('lh','rh'):ns['sharedInstanceIds']=['wheelends/'+side+'/knuckle']
 v['sections'].append(ns)
for g in pair['groups']:
 q=dict(id='frontarms-'+g['id'],title=g['title'],instances=[])
 for i in g['instances']:
  uid='frontarms/'+i['id']
  if i['sourceInstanceId']=='existing-knuckle':
   target='wheelends/'+i['id'].split('/')[0]+'/knuckle'
   assert oc[target]['position']==i['position'] and oc[target]['rotation']==i['rotation'] and oc[target]['partId']==i['partId']
   v['physicalAliases'][uid]=target;continue
  sign=-1 if i['id'].startswith('lh/') else 1 if i['id'].startswith('rh/') else 0
  j={**i,'id':uid,'explode':add(mul(i['explode'],.55),[sign*.30,-.18,-.12]),'sectionExplode':[sign*.34,-.20,-.12]}
  q['instances'].append(j)
  if i['id'] in pair['initialVisible']:v['initialVisible'].append(uid)
 if q['instances']:v['groups'].append(q)
v['subtitle']='Двигатель · АКПП · передняя подвеска и тормоза · выпуск · топливо'
v['description']=v['description'].replace('рычаги и стабилизатор подвески','подрамник и задняя подвеска').replace('верхние опоры условно обозначают предполагаемые точки кузова.','верхние опоры условно обозначают предполагаемые точки кузова. Добавлены нижние рычаги, шаровые, сайлентблоки и стабилизатор с резиновыми стойками; точки крепления подрамника оценочные.')
v['sources']=list(dict.fromkeys(v['sources']+src));vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for a in (lh,rh,stab,pair,v):
 ii=[i for g in a['groups'] for i in g['instances']];print(a['id'],len(ii),len({i['partId'] for i in ii}),'overview',len(a['initialVisible']),'sections',len(a.get('sections',{})),'aliases',len(a.get('physicalAliases',{})))
print('NEW_MODELS',len(new))
