"""Illustrative valve-body layout and catalogue nomenclature. No measured
hydraulic circuits, spool dimensions or valve installation order implied."""
# name, Russian, English, OE, visual axial length, visual max radius, lands.
SPOOLS=[
('lockup-signal','Золотник сигнала блокировки гидротрансформатора','Lock-up signal valve','35211-12010',25,3.9,3),
('lockup-relay','Золотник реле блокировки гидротрансформатора','Lock-up relay valve','35212-12010',27,4.1,4),
('lockup-control','Управляющий золотник реле блокировки','Lock-up relay control valve','35213-12010',19,3.0,3),
('primary-regulator','Золотник первичного регулятора давления','Primary regulator valve','35415-12020',32,4.8,4),
('primary-plunger','Плунжер первичного регулятора №1','Primary regulator plunger No.1','35416-12010',18,3.3,2),
('manual','Ручной золотник выбора диапазона','Manual valve','35418-12020',37,4.3,4),
('check','Обратный клапан №1','Check valve No.1','35419-12030',15,3.7,2),
('coast-modulator','Золотник модулятора тормозной ленты','Second coast modulator valve','35445-12010',28,4.2,4),
('pressure-relief','Золотник сброса давления','Pressure relief valve','35449-32010',19,3.8,3),
('detent-regulator','Золотник регулятора фиксации положения','Detent regulator valve','35453-20010',27,4.1,4),
('low-coast','Золотник торможения низшей передачей','Low coast shift valve','35454-20010',27,4.2,3),
('shift-23','Золотник переключения 2–3','2-3 shift valve','35456-32010',31,4.3,4),
('throttle-modulator','Золотник модулятора дроссельной заслонки','Throttle modulator valve','35457-12010',26,4.1,3),
('cutback','Золотник снижения давления','Cutback valve','35458-32020',27,4.3,3),
('throttle','Дроссельный золотник гидроблока','Throttle valve','35462-12030',34,4.1,4),
('shift-12-lower','Нижний золотник переключения 1–2','1-2 shift lower valve','35463-32010',22,3.9,3),
('shift-12-upper','Верхний золотник переключения 1–2','1-2 shift upper valve','35464-32020',20,3.8,3),
('intermediate','Золотник промежуточного переключения','Intermediate shift valve','35467-20010',26,4.0,4),
('secondary-regulator','Золотник вторичного регулятора давления','Secondary regulator valve','35468-12020',30,4.4,4),
('third-coast','Золотник торможения третьей передачей','Third coast valve','35476-20010',24,4.1,3),
('accumulator-control','Золотник управления гидроаккумулятором №1','Accumulator control valve No.1','35491-20010',26,4.0,4),
('shift-34','Золотник переключения 3–4','3-4 shift valve','35497-20020',28,4.2,4),
('shift-34-coast','Золотник торможения 3–4','3-4 coast shift valve','35498-20020',19,3.4,3),
('overdrive-sequence','Золотник последовательности повышающей передачи','Overdrive sequence valve','35499-20010',28,4.2,4),
]
# name, ru, en, OE, free visual length, radius, turns.
SPRINGS=[
('lockup-signal','Пружина клапана сигнала блокировки','Lock-up signal valve spring','90501-08057',12,2.9,6),
('lockup-relay','Пружина клапана реле блокировки','Lock-up relay valve spring','90501-05010',14,2.7,7),
('primary-regulator','Пружина первичного регулятора','Primary regulator spring','90501-16077',18,3.8,7),
('check','Пружина обратного клапана','Check valve spring','90501-10079',10,2.7,5),
('coast-modulator','Пружина модулятора тормозной ленты','Coast modulator spring','90501-10081',13,3.2,7),
('coast-modulator-inner','Внутренняя пружина модулятора тормоза','Coast modulator inner spring','90501-09046',11,2.1,6),
('pressure-relief','Пружина клапана сброса давления','Pressure relief valve spring','90501-09032',12,2.6,6),
('detent-regulator','Пружина регулятора фиксации','Detent regulator spring','90501-10080',14,3.1,7),
('shift-23','Пружина золотника переключения 2–3','2-3 shift valve spring','90501-06027',13,2.8,6),
('throttle-modulator','Пружина модулятора дросселя','Throttle modulator spring','90501-09040',15,2.8,7),
('downshift','Пружина пробки понижающего переключения','Downshift plug spring','90501-10207',14,3.0,7),
('throttle','Пружина дроссельного золотника','Throttle valve spring','90501-07027',16,3.1,8),
('shift-12','Пружина золотников переключения 1–2','1-2 shift valve spring','90501-06025',12,2.7,6),
('secondary-regulator','Пружина вторичного регулятора давления','Secondary regulator spring','90501-14105',15,3.3,7),
('accumulator-control','Пружина клапана управления аккумулятором','Accumulator control valve spring','90501-09111',16,3.0,8),
('overdrive-sequence','Пружина клапана повышающей передачи','Overdrive sequence valve spring','90501-08039',13,2.8,7),
]
# name, ru, en, OE, radius, axial length
PLUGS=[
('manual','Пробка отверстия ручного золотника','Manual valve bore plug','90339-04007',4,6),
('low-high','Пробка золотника переключения низшая–высшая','Low-high shift valve plug','90339-04002',4.1,6),
('low-coast','Пробка клапана торможения низшей передачей','Low coast shift valve plug','90339-04008',4.0,6),
('shift-23','Пробка золотника 2–3','2-3 shift valve plug','90339-07005',4.6,7),
('regulator-no2','Пробка регулятора давления №2','Pressure regulator No.2 plug','90339-05006',4.2,7),
('downshift','Пробка принудительного понижающего переключения','Downshift plug','35408-32010',4.0,8),
('intermediate','Пробка промежуточного золотника','Intermediate shift valve plug','35465-20010',4.3,7),
('lockup-control','Пробка клапана контроля блокировки','Lock-up control valve plug','90339-03004',3.7,6),
('accumulator-control','Пробка клапана управления аккумулятором','Accumulator control valve plug','90339-04042',4.1,6),
('shift-34','Пробка золотника 3–4','3-4 shift valve plug','90339-04006',4.3,6),
]
SLEEVES=[
('lockup-relay','Втулка золотника реле блокировки','Lock-up relay valve sleeve','35215-12021',5.2,4.3,22),
('primary-regulator','Втулка первичного регулятора давления','Primary regulator valve sleeve','35417-12020',5.7,4.9,25),
('throttle','Втулка дроссельного золотника','Throttle valve sleeve','35451-32010',5.2,4.2,25),
('primary-plunger','Втулка плунжера первичного регулятора','Primary regulator plunger sleeve','35465-12010',4.6,3.5,16),
]
KEYS=[
('signal','Прямой фиксатор клапана сигнала блокировки','Straight lock-up signal valve key','90282-03002'),
('shift-23','Фиксатор клапана 2–3','Straight 2-3 valve key','90282-03001'),
('cutback','Фиксатор клапана снижения давления','Straight cutback valve key','90282-03010'),
('accumulator','Фиксатор клапана аккумулятора','Straight accumulator valve key','90282-03003'),
]
PINS=[
('relay-sleeve','Прямой штифт втулки реле блокировки','Lock-up relay sleeve pin','90250-03038'),
('manual','Прямой штифт ручного золотника','Manual valve pin','90250-02007'),
('throttle-sleeve','Прямой штифт втулки дроссельного золотника','Throttle valve sleeve pin','90250-03045'),
]
# Upper/lower bores are representative, not actual port allocation.
UPPER=[(-94,-35),(-94,-18),(-94,0),(-94,18),(-94,36),(98,-18),(98,4),(98,26),(98,46)]
LOWER=[(-94,-36),(-94,-17),(-94,5),(-94,27),(98,-24),(98,-3),(98,18),(98,39)]
# labels, spools, spring keys, plug key, sleeve keys (displayed separately).
UPPER_STACKS=[
('primary',['primary-regulator','primary-plunger'],['primary-regulator'],None,['primary-regulator','primary-plunger']),
('lockup-signal',['lockup-signal'],['lockup-signal'],None,[]),
('lockup-relay',['lockup-relay','lockup-control'],['lockup-relay'],'lockup-control',['lockup-relay']),
('manual',['manual'],[],'manual',[]),
('check',['check'],['check'],None,[]),
('coast-modulator',['coast-modulator'],['coast-modulator','coast-modulator-inner'],'low-high',[]),
('pressure-relief',['pressure-relief'],['pressure-relief'],None,[]),
('throttle-modulator',['throttle-modulator'],['throttle-modulator'],None,[]),
('detent-regulator',['detent-regulator'],['detent-regulator'],None,[]),
]
LOWER_STACKS=[
('low-coast',['low-coast'],[],'low-coast',[]),
('shift-23',['shift-23'],['shift-23'],'shift-23',[]),
('cutback',['cutback'],[],None,[]),
('throttle',['throttle'],['throttle'],None,['throttle']),
('shift-12',['shift-12-lower','shift-12-upper'],['shift-12'],None,[]),
('intermediate',['intermediate'],[],'intermediate',[]),
('secondary-regulator',['secondary-regulator'],['secondary-regulator'],'regulator-no2',[]),
('shift-34',['shift-34','shift-34-coast'],[],'shift-34',[]),
]
AUX_STACKS=[
('third-coast',['third-coast'],[],None,[]),
('accumulator',['accumulator-control'],['accumulator-control'],'accumulator-control',[]),
('overdrive',['overdrive-sequence'],['overdrive-sequence'],None,[]),
('downshift',[],['downshift'],'downshift',[]),
]
# Metal bent tubes, only representative routing around the body.
TUBES=[
('line-pressure','Трубка линейного давления','Line pressure tube','35429-12030',[(-67,42,28),(-67,47,40),(-40,47,45),(14,42,45),(48,35,28)]),
('acc-back','Трубка обратного давления аккумуляторов №1','Accumulator back-pressure tube No.1','35844-12030',[(-75,-30,20),(-90,-40,27),(-80,-60,36),(-38,-60,36),(-30,-50,24)]),
('direct','Трубка аккумулятора прямого сцепления','Direct clutch accumulator tube','35845-12030',[(-50,-38,26),(-50,-47,39),(-5,-52,41),(22,-48,26)]),
('brake','Трубка гидроаккумулятора тормоза','Brake accumulator tube','35846-12040',[(-34,26,26),(-34,36,39),(7,58,44),(49,55,30)]),
('lube','Трубка подачи смазки АКПП','Transmission lube apply tube','35847-12010',[(-72,9,26),(-80,22,35),(-61,59,36),(-13,56,36),(8,44,26)]),
('forward','Трубка гидроаккумулятора переднего сцепления','Forward clutch accumulator tube','35848-12030',[(12,-35,26),(12,-47,40),(62,-61,40),(78,-48,28)]),
('governor-apply','Трубка подачи к регулятору','Governor apply tube','35849-20010',[(50,15,25),(78,15,36),(89,-10,44),(99,-35,44)]),
('differential-lube','Трубка подачи смазки дифференциала','Differential gear lube apply tube','35882-21020',[(39,-20,27),(58,-35,37),(69,-39,43),(93,-37,44)]),
('governor-pressure','Трубка давления регулятора','Governor pressure tube','35899-12010',[(61,35,26),(77,48,36),(93,48,40),(106,39,45)]),
]
