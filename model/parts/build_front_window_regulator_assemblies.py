import copy,json
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/front-door-window-regulator-hinge-05-1997-9705','https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=139']
cert='Оригинальная учебная реконструкция ножничного стеклоподъёмника EXZ10 по схеме руководства. Размеры, число зубьев и зазоры оценочные; показано статическое закрытое положение, без подтверждённой кинематики и заводской геометрии. Электродвигатель моделируется отдельно. Точную комплектацию проверять по номеру кузова.'
data=json.loads((P/'front_window_regulator_positions.json').read_text())
def pid(n):return 'body.structure.door_regulator_'+n.replace('-','_')
names={
 'drive-arm':('Ведущий рычаг со сквозными отверстиями','Driven regulator arm'),
 'cross-arm':('Перекрёстный рычаг стеклоподъёмника','Crossed regulator arm'),
 'sector':('Зубчатый сектор стеклоподъёмника','Toothed regulator sector'),
 'drive-plate':('Опорная монтажная пластина механизма','Regulator drive mounting plate'),
 'upper-rail':('Направляющая башмаков стекла с монтажными ушками','Upper glass carrier rail'),
 'lower-rail':('Нижняя неподвижная направляющая ролика','Fixed lower regulator guide'),
 'roller':('Полиамидный направляющий ролик','Polyamide guide roller'),
 'roller-shaft-long':('Длинная ось направляющего ролика','Long roller rivet'),
 'roller-shaft-short':('Короткая ось направляющего ролика','Short roller rivet'),
 'cross-pivot':('Центральная ось ножничного шарнира','Scissor pivot rivet'),
 'cross-spacer':('Дистанционная шайба ножничного шарнира','Scissor pivot spacer'),
 'drive-pivot':('Ось ведущего рычага и сектора','Drive pivot'),
 'drive-bush':('Втулка ведущей оси','Drive pivot bushing'),
 'mount-bolt':('Болт крепления стеклоподъёмника к двери','Regulator mounting bolt'),
 'glass-bolt':('Болт крепления башмака стекла','Glass carrier mounting bolt')
}
rp=P/'parts.json';reg=json.loads(rp.read_text());new=[]
for n in data['assets']:
 side=n[-2:] if n.endswith(('-rh','-lh')) else '';key=n[:-3] if side else n
 ru,en=names[key];ref='69801-46010' if side=='rh' else '69802-46010' if side=='lh' else '69801/69802 (внутренний элемент, отдельный номер не подтверждён)'
 if side:ru+=' '+('правой двери' if side=='rh' else 'левой двери');en+=' '+side.upper()
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/body-door-regulator-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=24))
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.door_regulator_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={}
def group(side,g):
 return groups.setdefault(side+'-'+g,dict(id=side+'-'+g,title=({'arms':'Ножничные рычаги и оси','drive':'Зубчатый сектор и опорная пластина','top':'Верхняя направляющая стекла и ролики','lower':'Нижняя направляющая и крепления','context':'Существующее стекло, башмаки и каркас'}[g]+' '+('правой' if side=='rh' else 'левой')+' двери'),instances=[]))
for x in data['instances']:
 group(x['side'],x['g'])['instances'].append(dict(id=x['id'],partId=pid(x['name']),position=x['p'],rotation=x['rot'],explode=x['ex']))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']}
canonical={}
for side in ('rh','lh'):
 for key,source in [('inner','body-front-doors/inner-'+side),('outer','body-front-doors/outer-'+side),('glass','body-door-glass/pane-'+side),('shoe-a','body-door-glass/shoe-'+side+'-1'),('shoe-b','body-door-glass/shoe-'+side+'-2'),('front-guide','body-front-doors/front-guide-'+side),('rear-guide','body-front-doors/rear-guide-'+side)]:
  i=existing[source];name='existing-'+key+'-'+side;canonical[name]=source
  group(side,'context')['instances'].append(dict(id=name,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
def local(id,title,pick,direction):
 gg=copy.deepcopy([g for g in groups.values() if pick(g['id'])])
 return dict(id=id,title=title,subtitle='Ножничные рычаги · зубчатые секторы · направляющие · ролики',group='structure',description=cert,sources=src,direction=direction,groups=gg,initialVisible=[i['id'] for g in gg for i in g['instances'] if not i['id'].startswith('existing-') or 'existing-glass' in i['id'] or 'existing-shoe' in i['id']])
a=local('body_front_window_regulators','Передние ножничные стеклоподъёмники Toyota Raum EXZ10',lambda g:True,[1.5,.5,.8])
r=local('body_front_window_regulator_rh','Правый передний стеклоподъёмник',lambda g:g.startswith('rh-'),[1.5,.35,.55])
l=local('body_front_window_regulator_lh','Левый передний стеклоподъёмник',lambda g:g.startswith('lh-'),[-1.5,.35,.55])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ids={x['id'] for x in [a,r,l]};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,r,l];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-door-regulator'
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
if ' · стеклоподъёмники' not in car['subtitle']:car['subtitle']+=' · стеклоподъёмники'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,r,l,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
