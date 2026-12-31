"""Original hydraulic steering models for the EXZ10 RHD layout."""
from pathlib import Path
import json, copy
from math import sin,cos,pi,sqrt,atan2,asin
from front_support_datum import RACK_PADS
P=Path(__file__).resolve().parent
E='https://xparts.kbsr.co.jp/chassis/EXZ10/front-steering-gear-link-05-1997-9705'
D='https://xparts.kbsr.co.jp/catalog/M/d78/d78ef4d90308133b1e13a1b5106af35a.png'
M='https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf'
G='https://www.daitomoparts.com/Panama/img/catalogos/gmb/Steering%20%26%20Suspension%20Parts%202018.pdf#page=103'
src=[E,D,M+'#page=113',M+'#page=114',M+'#page=115',G]
cert='Оригинальная учебная реконструкция реечного механизма гидроусилителя праворульной Toyota Raum EXZ10 2000 2WD по EPC и схеме руководства. Размеры, внутренние профили, зубчатые пары, формы опор, трассы трубок и посадки оценочные. Не заводская CAD, не инструкция по ремонту или регулировке, не верификация гидравлики, прочности и кинематики.'
rows=[
('housing','Литой корпус рулевой рейки с цилиндром','Steering rack cast housing','44240-10050'),
('rack-rod','Рейка с зубчатым участком и поршнем','Power steering rack bar and piston','44204-10040'),
('piston-seal','Тефлоновое кольцо поршня рейки','Rack piston PTFE ring','90562-34002'),
('piston-o-ring','Кольцевое уплотнение поршня','Rack piston O-ring','90301-29005'),
('cylinder-oil-seal','Сальник цилиндра рулевой рейки','Steering cylinder oil seal','90311-22017'),
('rack-bush','Втулка конца рулевой рейки','Rack end bushing','44205-10020'),
('bush-o-ring','Уплотнительное кольцо втулки','Rack bush O-ring','90301-33004'),
('bush-oil-seal','Сальник втулки рейки','Rack bush oil seal','90311-22014'),
('cylinder-stopper','Ограничитель конца цилиндра','Cylinder end stopper','44275-10020'),
('stopper-wire','Проволочное стопорное кольцо','Cylinder end retaining wire','90580-18001'),
('guide-shoe','Направляющая рейки с полукруглым седлом','Rack guide shoe','45504-16060'),
('guide-seat','Седло пружины направляющей','Rack guide spring seat',None),
('guide-spring','Пружина прижима рейки','Rack guide spring','90501-32031'),
('guide-spacer','Дистанционная шайба направляющей','Rack guide spacer','45542-12010'),
('guide-cap','Регулировочная крышка пружины рейки','Rack guide spring cap','45524-16050'),
('guide-locknut','Контргайка крышки направляющей','Rack guide cap locknut','90179-30002'),
('valve-housing','Корпус управляющего клапана ГУР','Steering control valve housing','44022-10040'),
('valve-gasket','Прокладка корпуса управляющего клапана','Valve housing gasket','44218-12020'),
('pinion-shaft','Вал-шестерня с верхним шлицевым концом','Steering pinion shaft','44201-16230 (состав)'),
('valve-spool','Ротор распределительного клапана','Hydraulic control valve spool','44201-16230 (состав)'),
('valve-ptfe-ring','Тефлоновое кольцо управляющего клапана','Control valve PTFE ring','90560-33007'),
('valve-o-ring','Эластичное кольцо управляющего клапана','Valve O-ring',None),
('valve-upper-seal','Верхний сальник управляющего клапана','Upper control valve oil seal','90311-19010'),
('valve-lower-seal','Нижний сальник управляющего клапана','Lower control valve oil seal','90311-26003'),
('valve-spacer','Распорное кольцо управляющего клапана','Control valve spacer','90560-33005'),
('valve-locknut','Контргайка вала управляющего клапана','Control valve shaft locknut','90179-10048'),
('pinion-bottom-cap','Нижняя крышка корпуса рейки','Rack housing cap','44283-16010'),
('valve-upper-bearing','Верхний подшипник управляющего клапана','Upper control valve bearing','90363-19007'),
('valve-center-bearing','Средний подшипник управляющего клапана','Center control valve bearing','90364-22006'),
('valve-lower-bearing','Нижний подшипник управляющего клапана','Lower control valve bearing','90363-12009'),
('valve-union-seat','Коническое седло штуцера клапана','Control valve pressure union seat','90410-05006'),
('valve-bolt','Болт крепления корпуса управляющего клапана','Control valve housing mounting bolt','91611-60825 / 91611-B0825'),
('inner-joint-socket','Корпус внутреннего шарнира рулевой тяги','Inner tie rod spherical socket','45503-19185 (состав)'),
('inner-joint-rod','Рулевая тяга с шаровой головкой','Inner steering tie rod','45503-19185 (состав)'),
('claw-washer','Стопорная шайба рулевой тяги с усиками','Steering rack end claw washer','90214-12002'),
('bellows','Гофрированный пыльник рулевой рейки','Steering rack rubber bellows','45535-10060'),
('boot-large-clamp','Большой хомут пыльника рейки','Large rack boot clamp','90461-08718'),
('boot-small-clamp','Малый хомут чехла рулевой тяги','Small rack boot clamp','90467-17021'),
('boot-clamp-screw','Винт хомута пыльника','Steering rack boot clamp screw','90149-30004'),
('outer-joint-housing','Корпус наконечника рулевой тяги','Outer tie rod end housing','45046-19206 (состав)'),
('outer-joint-liner','Полимерный вкладыш наконечника','Outer tie rod socket liner','45046-19206 (состав)'),
('outer-joint-stud','Шаровый палец наконечника с отверстием шплинта','Outer tie rod ball stud','45046-19206 (состав)'),
('outer-joint-boot','Резиновый защитный чехол наконечника','Outer tie rod dust boot','45046-19206 (состав)'),
('outer-joint-retainer','Стопорное кольцо чехла наконечника','Outer tie rod dust boot retainer','45046-19206 (состав)'),
('outer-joint-castle-nut','Корончатая гайка пальца наконечника','Outer tie rod castle nut','90171-12028'),
('outer-joint-cotter-pin','Шплинт корончатой гайки наконечника','Outer tie rod cotter pin','95381-03220'),
('rack-end-locknut','Контргайка регулировки длины рулевой тяги','Steering tie rod length locknut','90170-12018'),
('rack-grommet-one','Резиновая опора корпуса рейки №1','Rack housing grommet No.1','45516-16060'),
('rack-grommet-two','Резиновая опора корпуса рейки №2','Rack housing grommet No.2','45517-10070'),
('rack-mount-bracket','Штампованный кронштейн рулевой рейки','Steering rack mount saddle bracket','45514-46010'),
('rack-mount-bolt','Болт крепления кронштейна рулевой рейки','Rack housing mounting bolt','90119-10851'),
('pressure-tube-one','Трубка давления правого поворота','Right turn pressure tube','44418-10020'),
('pressure-tube-two','Трубка давления левого поворота','Left turn pressure tube','44419-10020'),
('tube-o-ring','Кольцевое уплотнение напорной трубки','Steering turn pressure tube O-ring','90080-30023'),
('tube-union-nut','Гайка штуцера напорной трубки','Pressure tube union nut',None)]
def pid(n):
 if n=='shared-mount-nut':return 'engine.mounting.nut_10088'
 return 'engine.steering.rack_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text());new=[]
for n,ru,en,oem in rows:
 asset='public/parts/raum-5efe/steering-rack-'+n+'.glb';assert (P.parent.parent/asset).is_file(),asset
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant='Toyota Raum EXZ10 2000 2WD RHD; учебная реконструкция',oemReference=oem,dimensionsMm=None,origin='glTF metres, X lateral Y up Z forward; native hardware datum',sources=src,geometryCertainty=cert,minimumTriangles=48))
reg['parts']=[x for x in reg['parts'] if not x['id'].startswith('engine.steering.rack_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
def mm(v):return [round(x/1000,9) for x in v]
def group(id,title):return dict(id=id,title=title,instances=[])
def put(g,id,n,pos=(0,0,0),rot=(0,0,0),exp=(0,80,0),visible=True):
 g['instances'].append(dict(id=id,partId=pid(n),position=mm(pos),rotation=[round(x,9) for x in rot],explode=mm(exp),_visible=visible))
def xrot(s):
 d=[x/sqrt(sum(y*y for y in s)) for x in s];return (0,atan2(-d[2],d[0]),asin(d[1]))
def R(v,rot):
 x,y,z=rot;a,b,c=v
 a,b=cos(z)*a-sin(z)*b,sin(z)*a+cos(z)*b
 a,c=cos(y)*a+sin(y)*c,-sin(y)*a+cos(y)*c
 b,c=cos(x)*b-sin(x)*c,sin(x)*b+cos(x)*c
 return (a,b,c)
def add(a,b,k=1):return tuple(x+y*k for x,y in zip(a,b))
def assembly(id,title,sub,groups):
 vis=[i['id'] for g in groups for i in g['instances'] if i.pop('_visible')]
 return dict(id=id,title=title,subtitle=sub,group='steering',description=cert,sources=src,direction=[1.2,.7,1.6],groups=groups,initialVisible=vis)
b=group('housing','Корпус и гидравлическая рейка')
put(b,'housing','housing',exp=(0,-130,0))
put(b,'rack','rack-rod',exp=(0,125,40),visible=False)
put(b,'seal','piston-seal',(-120,0,0),exp=(0,160,80),visible=False);put(b,'piston-o-ring','piston-o-ring',(-120,0,0),exp=(0,210,100),visible=False)
put(b,'cylinder-oil-seal','cylinder-oil-seal',(-430,0,0),exp=(-120,100,0),visible=False)
for n,x in [('rack-bush',230),('bush-o-ring',230),('bush-oil-seal',211),('cylinder-stopper',251),('stopper-wire',253)]:
 put(b,n,n,(x,0,0),exp=(100+(x-230)*4,120,40),visible=False)
g=group('guide','Направляющая рейки, пружина и регулировочная крышка')
for j,(n,z) in enumerate([('guide-shoe',18),('guide-seat',28.5),('guide-spacer',32),('guide-spring',43.5),('guide-cap',58),('guide-locknut',59.5)]):
 put(g,n,n,(140,0,z),(pi/2 if j>=4 else -pi/2,0,0),(0,25,90+j*35),j>=4)
v=group('valve','Вал-шестерня, гидравлический распределитель и подшипники')
put(v,'valve-housing','valve-housing',(140,54,-18),exp=(40,140,0))
put(v,'gasket','valve-gasket',(140,31,-18),exp=(40,90,15),visible=False)
put(v,'pinion','pinion-shaft',(140,10,-18),exp=(-80,150,25),visible=False)
put(v,'rotor','valve-spool',(140,53,-18),exp=(95,180,40),visible=False)
for j,y in enumerate((43,53,63)):
 put(v,'ptfe-'+str(j),'valve-ptfe-ring',(140,y,-18),exp=(130,170+j*35,40),visible=False)
for j,y in enumerate((48,58)):
 put(v,'valve-o-ring-'+str(j),'valve-o-ring',(140,y,-18),exp=(150,190+j*35,65),visible=False)
for n,y in [('valve-upper-seal',84.5),('valve-lower-seal',26.5),('valve-spacer',70.5),('valve-upper-bearing',76.5),('valve-center-bearing',34.5),('valve-lower-bearing',-20.5),('valve-locknut',-28.5),('pinion-bottom-cap',-36)]:
 put(v,n,n,(140,y,-18),exp=(80,110+2*abs(y),-40),visible=n=='pinion-bottom-cap')
for j,(x,z) in enumerate([(114,1),(114,-37),(166,1),(166,-37)]):put(v,'valve-bolt-'+str(j),'valve-bolt',(x,38,z),exp=(x-140,160,z-18))
for j,(y,z) in enumerate([(51,-46),(63,10)]):put(v,'union-seat-'+str(j),'valve-union-seat',(140,y,z),(pi/2,0,0),(75,120,50 if z>0 else -50))
t=group('pipes','Трубки давления на корпусе рейки')
for j,n in enumerate(('pressure-tube-one','pressure-tube-two'),1):put(t,'tube-'+str(j),n,exp=(0,75,60*j))
for j,(x,y,z) in enumerate([(140,51,-50.5),(-368,5,-32),(140,63,14.5),(90,5,32)],1):
 put(t,'tube-nut-'+str(j),'tube-union-nut',(x,y,z),(pi/2,0,0),(30,60,40))
 put(t,'tube-seal-'+str(j),'tube-o-ring',(x,y,z+(3.5 if z<0 else -3.5)),(pi/2,0,0),(50,45,70),False)
m=group('mounts','Две опоры, хомуты и крепление корпуса')
for j,(x,_,z) in enumerate(RACK_PADS,1):
 put(m,'grommet-'+str(j),'rack-grommet-one' if j==1 else 'rack-grommet-two',(x,0,0),exp=(0,70,0))
 put(m,'bracket-'+str(j),'rack-mount-bracket',(x,0,0),exp=(0,95,0))
 for k,zz in enumerate((-36,36),1):
  put(m,'mount-bolt-'+str(j)+'-'+str(k),'rack-mount-bolt',(x,-19.2,zz),exp=(0,125,zz))
  put(m,'mount-nut-'+str(j)+'-'+str(k),'shared-mount-nut',(x,-37,zz),exp=(0,-115,zz))
# Position steering ball stud axis exactly in the previously modelled knuckle bore.
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');old={i['id']:i for q in car['groups'] for i in q['instances']};ORIG=(0,-26,-400)
ends=[]
for side,sg,startx in [('lh',-1,-480),('rh',1,280)]:
 i=old['wheelends/'+side+'/knuckle'];rot=i['rotation'];p=add(tuple(x*1000 for x in i['position']),R((-62,0,65 if side=='lh' else -65),rot));ax=R((0,1,0),rot)
 ball=add(add(p,ORIG,-1),ax,-34);start=(startx,0,0);direction=tuple(x-y for x,y in zip(ball,start));r=xrot(direction);frm=R((1,0,0),r)
 q=group('end-'+side,'Левая рулевая тяга и наконечник' if side=='lh' else 'Правая рулевая тяга и наконечник');ends.append(q)
 # The large flange remains coaxial with the housing, the rubber boot
 # bends toward the tie rod. Separate visual left/right transforms reuse one asset.
 bootrot=(atan2(-frm[1],frm[2]),pi,0) if sg<0 else (atan2(frm[1],-frm[2]),0,0)
 for n,vis,off in [('inner-joint-socket',False,6.5),('inner-joint-rod',True,6.5),('claw-washer',False,5.0)]:
  put(q,side+'-'+n,n,add(start,frm,off),r,(sg*100,100,0),vis)
 put(q,side+'-bellows','bellows',start,bootrot,(sg*100,100,0),True)
 put(q,side+'-boot-large-clamp','boot-large-clamp',add(start,(sg,0,0),-19),bootrot,(sg*120,100,35))
 bt=R((cos(32.7*pi/180),0,-sin(32.7*pi/180)),bootrot);put(q,side+'-boot-small-clamp','boot-small-clamp',add(start,bt,124),xrot(bt),(sg*120,100,35))
 put(q,side+'-rack-end-locknut','rack-end-locknut',add(start,frm,201), (0,atan2(-frm[2],frm[0]),asin(frm[1])-pi/2),(sg*120,100,35))
 put(q,side+'-boot-clamp-screw','boot-clamp-screw',add(add(start,(sg,0,0),-19),R((0,30.5,0),bootrot)),bootrot,(sg*130,120,55),False)
 for n,vis in [('outer-joint-housing',True),('outer-joint-liner',False)]:
  put(q,side+'-'+n,n,ball,r if n=='outer-joint-housing' else rot,(sg*130,150,30),vis)
 for n,y,vis in [('outer-joint-stud',0,True),('outer-joint-boot',0,True),('outer-joint-retainer',0,True),('outer-joint-castle-nut',49,True),('outer-joint-cotter-pin',51,True)]:
  put(q,side+'-'+n,n,add(ball,ax,y),rot,(sg*140,130+y*3,45),vis)
rack=assembly('steering_rack','Рулевой механизм с гидроусилителем Toyota Raum EXZ10','Корпус · рейка · распределитель · направляющая · тяги и уплотнения',[b,g,v,t,m,*ends])
# Additional detailed assembly for the compact valve, excluding unrelated
# vehicle parts; the full vehicle uses only the original rack instance IDs.
vv=copy.deepcopy(v)
for i in vv['instances']:
 i['position']=[round(x-y,9) for x,y in zip(i['position'],(.140,.040,-.018))];i['_visible']=i['id'] in rack['initialVisible']
valve=assembly('steering_rack_valve','Управляющий клапан рулевой рейки Toyota Raum','Шестерня · распределительный ротор · подшипники · уплотнения',[vv])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ad['assemblies']=[a for a in ad['assemblies'] if a['id'] not in (rack['id'],valve['id'])]+[rack,valve];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='steering-rack';car['groups']=[q for q in car['groups'] if not q['id'].startswith(prefix+'-')];car['sections']=[q for q in car['sections'] if not q['id'].startswith(prefix+'-')];car['initialVisible']=[x for x in car['initialVisible'] if not x.startswith(prefix+'/')]
sec=dict(id=prefix+'-main',title=rack['title'],sourceAssembly=rack['id'],groupIds=[]);car['sections'].append(sec)
for g in rack['groups']:
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'position':add(i['position'],mm(ORIG)),'sourceAssembly':rack['id'],'sourceInstanceId':i['id'],'sectionExplode':[0,-.15,-.20]})
  if i['id'] in rack['initialVisible']:car['initialVisible'].append(uid)
 car['groups'].append(q)
car['sources']=list(dict.fromkeys(car['sources']+src));warn=' Рулевая рейка добавлена к ранее созданным поворотным кулакам и опоре; геометрия и размещение условны.'
if warn not in car['description']:car['description']+=warn
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for a in (rack,valve,car):
 ii=[i for g in a['groups'] for i in g['instances']];print(a['id'],len(ii),len({i['partId'] for i in ii}),len(a['initialVisible']),len(a.get('sections',[])),len(a.get('physicalAliases',{})))
