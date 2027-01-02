"""Register the EXZ10 dashboard independently and in the common RHD datum."""
import json,copy
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://www.megazip.ru/zapchasti-dlya-avtomobilej/toyota/raum-38358/exz10-55275/exz10-ahsxk-912729/instrument-panel-glove-compartment-17761772','https://storage.megazip.ru/catalog/M/226/226757d606a984b755ae28d1bcf269f4.png','https://www.picknbuy24.com/detail/?refno=0100896605','https://www.picknbuy24.com/photo/00/00/89/66/05/02_l3.jpg','https://www.carsensor.net/catalog/toyota/raum/F001/']
cert='Оригинальная учебная реконструкция по каталожной схеме EPC 550637-D (EXZ10, 05.1997–2003) и фотографии салона 2000 года. Щиток приборов справа над рулевой колонкой; центральный блок магнитолы, дефлекторов и управления климатом; перчаточный ящик слева, отдельный пассажирский модуль SRS. Основная панель — единая формованная оболочка с настоящими отверстиями; накладки щитка и магнитолы отдельные, также с проёмами. Тёмно-серая панель 55301-46010-B1, накладка щитка 55411-46011, стандартная накладка без навигации 55412-46010. Точные размеры, профиль, материал, цвет, положение и посадка не измерены; отверстия и сопряжения условны. Не заводская CAD, не руководство по ремонту SRS; сверять комплектацию по VIN. Приборы, магнитола, дефлекторы, воздуховоды, ящик, подушка и нижние накладки будут добавлены отдельно.'
rows=[('main','Торпедо: основная формованная панель','Instrument panel sub-assembly','55301-46010-B1'),('meter-bezel','Накладка щитка приборов (правый руль)','Instrument cluster finish panel No.1','55411-46011'),('radio-bezel','Центральная накладка проёма магнитолы (без навигации)','Instrument cluster center finish panel','55412-46010')]
pid=lambda n:'body.structure.instrument_panel_'+n.replace('-','_')
pos=json.loads((P/'instrument_panel_positions.json').read_text())
rp=P/'parts.json';reg=json.loads(rp.read_text());reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.instrument_panel_')]
for n,ru,en,ref in rows:
 reg['parts'].append(dict(id=pid(n),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/body-instrument-panel-'+n+'.glb',variant='Toyota Raum EXZ10 RHD 07.1999+, без штатной навигации; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres, common body datum',sources=src,geometryCertainty=cert,category='structure',minimumTriangles=80))
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups=[dict(id='shell',title='Формованная панель',instances=[dict(id='main',partId=pid('main'),position=pos['main'],rotation=[0,0,0],explode=[0,.18,.12])]),dict(id='bezels',title='Съёмные накладки',instances=[dict(id=n,partId=pid(n),position=pos[n],rotation=[0,0,0],explode=[.07 if n=='meter-bezel' else 0,.10,-.20]) for n in ('meter-bezel','radio-bezel')])]
def make(id,title,gs,show):
 return dict(id=id,title=title,subtitle='Правая рулевая колонка · центральная консоль · оболочка и съёмные накладки',group='structure',description=cert,sources=src,direction=[.7,2.6,-2.4] if id=='body_instrument_panel' else [-.1,1.15,-2.4],groups=copy.deepcopy(gs),initialVisible=show)
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(x for x in vd['assemblies'] if x['id']=='vehicle_systems');prefix='body-instrument-panel'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[s for s in car['sections'] if s['id']!=prefix];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
existing={i['id']:i for g in car['groups'] for i in g['instances']}
aliases={}
def context(gid,title,uids,ex):
 items=[]
 for uid in uids:
  i=existing[uid];key='existing-'+uid.replace('/','-');aliases[key]=uid
  items.append(dict(id=key,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=ex))
 return dict(id=gid,title=title,instances=items)
wheel=context('steering','Существующее рулевое колесо и кожух колонны',['steering-column/wheel-frame','steering-column/wheel-pad','steering-column/upper-cover','steering-column/lower-cover'],[0,0,-.25])
winds=context('glass','Лобовое стекло и облицовки стоек',['body-cowl/windshield','body-pillar-trim/a-lh','body-pillar-trim/a-rh'],[0,.24,.17])
fire=context('firewall','Кузовная перегородка (не часть торпедо)',['body-dash/panel'],[0,-.2,.2])
a=make('body_instrument_panel','Приборная панель Toyota Raum EXZ10',groups,['main','meter-bezel','radio-bezel'])
b=make('body_instrument_panel_mounted','Приборная панель рядом с правым рулём',[*groups,wheel,winds,fire],['main','meter-bezel','radio-bezel']+[i['id'] for i in wheel['instances']])
sec=dict(id=prefix,title='Торпедо и накладки',sourceAssembly=b['id'],groupIds=[],sharedInstanceIds=list(aliases.values()));car['sections'].append(sec)
for g in groups:
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':b['id'],'sourceInstanceId':i['id'],'sectionExplode':i['explode']});car['initialVisible'].append(uid)
 car['groups'].append(q)
for k,v in aliases.items():car['physicalAliases'][prefix+'/'+k]=v
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ad['assemblies']=[v for v in ad['assemblies'] if v['id'] not in {a['id'],b['id']}]+[a,b];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
car['sources']=list(dict.fromkeys(car['sources']+src));vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for a in [a,b,car]:
 ii=[i for g in a['groups'] for i in g['instances']];print(a['id'],len(ii),len({i['partId'] for i in ii}),len(a['initialVisible']),len(a.get('sections',[])),len(a.get('physicalAliases',{})))
