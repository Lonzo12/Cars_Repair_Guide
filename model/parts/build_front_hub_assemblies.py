"""Register wheel-end components and integrate the two front hubs."""
from pathlib import Path
import json,math
from math import pi,sin,cos,atan2,asin
P=Path(__file__).resolve().parent
H='https://xparts.kbsr.co.jp/chassis/EXZ10/front-axle-hub-05-1997-9705'
HP='https://xparts.kbsr.co.jp/catalog/M/c4f/c4fe5ab7acf52ce005ffc261da4a8af1.png'
K='https://xparts.kbsr.co.jp/chassis/EXZ10/front-axle-arm-steering-knuckle-05-1997-9705'
KP='https://xparts.kbsr.co.jp/catalog/M/c7f/c7f3d7a075b00919031c04f35dcb85d5.png'
BEAR='https://ecatalogue.lynxauto.jp/index.php?product_id=32945&route=product/product'
BEAR2='https://febest.com.au/dac38710033-30-febest-front-wheel-bearing-38x71x33x30.html'
DISC='https://ecom.eraspares.com/EC/print.asp?referenza=J3302123'
src=[H,HP,K,KP,BEAR,BEAR2,DISC]
note='Оригинальная учебная реконструкция EXZ10 2WD по EPC и размерам аналогов. Диаметры аналога явно указаны; контуры кулака, размеры отдельных деталей, число шариков и вентиляционных лопаток, посадки и зазоры оценочные. Не заводская CAD, не регламент ремонта.'
rows=[
('flange','Передняя ступица с открытым отверстием под шлицевой хвостовик и четырьмя отверстиями под шпильки','Front wheel hub with open spindle bore and four stud holes','43502-16040','',None),
('stud','Шпилька крепления переднего колеса','Front wheel hub stud','90942-02047','резьба условна',None),
('bearing-outer-race','Наружная обойма двухрядного подшипника ступицы','Front hub bearing outer race','90369-38006','внутренность узла; аналог 38×71×33/30',{'diameter':71,'width':33}),
('bearing-inner-race','Отдельная внутренняя обойма двухрядного подшипника ступицы','Front hub bearing individual inner race','90369-38006','внутренность узла; внешний профиль оценочный',{'innerDiameter':38,'width':15}),
('bearing-cage','Отдельный сепаратор ряда шариков ступичного подшипника','Front hub bearing ball cage','90369-38006','представительная внутренность узла, не отдельный OEM',None),
('bearing-ball','Отдельный шарик ступичного подшипника','Front hub bearing individual ball','90369-38006','представительная внутренность узла, количество условно',None),
('seal-inner','Внутреннее уплотнение ступицы','Front hub inner seal','90311-56017','',None),
('seal-outer','Наружное уплотнение ступицы','Front hub outer seal','90311-54003','',None),
('bearing-snap','Большое разрезное стопорное кольцо ступичного подшипника','Front hub bearing retaining ring','90521-77001','',None),
('vented-disc','Вентилируемый передний тормозной диск с открытыми каналами между фрикционными поверхностями','Front ventilated brake disc','43512-16080','альтернатива 43512-16130; габариты аналога ERA/Nipparts J3302123, четыре отверстия крепления',{'outerDiameter':254,'thickness':18,'height':43,'pcd':100,'innerDiameter':55}),
('axle-nut','Гайка шлицевого хвостовика наружного ШРУСа','Front axle spindle nut','90178-22001','резьба и размер оценочные',None),
('axle-lock-cap','Корончатый колпачок фиксации гайки ступицы','Front axle nut castellated lock cap','43525-20030','',None),
('axle-cotter-pin','Разрезной шплинт фиксации колпачка гайки ступицы','Front axle cotter pin','95381-04030','',None),
('knuckle-lh','Левый поворотный кулак с подшипниковым отверстием и посадочными ушами','Left cast steering knuckle','43212-46010','альтернатива 43212-59025',None),
('knuckle-rh','Правый поворотный кулак с подшипниковым отверстием и посадочными ушами','Right cast steering knuckle','43211-46010','альтернатива 43211-59025',None),
('knuckle-strut-bolt','Болт соединения стойки и поворотного кулака','Steering knuckle to strut bolt','90105-15004','представитель ряда 90105-15005/-15006/-15012',None),
('knuckle-strut-nut','Гайка болта стойки поворотного кулака','Steering knuckle strut nut','90179-15006','',None),
('knuckle-strut-washer','Плоская шайба крепления поворотного кулака','Steering knuckle mounting washer','94622-41400','',None),
]
def pid(n):return ('engine.brakes.' if n=='vented-disc' else 'engine.suspension.')+'front_hub_'+n.replace('-','_')
p=P/'parts.json';m=json.loads(p.read_text());new=[]
for n,ru,en,ref,variant,dims in rows:
 asset='public/parts/raum-5efe/front-hub-'+n+'.glb';assert (P.parent.parent/asset).exists(),asset
 q=dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant='Toyota Raum EXZ10 2WD 2000; '+variant.rstrip('; '),oemReference=ref,dimensionsMm=dims,origin='glTF metres Y up; local X toward wheel, cotter pin local Z transverse',sources=src,geometryCertainty=note)
 if n in ('knuckle-lh','knuckle-rh'):q['geometryCertainty']+=' Внутренний отлив рулевого рычага и отверстие наконечника вынесены от условной геометрии тормозного диска; положение не измерено.'
 if n in ('axle-nut','axle-cotter-pin','knuckle-strut-nut'):q['minimumTriangles']=48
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
 return dict(id=id,title=title,subtitle=subtitle,group='suspension',description=note+' '+extra,direction=[1.3,.8,1.5],sources=src,groups=groups,initialVisible=visible,**kwargs)
def one(side):
 gs=[];vis=[]
 def group(id,title):
  q=dict(id=id,title=title,instances=[]);gs.append(q);return q['instances']
 def put(g,id,n,pos=(0,0,0),ex=(0,0,0),rot=(0,0,0),visible=False):
  part=n if n.startswith('engine.') else pid(n)
  q=dict(id=id,partId=part,position=mm(pos),rotation=rnd(rot),explode=mm(ex));g.append(q)
  if visible:vis.append(id)
 g=group('spindle','Существующий наружный ШРУС (шлицевой хвостовик)')
 put(g,'existing-outer-housing','engine.transmission.front_axle_outer_housing',ex=(-175,0,0),visible=True)
 g=group('knuckle','Поворотный кулак и крепёж стойки')
 put(g,'knuckle','knuckle-'+side,(48,0,0),(-115,0,0),visible=True)
 for k,y in enumerate([63,84],1):
  put(g,f'strut-bolt-{k}','knuckle-strut-bolt',(38,y,0),(-80,35,0),visible=True)
  put(g,f'strut-nut-{k}','knuckle-strut-nut',(17,y,0),(-150,55,0),visible=True)
  put(g,f'strut-washer-{k}','knuckle-strut-washer',(24,y,0),(-130,45,0),visible=True)
 g=group('bearing','Двухрядный подшипник: обоймы, сепараторы, отдельные шарики')
 put(g,'bearing-outer','bearing-outer-race',(48,0,0),(-65,0,0))
 for j,x in enumerate([40.5,55.5],1):
  sign=(-1 if j==1 else 1)
  put(g,f'bearing-inner-{j}','bearing-inner-race',(x,0,0),(sign*62,-35,0))
  put(g,f'bearing-cage-{j}','bearing-cage',(x,0,0),(sign*78,-60,0))
  for k in range(14):
   a=2*pi*k/14
   put(g,f'bearing-ball-{j}-{k+1:02d}','bearing-ball',(x,27*cos(a),27*sin(a)),(sign*104,40*cos(a),40*sin(a)))
 put(g,'bearing-snap','bearing-snap',(65,0,0),(70,20,0))
 put(g,'seal-inner','seal-inner',(29,0,0),(-100,0,0))
 put(g,'seal-outer','seal-outer',(67,0,0),(90,0,0))
 g=group('hub','Ступица, четыре шпильки, гайка, колпачок и шплинт')
 put(g,'hub','flange',(70,0,0),(95,0,0),visible=True)
 for j in range(4):
  a=j*pi/2;put(g,f'stud-{j+1}','stud',(70,50*cos(a),50*sin(a)),(150,22*cos(a),22*sin(a)),visible=True)
 put(g,'axle-nut','axle-nut',(72,0,0),(185,0,0),visible=True)
 put(g,'lock-cap','axle-lock-cap',(79,0,0),(225,0,0),visible=True)
 put(g,'cotter','axle-cotter-pin',(79,0,0),(265,25,0),visible=True)
 g=group('disc','Вентилируемый тормозной диск')
 put(g,'disc','vented-disc',(82,0,0),(175,-50,0),visible=True)
 label='Левая' if side=='lh' else 'Правая'
 return assembly('front_hub_'+side,f'{label} передняя ступица и поворотный кулак Toyota Raum','Подшипник · обоймы · шарики · тормозной диск · шпильки · кулак',gs,vis,'Размеры аналога подшипника 38×71×33/30 мм (LYNXauto/Febest), диска 254×18 мм, высота 43 мм, центр 55 мм, PCD 100 мм (ERA/Nipparts). Форма кулака, 14 шариков на ряд, 32 вентиляционные лопатки и позиции учебные. Суппорт, колодки, стойка и нижний рычаг пока не добавлены. Шлицевой наружный корпус переиспользован из привода.')
lh=one('lh');rh=one('rh')
tp=P/'transmission_layouts.json';td=json.loads(tp.read_text());drives=next(x for x in td['assemblies'] if x['id']=='front_drive_axles')
previous={i['id']:i for g in drives['groups'] for i in g['instances']}
groups=[];sections=[];vis=[]
for a,side in [(lh,'lh'),(rh,'rh')]:
 target=previous[side+'/outer-housing'];B=mat(target['rotation']);off=target['position']
 sec=dict(id=side,title=('Левая ступица и кулак' if side=='lh' else 'Правая ступица и кулак'),sourceAssembly=a['id'],groupIds=[]);sections.append(sec)
 for g in a['groups']:
  q=dict(id=side+'__'+g['id'],title=g['title'],instances=[])
  for i in g['instances']:
   uid=side+'/'+i['id'];j={**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'position':add(off,vec(B,i['position'])),'rotation':euler(matmul(B,mat(i['rotation']))),'explode':add(vec(B,i['explode']),[-.08 if side=='lh' else .08,0,0]),'sectionExplode':[-.15 if side=='lh' else .15,0,0]}
   if i['id']=='existing-outer-housing':j['position']=target['position'];j['rotation']=target['rotation']
   q['instances'].append(j)
   if i['id'] in a['initialVisible']:vis.append(uid)
  groups.append(q);sec['groupIds'].append(q['id'])
pair=assembly('front_wheel_ends','Передние ступицы и кулаки EXZ10 — общая компоновка','Два поворотных кулака · два подшипника · два вентилируемых диска',groups,vis,'Две ступицы размещены относительно существующих наружных ШРУСов. Условные оси соответствуют визуальным приводам, не замерам углов установки колёс.',sections=sections,physicalAliases={})
td['assemblies']=[a for a in td['assemblies'] if a['id'] not in (lh['id'],rh['id'],pair['id'])]+[lh,rh,pair]
tp.write_text(json.dumps(td,ensure_ascii=False,separators=(',',':'))+'\n')
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());v=next(q for q in vd['assemblies'] if q['id']=='vehicle_systems')
v['groups']=[g for g in v['groups'] if not g['id'].startswith('wheelends-')]
v['sections']=[s for s in v['sections'] if not s['id'].startswith('wheelends-')]
v['initialVisible']=[i for i in v['initialVisible'] if not i.startswith('wheelends/')]
v['physicalAliases']={k:q for k,q in v['physicalAliases'].items() if not k.startswith('wheelends/')}
old={i['id']:i for g in v['groups'] for i in g['instances']}
for sec in pair['sections']:
 # Spindle-only group is canonical on the axle section; don't include empty group.
 groupset=[x for x in sec['groupIds'] if not x.endswith('__spindle')]
 v['sections'].append({**sec,'id':'wheelends-'+sec['id'],'groupIds':['wheelends-'+x for x in groupset],'sharedInstanceIds':['axles/'+sec['id']+'/outer-housing']})
for g in pair['groups']:
 q=dict(id='wheelends-'+g['id'],title=g['title'],instances=[])
 for i in g['instances']:
  uid='wheelends/'+i['id']
  if i['sourceInstanceId']=='existing-outer-housing':
   target='axles/'+i['id'].split('/')[0]+'/outer-housing'
   assert old[target]['position']==i['position'] and old[target]['rotation']==i['rotation'] and old[target]['partId']==i['partId']
   v['physicalAliases'][uid]=target;continue
  j={**i,'id':uid,'explode':add(mul(i['explode'],.55),[-.34 if i['id'].startswith('lh/') else .34,-.08,0]),'sectionExplode':[-.44 if i['id'].startswith('lh/') else .44,-.08,0]}
  q['instances'].append(j)
  if i['id'] in pair['initialVisible']:v['initialVisible'].append(uid)
 if q['instances']:v['groups'].append(q)
v['subtitle']='Двигатель · АКПП · передние приводы и ступицы · выпуск · топливная система'
v['description']=v['description'].replace('Остов кузова, ступицы, подвеска','Передние ступицы, подшипники, поворотные кулаки и вентилируемые диски добавлены по оценочным положениям хвостовиков наружных ШРУСов. Остов кузова, суппорты, подвеска')
v['sources']=list(dict.fromkeys(v['sources']+src));vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for a in (lh,rh,pair,v):
 ii=[i for g in a['groups'] for i in g['instances']];print(a['id'],len(ii),len({i['partId'] for i in ii}),'overview',len(a['initialVisible']),'sections',len(a.get('sections',[])),'aliases',len(a.get('physicalAliases',{})))
print('NEW_MODELS',len(new))
