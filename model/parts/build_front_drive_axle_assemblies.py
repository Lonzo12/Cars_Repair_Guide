"""Detailed educational EXZ10 FWD half shafts and common vehicle layout.
Form and dimensions are estimates from parts diagrams and the previous
vehicle/gearbox datum, not measurements or service/manufacturing specs.
"""
from pathlib import Path
import json,math,copy
from math import sin,cos,pi,atan2,asin,sqrt
P=Path(__file__).resolve().parent
RH='https://xparts.kbsr.co.jp/chassis/EXZ10/front-drive-shaft-05-1997-9705-exz10'
RHP='https://xparts.kbsr.co.jp/catalog/M/510/510b8bad3801a600eca027ac89ac8b3e.png'
LH='https://xparts.kbsr.co.jp/chassis/EXZ10/front-drive-shaft-05-1997-9705'
LHP='https://xparts.kbsr.co.jp/catalog/M/d93/d93d506df42883e3604922191f77794e.png'
sources=[RH,RHP,LH,LHP]
note='Оригинальная учебная реконструкция Toyota Raum EXZ10 2WD по EPC. Размеры, количество шлицев, игл, конфигурация и положения дорожек, длина и углы условны. Не заводская CAD, не инструкция установки или регулировки.'
rows=[
('inner-tulip','Корпус внутреннего ШРУСа — трипоид с тремя дорожками и интегральным шлицевым хвостовиком','Inner tripod tulip housing with three recessed tracks and integral splined stub','43403-10011','узел внутреннего ШРУСа; альтернативный 43403-0W031'),
('inner-dust-cover','Штампованный пылезащитный отражатель шлицевого хвостовика','Differential side shaft dust deflector','41336-12010',''),
('inner-diff-snap','Стопорное разрезное кольцо хвостовика дифференциала','Differential side gear shaft retaining ring','90521-26004',''),
('tripod-star','Трёхшиповик внутреннего шарнира с центральным отверстием','Tripod spider with integral trunnions','43403-10011','внутренняя деталь узла, отдельный OEM не подтверждён'),
('tripod-roller','Отдельный полый корончатый ролик трипоида','Individual hollow crowned tripod roller','43403-10011','внутренняя деталь узла, отдельный OEM не подтверждён'),
('tripod-needle-cage','Полый сепаратор игл ролика трипоида','Tripod roller needle cage','43403-10011','внутренняя деталь узла, конструкция оценочная'),
('tripod-needle','Индивидуальная игла ролика трипоида','Individual tripod roller needle','43403-10011','внутренняя деталь узла, количество условно'),
('tripod-roller-thrust','Упорная шайба ролика трипоида','Representative tripod roller thrust washer','43403-10011','внутренняя деталь узла, форма и присутствие не подтверждены отдельно'),
('shaft-snap','Стопорное кольцо трипоида на приводном валу','Tripod shaft retaining ring','90520-22001',''),
('outer-housing','Корпус наружного ШРУСа с чашей, шестью дорожками, шлицами и резьбовым хвостовиком','Outer CV joint hollow bell and integral spindle',None,'представительная форма узлов 43460-19616 RH / 43470-19527 LH; варианты 43460-80078 / 43470-80142'),
('outer-cage','Сферический сепаратор наружного ШРУСа с шестью открытыми окнами','Outer joint spherical six-window cage',None,'внутренность наружного узла, отдельный OEM не подтверждён'),
('outer-star','Внутренняя звёздочка наружного ШРУСа с шестью дорожками','Outer joint inner star with six tracks',None,'внутренность наружного узла, отдельный OEM не подтверждён'),
('outer-ball','Отдельный шарик наружного ШРУСа','Individual outer CV joint ball',None,'внутренность наружного узла, 6 шариков в учебной реконструкции'),
('outer-snap','Внутреннее разрезное кольцо наружного ШРУСа','Outer CV joint shaft retaining ring',None,'представительный стопор, отдельный OEM не подтверждён'),
('shaft-short','Короткий левый передний вал привода со ступенями и шлицами','Left front short halfshaft','43420-16132','OEM относится к приводу в сборе; альтернативный 43420-16230'),
('shaft-long','Длинный правый передний вал привода со ступенями и шлицами','Right front long halfshaft','43410-16201','OEM относится к приводу в сборе; альтернативный 43410-16300'),
('inner-boot','Полый гофрированный пыльник внутреннего ШРУСа','Inner CV joint hollow rubber boot','04438-16071','комплект; альтернативный 04438-16150; геометрия оценочная'),
('outer-boot','Полый гофрированный пыльник наружного ШРУСа','Outer CV joint hollow rubber boot',None,'комплекты 04438-16081 / 04428-16020 RH; 04438-16040 / 04428-16010 LH; типы A/B, показана одна условная форма'),
('inner-boot-large-clamp','Большой ленточный хомут внутреннего пыльника','Inner CV large boot clamp','90949-01146','варианты по EPC; соответствие размера условно'),
('inner-boot-small-clamp','Малый ленточный хомут внутреннего пыльника','Inner CV small boot clamp',None,'комплект пыльника; отдельный номер не подтверждён'),
('outer-boot-large-clamp','Большой ленточный хомут наружного пыльника','Outer CV large boot clamp','42345-52110','представительный хомут, варианты по EPC'),
('outer-boot-small-clamp','Малый ленточный хомут наружного пыльника','Outer CV small boot clamp','42345-52250','представительный хомут, варианты по EPC'),
('dynamic-damper','Резиновый динамический демпфер длинного правого вала','Right front drive shaft rubber dynamic damper','43474-52030','альтернатива 43474-20050'),
('dynamic-damper-clamp','Хомут динамического демпфера правого вала','Right drive shaft damper clamp','42345-14010',''),
]
def pid(n):return 'engine.transmission.front_axle_'+n.replace('-','_')
p=P/'parts.json';m=json.loads(p.read_text());new=[]
for n,ru,en,ref,variant in rows:
 asset=f'public/parts/raum-5efe/front-axle-{n}.glb'
 assert (P.parent.parent/asset).exists(),asset
 q=dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant='Toyota Raum EXZ10 2WD 2000; '+variant.rstrip('; '),oemReference=ref,dimensionsMm=None,origin='glTF metres Y up; local X towards wheel or local Y axis for roller and circlips',sources=sources,geometryCertainty=note)
 if n in ('tripod-needle','inner-diff-snap','outer-snap','shaft-snap'):q['minimumTriangles']=48
 new.append(q)
ids={r['id'] for r in new};m['parts']=[r for r in m['parts'] if r['id'] not in ids]+new
p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
def rnd(v):return [round(x,9) for x in v]
def mm(v):return rnd([x/1000 for x in v])
def add(a,b):return rnd([x+y for x,y in zip(a,b)])
def mul(v,s):return tuple(x*s for x in v)
def norm(v):
 l=sqrt(sum(x*x for x in v));return tuple(x/l for x in v)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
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
def basis_x(v):
 x=norm(v);up=(0,1,0);y=norm(tuple(up[k]-x[k]*dot(up,x) for k in range(3)));z=cross(x,y)
 return [[x[k],y[k],z[k]] for k in range(3)]
def assembly(id,title,subtitle,groups,visible,extra='',**kwargs):
 return dict(id=id,title=title,subtitle=subtitle,group='transmission',description=note+' '+extra,direction=[1.1,.8,1.6],sources=sources,groups=groups,initialVisible=visible,**kwargs)
def one(side,L):
 gs=[];vis=[]
 def group(id,title):
  q=dict(id=id,title=title,instances=[]);gs.append(q);return q['instances']
 def put(g,id,n,pos=(0,0,0),ex=(0,0,0),rot=(0,0,0),visible=False):
  part=n if n.startswith('engine.') else pid(n)
  q=dict(id=id,partId=part,position=mm(pos),rotation=rnd(rot),explode=mm(ex));g.append(q)
  if visible:vis.append(id)
 # rY->local +X for circlips imported from Blender Z. The case oil seal is
 # reused as one existing item; not a second new mesh.
 axrot=(0,0,-pi/2)
 g=group('inner-tulip','Внутренний ШРУС: открытый корпус и стопоры')
 put(g,'inner-tulip','inner-tulip',ex=(-125,0,0),visible=True)
 put(g,'dust-cover','inner-dust-cover',(-5,0,0),(-155,0,0),visible=True)
 put(g,'diff-snap','inner-diff-snap',(-32,0,0),(-190,0,0),axrot,True)
 put(g,'existing-case-seal','engine.transmission.a244l_case_axle_seal',(0,0,0),(-220,0,0),visible=True)
 g=group('tripod','Трипоид: трёхшиповик, ролики, сепараторы и индивидуальные иглы')
 put(g,'tripod-star','tripod-star',(40,0,0),(3,0,0))
 put(g,'shaft-snap','shaft-snap',(25,0,0),(-35,0,0),axrot)
 for j in range(3):
  a=2*pi*j/3;u=(0,cos(a),sin(a));s=(0,-sin(a),cos(a));R=22
  pos=add((40,0,0),mul(u,R));rot=(a,0,0)
  put(g,f'roller-{j+1}','tripod-roller',pos,add((8,0,0),mul(u,60)),rot)
  put(g,f'cage-{j+1}','tripod-needle-cage',pos,add((32,0,0),mul(u,55)),rot)
  for k in range(16):
   t=2*pi*k/16
   center=add(pos,add((8.6*cos(t),0,0),mul(s,8.6*sin(t))))
   ex=add((52+12*cos(t),0,0),add(mul(u,90),mul(s,12*sin(t))))
   put(g,f'needle-{j+1}-{k+1:02d}','tripod-needle',center,ex,rot)
  for k,delta in enumerate((-7.7,7.7)):
   put(g,f'washer-{j+1}-{k+1}','tripod-roller-thrust',add(pos,mul(u,delta)),add((45,0,0),mul(u,60+(k*54))),rot)
 g=group('shaft','Средний приводной вал и демпфер')
 put(g,'shaft','shaft-'+('short' if side=='lh' else 'long'),(40,0,0),(0,0,0),visible=True)
 if side=='rh':
  put(g,'damper','dynamic-damper',(405,0,0),(0,70,60),visible=True)
  put(g,'damper-clamp','dynamic-damper-clamp',(405,0,0),(0,100,80),visible=True)
 g=group('outer','Наружный ШРУС: чашка, звёздочка, сепаратор, шарики')
 X=40+L
 put(g,'outer-housing','outer-housing',(X,0,0),(150,0,0),visible=True)
 put(g,'outer-star','outer-star',(X,0,0),(-10,0,0))
 put(g,'outer-cage','outer-cage',(X,0,0),(63,0,0))
 put(g,'outer-snap','outer-snap',(X+8,0,0),(98,18,0),axrot)
 for j in range(6):
  a=2*pi*j/6
  put(g,f'outer-ball-{j+1}','outer-ball',(X,24*cos(a),24*sin(a)),(94,55*cos(a),55*sin(a)))
 g=group('boots','Пыльники и четыре ленточных хомута')
 put(g,'inner-boot','inner-boot',ex=(-50,100,0),visible=True)
 put(g,'inner-boot-large-clamp','inner-boot-large-clamp',(57,0,0),(-64,135,-20),visible=True)
 put(g,'inner-boot-small-clamp','inner-boot-small-clamp',(121,0,0),(14,125,0),visible=True)
 put(g,'outer-boot','outer-boot',(X,0,0),(80,100,0),visible=True)
 put(g,'outer-boot-large-clamp','outer-boot-large-clamp',(X-31,0,0),(128,130,20),visible=True)
 put(g,'outer-boot-small-clamp','outer-boot-small-clamp',(X-94,0,0),(16,135,0),visible=True)
 name='Левый короткий' if side=='lh' else 'Правый длинный'
 return assembly('front_drive_axle_'+side,f'{name} передний привод Toyota Raum','Трипоид · вал · наружный ШРУС · пыльники · иглы',gs,vis,'Длина между шарнирами оценена по ранее созданной компоновке, не равна измеренной длине товарного привода. Опорный сальник переиспользован из картера АКПП. Внутренности под пыльниками можно выбрать отдельно; отдельная шайба и число игл — условная реконструкция.')
lh=one('lh',218);rh=one('rh',718)
# Common vehicle coordinate system: X across from passenger side to driver
# side; Z forward; relative to engine crank datum. The exact stub axes
# remain unmeasured; slight articulation connects approximate wheel centres.
left_origin=[-.5005,-.046,-.155];right_origin=[-.2095,-.046,-.155]
left_basis=basis_x((-.258,-.020,-.040));right_basis=basis_x((.758,-.020,-.040))
groups=[];sections=[];visible=[]
for side,a,off,B in [('lh',lh,left_origin,left_basis),('rh',rh,right_origin,right_basis)]:
 sec=dict(id=side,title=('Левый короткий привод' if side=='lh' else 'Правый длинный привод'),sourceAssembly=a['id'],groupIds=[]);sections.append(sec)
 for g in a['groups']:
  q=dict(id=side+'__'+g['id'],title=g['title'],instances=[])
  for i in g['instances']:
   uid=side+'/'+i['id'];j={**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'position':add(off,vec(B,i['position'])),'rotation':euler(matmul(B,mat(i['rotation']))),'explode':add(vec(B,i['explode']),[-.08 if side=='lh' else .08,0,0]),'sectionExplode':[-.15 if side=='lh' else .15,0,0]}
   if i['id']=='existing-case-seal':j['position']=off;j['rotation']=[0,0,0]
   q['instances'].append(j)
   if i['id'] in a['initialVisible']:visible.append(uid)
  groups.append(q);sec['groupIds'].append(q['id'])
pair=assembly('front_drive_axles','Передние приводные валы EXZ10 — общая компоновка','Левый короткий · правый длинный · внутренние и наружные шарниры',groups,visible,'Плоскости сальников совпадают с уже созданной коробкой A244L. Наружные шарниры расположены приблизительно возле прежних колёсных центров, без подтверждения посадок/углов. Шарниры визуально разведены; реальные длины и поворот/ход подвески не моделируются.',sections=sections,physicalAliases={})
tp=P/'transmission_layouts.json';td=json.loads(tp.read_text())
td['assemblies']=[q for q in td['assemblies'] if q['id'] not in (lh['id'],rh['id'],pair['id'])]+[lh,rh,pair]
tp.write_text(json.dumps(td,ensure_ascii=False,separators=(',',':'))+'\n')
# Extend current vehicle assembly, reusing the two case seals (already
# physically present in A244L), without changing its earlier subviews.
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());v=next(q for q in vd['assemblies'] if q['id']=='vehicle_systems')
v['groups']=[g for g in v['groups'] if not g['id'].startswith('axles-')]
v['sections']=[s for s in v['sections'] if not s['id'].startswith('axles-')]
v['initialVisible']=[i for i in v['initialVisible'] if not i.startswith('axles/')]
v['physicalAliases']={k:q for k,q in v['physicalAliases'].items() if not k.startswith('axles/')}
base={i['id']:i for g in v['groups'] for i in g['instances']}
for sec in pair['sections']:
 ns={**sec,'id':'axles-'+sec['id'],'groupIds':['axles-'+x for x in sec['groupIds']]}
 ns['sharedInstanceIds']=['at/case/case/axle-seal-'+('2' if sec['id']=='lh' else '1')]
 v['sections'].append(ns)
for g in pair['groups']:
 q=dict(id='axles-'+g['id'],title=g['title'],instances=[])
 for i in g['instances']:
  uid='axles/'+i['id']
  if i['sourceInstanceId']=='existing-case-seal':
   target='at/case/case/axle-seal-'+('2' if i['id'].startswith('lh/') else '1')
   assert base[target]['partId']==i['partId'] and base[target]['position']==i['position']
   v['physicalAliases'][uid]=target
   if target not in v['initialVisible']:v['initialVisible'].append(target)
   continue
  j={**i,'id':uid,'explode':add(mul(i['explode'],.55),[-.25 if i['id'].startswith('lh/') else .25,-.12,0]),'sectionExplode':[-.4 if i['id'].startswith('lh/') else .4,-.12,0]}
  q['instances'].append(j)
  if i['id'] in pair['initialVisible']:v['initialVisible'].append(uid)
 if q['instances']:v['groups'].append(q)
v['subtitle']='Двигатель · АКПП · передние приводы · выпуск · топливная система'
v['description']=v['description'].replace('Остов кузова, приводы колёс, подвеска','Два передних привода с разборными ШРУСами добавлены по оценочному положению двух выходов дифференциала и колёс. Остов кузова, ступицы, подвеска')
v['sources']=list(dict.fromkeys(v['sources']+sources))
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for a in (lh,rh,pair,v):
 all_i=[i for g in a['groups'] for i in g['instances']]
 print(a['id'],len(all_i),len({i['partId'] for i in all_i}),'overview',len(a['initialVisible']),'sections',len(a.get('sections',[])),'aliases',len(a.get('physicalAliases',{})))
print('NEW_MODELS',len(new))
