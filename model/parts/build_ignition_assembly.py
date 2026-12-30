"""EXZ10 DIS-2 catalogue assembly, engine-global illustration datums."""
from pathlib import Path
import json,math
from ignition_datum import PLUG_X,PLUG_SEAT_Y,BOOT_Y,BRACKET,COILS,TOWERS,COIL_END_Y,ROUTES,MOUNT_HOLES,HEAD_HOLES
P=Path(__file__).resolve().parent;pi=math.pi
EPC='https://toyotaepc.com/toyota/raum/JP/ignition-coil-spark-plug-glow-plug?model_dir=146110'
PIC='https://toyotaepc.com/diagrams/JP_A2/190368B.webp'
MAN='https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf'
NUM='https://dub-se7en.toyotagtturbo.com/useful_info/OTHER_PDFS/5EFE_Engine_info.pdf#page=1'
AST='https://aftermarket.hitachiastemo.com/japan/ja/automotive/assets/docs/IGCOIL_application_2023_2024.pdf#page=35'
p=P/'parts.json';m=json.loads(p.read_text())
known={v['id']:v for v in m['parts']}
for v in m['parts']:
 if v['id'].startswith('engine.ignition.'):
  v['sources']=list(dict.fromkeys(v['sources']+[EPC,PIC,MAN+'#page=35',MAN+'#page=69',NUM,AST]))
  note=' Система DIS-2 по руководству Raum: две выносные катушки и четыре провода, цвет и четыре контакта разъёма, нумерация цилиндров и номенклатура подтверждены. Форма, размеры, посадки выводов и кронштейна визуально согласованы, но не измерены; это не заводской CAD.'
  prior=v['geometryCertainty'].split(' DIS-2 layout from Raum manual:')[0].split(' Система DIS-2 по руководству Raum:')[0]
  v['geometryCertainty']=prior+note
p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
G=[]
def group(id,title):
 g=dict(id=id,title=title,instances=[]);G.append(g);return g['instances']
def mm(v):return [round(x/1000,8) for x in v]
def item(g,id,part,pos,exp,rot=(0,0,0),title=None):
 pid='engine.ignition.'+part if not part.startswith('engine.') else part
 assert pid in known,pid
 v=dict(id=id,partId=pid,position=mm(pos),rotation=list(rot),explode=mm(exp))
 if title:v['nameRu']=title
 g.append(v)
g=group('plugs','Четыре свечи · нумерация от ремня ГРМ')
for n,x in enumerate(PLUG_X,1):item(g,f'plug-{n}','spark_plug',(x,PLUG_SEAT_Y,0),(x*.12,-110,0),title=f'Свеча цилиндра №{n}')
g=group('leads','Высоковольтные провода и фиксаторы')
for n,x in enumerate(PLUG_X,1):item(g,f'lead-{n}',f'lead_{n}',(x,BOOT_Y,0),(0,38+30*n,(n-2.5)*25),title=f'Провод цилиндра №{n}')
for n,(x,y,z) in enumerate(TOWERS,1):
 # bottom of open connector retainer below the coil tower tip, not on the wire run.
 item(g,f'holder-{n}','tower_holder',(x,y-11,z),(-30,65+17*n,(n-2.5)*28),title=f'Фиксатор вывода №{n}')
item(g,'clamp-three','clamp_1',(-90,381,25),(105,90,55),(0,pi/2,0))
item(g,'clamp-two','clamp_3',(-190,421,58),(-5,120,65),(0,pi/2,0))
item(g,'clamp-bolt','bolt',(-90,385,-4),(125,155,50))
g=group('coils','Две катушки и четыре крепёжных болта')
for pair in ('14','23'):
 x,y,z=COILS[pair];direction=1 if pair=='14' else -1
 item(g,'coil-'+pair,'coil_'+pair,(x,y,z),(-80,65,100*direction),(0,pi/2,0),title='Катушка цилиндров №'+pair[0]+' и №'+pair[1])
 for j,d in enumerate((-38,38),1):
  item(g,f'coil-{pair}-bolt-{j}','coil_mount_bolt',(x,y+5.9,z-d),(-75,155,125*direction+(j-1.5)*22),(0,0,0))
g=group('bracket','Кронштейн, два болта, шпилька и гайка')
item(g,'bracket','coil_bracket',BRACKET,(-145,-30,0),(0,pi/2,0))
for j,h in enumerate((-65,65),1):
 item(g,f'bracket-bolt-{j}','bracket_bolt',(-216.7,BRACKET[1]-15,BRACKET[2]-h),(-170,-15,-h*.8),(0,0,pi/2))
item(g,'bracket-stud','bracket_stud',(-214,BRACKET[1]-15,BRACKET[2]),(-100,-70,0),(0,0,pi/2))
item(g,'bracket-nut','bracket_nut',(-216.7,BRACKET[1]-15,BRACKET[2]),(-210,-70,0),(0,0,pi/2))
ass=dict(id='ignition_system',title='Система зажигания DIS-2 двигателя 5E-FE',subtitle='Четыре свечи · провода · две катушки · крепёж',group='ignition',description='Оригинальная разборная визуальная схема зажигания Toyota Raum EXZ10 5E-FE. Две выносные катушки обслуживают цилиндры 1/4 (серый разъём) и 2/3 (чёрный); цилиндр №1 со стороны ремня ГРМ. Четыре свечи DENSO K16TR11 и четыре провода, отдельные фиксаторы выводов, два зажима, два болта на каждую катушку, общий кронштейн с двумя болтами, шпилькой и гайкой. Комплект проводов не дублируется отдельной физической деталью. Схема размещения и номера подтверждены EPC и руководством, размеры и маршруты проводов, монтажная геометрия и форма внутренних деталей оценочные. Не заводские координаты, не электрическая схема подключения и не инструкция затяжки.',sources=list(dict.fromkeys([EPC,PIC,MAN+'#page=35',MAN+'#page=69',NUM,AST]+known['engine.ignition.spark_plug']['sources'])),direction=[1,.95,-1.6],groups=G)
cover=dict(id='head-cover-context',title='Крышка ГБЦ — физическая деталь',instances=[])
item(cover['instances'],'head-cover','engine.oil.head_cover',(3,330,0),(0,-135,-25))
comparison=dict(id='ignition_on_head',title='Зажигание на крышке головки блока',subtitle='Провода по местам свечей · две катушки',group='ignition',description=ass['description']+' Крышка ГБЦ показана в том же условном положении, что и в моторном отсеке, без дублирования её при полной сборке.',sources=list(dict.fromkeys(ass['sources']+known['engine.oil.head_cover']['sources'])),direction=[1,1.1,-1.6],groups=[cover]+G)
p=P/'assemblies.json';m=json.loads(p.read_text());m['assemblies']=[x for x in m['assemblies'] if x['id'] not in {ass['id'],comparison['id']}]+[ass,comparison];p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
print('Ignition system',sum(len(g['instances']) for g in G),'instances,',len({i['partId'] for g in G for i in g['instances']}),'unique')
