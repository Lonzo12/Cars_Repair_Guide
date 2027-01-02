"""Register the standard-spare alternate separately and one canonical carpet clip."""
from pathlib import Path
import json,copy
P=Path(__file__).resolve().parent
standard_src=['https://xparts.kbsr.co.jp/chassis/EXZ10/package-tray-panel-luggage-compartment-mat-05-1997-9705-exz10','https://storage.megazip.ru/catalog/M/edb/edb73c22adbc273ec4218427c279f02a.png','https://partsouq.com/en/catalog/toyota/diagram/JP/1999/RAUM/EXZ15-AHSSK/catalog/146110/category/3/diagram/6403/illustration/640238A']
clip_src=['https://www.megazip.ru/zapchasti-dlya-avtomobilej/toyota/raum-38358/exz10-55275/exz10-ahsxk-912729/mat-carpet-17761778','https://storage.megazip.ru/catalog/M/f7b/f7b120d01edca5857568c0141f95b859.png','https://xparts.kbsr.co.jp/chassis/EXZ10/mat-carpet-05-1997-9705-pb-sepa','https://www.toyotapartsdeal.com/oem/toyota~clip~deck~board~90467-06016-c0.html','https://www.toyotapartsdeal.com/resources/encry/actual-picture/tpd/large/4bb70a3058d7e6a1d25904f6f91b3b29/c65e169c92fb5ee0424698e05387fbd7.jpg']
standard_cert='Оригинальные учебные модели по EPC 640238-A. Нижняя иллюстрация с маркировкой штатной полноразмерной запаски показывает две несимметричные шумоизоляционные накладки 58676C и отдельную крышку 64770. 58676-46010 (правая), 58676-46020 (левая), крышка 64770-46020 относятся к этому альтернативному варианту EXZ10 PB/SEPA. Верхняя иллюстрация временной запаски показывает другие детали: 64770-46011 и четыре 64778-16030. Поэтому эти три альтернативные детали не устанавливаются в общую компоновку с докаткой. Точные форма, размеры, состав, цвет, высота, положение и опоры не измерены. Пол в контексте служит только пространственной ориентацией, не подтверждает монтаж штатной запаски в прежнюю нишу. Не заводская CAD, не раскрой и не руководство по установке. Сверять вариант по VIN.'
clip_cert='Оригинальная учебная реконструкция пистона 90467-06016-C0 по EPC 580379-A (одна каталожная позиция у задней части переднего ковра) и фото оригинальной детали: широкая округлая чёрная головка, тонкий зазубренный конический стержень. Приблизительные диаметр головки 24,2 мм, длина стержня 12 мм, максимальный диаметр зубца 6,84 мм — визуальные оценки, не заводские размеры. Для наглядности выполнено одно отверстие в ранее созданном ковре. Точная координата, посадочное отверстие под ковром, глубина и количество пистонов не подтверждены; не утверждается фиксация в металлическом основании. Не заводская CAD; проверять комплектацию по VIN.'
d=json.loads((P/'rear_floor_silencer_positions.json').read_text())
pid=lambda n:'body.structure.rear_floor_silencer_'+n.replace('-','_') if n!='carpet-clip' else 'body.structure.front_carpet_retaining_clip'
rp=P/'parts.json';reg=json.loads(rp.read_text());reg['parts']=[p for p in reg['parts'] if p['id'] not in {pid(n) for n in d['assets']}]
for n,x in d['assets'].items():
 clip=n=='carpet-clip'
 reg['parts'].append(dict(id=pid(n),nameRu=x['ru'],nameEn=x['en'],asset='public/parts/raum-5efe/body-rear-floor-silencer-'+n+'.glb',variant='Toyota Raum EXZ10 PB/SEPA, крепёж ковра; учебная реконструкция' if clip else 'Toyota Raum EXZ10 PB/SEPA, штатная запаска; альтернативный вариант, не установлен',oemReference=x['ref'],dimensionsMm=None,origin='glTF metres, original educational body datum',sources=clip_src if clip else standard_src,geometryCertainty=clip_cert if clip else standard_cert,category='structure',minimumTriangles=24))
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={}
titles={'pads-rh':'Правая накладка шумоизоляции','pads-lh':'Левая накладка шумоизоляции','cover':'Альтернативная крышка штатной запаски','clip':'Пистон ковра'}
for i in d['instances']:
 g=groups.setdefault(i['group'],dict(id=i['group'],title=titles[i['group']],instances=[]))
 p=i['p'] if i['asset']!='carpet-clip' else [(45-103.45)/1000,d['datum']['clipHeadUndersideY']/1000,-1.935]
 g['instances'].append(dict(id=i['id'],partId=pid(i['asset']),position=p,rotation=i['r'],explode=i['ex']))
def model(id,title,gs,cert,src,show=None,subtitle=''):
 return dict(id=id,title=title,subtitle=subtitle,group='structure',description=cert,sources=src,direction=[1.15,1.25,1.40],groups=copy.deepcopy(gs),initialVisible=show if show is not None else [i['id'] for g in gs for i in g['instances']])
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(x for x in vd['assemblies'] if x['id']=='vehicle_systems');prefix='body-front-carpet-clip'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[s for s in car['sections'] if s['id']!=prefix];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
existing={i['id']:i for g in car['groups'] for i in g['instances']}
def context(gid,title,uids,ex,aliases=None):
 items=[]
 for uid in uids:
  i=existing[uid];key='existing-'+uid.replace('/','-')
  if aliases is not None:aliases[key]=uid
  items.append(dict(id=key,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=ex))
 return dict(id=gid,title=title,instances=items)
std=[groups[n] for n in ('pads-rh','pads-lh','cover')]
a=model('body_standard_spare_deck','Шумоизоляция и крышка штатной запаски (другая комплектация)',std,standard_cert,standard_src,['pad-rh','pad-lh'],subtitle='Альтернативный вариант · две накладки, отдельная крышка')
# Exclude the temporary spare, its cover/protectors, and tool trays. The
# reference shell is a visual orientation context only, not validated fit.
rear=context('reference-floor','Пол багажника (условный ориентир)',['body-floor/rear-pan','body-floor/rear-side-rh','body-floor/rear-side-lh'],[0,-.22,0])
b=model('body_standard_spare_deck_reference','Альтернативные накладки рядом с нишей запаски',std+[rear],standard_cert,standard_src,['pad-rh','pad-lh']+[i['id'] for i in rear['instances']],subtitle='Контекст пола: не подтверждённая посадка полной запаски')
aliases={}
pile=context('carpet','Оригинальный передний ковёр',['body-front-floor-carpet/front-floor-carpet-pile'],[0,-.13,0],aliases)
felt=context('felt','Оригинальные волокнистые подслои',['body-front-floor-carpet/front-floor-carpet-felt-'+n for n in ('rh','lh','center')],[0,-.21,0],aliases)
floor=context('floor','Оригинальная центральная панель пола',['body-floor/center-pan'],[0,-.25,0],aliases)
c=model('body_front_carpet_clip_mounted','Пистон крепления переднего ковра: пример расположения',[groups['clip'],pile,felt,floor],clip_cert,clip_src,['carpet-clip']+[i['id'] for i in pile['instances']],subtitle='Условное отверстие в ковре · крепление под ним не подтверждено')
sec=dict(id=prefix,title='Пистон переднего ковра',sourceAssembly=c['id'],groupIds=[prefix+'-clip'],sharedInstanceIds=list(aliases.values()));car['sections'].append(sec)
i=groups['clip']['instances'][0];uid=prefix+'/'+i['id']
car['groups'].append(dict(id=prefix+'-clip',title='Пистон ковра',instances=[{**i,'id':uid,'sourceAssembly':c['id'],'sourceInstanceId':i['id'],'sectionExplode':i['explode']}]))
# Small clip underneath the seats: only accessible in its section and
# full-detail mode, avoiding creating a second visible overview item.
for k,v in aliases.items():car['physicalAliases'][prefix+'/'+k]=v
ap=P/'assemblies.json';ad=json.loads(ap.read_text());subs=[a,b,c];ad['assemblies']=[v for v in ad['assemblies'] if v['id'] not in {x['id'] for x in subs}]+subs;ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
car['sources']=list(dict.fromkeys(car['sources']+clip_src));vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for a in subs+[car]:
 ii=[i for g in a['groups'] for i in g['instances']];print(a['id'],len(ii),len({i['partId'] for i in ii}),len(a['initialVisible']),len(a.get('sections',[])),len(a.get('physicalAliases',{})))
