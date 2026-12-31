"""MacPherson front struts: illustrative decomposed EXZ10 assemblies."""
from pathlib import Path
import json,math
from math import pi,sin,cos,atan2,asin
P=Path(__file__).resolve().parent
E='https://xparts.kbsr.co.jp/chassis/EXZ10/front-spring-shock-absorber-05-1997-9705'
D='https://xparts.kbsr.co.jp/catalog/M/3af/3afbb1f2a9a1fcbabe585ca5271f0c25.png'
KYB='https://www.kyb.co.jp/kybclub/repair/news/repair_14-11_EXZ10raum.pdf#page=1'
KYB2='https://www.kyb.co.jp/kybclub/repair/tekigo/pdf/all.pdf#page=12'
src=[E,D,KYB,KYB2]
note='Оригинальная учебная реконструкция EXZ10 FF по EPC и каталогу KYB. Контур, углы, диаметры, длины, витки, положения и внутренности амортизатора условны; типовая двухтрубная схема, не подтверждённая разборкой оригинальной детали. Не заводская CAD, не расчёт подвески, не инструкция по разборке пружины.'
rows=[
('shell-lh','Левый корпус передней стойки с интегральной чашкой и двухболтовой вилкой','Left MacPherson strut outer shell with integrated seat and clevis','48520-49096','KYB KST5580L; альтернатива 48520-49095, OE стойка в сборе'),
('shell-rh','Правый корпус передней стойки с интегральной чашкой и двухболтовой вилкой','Right MacPherson strut outer shell with integrated seat and clevis','48510-49096','KYB KST5580R; альтернатива 48510-49095, OE стойка в сборе'),
('working-cylinder','Полый рабочий цилиндр типового двухтрубного амортизатора','Representative damper inner working cylinder',None,'внутренность стойки, не подтверждена отдельно'),
('rod','Хромированный ступенчатый шток передней стойки','Representative stepped damper piston rod',None,'внутренность стойки, размеры условны'),
('piston','Поршень амортизатора с открытыми условными каналами','Representative damper piston',None,'внутренность, каналы не рабочая схема'),
('piston-shim','Отдельная клапанная шайба поршня','Representative damper piston valve shim',None,'внутренность, число шайб условно'),
('base-shim','Клапанная шайба донного клапана','Representative damper base valve shim',None,'внутренность, число шайб условно'),
('piston-seal-band','Уплотнительная лента поршня','Representative damper piston seal band',None,'внутренность'),
('piston-nut','Гайка крепления поршня к штоку','Representative damper piston retaining nut',None,'внутренность'),
('base-valve','Полый донный клапан с условными каналами','Representative damper base valve body',None,'внутренность, каналы не рабочая схема'),
('base-retainer','Упорное кольцо донного клапана','Representative damper base valve retainer',None,'внутренность'),
('rod-guide','Направляющая втулка штока','Representative damper rod guide',None,'внутренность'),
('rod-seal','Радиальное уплотнение штока','Representative damper rod seal',None,'внутренность'),
('rod-guide-ring','Удерживающее кольцо направляющей штока','Representative damper rod guide retaining ring',None,'внутренность'),
('coil-spring','Винтовая пружина передней подвески','Front coil spring','48131-46010','одна модель обеих сторон; длина под нагрузкой и число витков оценочные'),
('spring-lower-insulator','Нижняя резиновая прокладка передней пружины','Front coil spring lower insulator','48158-16030',''),
('spring-upper-insulator','Верхняя резиновая прокладка передней пружины','Front coil spring upper insulator','48157-46010',''),
('spring-upper-seat','Верхняя штампованная тарелка передней пружины','Front coil spring upper seat','48044-46010',''),
('bump-stop','Эластомерный отбойник передней стойки','Front suspension jounce bumper','48331-12140',''),
('dust-bellows','Полый гофрированный защитный чехол штока передней стойки','Representative front strut dust bellows',None,'представительная форма, отдельный артикул не подтверждён'),
('top-mount-shell','Металлический корпус верхней опоры стойки с тремя отверстиями','Front strut upper support steel shell','48609-46010','узел опоры в сборе, разделён учебно'),
('top-mount-rubber','Резиновый упругий вкладыш верхней опоры стойки','Front strut upper support isolator','48609-46010','узел опоры в сборе'),
('top-bearing-outer','Наружная обойма условного опорного подшипника','Representative top support bearing outer race','48609-46010','внутренность опоры, тип не доказан'),
('top-bearing-inner','Внутренняя обойма условного опорного подшипника','Representative top support bearing inner race','48609-46010','внутренность опоры'),
('top-bearing-cage','Сепаратор условного опорного подшипника','Representative top support bearing cage','48609-46010','внутренность опоры'),
('top-bearing-ball','Отдельный условный шарик опорного подшипника','Representative top support bearing ball','48609-46010','количество условно'),
('top-dust-seal','Пылезащитное уплотнение опоры стойки','Front suspension support dust seal','90303-22049','до 05.2002; далее 90303-22002'),
('top-dust-cap','Верхняя пылезащитная крышка опоры стойки','Front strut support dust cover','48684-12070','варианты 48684-32010/-52010'),
('mount-stud','Шпилька верхней опоры передней стойки','Front strut support stud','48609-46010','условно выделенная часть опоры'),
('mount-nut','Гайка шпильки верхней опоры стойки','Front suspension top support nut','90179-08206',''),
('rod-top-nut','Гайка верхнего конца штока передней стойки','Front strut rod top nut','94182-11400',''),
]
def pid(n):return 'engine.suspension.front_strut_'+n.replace('-','_')
p=P/'parts.json';m=json.loads(p.read_text());new=[]
for n,ru,en,ref,ex in rows:
 asset='public/parts/raum-5efe/front-strut-'+n+'.glb';assert (P.parent.parent/asset).exists(),asset
 q=dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant='Toyota Raum EXZ10 2WD 2000; '+ex.rstrip('; '),oemReference=ref,dimensionsMm=None,origin='glTF metres Y up, damper local axis Y; shell integral wheel-end datum',sources=src,geometryCertainty=note)
 if n in ('piston-shim','base-shim','mount-nut','piston-nut','rod-top-nut'):q['minimumTriangles']=48
 new.append(q)
ids={q['id'] for q in new};m['parts']=[q for q in m['parts'] if q['id'] not in ids]+new;p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
def rnd(v):return [round(x,9) for x in v]
def mm(v):return rnd([x/1000 for x in v])
def add(a,b):return rnd([x+y for x,y in zip(a,b)])
def mul(v,s):return tuple(x*s for x in v)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def mat(a):
 x,y,z=a;cx,sx=cos(x),sin(x);cy,sy=cos(y),sin(y);cz,sz=cos(z),sin(z)
 return [[cy*cz,-cy*sz,sy],[cx*sz+sx*sy*cz,cx*cz-sx*sy*sz,-sx*cy],[sx*sz-cx*sy*cz,sx*cz+cx*sy*sz,cx*cy]]
def matmul(a,b):return [[sum(a[i][k]*b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def vec(M,a):return rnd([dot(r,a) for r in M])
def euler(R):
 y=asin(max(-1,min(1,R[0][2])))
 if abs(R[0][2])<.9999999:x,z=atan2(-R[1][2],R[2][2]),atan2(-R[0][1],R[0][0])
 else:x,z=atan2(R[2][1],R[1][1]),0
 return rnd([x,y,z])
T=mat((0,0,.06))
def assembly(id,title,subtitle,groups,visible,extra='',**kwargs):
 return dict(id=id,title=title,subtitle=subtitle,group='suspension',description=note+' '+extra,direction=[1.2,.7,1.4],sources=src,groups=groups,initialVisible=visible,**kwargs)
tp=P/'transmission_layouts.json';td=json.loads(tp.read_text());by={a['id']:a for a in td['assemblies']}
def one(side):
 gs=[];vis=[]
 def group(id,title):
  q=dict(id=id,title=title,instances=[]);gs.append(q);return q['instances']
 def put(g,id,n,pos=(0,0,0),ex=(0,0,0),rot=(0,0,0),visible=False,damper=True):
  part=n if n.startswith('engine.') else pid(n)
  p=add((-125,100,0),vec(T,pos)) if damper else pos
  r=euler(matmul(T,mat(rot))) if damper else rot
  q=dict(id=id,partId=part,position=mm(p),rotation=rnd(r),explode=mm(ex));g.append(q)
  if visible:vis.append(id)
 g=group('existing-knuckle','Существующий поворотный кулак и крепёж стойки')
 h=by['front_hub_'+side]
 knuckle_group=next(q for q in h['groups'] if q['id']=='knuckle')
 for i in knuckle_group['instances']:
  p=[x*1000 for x in i['position']];p[0]-=48
  put(g,'existing-'+i['id'],i['partId'],p,(-105,-70,0),i['rotation'],True,False)
 g=group('body','Корпус стойки, нижняя чашка и внутренняя рабочая труба')
 put(g,'shell','shell-'+side,ex=(-110,-65,0),visible=True,damper=False)
 put(g,'working-cylinder','working-cylinder',ex=(82,40,0))
 put(g,'rod','rod',ex=(0,155,0),visible=True)
 g=group('valves','Поршень, уплотнение, клапанные шайбы, донный клапан и направляющая')
 for n,y,shift in [('piston',133,65),('piston-seal-band',133,86),('piston-nut',124,25),('base-valve',17,-100),('base-retainer',9,-125),('rod-guide',263,130),('rod-seal',272,150),('rod-guide-ring',277,170)]:
  put(g,n,n,(0,y,0),(100,shift,0))
 for j,y in enumerate((125.8,127.3,139.5),1):put(g,f'piston-shim-{j}','piston-shim',(0,y,0),(125,40+j*12,18))
 for j,y in enumerate((22,24),1):put(g,f'base-shim-{j}','base-shim',(0,y,0),(125,-90+j*14,20))
 g=group('spring','Винтовая пружина, резиновые прокладки и верхняя тарелка')
 put(g,'spring','coil-spring',(0,210,0),(80,40,70),visible=True)
 put(g,'lower-insulator','spring-lower-insulator',(0,210,0),(90,-30,70),visible=True)
 put(g,'upper-insulator','spring-upper-insulator',(0,365,0),(75,115,70),visible=True)
 put(g,'upper-seat','spring-upper-seat',(0,365,0),(80,145,60),visible=True)
 g=group('protection','Эластичный отбойник и защитный чехол штока')
 put(g,'bump-stop','bump-stop',(0,299,0),(-80,60,60),visible=True)
 put(g,'dust-bellows','dust-bellows',(0,260,0),(-95,65,70),visible=True)
 g=group('mount','Верхняя опора, три шпильки, подшипник и гайки')
 for n,y,shift in [('top-bearing-outer',377,220),('top-bearing-inner',377,230),('top-bearing-cage',377,242),('top-dust-seal',372,200),('top-mount-shell',390,280),('top-mount-rubber',390,260),('rod-top-nut',407,315),('top-dust-cap',400,340)]:
  put(g,n,n,(0,y,0),(0,shift,0),visible=n in ('top-mount-shell','top-mount-rubber','rod-top-nut','top-dust-cap'))
 for j in range(16):
  a=math.tau*j/16;put(g,f'top-ball-{j+1:02d}','top-bearing-ball',(26*cos(a),377,-26*sin(a)),(20*cos(a),240,-20*sin(a)))
 for j in range(3):
  a=math.tau*j/3
  for n,y,shift in [('mount-stud',399,305),('mount-nut',412,335)]:put(g,f'{n}-{j+1}',n,(50*cos(a),y,-50*sin(a)),(25*cos(a),shift,-25*sin(a)),visible=True)
 return assembly('front_strut_'+side,('Левая' if side=='lh' else 'Правая')+' передняя стойка Toyota Raum','Амортизатор · пружина · опора · уплотнения · отдельные шайбы',gs,vis,'Стойки KYB KST5580L/R подтверждены производителем как аналоги EXZ10 FF. Внутренность типовая двухтрубная, число шайб/шариков оценочное. Нижний кулак и два болта с гайками/шайбами переиспользованы. Положение верхней опоры, наклон и высота условны; не указания по снятию пружины.')
lh=one('lh');rh=one('rh')
ends=by['front_wheel_ends'];old={i['id']:i for g in ends['groups'] for i in g['instances']}
groups=[];sections=[];vis=[]
for side,a in [('lh',lh),('rh',rh)]:
 kn=old[side+'/knuckle'];B=mat(kn['rotation']);off=kn['position']
 sec=dict(id=side,title=('Левая стойка' if side=='lh' else 'Правая стойка'),sourceAssembly=a['id'],groupIds=[]);sections.append(sec)
 for g in a['groups']:
  q=dict(id=side+'__'+g['id'],title=g['title'],instances=[])
  for i in g['instances']:
   uid=side+'/'+i['id'];j={**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'position':add(off,vec(B,i['position'])),'rotation':euler(matmul(B,mat(i['rotation']))),'explode':add(vec(B,i['explode']),[-.1 if side=='lh' else .1,0,0]),'sectionExplode':[-.15 if side=='lh' else .15,.14,0]}
   if i['id'].startswith('existing-'):
    target=old[side+'/'+i['id'][len('existing-'):]]
    assert target['partId']==i['partId'] and max(abs(x-y) for x,y in zip(j['position'],target['position']))<1e-7,(side,i['id'])
    j['position']=target['position'];j['rotation']=target['rotation']
   q['instances'].append(j)
   if i['id'] in a['initialVisible']:vis.append(uid)
  groups.append(q);sec['groupIds'].append(q['id'])
pair=assembly('front_struts','Передние стойки Макферсон EXZ10 — общая компоновка','Две стойки · упругие элементы · опоры · раздельные детали',groups,vis,'Ориентация от прежних поворотных кулаков; отверстия двух нижних болтов совпадают в учебной геометрии. Точки крепления к кузову и фактическое положение верхних опор не измерены.',sections=sections,physicalAliases={})
td['assemblies']=[a for a in td['assemblies'] if a['id'] not in (lh['id'],rh['id'],pair['id'])]+[lh,rh,pair];tp.write_text(json.dumps(td,ensure_ascii=False,separators=(',',':'))+'\n')
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());v=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems')
v['groups']=[g for g in v['groups'] if not g['id'].startswith('frontstruts-')]
v['sections']=[s for s in v['sections'] if not s['id'].startswith('frontstruts-')]
v['initialVisible']=[i for i in v['initialVisible'] if not i.startswith('frontstruts/')]
v['physicalAliases']={k:q for k,q in v['physicalAliases'].items() if not k.startswith('frontstruts/')}
old_car={i['id']:i for g in v['groups'] for i in g['instances']}
for sec in pair['sections']:
 side=sec['id'];shared=['wheelends/'+side+'/'+i['id'].split('/',1)[1][len('existing-'):] for g in pair['groups'] if g['id']==side+'__existing-knuckle' for i in g['instances']]
 v['sections'].append({**sec,'id':'frontstruts-'+side,'groupIds':['frontstruts-'+x for x in sec['groupIds'] if not x.endswith('__existing-knuckle')],'sharedInstanceIds':shared})
for g in pair['groups']:
 q=dict(id='frontstruts-'+g['id'],title=g['title'],instances=[])
 for i in g['instances']:
  uid='frontstruts/'+i['id']
  if i['sourceInstanceId'].startswith('existing-'):
   side=i['id'].split('/')[0];target='wheelends/'+side+'/'+i['sourceInstanceId'][len('existing-'):]
   assert old_car[target]['partId']==i['partId'] and old_car[target]['position']==i['position'] and old_car[target]['rotation']==i['rotation']
   v['physicalAliases'][uid]=target;continue
  j={**i,'id':uid,'explode':add(mul(i['explode'],.55),[-.36 if i['id'].startswith('lh/') else .36,.28,0]),'sectionExplode':[-.40 if i['id'].startswith('lh/') else .40,.28,0]}
  q['instances'].append(j)
  if i['id'] in pair['initialVisible']:v['initialVisible'].append(uid)
 if q['instances']:v['groups'].append(q)
v['subtitle']='Двигатель · АКПП · передние приводы, тормоза и стойки · выпуск · топливо'
v['description']=v['description'].replace('Остов кузова, задние тормоза, гидравлические магистрали тормозной системы, подвеска','Передние стойки Макферсон расположены около двух прежних кулаков; верхние опоры условно обозначают предполагаемые точки кузова. Остов кузова, задние тормоза, гидравлические магистрали тормозной системы, рычаги и стабилизатор подвески')
v['sources']=list(dict.fromkeys(v['sources']+src));vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for a in (lh,rh,pair,v):
 ii=[i for g in a['groups'] for i in g['instances']];print(a['id'],len(ii),len({i['partId'] for i in ii}),'overview',len(a['initialVisible']),'sections',len(a.get('sections',{})),'aliases',len(a.get('physicalAliases',{})))
print('NEW_MODELS',len(new))
