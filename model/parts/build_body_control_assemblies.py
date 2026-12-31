"""Original separate EXZ10 prop rod, hood cable and RH pull handle."""
import json,copy
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/hood-lock-hinge-05-1997-9705','https://xparts.kbsr.co.jp/catalog/M/1fd/1fd75a7ad71f7ae7415164d72356f200.png']
cert='Оригинальная учебная реконструкция по каталогу EXZ10; геометрия, маршрут троса, положения и размеры оценочные. Не заводская CAD, не проверка хода замка или безопасного удержания капота. Применяемость проверять по номеру кузова.'
rows=[
 ('prop-rod','Опорная тяга капота','Hood support rod','53440-46010','prop'),
 ('prop-pivot','Кронштейн поворота тяги капота','Prop rod pivot bracket','53440-46010 (условный состав)','prop'),
 ('prop-bush','Втулка шарнира тяги капота','Prop rod pivot bushing','53440-46010 (условный состав)','prop'),
 ('prop-clip','Защёлка удержания тяги капота','Hood support rod clip','53454-16010','prop'),
 ('cable-jacket','Полая наружная оболочка троса капота','Hood release Bowden outer jacket','53630-46010 (состав)','cable'),
 ('cable-core','Внутренний стальной трос открытия капота','Hood release inner cable','53630-46010 (состав)','cable'),
 ('latch-ferrule','Передняя обжимная втулка троса капота','Hood latch cable ferrule','53630-46010 (состав)','cable'),
 ('latch-barrel','Цилиндрический наконечник троса капота (условный)','Hood release cable terminal','53630-46010 (состав)','cable'),
 ('handle-ferrule','Задняя втулка троса у ручки','Interior-end cable ferrule','53630-46010 (состав)','cable'),
 ('firewall-grommet','Резиновый проход троса в моторном щите','Hood release cable firewall grommet','53630-46010 (условный состав)','cable'),
 ('cable-clamp','Защёлка крепления оболочки троса','Hood lock cable clamp','90467-09043','cable'),
 ('handle-bracket','Кронштейн салонной ручки открытия капота','Hood release handle mounting bracket','53601-16020-22 (состав)','handle'),
 ('handle-lever','Салонная ручка открытия капота','Hood release interior lever','53601-16020-22 (состав, вариант цвета)','handle'),
 ('handle-pin','Шарнирная ось салонной ручки','Handle pivot pin','53601-16020-22 (состав)','handle'),
 ('handle-screw','Винт крепления ручки капота','Hood release handle mounting screw','93567-55016 / 93568-55016','handle')]
def pid(n):return 'body.structure.control_'+n.replace('-','_')
pos=json.loads((P/'body_control_positions.json').read_text());assert set(pos)=={n for n,*_ in rows}
rp=P/'parts.json';reg=json.loads(rp.read_text());new=[]
for n,ru,en,oem,g in rows:
 asset='public/parts/raum-5efe/body-control-'+n+'.glb';assert (P.parent.parent/asset).exists()
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant='Toyota Raum EXZ10 2000 2WD; учебная реконструкция',oemReference=oem,dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=48))
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.control_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={k:dict(id=k,title=t,instances=[]) for k,t in [('prop','Опорная тяга, шарнир и защёлка'),('cable','Трос, полая оболочка, концевые втулки и проход'),('handle','Ручка открытия капота справа, крепление и ось'),('existing','Существующие детали кузова и замка')]}
def put(g,id,n,p,ex):
 groups[g]['instances'].append(dict(id=id,partId=pid(n),position=p,rotation=[0,0,0],explode=list(ex)))
for n,_,__,___,g in rows:
 if n=='handle-screw':continue
 ex={'prop-rod':(.03,-.08,.045),'prop-pivot':(-.045,.05,0),'prop-bush':(-.09,0,0),'prop-clip':(0,.08,.03),'cable-jacket':(.055,.06,0),'cable-core':(-.04,-.035,0),'latch-ferrule':(-.035,.04,.04),'latch-barrel':(-.035,.02,-.015),'firewall-grommet':(.06,.035,-.05),'handle-ferrule':(.04,.03,.02),'cable-clamp':(0,.06,.03),'handle-bracket':(0,.05,.035),'handle-lever':(0,-.055,-.04),'handle-pin':(.09,.03,0)}[n]
 put(g,n,n,pos[n],ex)
put('handle','handle-barrel','latch-barrel',[.604,.455,-.725],(.05,.035,-.035))
for i,x in enumerate((580,614),1):put('handle',f'handle-screw-{i}','handle-screw',[x/1000,.440,-.645],((i*2-3)*.04,0,-.045))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(x for x in vd['assemblies'] if x['id']=='vehicle_systems');old={i['id']:i for g in car['groups'] for i in g['instances']}
canonical=['body-hood/panel','body-hinge/latch-release-lever','body-dash/panel','body-dash/insulator']
for k in canonical:
 q={j:copy.deepcopy(v) for j,v in old[k].items() if j in ('partId','position','rotation','explode')};q['id']='existing-'+k.replace('/','-');groups['existing']['instances'].append(q)
def local(id,title,subtitle,pick,hidden=[],direction=[1.22,.85,1.45]):
 gg=[]
 for g in groups.values():
  ii=[copy.deepcopy(i) for i in g['instances'] if pick(i['id'])]
  if ii:gg.append(dict(id=g['id'],title=g['title'],instances=ii))
 return dict(id=id,title=title,subtitle=subtitle,group='structure',description=cert,sources=src,direction=direction,groups=gg,initialVisible=[i['id'] for g in gg for i in g['instances'] if i['id'] not in hidden])
hide=['existing-body-hood-panel','existing-body-dash-panel','existing-body-dash-insulator']
a=local('body_hood_control','Механизм открытия капота Toyota Raum EXZ10','Опорная тяга · трос · защёлки · ручка справа',lambda x:True,hide)
prop=local('body_hood_prop','Опорная тяга капота Toyota Raum EXZ10','Тяга · шарнир · втулка · защёлка',lambda x:x.startswith('prop-') or x=='existing-body-hood-panel',['existing-body-hood-panel'],[1.2,.9,1.4])
cable=local('body_hood_control_cable','Трос открытия капота Toyota Raum EXZ10','Раздельные жила и оболочка · проход · концевые втулки',lambda x:x.startswith(('cable-','latch-','handle-ferrule','firewall-')) or x=='existing-body-hinge-latch-release-lever',[],[1.15,.9,1.4])
handle=local('body_hood_pull_handle','Правая салонная ручка открытия капота Toyota Raum EXZ10','Кронштейн · рычаг · ось · крепёж',lambda x:x.startswith('handle-'),[],[1.2,.85,-1.45])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ids={x['id'] for x in [a,prop,cable,handle]};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,prop,cable,handle];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-control';car['groups']=[q for q in car['groups'] if not q['id'].startswith(prefix+'-')];car['sections']=[q for q in car['sections'] if not q['id'].startswith(prefix+'-')];car['initialVisible']=[x for x in car['initialVisible'] if not x.startswith(prefix+'/')]
sec=dict(id=prefix+'-main',title=a['title'],sourceAssembly=a['id'],groupIds=[],sharedInstanceIds=canonical);car['sections'].append(sec)
for g in groups.values():
 if g['id']=='existing':continue
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':[.04,.09,.09]});car['initialVisible'].append(uid)
 car['groups'].append(q)
car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
for k in canonical:car['physicalAliases'][prefix+'/existing-'+k.replace('/','-')]=k
car['sources']=list(dict.fromkeys(car['sources']+src))
if ' · тяга и трос открытия капота' not in car['subtitle']:car['subtitle']+=' · тяга и трос открытия капота'
car['description']=car['description'].replace('петли и замок созданы','петли, замок, тяга и трос открытия созданы')
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,prop,cable,handle,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
