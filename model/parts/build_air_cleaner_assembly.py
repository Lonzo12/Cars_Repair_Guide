"""Source-local air cleaner with reused service models and distinct catalog fasteners."""
import json,math
from pathlib import Path
P=Path(__file__).resolve().parent
EPC='https://xparts.kbsr.co.jp/chassis/EXZ10/air-cleaner-05-1997-9705'
PIC='https://xparts.kbsr.co.jp/catalog/M/176/1762be81d861003449248d7582cd0cf0.png'
T='https://toyotaepc.com/part/'
rows=[
 ('inlet-bracket','Кронштейн впускного воздуховода','Air cleaner inlet duct bracket','17771-11130'),
 ('connector-bracket','Кронштейн соединителя впуска №2','Intake air connector bracket No. 2','17772-11030'),
 ('resonator-clamp','Хомут ответвления к резонатору','Intake hose branch clamp','96111-10380'),
 ('bolt-m6-short','Болт воздуховода с шайбой','Inlet duct bolt with washer','91626-B0620'),
 ('bolt-m6-case','Болт крепления корпуса с шайбой','Cleaner mounting bolt with washer','90119-06770'),
 ('bolt-m8-bracket','Болт крепления кронштейна с шайбой','Bracket bolt with washer','91635-60820'),
 ('nut-m6','Гайка крепления кронштейна','Bracket mounting nut','90179-06216'),
]
def pid(n):return 'engine.air.hardware_'+n.replace('-','_')
p=P/'parts.json';m=json.loads(p.read_text());new=[]
for n,ru,en,oem in rows:
 v=dict(id=pid(n),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/air-hardware-'+n+'.glb',variant='EXZ10 5E-FE; визуально реконструированная разновидность',oemReference=oem,dimensionsMm=None,origin='local visual datum; glTF Y-up, metres',sources=[EPC,PIC,T+oem],geometryCertainty='Original geometry from catalog item type and project interface; bracket bend, installed count, clamp diameter, hardware dimensions and material are interpreted, not factory CAD or a fitment specification.')
 assert (P.parent.parent/v['asset']).exists();new.append(v)
ids={v['id'] for v in new};m['parts']=[v for v in m['parts'] if v['id'] not in ids]+new
by={v['id']:v for v in m['parts']}
duct=by['engine.air.inlet']
duct_note=' Added visual moulded attachment ear with an open through bore that mates with the reconstructed duct bracket; location and dimensions are interpreted.'
if duct_note not in duct['geometryCertainty']:duct['geometryCertainty']+=duct_note
h=by['engine.air.manifold_throttle_housing']
note=' Visual inlet neck tapered to meet project air cleaner hose cuff; bore remains open with illustrative 58 mm internal diameter, not an OEM measured dimension.'
if note not in h['geometryCertainty']:h['geometryCertainty']+=note
# Fasteners use their individual catalog equivalents, never additional
# alternate codes from the supersession list.
p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
pi=math.pi;groups=[]
def add(id,title):
 g=dict(id=id,title=title,instances=[]);groups.append(g);return g['instances']
def inst(g,id,part,pos,exp,rot=(0,0,0)):
 assert part in by,part
 g.append(dict(id=id,partId=part,position=list(pos),rotation=list(rot),explode=list(exp)))
def a(g,id,n,pos,exp,rot=(0,0,0)):
 inst(g,id,'engine.air.'+n,pos,exp,rot)
def hw(g,id,n,pos,exp,rot=(0,0,0)):
 inst(g,id,pid(n),pos,exp,rot)
g=add('case','Разборный корпус и фильтрующий элемент')
a(g,'case','case',[0,0,0],[0,-.15,0])
a(g,'filter','filter',[0,0,0],[0,.11,0])
a(g,'cap','cap',[0,0,0],[0,.25,0])
for n,x in enumerate((-.063,.063),1):
 a(g,f'clip-{n}','clip',[x,-.027,.101],[x*.8,.1,.10])
g=add('ducts','Впускной воздуховод, патрубок и резонатор')
a(g,'hose','hose',[-.105,.031,0],[-.21,.02,0])
a(g,'inlet','inlet',[0,-.067,.105],[.02,-.04,.21])
# Project duct ends share axial datums. Branch neck opens toward hose, not
# a detached object. Exact chassis routing is explicitly not asserted.
a(g,'resonator','resonator',[-.215,.035,.056],[-.13,.04,.14],[-pi/2,0,0])
a(g,'clamp-cleaner','hose_clamp',[-.113,.031,0],[-.10,.13,0])
a(g,'clamp-throttle','hose_clamp',[-.277,.043,-.006],[-.24,.13,0])
hw(g,'clamp-resonator','resonator-clamp',[-.215,.035,.042],[-.13,.14,.11],[pi/2,0,0])
g=add('mounts','Кронштейны и отдельные крепёжные детали')
# Ear hole datums from the existing case mesh. Fastener bearing faces sit on
# the same model; metal brackets continue toward schematic body attachment.
for n,(x,z) in enumerate(((-.083,-.086),(.083,.086)),1):
 hw(g,f'case-bolt-{n}','bolt-m6-case',[x,-.0795,z],[x*.8,-.02,z*.9])
hw(g,'inlet-bracket','inlet-bracket',[.03,-.0575,.218],[.10,-.15,.09],[0,pi/2,0])
hw(g,'inlet-bolt','bolt-m6-short',[.03,-.0565,.218],[.14,.05,.09])
hw(g,'bracket-bolt','bolt-m8-bracket',[.03,-.087,.17],[.18,-.15,.03])
# Resonator's tab is offset to +X from neck, faces Z in this arrangement.
hw(g,'connector-bracket','connector-bracket',[-.167,.035,.094],[-.02,-.09,.17],[pi/2,0,0])
hw(g,'connector-bolt','bolt-m6-short',[-.167,.035,.096],[-.05,.12,.13],[pi/2,0,0])
hw(g,'connector-nut','nut-m6',[-.134,.035,.066],[-.05,-.10,.16],[pi/2,0,0])
ass=dict(id='air_cleaner',title='Воздушный фильтр и впускной тракт Toyota Raum',subtitle='Корпус · фильтр · патрубок · резонатор · крепления',group='air',description='Разборная визуальная реконструкция корпуса воздушного фильтра 17700-11860/11861, крышки, элемента A-1165, двух защёлок, впускного воздуховода, патрубка, резонатора, хомутов и двух различных кронштейнов с крепежом. Номенклатура по EPC, габарит элемента 180×167×51 мм по каталогу Sakura; остальные формы, количество креплений и монтажные координаты оценочные. Альтернативные номера замен не являются дополнительными деталями. Положение воздуховода относительно кузова уточняется; не использовать как заводской чертёж или инструкцию подбора крепежа.',sources=list(dict.fromkeys([EPC,PIC]+by['engine.air.filter']['sources']+[T+oem for _,_,_,oem in rows])),direction=[1.1,.9,1.6],groups=groups)
# Local fit comparison including the same physical throttle housing; engine bay
# references only air_cleaner, not this comparison (no duplicate throttle).
throt=dict(id='throttle-interface',title='Присоединение дроссельного узла',instances=[])
# Local hose distal end -0.285, y+.043 z-.006. A matching inlet face at -0.275
# (10 mm overlap) on the +X side of rotated throttle's body, to maintain bore axis.
inst(throt['instances'],'throttle-housing','engine.air.manifold_throttle_housing',[-.339,.043,-.006],[-.31,.01,0],[0,pi,0])
comparison=dict(id='air_intake_interface',title='Воздушный тракт и дроссель — соединение',subtitle='Проверяемая наглядная компоновка патрубка и входного горла',group='air',description=ass['description']+' Дроссель показан в положении, согласованном с условным диаметром входного горла и общей осью патрубка. Это не измерение реальной посадки.',sources=list(dict.fromkeys(ass['sources']+h['sources'])),direction=[1.1,.9,1.6],groups=groups+[throt])
p=P/'assemblies.json';m=json.loads(p.read_text());m['assemblies']=[v for v in m['assemblies'] if v['id'] not in {ass['id'],comparison['id']}]+[ass,comparison];p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
print('Air cleaner',sum(len(g['instances']) for g in ass['groups']),'physical instances',len({i['partId'] for g in groups for i in g['instances']}),'unique')
