"""Physical accessory drive models and aligned illustrative 4PK820 assembly.

The three axis positions are solved for the manufacturer's nominal path
length using the already modelled pulley radii. This is a demonstrative
layout rather than measured engine mounting coordinates.
"""
import math,json
from pathlib import Path
P=Path(__file__).resolve().parent
pi=math.pi
EPC='https://xparts.kbsr.co.jp/chassis/EXZ10/v-belt-05-1997-9705'
B='https://masuma.parts/product/drive-v-ribbed-belt-masuma-4pk-820-30303/'
M='https://masuma.parts/find-car-parts/toyota-raum-exz10-1598/accessory-drive-belt-141/'
PK='https://www.continental-industry.com/getmedia/f9f4795f-11e7-4c54-a170-75634f11afd0/ptg1013-deenesfritru-applicationguide.pdf#page=582'
X='https://xparts.kbsr.co.jp/chassis/EXZ10/radiator-water-outlet-05-1997-9705'
S='https://xparts.kbsr.co.jp/chassis/EXZ10/mounting-05-1997-9705'
F='https://xparts.kbsr.co.jp/chassis/EXZ10/fuel-injection-system-05-1997-9705'
rows=[
 ('alternator-belt','Ремень генератора и помпы 4PK820','Alternator and water pump accessory belt','99364-20820',[EPC,B,M,PK],820),
 ('ac-ps-belt','Ремень кондиционера и ГУР 4PK1100','Air conditioning and power steering belt','99364-91100',[EPC,M,PK],1100),
 ('adjusting-bar','Регулировочная планка генератора','Fan belt adjusting bar','16381-11030',[X],None),
 ('adjuster-bolt','Болт регулировочной планки','Alternator adjusting bolt','91511-60840',[F,X],None),
 ('pivot-bolt','Поворотный болт генератора','Alternator pivot bolt','90105-10111',[S],None),
 ('pivot-spacer','Втулка кронштейна генератора','Alternator mounting bracket bush','90387-10013',[S],None),
 ('alternator-bracket','Нижний кронштейн генератора №1','Alternator bracket No.1','12511-11020',[S],None),
 ('bracket-bolt','Болт кронштейна генератора','Alternator bracket fixing bolt','90119-08173',[S],None),
]
def pid(s):return 'engine.drive.'+s.replace('-','_')
p=P/'parts.json';m=json.loads(p.read_text());new=[]
for name,ru,en,oem,refs,length in rows:
 variant='EXZ10 5E-FE; визуальная реконструкция'
 if length:variant+='; номинал по каталогу аналога; монтажная трасса демонстрационная'
 if name=='ac-ps-belt':variant+='; вариант с кондиционером и ГУР, точная комплектация по VIN'
 if 'bolt' in name:variant+='; размеры и исполнение крепежа оценочные'
 new.append(dict(id=pid(name),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/accessory-'+name+'.glb',variant=variant,oemReference=oem,dimensionsMm={'nominalEffectiveLength':length,'ribPitch':3.56,'nominalVisualWidth':14.24} if length else None,origin='local visual datum, glTF Y-up metres',sources=refs,geometryCertainty='Original educational geometry. Nominal effective belt length from replacement manufacturer and PK pitch from standards catalogue; visual pulley diameters, centres, cross-section, materials, bracket dimensions and fastener geometry estimates. No repair tension, fit or factory dimensions asserted.'))
assert all((P.parent.parent/i['asset']).is_file() for i in new)
m['parts']=[i for i in m['parts'] if not i['id'].startswith('engine.drive.')]+new
# Existing pulley identities retained; replace geometry with four visible
# pitch-matched grooves. No duplicate physical pulley models.
for i in m['parts']:
 if i['id'] in ('engine.shortblock.crank_pulley','engine.cooling.pump_pulley','engine.charging.pulley'):
  i['sources']=list(dict.fromkeys(i['sources']+[EPC,B,PK]))
  note=' Four visual matching 3.56 mm PK grooves based on 4PK820 nominal profile; pulley radius and actual installed position illustrative.'
  if note not in i['geometryCertainty']:i['geometryCertainty']+=note
p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
# Same exact effective path calculation used by geometry script.
BASE=[(0,0,56),(186,65,55),(137,181,29)]
def angles(w):
 return [math.atan2(w[(j+1)%len(w)][1]-z,w[(j+1)%len(w)][0]-y)-math.acos((r-w[(j+1)%len(w)][2])/math.hypot(w[(j+1)%len(w)][0]-y,w[(j+1)%len(w)][1]-z)) for j,(y,z,r) in enumerate(w)]
def length(w):
 a=angles(w)
 return sum(math.sqrt((w[(j+1)%len(w)][0]-y)**2+(w[(j+1)%len(w)][1]-z)**2-(r-w[(j+1)%len(w)][2])**2)+r*((a[j]-a[j-1])%math.tau) for j,(y,z,r) in enumerate(w))
lo,hi=.55,1.8
for _ in range(70):
 s=(lo+hi)/2
 if length([(y*s,z*s,r) for y,z,r in BASE])<820:lo=s
 else:hi=s
s=(lo+hi)/2;w=[(y*s,z*s,r) for y,z,r in BASE]
assert abs(length(w)-820)<.0001
wc=[(0,round(y/1000,8),round(z/1000,8)) for y,z,r in w]
# Belt plane at X=0 in assembly; global X=.263. Alternator bracket actual
# model axis nominal -20mm behind alternator's front datum, visual only.
eary=wc[2][1];earz=wc[2][2]+.063
otherz=wc[2][2]-.063
earx=-.043
# Align an adjusting bar from representative block attachment to alternate
# ear. Matrix maps local plate XY axes into global YZ; only a visual fit.
fixed=[earx,.237,.051]
dy=eary-fixed[1];dz=otherz-fixed[2];norm=math.hypot(dy,dz)
v=[0,dy/norm,dz/norm];u=[0,v[2],-v[1]]
# local slot centre on design bar x~.019,y~.120
a=math.atan2(.019,.120);c=math.cos(a);ss=math.sin(a)
U=[c*u[k]+ss*v[k] for k in range(3)];V=[-ss*u[k]+c*v[k] for k in range(3)]
R=[[U[k],V[k],[1,0,0][k]] for k in range(3)]
def euler(a):
 y=math.asin(max(-1,min(1,a[0][2])))
 if abs(a[0][2])<.9999999:x=math.atan2(-a[1][2],a[2][2]);z=math.atan2(-a[0][1],a[0][0])
 else:x=math.atan2(a[2][1],a[1][1]);z=0
 return [round(x,9),round(y,9),round(z,9)]
groups=[]
def g(id,title):
 a=dict(id=id,title=title,instances=[]);groups.append(a);return a['instances']
def i(g,id,p,pos,rot=(0,0,0),exp=(0,0,0)):
 g.append(dict(id=id,partId=p,position=list(pos),rotation=list(rot),explode=list(exp)))
drive=g('belt','Один замкнутый поликлиновой ремень и три шкива')
i(drive,'belt',pid('alternator-belt'),[0,0,0],exp=[.21,0,0])
i(drive,'crank-pulley','engine.shortblock.crank_pulley',wc[0],exp=[-.09,-.04,0])
i(drive,'pump-pulley','engine.cooling.pump_pulley',wc[1],exp=[-.09,.06,-.03])
i(drive,'alternator-pulley','engine.charging.pulley',wc[2],[0,0,-pi/2],[-.09,.01,.05])
adjust=g('adjuster','Регулировочная планка и два болта')
i(adjust,'adjusting-bar',pid('adjusting-bar'),fixed,euler(R),[-.17,.07,.01])
i(adjust,'fixed-bolt',pid('adjuster-bolt'),[earx+.012,fixed[1],fixed[2]],[0,0,-pi/2],[.12,.07,.01])
i(adjust,'adjustment-bolt',pid('adjuster-bolt'),[earx+.014,eary,otherz],[0,0,-pi/2],[.12,.02,-.04])
pivot=g('mount','Нижний кронштейн, втулка и крепления')
i(pivot,'alternator-bracket',pid('alternator-bracket'),[earx,eary,earz],exp=[-.14,-.025,.095])
i(pivot,'pivot-bolt',pid('pivot-bolt'),[earx+.034,eary,earz],[0,0,-pi/2],[.16,0,.10])
i(pivot,'pivot-spacer',pid('pivot-spacer'),[earx,eary,earz],[0,0,-pi/2],[-.07,.055,.10])
for j,x in enumerate([-21,21],1):
 i(pivot,'bracket-bolt-'+str(j),pid('bracket-bolt'),[earx+x/1000,eary,earz-.110],[pi/2,0,0],[-.10,-.03,.10])
a=dict(id='accessory_drive',title='Привод генератора и водяного насоса 5E-FE',subtitle='4PK820 · четыре ручья · регулировка и крепление',group='drive',description='Учебная схема трёх шкивов и одного замкнутого четырёхручьевого ремня. Номинал 4PK820 и шаг 3,56 мм подтверждены каталогами аналогов; реальные диаметры и положение шкивов, механизм регулировки и размеры крепления визуальные. Второй ремень 4PK1100 для версии с кондиционером и ГУР представлен в отдельной сборке; оба ремня доступны в сравнительной сборке. Нельзя использовать как заводской чертёж, инструкцию по натяжению или подтверждение совместимости.',sources=[EPC,B,M,PK,X,S,F],direction=[1.75,.65,1.2],groups=groups,beltDatum=dict(nominalEffectiveLengthMm=820,pulleyCenters=wc,visualPlaneX=.263))
p=P/'assemblies.json';m=json.loads(p.read_text());m['assemblies']=[x for x in m['assemblies'] if x['id']!=a['id']]+[a];p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
items=[j for g in groups for j in g['instances']]
print('drive',len(items),'instances',len({j['partId'] for j in items}),'unique', 'centers',wc,'new parts',len(new))
