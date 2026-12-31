import copy,json
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/mirror-05-1997-9705','https://em-kunststofftechnik.com/mirror-actuators/','https://minkara.carview.co.jp/userid/163683/car/434592/6621241/note.aspx']
cert='Оригинальная учебная реконструкция двухосевого механизма регулировки наружного зеркала Toyota Raum EXZ10. Каталог подтверждает зеркала в сборе, а устройство двухмоторных приводов иллюстрируют общие фотографии производителя. Внутренние детали, форма, размеры, кинематика, характеристики и схема оценочные, не заводская CAD, не подтверждённая совместимость или ремонтная инструкция.'
data=json.loads((P/'front_mirror_adjuster_positions.json').read_text())
def pid(n):return 'body.structure.mirror_adjust_'+n.replace('-','_')
names={'motor-can': ('Полый корпус микродвигателя', 'Hollow motor can', '87910/87940 (учебные элементы)'), 'motor-front-plate': ('Передняя крышка микродвигателя', 'Motor front plate', '87910/87940 (учебные элементы)'), 'motor-rear-cap': ('Изолирующая задняя крышка двигателя', 'Motor end cap', '87910/87940 (учебные элементы)'), 'motor-bearing': ('Втулка двигателя', 'Motor plain bearing', '87910/87940 (учебные элементы)'), 'motor-shaft': ('Вал якоря двигателя', 'Motor rotor shaft', '87910/87940 (учебные элементы)'), 'motor-magnet-pair': ('Два дуговых магнита двигателя', 'Motor ferrite magnet pair', '87910/87940 (учебные элементы)'), 'motor-magnet-a': ('Дуговой магнит двигателя A', 'Motor ferrite arc A', '87910/87940 (учебные элементы)'), 'motor-magnet-b': ('Дуговой магнит двигателя B', 'Motor ferrite arc B', '87910/87940 (учебные элементы)'), 'armature-core': ('Трёхполюсный сердечник якоря', 'Motor laminated armature core', '87910/87940 (учебные элементы)'), 'armature-winding': ('Обмотка якоря', 'Armature winding', '87910/87940 (учебные элементы)'), 'commutator': ('Коллектор двигателя', 'Motor commutator', '87910/87940 (учебные элементы)'), 'motor-brush': ('Щётка микродвигателя', 'Motor carbon brush', '87910/87940 (учебные элементы)'), 'motor-terminal': ('Клемма микродвигателя', 'Motor terminal', '87910/87940 (учебные элементы)'), 'worm': ('Червяк привода с объёмной спиралью', 'Worm reduction drive', '87910/87940 (учебные элементы)'), 'reduction-wheel': ('Зубчатое колесо привода', 'Annular reduction wheel', '87910/87940 (учебные элементы)'), 'gear-thrust-ring': ('Упорное кольцо колеса', 'Gear thrust ring', '87910/87940 (учебные элементы)'), 'lead-link': ('Винтовой толкатель с шаровым концом', 'Threaded actuator link', '87910/87940 (учебные элементы)'), 'link-receiver': ('Шаровое гнездо толкателя', 'Link ball receiver', '87910/87940 (учебные элементы)'), 'link-receiver-spacer': ('Опорная проставка гнезда', 'Receiver spacer', '87910/87940 (учебные элементы)'), 'link-bellows': ('Гофрированный пыльник толкателя', 'Link bellows', '87910/87940 (учебные элементы)'), 'central-ball': ('Центральная шаровая опора', 'Central pivot ball', '87910/87940 (учебные элементы)'), 'central-socket': ('Центральное шаровое гнездо', 'Central pivot socket', '87910/87940 (учебные элементы)'), 'cover-screw': ('Монтажный винт крышки', 'Actuator cover screw', '87910/87940 (учебные элементы)'), 'connector-shell': ('Полая колодка питания', 'Connector shroud', '87910/87940 (учебные элементы)'), 'connector-blade': ('Контакт колодки питания', 'Connector blade', '87910/87940 (учебные элементы)'), 'case': ('Полый корпус редуктора', 'Hollow actuator gearcase', '87910/87940 (учебные элементы)'), 'cover': ('Крышка привода с проходами', 'Pierced gearcase cover', '87910/87940 (учебные элементы)'), 'cradle': ('Внутренняя опорная рама', 'Internal supporting cradle', '87910/87940 (учебные элементы)')}
rp=P/'parts.json';reg=json.loads(rp.read_text());new=[]
for n in data['assets']:
 side=n[-2:] if n.endswith(('-rh','-lh')) else '';key=n[:-3] if side else n
 ru,en,ref=names[key]
 if side:ref='87910-46010 (варианты; элемент реконструкции)' if side=='rh' else '87940-46010 (варианты; элемент реконструкции)'
 if side:ru+=' '+('правой двери' if side=='rh' else 'левой двери');en+=' '+side.upper()
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/body-mirror-adjust-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=24))
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.mirror_adjust_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={}
def group(side,g):
 return groups.setdefault(side+'-'+g,dict(id=side+'-'+g,title=({'case':'Корпус и съёмная крышка','mount':'Опорная рама и винты','links':'Шаровые опоры, толкатели и пыльники','gear':'Червяки и зубчатые колёса','motor':'Два микродвигателя и внутренние детали','connector':'Колодка и контакты','shell-context':'Существующий корпус и втулка','glass-context':'Существующее стекло и подложка'}[g]+' '+('правого' if side=='rh' else 'левого')+' зеркала'),instances=[]))
for x in data['instances']:
 group(x['side'],x['g'])['instances'].append(dict(id=x['id'],partId=pid(x['name']),position=x['p'],rotation=x['rot'],explode=x['ex']))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']}
canonical={}
for side in ('rh','lh'):
 for source,key,g in [('body-door-mirror/shell-'+side,'shell','shell-context'),('body-door-mirror/pivot-sleeve-'+side,'pivot-sleeve','shell-context'),('body-door-mirror/glass-'+side,'glass','glass-context'),('body-door-mirror/backplate-'+side,'backplate','glass-context')]:
  i=existing[source];name='existing-'+key+'-'+side;canonical[name]=source
  group(side,g)['instances'].append(dict(id=name,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
def local(id,title,pick,direction):
 gg=copy.deepcopy([g for g in groups.values() if pick(g['id'])])
 return dict(id=id,title=title,subtitle='Корпус · два мотора · червяки · зубчатые колёса · шаровые опоры',group='structure',description=cert,sources=src,direction=direction,groups=gg,initialVisible=[i['id'] for g in gg for i in g['instances'] if not i['id'].startswith('existing-')])
a=local('body_front_mirror_adjusters','Приводы регулировки наружных зеркал Toyota Raum EXZ10',lambda g:True,[1.5,.55,.8])
r=local('body_front_mirror_adjuster_rh','Привод регулировки правого зеркала',lambda g:g.startswith('rh-'),[-1.25,.45,1.8])
l=local('body_front_mirror_adjuster_lh','Привод регулировки левого зеркала',lambda g:g.startswith('lh-'),[1.25,.45,1.8])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ids={x['id'] for x in [a,r,l]};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,r,l];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-mirror-adjust'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[g for g in car['sections'] if not g['id'].startswith(prefix+'-')];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
for sub,side,s in [(r,'rh',1),(l,'lh',-1)]:
 sec=dict(id=prefix+'-'+side,title=sub['title'],sourceAssembly=sub['id'],groupIds=[],sharedInstanceIds=[v for k,v in canonical.items() if k.endswith('-'+side)]);car['sections'].append(sec)
 for g in sub['groups']:
  if g['id'].endswith('-context'):continue
  q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in g['instances']:
   uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':sub['id'],'sourceInstanceId':i['id'],'sectionExplode':[s*.16,.08,0]});car['initialVisible'].append(uid)
  car['groups'].append(q)
for k,v in canonical.items():car['physicalAliases'][prefix+'/'+k]=v
car['sources']=list(dict.fromkeys(car['sources']+src))
if ' · приводы зеркал' not in car['subtitle']:car['subtitle']+=' · приводы зеркал'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,r,l,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
