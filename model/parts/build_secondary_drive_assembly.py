"""Source-local four-PK secondary layout and dual-belt comparison."""
import json
from pathlib import Path
from secondary_drive_datum import centres,SECONDARY_X,PRIMARY_X,SECONDARY_LENGTH,MANUAL
P=Path(__file__).resolve().parent
EPC='https://xparts.kbsr.co.jp/chassis/EXZ10/v-belt-05-1997-9705'
PIC='https://xparts.kbsr.co.jp/catalog/M/94b/94bcbe2c6fe416adeafeccf78a151803.png'
PK='https://www.continental-industry.com/getmedia/f9f4795f-11e7-4c54-a170-75634f11afd0/ptg1013-deenesfritru-applicationguide.pdf#page=582'
PS='https://xparts.kbsr.co.jp/chassis/EXZ10/vane-pump-reservoir-power-steering-05-1997-9705'
AC='https://xparts.kbsr.co.jp/chassis/EXZ10/heating-air-conditioning-compressor-05-1997-9705'
p=P/'parts.json';m=json.loads(p.read_text())
parts={i['id']:i for i in m['parts']}
for id in ['engine.drive.ac_ps_belt','engine.shortblock.crank_pulley_secondary','engine.aircon.clutch_rotor','engine.pspump.pulley']:
 i=parts[id];i['sources']=list(dict.fromkeys(i['sources']+[EPC,PIC,MANUAL,PK]))
 note=' Secondary 4PK1100 loop matches the manual topology on the opposite side of the primary belt, with visually estimated centre spacing and pulley diameters; no installed dimensions or tension claimed.'
 if note not in i['geometryCertainty']:i['geometryCertainty']+=note
p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
p=P/'assemblies.json';m=json.loads(p.read_text());by={a['id']:a for a in m['assemblies']}
wc=centres()
def inst(name,p,pos,exp):return dict(id=name,partId=p,position=list(pos),rotation=[0,0,0],explode=list(exp))
items=[inst('belt','engine.drive.ac_ps_belt',[0,0,0],[.18,0,0]),
 inst('secondary-crank-pulley','engine.shortblock.crank_pulley_secondary',wc[0],[-.10,-.035,0]),
 inst('compressor-pulley','engine.aircon.clutch_rotor',wc[1],[-.08,-.04,-.02]),
 inst('ps-pulley','engine.pspump.pulley',wc[2],[-.08,.055,-.03])]
assert all(i['partId'] in parts for i in items)
sec=dict(id='secondary_accessory_drive',title='Привод кондиционера и гидроусилителя 5E-FE',subtitle='4PK1100 · отдельный ведущий шкив · четыре ручья',group='drive',description='Замкнутый четырехручьевой ремень привода насоса ГУР и компрессора кондиционера с отдельным шкивом коленвала по топологии схемы руководства Toyota Raum, стр. 24 и 30. Шаг 3,56 мм, номинал ремня 1100 мм по каталогу аналога; центры и диаметры шкивов, профиль и посадки оценочные. Это не заводская размерная компоновка и не инструкция по установке или натяжению.',sources=[EPC,PIC,MANUAL,PK,PS,AC]+parts['engine.drive.ac_ps_belt']['sources'],direction=[1.65,.65,-1.2],groups=[dict(id='belt',title='Четыре физических детали',instances=items)],beltDatum=dict(nominalEffectiveLengthMm=SECONDARY_LENGTH,pulleyCenters=[list(w) for w in wc],visualPlaneX=SECONDARY_X))
# A separate comparison view, not a second copy in the complete engine.
first=by['accessory_drive'];ori=next(g for g in first['groups'] if g['id']=='belt')
primary=[{**i,'id':'primary-'+i['id'],'explode':[i['explode'][0]-.10,*i['explode'][1:]]} for i in ori['instances']]
dualitems=[{**i,'id':'secondary-'+i['id'],'position':[round(i['position'][0]+SECONDARY_X-PRIMARY_X,8),*i['position'][1:]],'explode':[i['explode'][0]+.10,*i['explode'][1:]]} for i in items]
dual=dict(id='dual_accessory_drive',title='Два ременных привода двигателя 5E-FE',subtitle='4PK820 и 4PK1100 · два отдельных ведущих шкива на одной оси',group='drive',description='Сравнение двух независимых замкнутых ремней по схеме расположения руководства. Каждый ремень виден на своей плоскости, общая ось коленвала имеет два отдельных шкива. Компрессор и ГУР находятся с другой стороны от генератора и помпы. Центры и диаметры визуальные; не использовать для регулировки, изготовления или выбора деталей. Реальные положения в машине зависят от исполнения.',sources=list(dict.fromkeys(first['sources']+sec['sources'])),direction=[1.55,.65,1.3],groups=[dict(id='primary',title='Генератор и водяной насос 4PK820',instances=primary),dict(id='secondary',title='Кондиционер и ГУР 4PK1100',instances=dualitems)])
m['assemblies']=[a for a in m['assemblies'] if a['id'] not in {sec['id'],dual['id']}]+[sec,dual]
p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
print('Secondary drive:',wc,'4 unique; dual drive 8 unique')
