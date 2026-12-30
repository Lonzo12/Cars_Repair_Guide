"""Build the EXZ10 engine mount inventory and illustrative local layout.

The three assemblies are intentionally arranged side by side, NOT at their
installed chassis positions. The bonded shell, web and sleeve are exposed as
constituent pieces without assigning them independent Toyota part numbers.
"""
import json,math
from pathlib import Path
P=Path(__file__).resolve().parent
S='https://xparts.kbsr.co.jp/chassis/EXZ10/mounting-05-1997-9705'
D='https://xparts.kbsr.co.jp/catalog/M/986/986928926a19057072c02f452ddbb6e9.png'
specific={
 'rh-bracket':'https://www.nengun.com/oem/toyota/12315-11040',
 'rear-bracket':'https://toyotaepc.com/part/12303-11090',
 'lh-bracket':'https://www.nengun.com/oem/toyota/12325-11030',
 'rear-shell':'https://toyotaepc.com/part/12371-11510',
 'lh-shell':'https://www.nengun.com/oem/toyota/12372-11180',
}
sides=[('rh','Правой','right','12362-11300','12315-11040'),
       ('rear','Задней','rear','12371-11510','12303-11090'),
       ('lh','Левой','left','12372-11180','12325-11030')]
rows=[]
for side,ru,en,bond,bracket in sides:
 for tag,label_ru,label_en in [
  ('shell','Наружный стальной корпус','Outer steel shell'),
  ('rubber','Резиновый упругий элемент','Bonded rubber web'),
  ('sleeve','Внутренняя металлическая втулка','Inner steel sleeve')]:
  rows.append((f'{side}-{tag}',f'{label_ru} {ru.lower()} опоры',f'{label_en} of {en} engine mount',None,bond))
 rows.append((f'{side}-bracket',f'Кронштейн {ru.lower()} опоры',f'{en.title()} engine mount bracket',bracket,None))
hardware=[
 ('10268','Болт кузовной лапы правой опоры','RH body foot bolt','90105'),
 ('10355','Болт с опорным фланцем правой опоры','RH flanged body foot bolt','90105'),
 ('10312','Сквозной болт правой опоры','RH mount through bolt','90105'),
 ('10266','Болт кронштейна правой опоры','RH engine bracket bolt','90105'),
 ('08202','Крепёж верхней площадки правого кронштейна','RH upper pad fastener','90109'),
 ('12226','Фланцевый болт задней опоры EXZ10','Rear mount body flange bolt','90119'),
 ('10215','Болт заднего кронштейна','Rear bracket bolt','90105'),
 ('12191','Сквозной болт левой опоры','LH mount through bolt','90119'),
 ('10623','Фланцевый болт левого кронштейна','LH bracket flanged bolt','90119'),
 ('10127','Болт нижней площадки левого кронштейна','LH lower pad bolt','90105'),
]
for suffix,ru,en,pre in hardware:rows.append(('bolt-'+suffix,ru,en,pre+'-'+suffix,None))
rows.append(('nut-10088','Гайка верхней площадки правого кронштейна','RH upper pad nut','90179-10088',None))
def pid(n):return 'engine.mounting.'+n.replace('-','_')
p=P/'parts.json';m=json.loads(p.read_text());new=[]
for n,ru,en,oem,parent in rows:
 variant='EXZ10 5E-FE; визуальная реконструкция, не обмер'
 if parent:variant+=f'; составная часть неразборной опоры {parent}, не самостоятельный товар OEM'
 certainty='Original educational shape based on EPC fig. 110546-A, EXZ10 configuration. Sizes, alloys, cast contour, rubber relief geometry, fastener thread and mounting interfaces estimated. Not a verified fit or safety/repair specification.'
 if parent:certainty+=' Bonded constituent: no separate genuine part number established. Parent number identifies complete insulator only.'
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/mount-'+n+'.glb',variant=variant,oemReference=oem,parentOemReference=parent,dimensionsMm=None,origin='local sleeve datum, glTF Y-up metres',sources=list(dict.fromkeys([S,D]+([specific[n]] if n in specific else []))),geometryCertainty=certainty))
assert len(new)==23 and all((P.parent.parent/i['asset']).is_file() for i in new)
old=[i for i in m['parts'] if not i['id'].startswith('engine.mounting.')]
refs={i.get('oemReference') for i in old if i.get('oemReference')}
assert not refs.intersection(i['oemReference'] for i in new if i['oemReference'])
assert next(i for i in old if i['id']=='engine.drive.pivot_bolt')['oemReference']=='90105-10111'
m['parts']=old+new;p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
# mm -> glTF metre coordinates with Blender Z up and Y toward body foot.
pi=math.pi
groups=[]
def group(id,title,cx):
 g=dict(id=id,title=title,instances=[]);groups.append(g);return g['instances'],cx
def add(g,id,part,pos=(0,0,0),rot=(0,0,0),explode=(0,0,0),nameRu=None):
 a,cx=g;x,y,z=pos
 inst=dict(id=id,partId=part,position=[(x+cx)/1000,z/1000,-y/1000],rotation=list(rot),explode=list(explode))
 if nameRu:inst['nameRu']=nameRu
 a.append(inst)
def solid(g,s):
 add(g,s+'-housing',pid(s+'-shell'),explode=(0,.015,-.065))
 add(g,s+'-rubber',pid(s+'-rubber'),explode=(.060,0,0))
 add(g,s+'-sleeve',pid(s+'-sleeve'),explode=(-.060,0,0))
 add(g,s+'-bracket',pid(s+'-bracket'),explode=(0,-.10,.045))
def bolt(g,id,suffix,pos,exp=(0,.055,0),axial=False,reverse=False,part=None,name=None):
 rot=(0,0,-pi/2) if axial else ((0,0,pi) if reverse else (0,0,0))
 add(g,id,part or pid('bolt-'+suffix),pos,rot,exp,name)
rh=group('rh','Правая опора двигателя: корпус, резина, втулка и крепёж',-245);solid(rh,'rh')
bolt(rh,'rh-through','10312',(32,0,0),(.115,0,0),axial=True)
bolt(rh,'rh-foot-1','10268',(-28,40,-31.5),(0,.07,-.03))
bolt(rh,'rh-foot-2','10355',(28,40,-31.5),(0,.065,-.03))
for j,(x,y) in enumerate([(-18,-42),(18,-42),(0,-12)],1):
 bolt(rh,f'rh-bracket-bolt-{j}','10266',(x,y,-94.5),(0,-.06,.04),reverse=True)
bolt(rh,'rh-upper-fastener','08202',(-13,-17,-44.5),(0,-.045,.025),reverse=True)
# The catalogue's nut and upper fastener are different diameters; don't
# represent them as mating threads. Its pad is illustrative.
add(rh,'rh-upper-nut',pid('nut-10088'),(13,-17,-31.5),explode=(.02,.06,.045))
rear=group('rear','Задняя опора двигателя EXZ10: треугольная плита',0);solid(rear,'rear')
bolt(rear,'rear-through','',(34.5,0,0),(.115,0,0),axial=True,part='engine.drive.pivot_bolt',name='Сквозной болт задней опоры (90105-10111)')
for j,(x,y) in enumerate([(-49,13),(49,13),(-41,68),(41,68),(0,81)],1):
 bolt(rear,f'rear-body-{j}','12226',(x,y,-34),(0,.065,-.025))
for j,x in enumerate([-22,22],1):
 bolt(rear,f'rear-bracket-{j}','10215',(x,-47,-62),(0,-.065,.025),reverse=True)
lh=group('lh','Левая опора и кронштейн коробки передач',245);solid(lh,'lh')
bolt(lh,'lh-through','12191',(31.5,0,0),(.115,0,0),axial=True)
for j,(x,y) in enumerate([(-23,-46),(23,-46),(0,-58)],1):
 bolt(lh,f'lh-upper-{j}','10623',(x,y,-37),(0,.055,.045))
for j,x in enumerate([-27,27],1):
 bolt(lh,f'lh-lower-{j}','10127',(x,-25,-74.5),(0,-.065,.045),reverse=True)
a=dict(id='engine_mounts',title='Опоры двигателя и коробки Toyota Raum EXZ10',subtitle='Три опоры (правая, задняя и левая) · корпус, резина, втулки и крепёж',group='mounting',
 description='Учебная раскладка трёх опор 5E-FE по деталировке 110546-A для EXZ10 (не EXZ15). Связанные резиной корпус, упругий элемент и втулку можно рассматривать раздельно, но в автомобиле это неразборная опора в сборе. Отдельные артикулы внутренних компонентов не подтверждены. Три узла размещены рядом для обзора: форма, габариты, стыковка кронштейнов и расположение крепежа только ориентировочные, не реальные установочные координаты машины. Не инструкция по ремонту, установке, моментам затяжки или изготовлению.',
 sources=[S,D]+list(specific.values()),direction=[1.05,.65,1.6],groups=groups)
p=P/'assemblies.json';m=json.loads(p.read_text());m['assemblies']=[x for x in m['assemblies'] if x['id']!=a['id']]+[a];p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
items=[i for g in groups for i in g['instances']]
assert len(items)==34 and len({i['partId'] for i in items})==24
assert [len(g['instances']) for g in groups]==[12,12,10]
print('engine mounts',len(items),'physical instances',len({i['partId'] for i in items}),'unique',len(new),'new physical models')
