"""Register visual front inner buckle subassemblies; reuse EPC bolt."""
from pathlib import Path
import json,copy
P=Path(__file__).resolve().parent
src=['https://toyotaepc.com/toyota/raum/JP/seat-belt-child-restraint-seat?model_dir=146110','https://toyotaepc.com/diagrams/JP_A2/710567.webp','https://xparts.kbsr.co.jp/chassis/EXZ10/seat-belt-child-restraint-seat-05-1997-9705','https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=10']
cert='Оригинальная статическая учебная реконструкция внешнего вида внутренних замков передних ремней Toyota Raum EXZ10 SEPA раннего 2000 года. EPC 710567: 73230-46020-C0 правый внутренний замок, 73240-46010-C0 левый; болт 90901-19040 представлен общей моделью. Наружные корпуса, красные кнопки, стойки, защитные чехлы и проушины реконструированы оценочно по схеме и общему виду, измерения оригинала отсутствуют. Места, размеры и профили крепления к виртуальному каркасу сиденья условные. Механизм фиксации, прочность, электроника, рабочие и ремонтные характеристики не моделировались. Не заводская CAD и не инструкция по ремонту; реальное исполнение по VIN и руководству Toyota.'
d=json.loads((P/'front_belt_buckle_positions.json').read_text())
def pid(n):return 'body.structure.front_belt_buckle_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text())
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.front_belt_buckle_')]
for n,x in d['assets'].items():
 reg['parts'].append(dict(id=pid(n),nameRu=x['ru'],nameEn=x['en'],asset='public/parts/raum-5efe/body-front-belt-buckle-'+n+'.glb',variant='Toyota Raum EXZ10 SEPA ранний 2000; учебная реконструкция',oemReference=x['ref'],dimensionsMm=None,origin='glTF metres, local visual datum',sources=src,geometryCertainty=cert,category='structure',minimumTriangles=24))
for p in reg['parts']:
 if p['id'] in ('body.structure.front_seat_trim_inner_rh','body.structure.front_seat_trim_inner_lh','body.structure.front_seat_cushion_frame_rh','body.structure.front_seat_cushion_frame_lh'):
  p['sources']=list(dict.fromkeys(p.get('sources',[])+src));extra=' Добавлен условный верхний вырез для визуальной стойки внутреннего замка ремня; оригинальная форма не измерена.' if 'trim' in p['id'] else ' Добавлено условное отдельное отверстие в каркасе для визуального крепления внутреннего замка ремня; реальное положение не подтверждено.'
  if extra not in p['geometryCertainty']:p['geometryCertainty']+=extra
 if p['id']=='body.structure.front_belt_webbing_lower_bolt':
  p['nameRu']='Болт крепления нижней проушины и внутреннего замка переднего ремня'
  p['nameEn']='Illustrative front belt lower anchor and inner buckle bolt'
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
titles=dict(stalk='Стойка и защитный чехол',eye='Металлическая проушина',housing='Корпус, накладка и красная кнопка',fasteners='Болт крепления')
labels=dict(rh='Правая сторона',lh='Левая сторона')
groups={}
for i in d['instances']:
 side,typ=i['group'].split('-',1);g=groups.setdefault(i['group'],dict(id=i['group'],title=labels[side]+' · '+titles[typ],instances=[]))
 partId='body.structure.front_belt_webbing_lower_bolt' if i['asset']=='existing-90901-19040' else pid(i['asset'])
 g['instances'].append(dict(id='front-belt-buckle-'+i['id'],partId=partId,position=i['p'],rotation=i['r'],explode=i['ex']))
def model(id,title,gs,show=None,direction=None):
 return dict(id=id,title=title,subtitle='Корпус · кнопка · стойка · проушина · болт',group='structure',description=cert,sources=src,direction=direction or [1.4,.4,1.1],groups=copy.deepcopy(gs),initialVisible=show if show is not None else [i['id'] for g in gs for i in g['instances']])
a=model('body_front_belt_buckles','Внутренние замки передних ремней Toyota Raum',list(groups.values()))
subs=[a];vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(x for x in vd['assemblies'] if x['id']=='vehicle_systems')
prefix='body-front-belt-buckles'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[s for s in car['sections'] if not s['id'].startswith(prefix+'-')];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
existing={i['id']:i for g in car['groups'] for i in g['instances']}
ap=P/'assemblies.json';ad=json.loads(ap.read_text());lookup={v['id']:v for v in ad['assemblies']}
pair=[];complete=[];fullseat=[]
for side,sg in [('rh',1),('lh',-1)]:
 gg=[g for g in a['groups'] if g['id'].startswith(side+'-')]
 subs.append(model('body_front_belt_buckle_'+side,labels[side]+': внутренний замок переднего ремня',gg,direction=[-sg*1.4,1.1,1.1]))
 contexts=[];aliases={}
 for n,uid in [('frame','body-seat-cushions/frame-'+side),('trim','body-seat-trim/seat-trim-inner-'+side),('pad','body-seat-cushions/pad-'+side),('cover','body-seat-cushions/cover-'+side)]:
  i=existing[uid];key='existing-seat-'+n+'-'+side;aliases[key]=uid
  contexts.append(dict(id=key,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=[sg*.14 if n in ('frame','pad','cover') else -sg*.11,.035,0]))
 context=dict(id=side+'-context',title=labels[side]+': подушка, каркас и внутренняя накладка',instances=contexts)
 m=model('body_front_belt_buckle_mounted_'+side,labels[side]+': внутренний замок у сиденья',gg+[context],direction=[-sg*1.4,1.1,1.2]);subs.append(m);pair.append(m)
 sec=dict(id=prefix+'-'+side,title=labels[side]+': внутренний замок переднего ремня',sourceAssembly=m['id'],groupIds=[],sharedInstanceIds=list(aliases.values()));car['sections'].append(sec)
 for g in gg:
  q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in g['instances']:
   uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':m['id'],'sourceInstanceId':i['id'],'sectionExplode':i['explode']});car['initialVisible'].append(uid)
  car['groups'].append(q)
 for k,v in aliases.items():car['physicalAliases'][prefix+'/'+k]=v
 # Full seat and full restraint contexts link previous local parts without
 # adding them again to the canonical vehicle.
 old=lookup['body_front_seat_trimmed_'+side];oldgroups=copy.deepcopy(old['groups'])
 for g in oldgroups:g['id']='prior-seat-'+g['id']
 s=model('body_front_seat_with_buckle_'+side,labels[side]+': переднее сиденье с внутренним замком',gg+oldgroups,[i['id'] for g in gg for i in g['instances']]+old['initialVisible'],[-sg*1.4,.8,1.1]);subs.append(s);fullseat.append(s)
 old=lookup['body_front_belt_outer_'+side];oldgroups=copy.deepcopy(old['groups'])
 for g in oldgroups:g['id']='prior-belt-'+g['id']
 b=model('body_front_belt_complete_'+side,labels[side]+': передняя система ремня в сборе',gg+oldgroups,direction=[-sg*1.4,.35,1.1]);subs.append(b);complete.append(b)
subs.extend([model('body_front_belt_buckles_mounted','Два внутренних замка у передних сидений',[g for m in pair for g in m['groups']]),model('body_front_seats_with_buckles','Передние сиденья с внутренними замками',[g for m in fullseat for g in m['groups']],[i for m in fullseat for i in m['initialVisible']]),model('body_front_belts_complete','Две полные системы передних ремней безопасности',[g for m in complete for g in m['groups']])])
ad['assemblies']=[v for v in ad['assemblies'] if v['id'] not in {x['id'] for x in subs}]+subs;ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
car['sources']=list(dict.fromkeys(car['sources']+src));vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for a in subs+[car]:
 ii=[i for g in a['groups'] for i in g['instances']];print(a['id'],len(ii),len({i['partId'] for i in ii}),len(a['initialVisible']),len(a.get('sections',[])),len(a.get('physicalAliases',{})))
