import copy,json
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/switch-relay-computer-05-1997-instrument-panel-switch-9705','https://aland.ru/avtozapchasti/knopka-steklopodemnika/kontraktniy-00127288/','https://autoparts.beforward.jp/detail/Electrical-Parts/Power-Window-Switches/PA86517922/','https://xparts.kbsr.co.jp/chassis/EXZ10/front-door-panel-glass-05-1997-9705','https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=139','https://auto.drom.ru/novosibirsk/toyota/raum/345248957.html']
cert='Оригинальная учебная реконструкция передних переключателей Toyota Raum EXZ10 по EPC и фотографиям органов управления. Правый модуль 84820-46011 и левый 84810-46010 (варианты); форма, детали механизма и размеры оценочные. Плата, контакты, пружины, разъёмы и схемы расположения иллюстративны, без заводской распиновки, номиналов, схемы или подтверждения функций. Уточнять комплектацию по номеру кузова.'
data=json.loads((P/'front_door_switch_positions.json').read_text())
def pid(n):return 'body.structure.door_switch_'+n.replace('-','_')
names={'rocker': ('Клавиша стеклоподъёмника', 'Window rocker', '84820/84810 (элемент реконструкции)'), 'auto-rocker': ('Клавиша стеклоподъёмника AUTO', 'AUTO window rocker', '84820/84810 (элемент реконструкции)'), 'passenger-rocker': ('Клавиша пассажирского стеклоподъёмника', 'Passenger window rocker', '84820/84810 (элемент реконструкции)'), 'window-lock-button': ('Кнопка блокировки стеклоподъёмников', 'Window lock button', '84820/84810 (элемент реконструкции)'), 'door-lock-button': ('Кнопка управления дверными замками', 'Door lock button', '84820/84810 (элемент реконструкции)'), 'rocker-pivot': ('Ось оконной клавиши', 'Window rocker pivot', '84820/84810 (элемент реконструкции)'), 'passenger-pivot': ('Ось пассажирской клавиши', 'Passenger rocker pivot', '84820/84810 (элемент реконструкции)'), 'contact-block': ('Изолирующая опора контакта', 'Contact insulating block', '84820/84810 (элемент реконструкции)'), 'contact-ring': ('Кольцевой контакт', 'Annular contact', '84820/84810 (элемент реконструкции)'), 'return-spring': ('Возвратная пружина клавиши', 'Switch return spring', '84820/84810 (элемент реконструкции)'), 'plunger': ('Толкатель переключателя', 'Switch plunger', '84820/84810 (элемент реконструкции)'), 'connector-terminal': ('Контакт разъёма переключателя', 'Switch connector terminal', '84820/84810 (элемент реконструкции)'), 'ic-package': ('Условный корпус интегральной микросхемы', 'Illustrative IC package', '84820/84810 (элемент реконструкции)'), 'passive-package': ('Условный пассивный компонент', 'Illustrative passive package', '84820/84810 (элемент реконструкции)'), 'cover-screw': ('Винт нижней крышки модуля', 'Switch cover screw', '84820/84810 (элемент реконструкции)'), 'case': ('Полый корпус блока переключателей', 'Hollow switch housing', '84820/84810 (элемент реконструкции)'), 'bottom-cover': ('Нижняя крышка блока переключателей', 'Switch bottom cover', '84820/84810 (элемент реконструкции)'), 'connector': ('Полая колодка разъёма', 'Open connector shroud', '84820/84810 (элемент реконструкции)'), 'pcb': ('Условная плата блока переключателей', 'Illustrative switch PCB', '84820/84810 (элемент реконструкции)'), 'carrier': ('Опорная пластина с осями клавиш', 'Actuator and pivot carrier', '84820/84810 (элемент реконструкции)')}
rp=P/'parts.json';reg=json.loads(rp.read_text());new=[]
for n in data['assets']:
 side=n[-2:] if n.endswith(('-rh','-lh')) else '';key=n[:-3] if side else n
 ru,en,ref=names[key]
 if side:ref='84820-46011-B1 / -B2 (элемент реконструкции)' if side=='rh' else '84810-46010-B1 / -B2 (элемент реконструкции)'
 if side:ru+=' '+('правой двери' if side=='rh' else 'левой двери');en+=' '+side.upper()
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/body-door-switch-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=24))
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.door_switch_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={}
def group(side,g):
 return groups.setdefault(side+'-'+g,dict(id=side+'-'+g,title=({'keys':'Клавиши и оси','case':'Корпус, крышка и крепёж','connector':'Разъём и контакты','electronics':'Условная плата и компоненты','mechanism':'Толкатели, пружины, контакты и опоры','bezel-context':'Существующая панель переключателей','body-context':'Существующие корпус и крышка подлокотника'}[g]+' '+('правой' if side=='rh' else 'левой')+' двери'),instances=[]))
for x in data['instances']:
 group(x['side'],x['g'])['instances'].append(dict(id=x['id'],partId=pid(x['name']),position=x['p'],rotation=x['rot'],explode=x['ex']))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']}
canonical={}
for side in ('rh','lh'):
 for source,key,g in [('body-door-armrest/switch-bezel-'+side,'bezel','bezel-context'),('body-door-armrest/base-'+side,'armrest-base','body-context'),('body-door-armrest/upper-'+side,'armrest-upper','body-context')]:
  i=existing[source];name='existing-'+key+'-'+side;canonical[name]=source
  group(side,g)['instances'].append(dict(id=name,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
def local(id,title,pick,direction):
 gg=copy.deepcopy([g for g in groups.values() if pick(g['id'])])
 return dict(id=id,title=title,subtitle='Клавиши · оси · плунжеры · пружины · плата · разъём',group='structure',description=cert,sources=src,direction=direction,groups=gg,initialVisible=[i['id'] for g in gg for i in g['instances'] if not i['id'].startswith('existing-armrest-')])
a=local('body_front_door_switches','Блоки переключателей передних дверей Toyota Raum EXZ10',lambda g:True,[1.5,.55,.8])
r=local('body_front_door_switch_rh','Блок переключателей правой передней двери',lambda g:g.startswith('rh-'),[-1.25,.45,1.8])
l=local('body_front_door_switch_lh','Блок переключателей левой передней двери',lambda g:g.startswith('lh-'),[1.25,.45,1.8])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ids={x['id'] for x in [a,r,l]};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,r,l];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-door-switch'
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
if ' · переключатели передних дверей' not in car['subtitle']:car['subtitle']+=' · переключатели передних дверей'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,r,l,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
