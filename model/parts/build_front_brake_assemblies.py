"""Register EXZ10 single-piston front floating brake calipers."""
from pathlib import Path
import json,math
from math import pi,sin,cos,atan2,asin
P=Path(__file__).resolve().parent
E='https://xparts.kbsr.co.jp/chassis/EXZ10/front-disc-brake-caliper-dust-cover-05-1997-9705'
D='https://xparts.kbsr.co.jp/catalog/M/676/676b38f5c069e537a8cafe9aa722f313.png'
PS='https://partsouq.com/en/catalog/toyota/diagram/JP/1999/RAUM/EXZ15-AHSSK/catalog/146110/category/2/diagram/4705/illustration/470462'
F='https://febest.co.ke/site/products/page/152/sort/code.desc'
FIG='https://www.frenkit.es/files/2020/02/figures.pdf#page=37'
src=[E,D,PS,F,FIG]
note='Оригинальная учебная реконструкция EXZ10 по EPC. Диаметр поршня 51 мм по каталогу аналога Febest 0176-AE110F с OE 47731-12150. Остальные размеры, профили, внутренние каналы, форма фрикционных накладок и позиции оценочные. Не заводская CAD, не руководство ремонта или проверки тормозов.'
rows=[
('body-lh','Левый плавающий корпус переднего суппорта с открытым цилиндром','Left front floating caliper hollow housing','47750-10111','OE цилиндр в сборе; корпус разделён с остальными деталями',None),
('body-rh','Правый плавающий корпус переднего суппорта с открытым цилиндром','Right front floating caliper hollow housing','47730-10111','OE цилиндр в сборе; корпус разделён с остальными деталями',None),
('carrier','Скоба переднего суппорта с пазами колодок и отверстиями направляющих','Front caliper mounting carrier','47721-10010','один каталожный номер для обеих сторон',None),
('piston','Полый стальной поршень переднего суппорта','Front caliper hollow steel piston','47731-12150','D51 по аналогу Febest; высота оценочная',{'outerDiameter':51}),
('piston-pressure-seal','Кольцевая манжета гидравлического поршня','Brake caliper piston pressure seal','04479-12091','деталь комплекта цилиндра',None),
('piston-dust-boot','Эластичный защитный пыльник поршня','Caliper piston dust boot','04479-12091','деталь комплекта цилиндра',None),
('piston-boot-ring','Разрезное кольцо фиксации пыльника поршня','Caliper piston boot retaining ring','90522-61001','',None),
('pad','Тормозная колодка переднего диска с отдельной геометрией накладки и стальной основы','Front disc brake bonded friction pad','04465-16120','OE комплект колодок; толщина и форма оценочные',None),
('shim-flat','Плоская антискрипная накладка тормозной колодки','Flat brake pad anti-squeal shim','04945-13020','деталь комплекта',None),
('shim-slotted','Прорезная антискрипная пружинная накладка','Slotted brake pad anti-squeal shim','04945-13020','деталь комплекта',None),
('pad-support-one','Пружинная опорная пластина колодки №1','Front brake pad support plate No.1','47716-20140','',None),
('pad-support-two','Пружинная опорная пластина колодки №2','Front brake pad support plate No.2','47717-20140','',None),
('pad-wear-indicator','Пружинный механический индикатор износа колодки','Brake pad wear indicator','47771-12050','',None),
('slide-bush-one','Полая втулка направляющей суппорта №1','Caliper sliding guide sleeve No.1','47769-12030','',None),
('slide-bush-two','Полая втулка направляющей суппорта №2','Caliper sliding guide sleeve No.2','47779-16010','',None),
('slide-bolt-one','Болт направляющей суппорта №1','Caliper cylinder slide bolt No.1','90119-09003','',None),
('slide-bolt-two','Болт направляющей суппорта №2','Caliper cylinder slide bolt No.2','90119-09004','',None),
('slide-dust-boot','Полый резиновый пыльник втулки направляющей','Caliper slide guide dust boot','47775-32010','',None),
('mount-bolt','Болт крепления скобы суппорта к поворотному кулаку','Front caliper mounting hex bolt','90119-12040','',None),
('bleeder','Штуцер прокачки с открытым продольным каналом','Brake caliper hollow bleeder plug','47547-20010','геометрия канала оценочная',None),
('bleeder-cap','Резиновый защитный колпачок штуцера прокачки','Bleeder protective rubber cap','31478-30010','',None),
('dust-shield-lh','Левый защитный щиток переднего тормозного диска','Left front brake dust shield','47782-10070','',None),
('dust-shield-rh','Правый защитный щиток переднего тормозного диска','Right front brake dust shield','47781-10070','',None),
('dust-shield-bolt','Малый болт крепления защитного щитка','Brake dust shield mounting bolt','90109-06134','',None),
]
def pid(n):return 'engine.brakes.front_brake_'+n.replace('-','_')
p=P/'parts.json';m=json.loads(p.read_text());new=[]
for n,ru,en,ref,extra,dims in rows:
 asset='public/parts/raum-5efe/front-brake-'+n+'.glb';assert (P.parent.parent/asset).is_file(),asset
 q=dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant='Toyota Raum EXZ10 2WD 2000; '+extra.rstrip('; '),oemReference=ref,dimensionsMm=dims,origin='glTF metres Y up; X axial, local Y radial for caliper; centre around pad or part',sources=src,geometryCertainty=note)
 if n in ('pad-wear-indicator','dust-shield-bolt','pad-support-one','pad-support-two','shim-flat','shim-slotted'):q['minimumTriangles']=48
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
def assembly(id,title,subtitle,groups,visible,extra='',**kwargs):
 return dict(id=id,title=title,subtitle=subtitle,group='brakes',description=note+' '+extra,direction=[1.4,1.1,1.6],sources=src,groups=groups,initialVisible=visible,**kwargs)
def one(side):
 gs=[];vis=[];sg=1 if side=='rh' else -1
 def group(id,title):
  q=dict(id=id,title=title,instances=[]);gs.append(q);return q['instances']
 def put(g,id,n,pos=(0,0,0),ex=(0,0,0),rot=(0,0,0),visible=False):
  part=n if n.startswith('engine.') else pid(n)
  q=dict(id=id,partId=part,position=mm(pos),rotation=rnd(rot),explode=mm(ex));g.append(q)
  if visible:vis.append(id)
 # Reused wheel-end rotor and knuckle use inverse local caliper orientation.
 g=group('shared-wheel-end','Существующий диск и поворотный кулак')
 put(g,'existing-disc','engine.brakes.front_hub_vented_disc',(34,-100,0),(40,-80,0),(-sg*pi/2,0,0),True)
 put(g,'existing-knuckle','engine.suspension.front_hub_knuckle_'+side,(0,-100,0),(-110,-90,0),(-sg*pi/2,0,0),True)
 g=group('body','Плавающий корпус, поршень, манжеты и штуцер прокачки')
 put(g,'body','body-'+side,ex=(-145,60,0),visible=True)
 put(g,'piston','piston',(-48.5,0,0),(-48,40,0))
 put(g,'pressure-seal','piston-pressure-seal',(-33.5,0,0),(-26,70,0))
 put(g,'dust-boot','piston-dust-boot',(-25,0,0),(-12,88,0))
 put(g,'boot-ring','piston-boot-ring',(-24,0,0),(8,105,0))
 put(g,'bleeder','bleeder',(-70,31,-sg*22),(-160,100,-sg*45),visible=True)
 put(g,'bleeder-cap','bleeder-cap',(-70,49,-sg*22),(-160,136,-sg*45),visible=True)
 g=group('carrier','Скоба и крепёж к кулаку')
 put(g,'carrier','carrier',ex=(0,100,0),visible=True)
 for j,z in enumerate([-25,25],1):
  put(g,f'mount-bolt-{j}','mount-bolt',(-19,-52,z),(-100,-43,z*1.4),visible=True)
 g=group('pads','Две колодки, четыре накладки, опорные пластины и индикатор')
 for name,s in [('inner',-1),('outer',1)]:
  rot=(0,0,0) if s==-1 else (0,pi,0)
  put(g,name+'-pad','pad',(s*16.5,0,0),(s*80,18,0),rot,True)
  put(g,name+'-shim-flat','shim-flat',(s*25.15,0,0),(s*115,18,0),rot,True)
  put(g,name+'-shim-slotted','shim-slotted',(s*26.25,0,0),(s*138,22,0),rot,True)
  for j,z in enumerate([-59,59],1):
   put(g,f'{name}-support-{j}','pad-support-'+('one' if j==1 else 'two'),(s*16.5,4,z),(s*65,30,z*.7),rot,True)
 put(g,'wear-indicator','pad-wear-indicator',(-20,0,-48),(-98,48,-46),visible=True)
 g=group('slides','Две направляющие, втулки, болты и четыре пыльника')
 for j,z in enumerate([-62,62],1):
  key='one' if j==1 else 'two';d=37 if j==1 else 33
  put(g,f'slide-bush-{j}','slide-bush-'+key,(-30,3,z),(-40,65,z*.35))
  put(g,f'slide-bolt-{j}','slide-bolt-'+key,(-12,3,z),(105,60,z*.55),visible=True)
  for k,x in enumerate([-30-d/2,-30+d/2],1):
   put(g,f'slide-boot-{j}-{k}','slide-dust-boot',(x,3,z),((-90 if k==1 else 100),85,z*.6),visible=True)
 g=group('shield','Защитный щиток тормозного диска и крепёж')
 put(g,'dust-shield','dust-shield-'+side,(-17,-100,0),(-160,-70,0),visible=True)
 for j,a in enumerate([1.4,pi,4.88],1):
  put(g,f'shield-bolt-{j}','dust-shield-bolt',(-15,-100+49*cos(a),-49*sin(a)),(-195,-75,(-49*sin(a))*.6),visible=True)
 return assembly('front_brake_'+side,('Левый' if side=='lh' else 'Правый')+' передний дисковый тормоз Toyota Raum','Суппорт · поршень · колодки · направляющие · щиток',gs,vis,'Плавающий однопоршневой суппорт: два ранее созданных компонента (диск и кулак) переиспользованы; колодка представляет одну физическую деталь с геометрией основания и накладки. Четыре антискрипные пластины и четыре пыльника направляющих показаны по EPC. Схема подводки тормозной жидкости и параметры давления не моделируются.')
lh=one('lh');rh=one('rh')
tp=P/'transmission_layouts.json';td=json.loads(tp.read_text());ends=next(a for a in td['assemblies'] if a['id']=='front_wheel_ends')
old={i['id']:i for g in ends['groups'] for i in g['instances']}
groups=[];sections=[];vis=[]
for side,a in [('lh',lh),('rh',rh)]:
 sg=1 if side=='rh' else -1;kn=old[side+'/knuckle'];B=mat(kn['rotation']);C=matmul(B,mat((sg*pi/2,0,0)));off=add(kn['position'],vec(B,(0,0,sg*.100)))
 sec=dict(id=side,title=('Левый тормоз' if side=='lh' else 'Правый тормоз'),sourceAssembly=a['id'],groupIds=[]);sections.append(sec)
 for g in a['groups']:
  q=dict(id=side+'__'+g['id'],title=g['title'],instances=[])
  for i in g['instances']:
   uid=side+'/'+i['id'];j={**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'position':add(off,vec(C,i['position'])),'rotation':euler(matmul(C,mat(i['rotation']))),'explode':add(vec(C,i['explode']),[-.1 if side=='lh' else .1,0,0]),'sectionExplode':[-.15 if side=='lh' else .15,0,0]}
   if i['id'] in ('existing-disc','existing-knuckle'):
    canonical=old[side+'/'+('disc' if i['id']=='existing-disc' else 'knuckle')]
    assert canonical['partId']==i['partId'];assert max(abs(x-y) for x,y in zip(canonical['position'],j['position']))<1e-6,(i['id'],side,canonical['position'],j['position'])
    j['position']=canonical['position'];j['rotation']=canonical['rotation']
   q['instances'].append(j)
   if i['id'] in a['initialVisible']:vis.append(uid)
  groups.append(q);sec['groupIds'].append(q['id'])
pair=assembly('front_disc_brakes','Передние дисковые тормоза EXZ10 — общая компоновка','Два суппорта · четыре колодки · направляющие и щитки',groups,vis,'Суппорты ориентированы по колесным концам текущей учебной геометрии. Кулаки и диски совпадают с предыдущими физическими экземплярами; зазоры не заводские и не проверены на реальном автомобиле.',sections=sections,physicalAliases={})
td['assemblies']=[a for a in td['assemblies'] if a['id'] not in (lh['id'],rh['id'],pair['id'])]+[lh,rh,pair];tp.write_text(json.dumps(td,ensure_ascii=False,separators=(',',':'))+'\n')
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());v=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems')
v['groups']=[g for g in v['groups'] if not g['id'].startswith('frontbrakes-')]
v['sections']=[s for s in v['sections'] if not s['id'].startswith('frontbrakes-')]
v['initialVisible']=[i for i in v['initialVisible'] if not i.startswith('frontbrakes/')]
v['physicalAliases']={k:q for k,q in v['physicalAliases'].items() if not k.startswith('frontbrakes/')}
old_car={i['id']:i for g in v['groups'] for i in g['instances']}
for sec in pair['sections']:
 side=sec['id'];v['sections'].append({**sec,'id':'frontbrakes-'+side,'groupIds':['frontbrakes-'+x for x in sec['groupIds'] if not x.endswith('__shared-wheel-end')],'sharedInstanceIds':['wheelends/'+side+'/disc','wheelends/'+side+'/knuckle']})
for g in pair['groups']:
 q=dict(id='frontbrakes-'+g['id'],title=g['title'],instances=[])
 for i in g['instances']:
  uid='frontbrakes/'+i['id']
  if i['sourceInstanceId'] in ('existing-disc','existing-knuckle'):
   side=i['id'].split('/')[0];target='wheelends/'+side+'/'+('disc' if i['sourceInstanceId']=='existing-disc' else 'knuckle')
   assert old_car[target]['position']==i['position'] and old_car[target]['rotation']==i['rotation'] and old_car[target]['partId']==i['partId']
   v['physicalAliases'][uid]=target;continue
  j={**i,'id':uid,'explode':add(mul(i['explode'],.55),[-.42 if i['id'].startswith('lh/') else .42,.12,.05]),'sectionExplode':[-.48 if i['id'].startswith('lh/') else .48,.12,.05]}
  q['instances'].append(j)
  if i['id'] in pair['initialVisible']:v['initialVisible'].append(uid)
 if q['instances']:v['groups'].append(q)
v['subtitle']='Двигатель · АКПП · передние приводы, ступицы и тормоза · выпуск · топливо'
v['description']=v['description'].replace('Остов кузова, суппорты, подвеска','Передние плавающие суппорты, колодки, щитки и направляющие включены с переиспользованием дисков и кулаков. Остов кузова, задние тормоза, гидравлические магистрали тормозной системы, подвеска')
v['sources']=list(dict.fromkeys(v['sources']+src));vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for a in (lh,rh,pair,v):
 ii=[i for g in a['groups'] for i in g['instances']];print(a['id'],len(ii),len({i['partId'] for i in ii}),'overview',len(a['initialVisible']),'sections',len(a.get('sections',[])),'aliases',len(a.get('physicalAliases',{})))
print('NEW_MODELS',len(new))
