"""Join previously verified physical A244L models and vehicle system views.
This is a provisional, independently inspectable assembly, not measured CAD.
Run after the transmission builders and build_fuel_lines_assemblies.py.
"""
from pathlib import Path
import json,math,copy
from math import pi
P=Path(__file__).resolve().parent
tp=P/'transmission_layouts.json';vp=P/'vehicle_layouts.json'
td=json.loads(tp.read_text());vd=json.loads(vp.read_text())
by={a['id']:a for a in td['assemblies']}
def rnd(v):return [round(x,8) for x in v]
def add(a,b):return rnd([x+y for x,y in zip(a,b)])
def scale(v,s):return [x*s for x in v]
def yr(v):return [-v[0],v[1],-v[2]]
def rot_y_pi(a): # left multiply R_y(pi) with existing Euler XYZ
 x,y,z=a
 cx,sx=math.cos(x),math.sin(x);cy,sy=math.cos(y),math.sin(y);cz,sz=math.cos(z),math.sin(z)
 R=[[cy*cz,-cy*sz,sy],[cx*sz+sx*sy*cz,cx*cz-sx*sy*sz,-sx*cy],[sx*sz-cx*sy*cz,sx*cz+cx*sy*sz,cx*cy]]
 R=[[-v for v in R[0]],R[1],[-v for v in R[2]]]
 Y=math.asin(max(-1,min(1,R[0][2])))
 X,Z=(math.atan2(-R[1][2],R[2][2]),math.atan2(-R[0][1],R[0][0])) if abs(R[0][2])<.9999999 else (math.atan2(R[2][1],R[1][1]),0)
 return rnd([X,Y,Z])
def inst(i,uid,offset,explode,turn=False,fac=.5):
 p=yr(i['position']) if turn else i['position'];e=yr(i['explode']) if turn else i['explode']
 return {**i,'id':uid,'position':add(p,offset),'rotation':rot_y_pi(i['rotation']) if turn else i['rotation'],'explode':add(scale(e,fac),explode),'sectionExplode':explode}
def allinst(a):return [i for g in a['groups'] for i in g['instances']]
def source_groups(a,prefix):return [g for g in by[a]['groups'] if g['id'].startswith(prefix)]
specs=[
 # section, title, source view, original groups, gearbox offset, flip Y, exploded offset
 ('case','Картер, крышки, поддон, щуп и наружные крепления','a244l_case',source_groups('a244l_transaxle_partial','case-'),[0,0,0],False,[0,.23,0]),
 ('converter','Приводной диск, гидротрансформатор, передний масляный насос','a244l_converter_interface',source_groups('a244l_transaxle_partial','converter-'),[0,0,0],False,[.56,0,0]),
 ('differential','Дифференциал и главная передача','a244l_differential',source_groups('a244l_transaxle_partial','differential-'),[0,0,0],False,[.15,-.11,-.35]),
 ('clutches','Переднее и прямое сцепления, второй тормоз','a244l_clutch_train',source_groups('a244l_mechanical_train','clutches-'),[0,0,0],False,[.28,.18,0]),
 ('planetary','Планетарные ряды, водила и промежуточные опоры','a244l_planetary_rows',source_groups('a244l_mechanical_train','planetary-'),[0,0,0],False,[-.11,.23,0]),
 ('reverse','Тормоз первой и задней передач','a244l_reverse_brake',source_groups('a244l_mechanical_train','reverse-'),[0,0,0],False,[-.44,.14,.05]),
 ('counter','Промежуточные шестерни и подшипники','a244l_counter_gears',source_groups('a244l_mechanical_train','counter-'),[0,0,0],False,[-.40,-.06,-.30]),
 ('underdrive','Дополнительная планетарная ступень','a244l_underdrive',by['a244l_underdrive']['groups'],[0,0,0],False,[-.3,.02,-.48]),
 ('governor','Центробежный регулятор','a244l_governor',by['a244l_governor']['groups'],[-.444,.014,-.082],True,[-.58,.05,-.12]),
 ('valvebody','Гидроблок, фильтр ATF, аккумуляторы и клапан','a244l_valve_body',by['a244l_valve_body']['groups'],[-.270,-.104,-.015],False,[0,-.40,.10]),
 ('parking','Ручной вал и механизм парковочной блокировки','a244l_parking_linkage',by['a244l_parking_linkage']['groups'],[0,0,0],False,[0,.19,.30]),
]
def exterior(sec,g,i):
 id=i['id']
 if sec=='case':return not any(n in id for n in ('dowel','magnet','pan-gasket','seal'))
 if sec=='converter':return any(k in g['id'] for k in ('drive-disc','drive-fasteners','converter-shell'))
 if sec=='governor':return id in ('cover','cover-bracket') or id.startswith(('cover-bolt-','adapter-bolt-'))
 if sec=='parking':return id in ('external-lever','external-nut','external-washer')
 return False
groups=[];sections=[];visible=[];aliases={}
for sec,title,src,gs,off,turn,ex in specs:
 section=dict(id=sec,title=title,sourceAssembly=src,groupIds=[]);sections.append(section)
 for g in gs:
  q=dict(id=sec+'__'+g['id'],title=g['title'],instances=[])
  for i in g['instances']:
   uid=sec+'/'+i['id']
   j=inst(i,uid,off,ex,turn,.32)
   if sec in ('case','converter','differential','clutches','planetary','reverse','counter'):
    j['sourceInstanceId']=i['id'].split('/',1)[1]
   else:j['sourceInstanceId']=i['id']
   j['sourceAssembly']=src
   q['instances'].append(j)
   if exterior(sec,g,i):visible.append(uid)
  if q['instances']:groups.append(q);section['groupIds'].append(q['id'])
# Planetary shared sun physically remains in clutch train; expose it in both sections.
clutch_sun=next((i for g in groups if g['id'].startswith('clutches__') for i in g['instances'] if i['id'].endswith('/sun-gear')),None)
if not clutch_sun:
 candidates=[i for g in groups if g['id'].startswith('clutches__') for i in g['instances'] if 'sun_gear' in i['partId']]
 assert len(candidates)==1,candidates
 clutch_sun=candidates[0]
aliases['planetary/shared-sun-gear']=clutch_sun['id']
next(s for s in sections if s['id']=='planetary')['sharedInstanceIds']=[clutch_sun['id']]
a=dict(id='a244l_transaxle',title='АКПП A244L — общая разборная 3D-сборка',subtitle='Картер · гидротрансформатор · сцепления · дифференциал · гидроблок',group='transmission',description='Предварительная учебная компоновка ранее созданных физических деталей A244L. Общий продольный datum X=0 — условная плоскость присоединения к двигателю. Основной и промежуточный валы, дифференциал, гидротрансформатор и насос используют прежние позиции. Гидроблок помещён над поддоном, регулятор ориентирован у конца промежуточного вала. Эти посадки, положение парковочного механизма и реальные внутренние зазоры не измерены. Восемь золотников без подтверждённых гнёзд остаются учебной раскладкой внутри раздела гидроблока. Обзор показывает картер и наружные элементы; выберите узел или все детали, чтобы разбирать внутренности. Общая солнечная шестерня физически одна. Не заводской CAD, не проверка механического зацепления и не регламент ремонта.',sources=list(dict.fromkeys(s for _,_,src,*_ in specs for s in by[src]['sources'])),direction=[1.0,.8,1.5],groups=groups,sections=sections,initialVisible=visible,physicalAliases=aliases)
td['assemblies']=[x for x in td['assemblies'] if x['id']!=a['id']]+[a]
tp.write_text(json.dumps(td,ensure_ascii=False,separators=(',',':'))+'\n')
# Extend the original combined vehicle view without changing the older
# independent engine-bay and underbody views. Same cooler hardware is
# canonical to radiator_module in the vehicle rather than duplicated.
v=next(x for x in vd['assemblies'] if x['id']=='vehicle_systems')
v['groups']=[g for g in v['groups'] if not g['id'].startswith(('at-','atcool-','atcable-'))]
v['sections']=[s for s in v['sections'] if not s['id'].startswith(('at-','atcool-','atcable-'))]
v['initialVisible']=[i for i in v['initialVisible'] if not i.startswith(('at/','atcool/','atcable/'))]
v['physicalAliases']={k:q for k,q in v['physicalAliases'].items() if not k.startswith(('at/','atcool/','atcable/'))}
lookup={i['id']:i for i in allinst(v)}
offset=[-.2045,0,0]
for sec in a['sections']:
 ns={**sec,'id':'at-'+sec['id'],'groupIds':['at-'+g for g in sec['groupIds']]}
 if sec.get('sharedInstanceIds'):ns['sharedInstanceIds']=['at/'+i for i in sec['sharedInstanceIds']]
 v['sections'].append(ns)
for g in a['groups']:
 q={'id':'at-'+g['id'],'title':g['title'],'instances':[]}
 for i in g['instances']:
  uid='at/'+i['id'];j={**i,'id':uid,'position':add(i['position'],offset),'sectionExplode':add(scale(i['sectionExplode'],.65),[-.45,0,.07]),'explode':add(scale(i['explode'],.65),[-.45,0,.07])}
  q['instances'].append(j)
  if i['id'] in a['initialVisible']:v['initialVisible'].append(uid)
 v['groups'].append(q)
v['physicalAliases'].update({'at/'+k:'at/'+j for k,j in a['physicalAliases'].items()})
for pre,source,title,ex in [('atcool','a244l_atf_cooling','Магистрали охлаждения ATF',[0,.05,.42]),('atcable','a244l_throttle_cable','Трос дроссельного управления АКПП',[-.30,.25,-.05])]:
 sec=dict(id=pre+'-system',title=title,sourceAssembly=source,groupIds=[]);v['sections'].append(sec)
 for g in by[source]['groups']:
  q=dict(id=pre+'-'+g['id'],title=g['title'],instances=[])
  for i in g['instances']:
   uid=pre+'/'+i['id'];j=inst(i,uid,offset,ex,fac=.7)
   if pre=='atcool' and i['id'].startswith('radiator/'):
    cv=[n for n in lookup.values() if n['partId']==i['partId'] and max(abs(x-y) for x,y in zip(n['position'],j['position']))<1e-6]
    assert len(cv)==1,(i,cv)
    v['physicalAliases'][uid]=cv[0]['id'];sec.setdefault('sharedInstanceIds',[]).append(cv[0]['id']);continue
   j['sourceAssembly']=source;j['sourceInstanceId']=i['id'];q['instances'].append(j)
   if pre=='atcool' or i['id']!='wire':v['initialVisible'].append(uid)
  if q['instances']:v['groups'].append(q);sec['groupIds'].append(q['id'])
v['direction']=[-1.30,1.05,1.55]
v['subtitle']='Двигатель · АКПП · выпуск · топливная система · магистрали'
v['description']='Предварительная общая учебная компоновка Toyota Raum EXZ10 2000 2WD: моторный отсек, разборная АКПП A244L, контур ATF, выпуск, бак и топливные магистрали. Плоскость соединения коробки и коленчатого вала совмещена в общей системе координат; положения гидроблока, регулятора, парковочного механизма и трасс оценочные. Остов кузова, приводы колёс, подвеска, рулевой механизм, тормоза, электрика и интерьер пока не входят в эту сборку. Теплообменник ATF в радиаторе, его крепёж, коллектор, соединение выпуска и общая солнечная шестерня сведены к исходным физическим экземплярам без дублирования. Внутренние детали доступны по узлам и по всем деталям. Не заводской CAD и не регламент ремонта.'
v['sources']=list(dict.fromkeys(v['sources']+a['sources']+by['a244l_atf_cooling']['sources']+by['a244l_throttle_cable']['sources']))
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for q in (a,v):
 zz=allinst(q);print(q['id'],len(zz),len(set(i['partId'] for i in zz)),'overview',len(q['initialVisible']),'sections',len(q['sections']),'aliases',len(q['physicalAliases']))
