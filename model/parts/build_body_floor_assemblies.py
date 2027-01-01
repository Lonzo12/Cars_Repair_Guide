"""Register EXZ10 floor components/assemblies on common legacy RHD datum."""
from pathlib import Path
import json,math,copy
P=Path(__file__).resolve().parent
E='https://xparts.kbsr.co.jp/chassis/EXZ10/floor-pan-lower-back-panel-05-1997-9705-exz10'
D='https://xparts.kbsr.co.jp/catalog/M/207/207d3c9f3751e530461f008fa4bd2b3d.png'
F='https://xparts.kbsr.co.jp/chassis/EXZ10/floor-side-member-05-1997-9705-exz10'
FD='https://xparts.kbsr.co.jp/catalog/M/b1c/b1c0612bb98c83eb5cdfb545fb0c4ab1.png'
S='https://www.toyota-global.com/company/history_of_toyota/75years/vehicle_lineage/car/id60012598/index.html'
C='https://www.toyota.co.jp/jpn/company/history/75years/vehicle_lineage/car/id60012598/news/60012598.pdf#page=2'
src=[E,D,F,FD,S,C]
cert='Оригинальная учебная реконструкция штампованных панелей пола GF-EXZ10 2000 2WD по EPC и общей колёсной базе 2520 мм. Геометрия профилей, швов, рёбер, отверстий, толщины листа, крепления и координаты оценочные; точный вариант комплектации неизвестен. Сварные панели условно разделены для изучения; это не руководство по кузовному ремонту или данные о прочности. Ниша запасного колеса и сервисный доступ бака согласованы с визуальным датумом, не заводские CAD.'
rows=[]
def row(n,ru,en,oem,g):rows.append((n,ru,en,oem,g))
row('front-pan','Передняя штампованная панель пола с двумя углублениями для ног','Front floor pan','58111-16903','pan')
row('front-rear-panel','Задняя переходная панель переднего пола','Front floor rear panel','58112-46010','pan')
row('center-pan','Центральная панель пола с сервисным отверстием топливного бака','Center floor pan','58211-16091','pan')
row('rear-pan','Задняя панель пола с глубокой нишей запасного колеса','Rear floor pan','58311-10193','pan')
row('lower-back-panel','Нижняя задняя штампованная панель кузова','Lower back body panel','58307-46010','pan')
for side,ru,en,i in [('rh','правая','RH',0),('lh','левая','LH',1)]:
 caps=ru.capitalize()
 row('front-side-'+side,caps+' боковая панель переднего пола','Front floor side panel '+en,['58113-46010 / 58113-46020','58123-46010 / 58123-46020'][i],'pan')
 row('front-rear-side-'+side,caps+' задняя верхняя боковина переднего пола','Front floor rear upper side panel '+en,['58116-46020','58126-46020'][i],'pan')
 row('center-side-'+side,caps+' боковая штампованная панель центрального пола','Center floor side stamping '+en,['58227-46010 (RH)',None][i],'pan')
 row('rear-side-'+side,caps+' боковая панель заднего пола','Rear floor side panel '+en,['58313-16030','58314-16090'][i],'pan')
 row('rear-extension-'+side,caps+' задняя боковая надставка панели пола','Rear floor extension '+en,['58315-46010','58316-46010'][i],'pan')
 row('inner-side-member-'+side,caps+' внутренняя продольная балка пола','Inner floor side member '+en,['57401-46010','57402-46010'][i],'rails')
 row('front-under-reinforcement-'+side,caps+' усилительная штамповка под передним полом','Front floor under reinforcement '+en,['57417-16010 (показан общий профиль)','57417-16010 (зеркальная учебная сторона)'][i],'rails')
 row('center-under-reinforcement-'+side,caps+' внутренняя продольная усилительная планка пола','Inner floor under reinforcement '+en,'57423-46010 (общий профиль)','rails')
 row('rear-side-member-'+side,caps+' ступенчатая задняя продольная балка пола','Rear floor side member '+en,['57601-46010','57602-46010'][i],'rails')
 row('rear-member-rear-'+side,caps+' замыкающая задняя часть продольной балки','Rear floor side member rear '+en,['57615-16916','57616-16912'][i],'rails')
 row('front-seat-outside-bracket-'+side,caps+' наружная задняя опора переднего сиденья','Front seat outside rear bracket '+en,['58105-46010','58106-46010'][i],'brackets')
 row('center-floor-reinforcement-'+side,caps+' усилительная опора центрального пола','Center floor panel reinforcement '+en,['58203-46010 / -46030','58204-46010 / -46030'][i],'brackets')
 row('seat-belt-anchor-floor-'+side,caps+' усилительная опора напольного крепления ремня','Seat belt anchor floor reinforcement '+en,['58298-46010','58299-46010'][i],'brackets')
 row('belt-anchor-no3-'+side,caps+' усилительная пластина крепления ремня №3','Belt anchor reinforcement No.3 '+en,['58015-16050','58016-10020'][i],'brackets')
 row('rear-floor-upper-gusset-'+side,caps+' верхняя косынка нижней задней панели','Lower back upper gusset '+en,['58384-46010','58385-46010'][i],'brackets')
for n,ru,en,oem in [
 ('front-cross-one','Первая передняя поперечина пола','Front floor crossmember','57408-16040'),('front-cross-two','Вторая передняя поперечина пола','Front floor crossmember No.2','57452-46010'),('front-cross-three','Третья передняя поперечина пола','Front floor crossmember No.3','57453-10021'),('rear-cross-front','Передняя поперечина заднего пола','Rear floor crossmember front','57661-46010 / -46020'),('rear-cross-one','Первая поперечина заднего пола','Rear floor crossmember No.1','57605-46010'),('rear-cross-two','Вторая поперечина заднего пола','Rear floor crossmember No.2','57606-16110')]:
 row(n,ru,en,oem,'cross')
for n,ru,en,oem in [
 ('rear-seat-mount-reinforcement','Усилитель крепления заднего сиденья','Rear seat mounting reinforcement','58205-46011'),
 ('seat-belt-reinforcement','Усилитель крепления ремня на переднем полу','Seat belt anchor reinforcement','58027-46020'),
 ('parking-brake-mount-plate','Монтажная пластина стояночного тормоза','Parking brake mounting plate','58172-46010'),
 ('parking-brake-base-reinforcement','Усилитель основания стояночного тормоза №1','Parking brake base reinforcement No.1','58175-46010'),
 ('instrument-brace-bracket','Кронштейн подкоса панели приборов','Instrument panel brace mounting bracket','58193-16060'),
 ('rear-seat-hinge-bracket-one','Центральная опора шарнира заднего сиденья №1','Rear seat center hinge bracket No.1','58245-46010'),
 ('rear-seat-hinge-bracket-two','Центральная опора шарнира заднего сиденья №2','Rear seat center hinge bracket No.2','58246-46010')]:
 row(n,ru,en,oem,'brackets')
for n,ru,en,oem in [
 ('drain-plug-30','Заглушка отверстия пола, около 30 мм','Floor aperture plug, approx. 30 mm','90333-30002'),
 ('drain-plug-24','Заглушка отверстия пола, около 24 мм','Floor aperture plug, approx. 24 mm',None),
 ('hole-plug-18','Заглушка отверстия пола, около 18 мм','Floor aperture plug, approx. 18 mm','90950-01867'),
 ('hole-plug-16','Заглушка отверстия пола, около 16 мм','Floor aperture plug, approx. 16 mm',None)]:
 row(n,ru,en,oem,'plugs')
row('spare-clamp-anchor','Штампованная опора фиксатора запасного колеса','Spare wheel clamp mounting bracket','58305-10011','spare')
row('spare-clamp-screw','Прижимной винт временного запасного колеса со ступицей и верхней резьбой','Temporary spare wheel carrier assembly','51900-18010','spare')
def pid(n):return 'body.structure.floor_'+n.replace('-','_')
positions=json.loads((P/'body_floor_positions.json').read_text())
assert set(positions)=={n for n,*_ in rows},(positions.keys()-{n for n,*_ in rows},{n for n,*_ in rows}-positions.keys())
rp=P/'parts.json';reg=json.loads(rp.read_text());new=[]
for n,ru,en,oem,g in rows:
 asset='public/parts/raum-5efe/body-floor-'+n+'.glb';assert (P.parent.parent/asset).is_file()
 local_src=src;local_cert=cert
 if n=='lower-back-panel':
  local_src=src+['https://xparts.kbsr.co.jp/chassis/EXZ10/deck-board-deck-trim-cover-05-1997-9705','https://xparts.kbsr.co.jp/catalog/M/861/8617384708f0722565c9ed0b7cc377fe.png','https://partsouq.com/en/catalog/toyota/diagram/JP/1999/RAUM/EXZ15-AHSSK/catalog/146110/category/3/diagram/6404/illustration/640245B','https://www.farpost.ru/vladivostok/zapchasti/nakladka-zamka-bagazhnika-toyota-raum-2000-6471646010b1-exz10-5e-fe-g12484737175.html']
  local_cert+=' Дополнена условная верхняя внутренняя полка с пятью настоящими отверстиями для клипс задней облицовки; исходная штамповка и её положение сохранены.'
 if n=='spare-clamp-screw':
  local_src=src+['https://xparts.kbsr.co.jp/chassis/EXZ10/spare-wheel-carrier-05-1997-9705','https://xparts.kbsr.co.jp/catalog/M/6f6/6f64fede53da50d2643c1cada6095a19.png','https://partsouq.com/en/catalog/toyota/diagram/JP/1999/RAUM/EXZ15-AHSSK/catalog/146110/category/3/diagram/5104/illustration/510121']
  local_cert+=' Уточнена геометрия оригинального фиксатора 51900-18010 для докатки: нижняя и верхняя винтовые поверхности, штампованная чашка и крылья. Верхняя шпилька условно удлинена под уже реконструированный отсек; точные размеры, профиль резьбы и совместимость не подтверждены. Не чертёж для изготовления и не руководство по затяжке.'
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant='Toyota Raum EXZ10 2000 2WD; учебная реконструкция',oemReference=oem,dimensionsMm=None,origin='glTF metres, natural part centre, common vehicle datum',sources=local_src,geometryCertainty=local_cert,minimumTriangles=48))
reg['parts']=[x for x in reg['parts'] if not x['id'].startswith('body.structure.floor_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
titles={'pan':'Панели пола, боковины и нижняя задняя панель','rails':'Продольные балки и нижние усилители','cross':'Поперечины пола','brackets':'Опоры и усилители сидений, ремней, пола','plugs':'Сервисные и дренажные заглушки','spare':'Крепление и запасное колесо'}
groups={n:dict(id=n,title=t,instances=[]) for n,t in titles.items()}
visible=[]
def put(g,id,part,pos,rot=(0,0,0),ex=(0,.13,0),vis=True):
 groups[g]['instances'].append(dict(id=id,partId=part,position=[round(x,8) for x in pos],rotation=list(rot),explode=list(ex)))
 if vis:visible.append(id)
def putpart(g,n):
 pos=positions[n]
 sg=-1 if pos[0]<-.10345 else 1
 if g=='pan':
  if n=='front-pan':ex=(0,.19,.24)
  elif n=='front-rear-panel':ex=(0,.24,.06)
  elif n=='center-pan':ex=(0,.21,-.02)
  elif n=='rear-pan':ex=(0,.19,-.25)
  elif n=='lower-back-panel':ex=(0,.16,-.45)
  else:ex=(sg*.28,.24,.19 if 'front' in n else -.16 if 'rear' in n else 0)
 elif g=='rails':ex=(sg*.35,-.22,.12 if 'front' in n else -.15 if 'rear' in n else 0)
 elif g=='cross':ex=(0,.38,(pos[2]+2)*.23)
 elif g=='brackets':ex=(sg*.13,.52,(pos[2]+2)*.12)
 else:ex=(0,.36 if n=='spare-clamp-anchor' else .62,0)
 put(g,n,pid(n),pos,ex=ex,vis=n!='spare-clamp-screw')
for n,ru,en,oem,g in rows:
 if g!='plugs':putpart(g,n)
# Actual hole plugs reused per size; illustrative quantities only at modelled apertures.
CX=-.10345
def plug(n,j,x,y,z):
 put('plugs',n+'-'+str(j),pid(n),(CX+x/1000,y/1000,z/1000),ex=(0,.40,0))
for j,x in enumerate((-400,400),1):
 plug('drain-plug-30',j,x,109.6,-1210)
 plug('hole-plug-18',j,x,109.6,-1370)
for j,x in enumerate((-612,612),1):plug('hole-plug-16',j,x,109.6,-1250)
# Center floor plug seats follow pan stamping, not arbitrary count.
for j,(x,z,y) in enumerate([(-365,-1770,141.6),(365,-1770,141.6),(-365,-2045,148.3),(365,-2045,148.3),(-350,-2500,166.6),(350,-2500,166.6)],1):plug('drain-plug-24',j,x,y,z)
# Existing spare tyre and rim, not duplicate physical assets. Wheel axis horizontal->vertical.
ap=P/'assemblies.json';ad=json.loads(ap.read_text());sp=next(a for a in ad['assemblies'] if a['id']=='road_wheel_spare')
# Road wheel local X outward, rotate about Z +pi/2. Reuse exact tyre/valve placement.
for g in sp['groups']:
 for q in g['instances']:
  if q['id'] not in ('tyre','rim','valve','core','cap'):continue
  x,y,z=q['position'];rx,ry,rz=q['rotation']
  # compose Rz(pi/2) with the local valve Ry(-pi/6); Three XYZ euler decomposition
  if abs(ry)>1e-7:rot=(-ry,0,math.pi/2)
  else:rot=(0,0,math.pi/2)
  put('spare','spare-wheel/'+q['id'],q['partId'],(CX-y,.204+x,-3.075+z),rot,ex=(0,.48 if q['id']=='tyre' else .60 if q['id']=='rim' else .73,0),vis=False)
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(q for q in vd['assemblies'] if q['id']=='vehicle_systems')
old={i['id']:i for g in car['groups'] for i in g['instances']}
# The existing fuel service hatch is shown in the local floor assembly, and
# references its canonical instance in the combined vehicle rather than duplicating.
hatch=dict(id='hatch-context',title='Существующая крышка сервисного доступа топливного бака',instances=[])
for id in ('fuel_tank/hatch','fuel_tank/hatch-seal'):
 i=old[id];q={k:copy.deepcopy(v) for k,v in i.items() if k in ('partId','position','rotation','explode')};q['id']='existing-'+id.split('/')[-1];hatch['instances'].append(q)
groups_list=list(groups.values())+[hatch];vis=[*visible,*[i['id'] for i in hatch['instances']]]
a=dict(id='body_floor_structure',title='Несущий пол кузова Toyota Raum EXZ10',subtitle='Панели · продольные балки · поперечины · крепления · ниша запасного колеса',group='structure',description=cert,sources=src,direction=[1.1,1.15,-1.25],groups=groups_list,initialVisible=vis)
well_groups=[dict(id='well',title='Штампованная ниша запасного колеса',instances=[copy.deepcopy(next(i for i in groups['pan']['instances'] if i['id']=='rear-pan'))]),copy.deepcopy(groups['spare'])]
well_vis=[i['id'] for g in well_groups for i in g['instances'] if not i['id'].endswith('/core')]
well=dict(id='body_floor_spare_well',title='Ниша и крепление запасного колеса Toyota Raum',subtitle='Штампованный задний пол · фиксатор · запасное колесо',group='structure',description=cert,sources=src,direction=[1.0,1.4,-1.0],groups=well_groups,initialVisible=well_vis)
ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in (a['id'],well['id'])]+[a,well];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-floor'
car['groups']=[q for q in car['groups'] if not q['id'].startswith(prefix+'-')];car['sections']=[q for q in car['sections'] if not q['id'].startswith(prefix+'-')];car['initialVisible']=[x for x in car['initialVisible'] if not x.startswith(prefix+'/')]
sec=dict(id=prefix+'-main',title=a['title'],sourceAssembly=a['id'],groupIds=[],sharedInstanceIds=['fuel_tank/hatch','fuel_tank/hatch-seal']);car['sections'].append(sec)
for g in groups.values():
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':[0,.23,0]})
  if i['id'] in visible:car['initialVisible'].append(uid)
 car['groups'].append(q)
car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
for i in hatch['instances']:car['physicalAliases'][prefix+'/'+i['id']]='fuel_tank/'+i['id'].removeprefix('existing-')
car['sources']=list(dict.fromkeys(car['sources']+src))
warn=' Добавлен несущий пол, открытая ниша запасного колеса и усилители; внешний кузов, двери и точные кузовные точки ещё не реконструированы.'
if warn not in car['description']: car['description']+=warn
# Keep the old mechanical-only overview as clearly labelled, but add actual floor.
car['title']='Общая 3D-компоновка систем Toyota Raum (с несущим полом)'
if 'несущий пол' not in car['subtitle']:car['subtitle']+=' · несущий пол'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for a0 in (a,car):
 ii=[i for g in a0['groups'] for i in g['instances']];print(a0['id'],len(ii),len({i['partId'] for i in ii}),len(a0['initialVisible']),len(a0.get('sections',[])),len(a0.get('physicalAliases',{})))
