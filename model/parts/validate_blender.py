import bpy, math, json, os
from mathutils import Vector
from pathlib import Path
P=Path(__file__).resolve().parent
rotating_assets=[(Path(p['asset']).name,None) for p in json.loads((P/'parts.json').read_text())['parts'] if p['id'].startswith(('engine.starter.','engine.charging.','engine.shortblock.','engine.cylinderhead.','engine.timing.','engine.oilpump.','engine.cooling.','engine.air.manifold_','engine.air.vacuum_','engine.exhaust.sensor_','engine.electrical.sensor_','engine.exhaust.manifold_','engine.exhaust.pipe_','engine.fuel.manifold_','engine.fuel.supply_','engine.fuel.pump_','engine.fuel.tank_','engine.fuel.lines_','engine.drive.','engine.mounting.','engine.aircon.','engine.pspump.','engine.transmission.a244l_','engine.transmission.front_axle_','engine.suspension.front_hub_','engine.brakes.front_hub_','engine.brakes.front_brake_','engine.suspension.front_strut_','engine.suspension.front_arm_','engine.suspension.front_support_','engine.suspension.rear_beam_','engine.suspension.rear_strut_','engine.suspension.rear_hub_','engine.brakes.rear_drum_','engine.brakes.hydraulic_','engine.brakes.abs_','engine.brakes.lines_','engine.controls.pedal_','engine.controls.cable_','engine.steering.rack_','engine.steering.column_','engine.suspension.road_wheel_','body.structure.floor_','body.structure.front_'))]
checks=[('oil-filter-w68-3.glb',(66,66,75)),('drain-plug-m49.glb',(19,19,30.2)),('drain-washer.glb',(21,21,1.4)),('oil-filler-cap.glb',None),('oil-filler-gasket.glb',None),('oil-level-gauge.glb',None),('oil-level-guide.glb',None),('oil-pan.glb',None),('air-filter-a1165.glb',(180,167,51)),('air-cleaner-case.glb',None),('air-cleaner-cap.glb',None),('air-cleaner-clip.glb',None),('air-intake-hose.glb',None),('air-hose-clamp.glb',None),('air-inlet-snorkel.glb',None),('air-resonator.glb',None),('battery-b19r.glb',(187,127,227)),('battery-carrier.glb',None),('battery-hold-down.glb',None),('battery-clamp-rod-a.glb',None),('battery-clamp-rod-b.glb',None),('battery-clamp-nut.glb',None),('battery-terminal-positive.glb',None),('battery-terminal-negative.glb',None),('battery-positive-cover.glb',None),('wiper-frame-rh550.glb',None),('wiper-frame-lh450.glb',None),('wiper-rubber-rh550.glb',(550,None,None)),('wiper-rubber-lh450.glb',(450,None,None)),('wiper-rail-rh550.glb',None),('wiper-rail-lh450.glb',None),('wiper-arm-rh.glb',None),('wiper-arm-lh.glb',None),('wiper-hook-adapter.glb',None),('wiper-release-tab.glb',None),('wiper-arm-nut.glb',None),('wiper-arm-cap.glb',None),('wiper-protection-context.glb',None),('headlamp-h4.glb',(None,None,82)),('headlamp-dust-boot.glb',None),('headlamp-h4-connector.glb',None),('headlamp-bulb-holder.glb',None),('headlamp-retaining-spring.glb',None),('headlamp-housing-lh.glb',None),('headlamp-lens-lh.glb',None),('headlamp-reflectors-lh.glb',None),('washer-reservoir.glb',None),('washer-reservoir-cap.glb',None),('washer-pump-grommet.glb',None),('washer-front-pump.glb',None),('washer-hose-main.glb',None),('washer-tee.glb',None),('washer-hose-branch1-a.glb',None),('washer-inline-joint.glb',None),('washer-hose-branch1-b.glb',None),('washer-hose-branch2-a.glb',None),('washer-elbow.glb',None),('washer-hose-branch2-b.glb',None),('washer-nozzle.glb',None),('washer-repair-hose.glb',None),('washer-route-clip.glb',None),('washer-fluid-context.glb',None),('washer-brush-context.glb',None),('washer-spray-glass-context.glb',None),('washer-spray-context.glb',None),('oil-cylinder-head-cover.glb',None),('oil-cylinder-head-cover-gasket.glb',None),('oil-spark-tube-gasket.glb',None),('oil-cover-cap-nut.glb',None),('oil-cover-seal-washer.glb',None),('oil-filter-union.glb',None),('oil-pressure-switch.glb',None),('oil-filter-mount-context.glb',None),('oil-preparation-context.glb',None),('oil-drain-tray-context.glb',None),('oil-drain-stream-context.glb',None),('oil-funnel-context.glb',None),('oil-pour-context.glb',None),('oil-warning-context.glb',None),('oil-drain-seat-context.glb',None)]+[(f'ignition-{name}.glb',None) for name in ['spark-plug','coil-14','coil-23','lead-1','lead-2','lead-3','lead-4','tower-holder','cord-clamp-1','cord-clamp-3','coil-bracket','bolt','coil-mount-bolt','bracket-bolt','bracket-stud','bracket-nut','socket-context','seat-context']]+rotating_assets
checks += [(f'air-hardware-{name}.glb',None) for name in ['inlet-bracket','connector-bracket','resonator-clamp','bolt-m6-short','bolt-m6-case','bolt-m8-bracket','nut-m6']]
selected_prefixes=tuple(filter(None,os.environ.get('VALIDATE_ASSET_PREFIXES','').split(',')))
for name,expected in checks:
 if selected_prefixes and not name.startswith(selected_prefixes):continue
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(P.parent.parent/'public'/'parts'/'raum-5efe'/name))
 v=[o.matrix_world@Vector(c) for o in bpy.context.scene.objects if o.type=='MESH' for c in o.bound_box]
 dims=[1000*(max(x[i] for x in v)-min(x[i] for x in v)) for i in range(3)]
 print(name,'mm:',[round(d,3) for d in dims],flush=True)
 if expected is not None:
  assert all(b is None or abs(a-b)<.25 for a,b in zip(dims,expected)),(dims,expected)
 else:
  # Visual estimate only, not a measured OEM dimension. Check nonzero geometry
  # and plausible scale rather than pretending the mesh is factory calibrated.
  assert min(dims)>0 and max(dims)<(4000 if name.startswith(('exhaust-','fuel-lines-','brake-lines-','body-floor-','body-front-')) else 1500 if name.startswith(('front-arm-','front-support-','rear-beam-')) else 1200 if name.startswith('tank-') else 800 if name.startswith(('radiator-','front-axle-')) or name in ('wiper-protection-context.glb','oil-preparation-context.glb') else 600), dims
 # Ray tests use Blender's imported metre coordinates. Verify actual voids,
 # not opaque decals, without treating the visual model as a production drawing.
 def ray(name,start,direction):
  obj=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith(name))
  inv=obj.matrix_world.inverted();v=inv@Vector(start);d=(inv.to_3x3()@Vector(direction)).normalized()
  hit,point,normal,index=obj.ray_cast(v,d)
  return (hit,obj.matrix_world@point if hit else None)
 if name.startswith('mount-') and name.endswith(('-shell.glb','-rubber.glb','-sleeve.glb','-bracket.glb')):
  side=name.split('-')[1]
  objs=[o for o in bpy.context.scene.objects if o.type=='MESH']
  def hit_object(o,start,direction):
   inv=o.matrix_world.inverted()
   return o.ray_cast(inv@Vector(start),(inv.to_3x3()@Vector(direction)).normalized())[0]
  # All geometry must leave the central shaft path open. Test each object,
  # including the cast ears, body-foot and support ribs.
  assert all(not hit_object(o,(-.15,0,0),(1,0,0)) for o in objs),(name,'blocked pivot axis')
  if name.endswith('-rubber.glb'):
   for sign in [-1,1]:
    r={'rh':34,'rear':37,'lh':31}[side]*.58*sign/1000
    assert not ray(side+'.bonded_rubber',(-.10,r,0),(1,0,0))[0],(name,'rubber relief blocked')
   assert ray(side+'.bonded_rubber',(-.10,0,.019),(1,0,0))[0],(name,'bonded web missing')
  if name.endswith('-shell.glb'):
   holes={'rh':[(-28,40),(28,40)],'rear':[(-49,13),(49,13),(-41,68),(41,68),(0,81)],'lh':[(-21,21),(21,21)]}[side]
   plate=next(o for o in objs if o.name.startswith({'rh':'rh.body_mounting_foot','rear':'rear.wide_stamped_mounting_plate','lh':'lh.lower_tab'}[side]))
   assert all(not hit_object(plate,(x/1000,y/1000,-.12),(0,0,1)) for x,y in holes), (name,'mount foot blocked')
  if name.endswith('-bracket.glb'):
   ears=[o for o in objs if '.cast_pivot_ear' in o.name]
   assert len(ears)==2 and all(not hit_object(o,(-.15,0,0),(1,0,0)) for o in ears),(name,'pivot bore blocked')
 if name=='mount-nut-10088.glb':
  assert not ray('90179-10088.flange_hex',(0,0,-.04),(0,0,1))[0],'nut bore blocked'
 if name=='oil-pan.glb':
  assert not ray('oil_pan.pressed_shell',(-.120,.040,-.16),(0,0,1))[0], 'drain hole blocked'
  assert not ray('oil_pan.drain_boss',(-.120,.040,-.16),(0,0,1))[0], 'boss bore blocked'
  hit,pt=ray('oil_pan.pressed_shell',(.050,0,.050),(0,0,-1))
  assert hit and pt.z<-.04, 'sump cavity filled'
  assert not ray('oil_pan.pressed_shell',(-.0815,-.111,.020),(0,0,-1))[0], 'flange hole blocked'
 if name=='air-cleaner-case.glb':
  hit,pt=ray('air_cleaner.lower_hollow_case',(0,0,.025),(0,0,-1))
  assert hit and pt.z<-.07, 'lower case cavity filled'
  hit,pt=ray('air_cleaner.lower_hollow_case',(0,-.13,-.067),(0,1,0))
  assert hit and pt.y>.04, 'inlet blocked'
 if name=='air-cleaner-cap.glb':
  hit,pt=ray('air_cleaner.upper_hollow_cap',(0,0,-.025),(0,0,1))
  assert hit and pt.z>.035, 'cap cavity filled'
  hit,pt=ray('air_cleaner.upper_hollow_cap',(-.15,0,.031),(1,0,0))
  assert hit and pt.x>0, 'outlet blocked'
 if name=='air-intake-hose.glb':
  assert not ray('air_hose.continuous_open_bellows',(.020,0,0),(-1,0,0))[0], 'hose main lumen blocked'
  assert not ray('air_hose.open_side_takeoff',(-.110,-.06,.004),(0,1,0))[0], 'side neck blocked'
  hit,pt=ray('air_hose.continuous_open_bellows',(-.110,-.060,.004),(0,1,0));assert hit and pt.y>0, 'side opening blocked'
 if name=='air-inlet-snorkel.glb':
  hit,pt=ray('air_inlet.hollow_snorkel',(0,.020,0),(0,-1,0));assert hit and pt.y<-.020, 'inlet mouth blocked'
  assert not ray('air_inlet.moulded_mount_ear',(.03,-.113,.04),(0,0,-1))[0], 'inlet ear bolt hole blocked'
  assert not ray('air_inlet.hollow_snorkel',(.03,-.113,.04),(0,0,-1))[0], 'inlet ear not outside duct wall'
 if name=='air-resonator.glb':
  hit,pt=ray('air_resonator.moulded_chamber',(0,0,.020),(0,0,-1));assert hit and pt.z<-.045, 'resonator cavity blocked'
 if name=='battery-carrier.glb':
  assert not ray('battery_carrier.shallow_tray',(-.049,0,.020),(0,0,-1))[0], 'carrier bore blocked'
 if name=='battery-hold-down.glb':
  assert not ray('battery_clamp.stamped_channel',(0,-.078,.030),(0,0,-1))[0], 'hold-down bore blocked'
 if name in ('battery-terminal-positive.glb','battery-terminal-negative.glb'):
  assert not ray('battery_terminal.split_open_collar',(0,0,-.020),(0,0,1))[0], 'terminal bore blocked'
 if name=='battery-clamp-nut.glb':
  assert not ray('battery_clamp_nut.hex_body',(0,0,-.015),(0,0,1))[0], 'nut bore blocked'
 if name=='battery-b19r.glb':
  pos=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith('battery.positive_post'))
  neg=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith('battery.negative_post'))
  # Geometry vertices are local to the root; verify R layout looking at terminal side (-Y).
  center=lambda o:sum((o.matrix_world@Vector(c) for c in o.bound_box),Vector())/8
  assert center(pos).x>0 and center(neg).x<0 and center(pos).y<0 and center(neg).y<0,'R polarity reversed'
 if name in ('wiper-arm-rh.glb','wiper-arm-lh.glb'):
  # An actual open J-shaped ribbon, not a solid loop.
  assert not ray('wiper_arm.j_hook',(0,0,0),(-1,0,0))[0], 'return hook blocked'
  hit,pt=ray('wiper_arm.j_hook',(-.022,0,0),(1,0,0));assert hit and .004<pt.x<.012,'curved hook tip missing'
 if name=='wiper-hook-adapter.glb':
  assert not ray('wiper_adapter.open_pivot_bore',(0,-.020,0),(0,1,0))[0], 'adapter pivot bore blocked'
  assert not ray('wiper_adapter.inner_guide',(0,-.020,0),(0,1,0))[0], 'guide blocks pivot bore'
 if name=='wiper-arm-nut.glb':
  assert not ray('wiper_arm_nut.hex',(0,0,-.02),(0,0,1))[0], 'arm nut bore blocked'
 if name=='wiper-arm-cap.glb':
  hit,pt=ray('wiper_arm_cap.hollow_inner_lip',(.001,0,-.02),(0,0,1));assert hit and pt.z>.01,'arm cap cavity blocked'
  hit,pt=ray('wiper_arm_cap.closed_crown',(0,0,-.02),(0,0,1));assert hit and pt.z>.01,'cap center uncapped'
 if name=='headlamp-dust-boot.glb':
  assert not ray('headlamp_boot.open_concentric_bellows',(0,0,-.04),(0,0,1))[0], 'boot bore blocked'
 if name=='headlamp-bulb-holder.glb':
  assert not ray('headlamp_holder.open_metal_seat',(0,0,-.04),(0,0,1))[0], 'holder bore blocked'
 if name=='headlamp-housing-lh.glb':
  assert not ray('headlamp_case.moulded_open_housing',(0,0,-.04),(0,0,1))[0], 'housing access blocked'
 if name=='headlamp-reflectors-lh.glb':
  assert not ray('headlamp_reflector.primary_H4_open_bowl',(0,0,-.04),(0,0,1))[0], 'reflector bulb passage blocked'
 if name=='headlamp-h4-connector.glb':
  for x,y in [(-.008,-.004),(.008,-.004),(0,.008)]:
   hit,pt=ray('h4_socket.three_slotted_body',(x,y,.020),(0,0,-1));assert hit and pt.z<-.006,'connector slot blocked'

 if name=='washer-reservoir.glb':
  hit,pt=ray('washer_tank.hollow_blow_mould_body',(.065,.007,.265),(0,0,-1));assert hit and pt.z<.02,'tank fill passage or cavity blocked'
  hit,pt=ray('washer_tank.hollow_blow_mould_body',(0,-.100,.027),(0,1,0));assert hit and pt.y>.01,'pump aperture blocked'
 if name=='washer-reservoir-cap.glb':
  hit,pt=ray('washer_cap.hollow_snap_cover',(.002,0,-.02),(0,0,1));assert hit and pt.z>.001,'cap not hollow'
 if name=='washer-pump-grommet.glb':
  assert not ray('washer_grommet.open_sealing_bore',(0,-.015,0),(0,1,0))[0], 'grommet bore blocked'
 if name=='washer-front-pump.glb':
  assert not ray('washer_pump.open_suction_inlet',(0,.02,0),(0,-1,0))[0], 'pump suction bore blocked'
  assert not ray('washer_pump.open_delivery_barb',(.05,-.024,.004),(-1,0,0))[0], 'pump delivery bore blocked'
 if name=='washer-inline-joint.glb':
  assert not ray('washer_inline_connector.open_through_bore',(-.03,0,0),(1,0,0))[0], 'connector bore blocked'
 if name=='washer-tee.glb':
  assert not ray('washer_tee.horizontal_barbed_bore',(-.03,0,0),(1,0,0))[0], 'horizontal tee bore blocked'
  assert not ray('washer_tee.branch_manifold',(-.03,0,0),(1,0,0))[0], 'manifold bore blocked'
  hit,pt=ray('washer_tee.horizontal_barbed_bore',(0,0,.04),(0,0,-1));assert hit and pt.z<-.002,'tee branch blocked'
 if name=='washer-repair-hose.glb':
  assert not ray('washer_repair_hose_section.open_hollow_rubber',(.02,0,0),(-1,0,0))[0], 'hose lumen blocked'
 if name=='washer-nozzle.glb':
  for x in [.013,.021]:
   hit,pt=ray('washer_nozzle.rounded_twin_jet_head',(x,-.03,.015),(0,1,0));assert hit and pt.y>.004, 'nozzle jet pocket blocked'

 if name=='oil-cylinder-head-cover.glb':
  assert not ray('head_cover.hollow_cast_shell',(-.174,.048,.10),(0,0,-1))[0], 'filler roof bore blocked'
  assert not ray('head_cover.open_filler_neck',(-.174,.048,.10),(0,0,-1))[0], 'filler neck bore blocked'
  for x in [-.135,-.047,.041,.129]:
   assert not ray('head_cover.hollow_cast_shell',(x,0,.10),(0,0,-1))[0], 'plug well opening blocked'
   assert not ray('head_cover.internal_pressed_oil_baffle',(x,0,.10),(0,0,-1))[0], 'baffle plug opening blocked'
  hit,pt=ray('head_cover.hollow_cast_shell',(.080,.030,-.04),(0,0,1));assert hit and pt.z>.035,'hollow cover underside closed'
 if name=='oil-cylinder-head-cover-gasket.glb':
  assert not ray('head_cover_gasket.moulded_open_perimeter',(0,0,-.03),(0,0,1))[0], 'perimeter gasket solid'
 if name=='oil-spark-tube-gasket.glb':
  assert not ray('spark_tube_seal.open_double_lip',(0,0,-.03),(0,0,1))[0], 'spark seal bore blocked'
 if name=='oil-filter-union.glb':
  assert not ray('oil_filter_union.hollow_core',(0,0,-.04),(0,0,1))[0], 'filter union bore blocked'
 if name=='oil-funnel-context.glb':
  assert not ray('oil_funnel.open_bowl_and_spout',(0,0,-.08),(0,0,1))[0], 'funnel bore blocked'
 if name=='oil-drain-tray-context.glb':
  hit,pt=ray('oil_drain_tray.open_containment',(0,0,.04),(0,0,-1));assert hit and pt.z<-.025,'tray cavity blocked'
 if name=='oil-drain-seat-context.glb':
  assert not ray('oil_drain_seat.local_pressed_pan_patch',(0,0,-.03),(0,0,1))[0], 'local drain bore blocked'
 if name=='ignition-spark-plug.glb':
  def mesh_obj(prefix):return next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith(prefix))
  def verts(o):return [o.matrix_world@p.co for p in o.data.vertices]
  th=verts(mesh_obj('plug.M14x1_25_visual_thread'))
  assert abs(max(math.hypot(v.x,v.y) for v in th)*2000-14)<.05,'nominal thread diameter'
  center=verts(mesh_obj('plug.nickel_center_electrode'))
  for side in [-1,1]:
   ground=verts(mesh_obj('plug.double_ground_electrode_'+str(side)))
   gap=1000*(min(v.x*side for v in ground)-max(v.x*side for v in center))
   assert abs(gap-1.1)<.05,(side,gap)
  assert len([o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith('plug.double_ground_electrode')])==2
 if name in ('ignition-coil-14.glb','ignition-coil-23.glb'):
  contacts=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith('coil.recessed_connector_contact_')]
  assert len(contacts)==4, 'four visible connector contacts'
  for x in [-.016,.016]:
   # Both round tower rims are open; no closed lid at the sockets.
   towers=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith('coil.open_high_voltage_tower')]
   assert len(towers)==2
   for o in towers:
    inv=o.matrix_world.inverted(); hit,*_=o.ray_cast(inv@Vector((x,0,.09)),(inv.to_3x3()@Vector((0,0,-1))).normalized())
    assert not hit,'tower opening obstructed'
 if name.startswith('ignition-lead-'):
  assert not ray('lead.plug_boot_open_bore',(0,0,-.110),(0,0,1))[0], 'plug boot bore closed'
 if name=='ignition-coil-bracket.glb':
  for x in [-.087,-.011,.011,.087]:
   assert not ray('bracket.stamped_base',(x,0,.020),(0,0,-1))[0], 'bracket mounting aperture obstructed'
  ears=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith('bracket.vertical_head_attachment_ear')]
  assert len(ears)==3
  for x in [-.065,0,.065]:
   for o in ears:
    inv=o.matrix_world.inverted()
    hit,*_=o.ray_cast(inv@Vector((x,-.080,-.015)),(inv.to_3x3()@Vector((0,1,0))).normalized())
    assert not hit,'bracket head bolt hole blocked'
 if name=='ignition-tower-holder.glb':
  assert not ray('tower_holder.open_keyed_collar',(0,0,-.02),(0,0,1))[0], 'tower holder bore blocked'
 if name=='ignition-bracket-nut.glb':
  assert not ray('bracket_nut.open_hex_body',(0,0,-.02),(0,0,1))[0], 'nut through bore closed'
 if name=='ignition-seat-context.glb':
  assert not ray('plug_seat.local_cast_patch',(0,0,.03),(0,0,-1))[0], 'plug seat bore closed'
 if name=='ignition-socket-context.glb':
  assert not ray('plug_socket.open_chrome_body',(0,0,-.02),(0,0,1))[0], 'socket driver path closed'
 if name=='starter-yoke.glb':
  assert not ray('starter.yoke.painted_steel_can',(0,0,.03),(0,0,-1))[0],'yoke tube blocked'
 if name=='starter-drive-housing.glb':
  # Axis clear, and lateral window leads to the interior.
  assert not ray('starter.drive_housing.hollow_cast_shell',(0,0,.06),(0,0,-1))[0],'starter drive axis blocked'
  hit,pt=ray('starter.drive_housing.hollow_cast_shell',(.06,0,.02),(-1,0,0))
  assert hit and pt.x<0,'pinion access window blocked'
 if name=='starter-rear-frame.glb':
  assert not ray('starter.rear_end_frame.hollow_cast_cap',(0,0,.04),(0,0,-1))[0],'rear bearing aperture blocked'
 if name=='starter-ring-gear.glb':
  assert not ray('starter.planet_ring.actual_inner_teeth',(0,0,.04),(0,0,-1))[0],'ring gear centre obstructed'
 if name=='starter-planet-gear.glb':
  assert not ray('starter.planet_gear.through_bore',(0,0,.04),(0,0,-1))[0],'planet bore obstructed'
 if name=='starter-clutch.glb':
  assert not ray('starter.clutch.hollow_pinions_shoulder',(0,0,.05),(0,0,-1))[0],'clutch shoulder obstructed'
 if name.endswith('-bush.glb') and name.startswith('starter-'):
  o=next(o for o in bpy.context.scene.objects if o.type=='MESH')
  assert not ray(o.name,(0,0,.05),(0,0,-1))[0],'bearing sleeve bore obstructed'
 if name=='starter-terminal-nut.glb':
  assert not ray('starter.terminal_nut.open_hex',(0,0,.03),(0,0,-1))[0],'terminal nut bore blocked'
 if name=='starter-armature.glb':
  segments=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith('starter.armature.segmented_commutator')]
  assert len(segments)==24,'commutator geometry missing'
 if name=='starter-planet-carrier.glb':
  pins=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith('starter.carrier.planet_pin')]
  assert len(pins)==3,'planet carrier pins missing'
 if name=='alternator-front-frame.glb':
  assert not ray('alternator.drive_frame.bearing_tower',(0,0,.04),(0,0,-1))[0],'front bearing seat blocked'
  assert len([o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith('alternator.drive_frame.side_vent_rib')])==22,'vent ribs missing'
 if name=='alternator-rear-frame.glb':
  assert not ray('alternator.rear_frame.central_bearing_support',(0,0,.04),(0,0,-1))[0],'rear bearing seat blocked'
 if name=='alternator-rear-cover.glb':
  assert not ray('alternator.rear_cover.vented_end_sheet',(.04,0,.04),(0,0,-1))[0],'rear cover vent blocked'
 if name=='alternator-pulley.glb':
  assert not ray('alternator.pulley.visual_poly_v_grooves',(0,0,.03),(0,0,-1))[0],'pulley bore blocked'
 if name=='alternator-rotor.glb':
  assert len([o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith('alternator.rotor.interleaved_claw')])==12,'claw poles missing'
  assert len([o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith('alternator.rotor.continuous_slip_ring')])==2,'slip rings missing'
 if name=='alternator-stator.glb':
  assert not ray('alternator.stator.open_laminated_core',(0,0,.05),(0,0,-1))[0],'stator opening blocked'
  assert len([o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith('alternator.stator.internal_tooth')])==36,'stator tooth slots missing'
 if name in ('alternator-front-bearing.glb','alternator-rear-bearing.glb'):
  race=next(o for o in bpy.context.scene.objects if o.type=='MESH' and '.inner_race' in o.name)
  assert not ray(race.name,(0,0,.03),(0,0,-1))[0],'bearing bore blocked'
 if name=='alternator-terminal-insulator.glb':
  assert not ray('alternator.terminal_insulator.open_stepped_body',(0,0,.03),(0,0,-1))[0],'terminal insulator bore blocked'
 if name=='shortblock-cylinder-block.glb':
  for x in [-.132,-.044,.044,.132]:
   assert not ray('shortblock.machined_deck',(x,0,.22),(0,0,-1))[0],'deck bore obstructed'
   assert not ray('shortblock.casting.upper_iron_block',(x,0,.22),(0,0,-1))[0],'cylinder bore obstructed'
   hit,pt=ray('shortblock.casting.upper_iron_block',(x,0,.13),(0,1,0))
   assert hit and abs(pt.y-.037)<.0004,'nominal bore not 74 mm'
 if name=='shortblock-crankshaft.glb':
  for prefix,n in [('shortblock.crank.main_journal',5),('shortblock.crank.crankpin',4),('shortblock.crank.forged_counterweight',8)]:
   assert len([o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith(prefix)])==n
 if name=='shortblock-main-cap.glb':
  for y in [-.037,.037]:
   assert not ray('shortblock.main_cap.lower_cast_body',(0,y,-.05),(0,0,1))[0],'main cap bolt passage blocked'
 if name=='shortblock-piston.glb':
  assert not ray('shortblock.piston.open_skirt_and_ring_grooves',(-.05,0,0),(1,0,0))[0],'piston pin bore blocked'
  hit,pt=ray('shortblock.piston.open_skirt_and_ring_grooves',(.005,0,-.04),(0,0,1))
  assert hit and pt.z>.02,'piston skirt not hollow'
 if name=='shortblock-piston-pin.glb':
  assert not ray('shortblock.wrist_pin.open_hollow_steel',(-.05,0,0),(1,0,0))[0],'wrist pin bore blocked'
 if name=='cylinderhead-casting.glb':
  for x in [-.132,-.044,.044,.132]:
   assert not ray('cylinderhead.casting.hollow_machined_body',(x,0,.15),(0,0,-1))[0],'spark plug through bore blocked'
   assert not ray('cylinderhead.machined_deck_face',(x,0,-.01),(0,0,1))[0],'combustion chamber deck blocked'
   for s in [-1,1]:
    hit,pt=ray('cylinderhead.casting.hollow_machined_body',(x,s*.12,.038),(0,-s,0))
    assert not hit or s*pt.y<.065,'manifold mouth is blocked'
    for dx in [-.016,.016]:
     a=Vector((x,s*.047,.037));b=Vector((x+dx,s*.017,.010));hit,pt=ray('cylinderhead.casting.hollow_machined_body',a,b-a)
     assert not hit or pt.z<.025,'illustrative port branch blocked near entry'
  assert not ray('cylinderhead.cast_open_cover_perimeter',(0,0,.16),(0,0,-1))[0],'perimeter rail filled central opening'
 if name=='cylinderhead-gasket.glb':
  for x in [-.132,-.044,.044,.132]:
   assert not ray('cylinderhead.gasket.open_layered_sheet',(x,0,.012),(0,0,-1))[0],'gasket cylinder aperture blocked'
 if name in ('cylinderhead-guide-intake.glb','cylinderhead-guide-exhaust.glb'):
  pref='intake_guide' if 'intake' in name else 'exhaust_guide'
  assert not ray(pref,(0,0,-.02),(0,0,1))[0],'guide bore blocked'
  expect=38.5 if 'intake' in name else 40.5
  assert abs(dims[2]-expect)<.1
 if name in ('cylinderhead-valve-intake.glb','cylinderhead-valve-exhaust.glb'):
  expect=93.45 if 'intake' in name else 93.89
  assert abs(dims[2]-expect)<.1
 if name=='cylinderhead-lifter.glb':
  hit,pt=ray('valve_lifter_13751_11010.hollow_bucket',(.006,0,-.02),(0,0,1))
  assert hit and pt.z>.01,'bucket interior filled'
 if name=='cylinderhead-valve-spring.glb':
  assert abs(dims[2]-39.8)<.4,'free spring envelope mismatch'
 if name in ('cylinderhead-cam-intake.glb','cylinderhead-cam-exhaust.glb'):
  pref='camshaft_intake' if 'intake' in name else 'camshaft_exhaust'
  for suffix,n in [('.polished_journal',5),('.eccentric_lobe',8)]:
   assert len([o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith(pref) and suffix in o.name])==n
 if name in ('cylinderhead-cam-cap-first.glb','cylinderhead-cam-cap.glb'):
  pref='camshaft_first_bearing_cap_physical' if 'first' in name else 'camshaft_bearing_cap_physical'
  for y in [-.015,.015]:
   assert not ray(pref+'.upper_bridge',(0,y,-.01),(0,0,1))[0],'cam cap bolt passage blocked'
 if name=='timing-belt.glb':
  assert abs(dims[0]-26)<.15,'nominal belt width'
  teeth=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith('timing_belt.128_raised_teeth'))
  assert sum(len(p.vertices)-2 for p in teeth.data.polygons)==128*12,'128 independent raised tooth geometries required'
  band=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith('timing_belt.continuous_26mm_band'))
  assert len(band.data.polygons)>2000,'continuous closed belt mesh missing'
 if name=='shortblock-crank-timing-pulley.glb':
  assert dims[0]>=26,'timing sprocket must visually span belt nominal width'
  assert not ray('shortblock.crank_timing_pulley.visual_teeth',(-.03,0,0),(1,0,0))[0],'crank timing sprocket bore blocked'
 if name in ('timing-cam-pulley.glb','timing-oil-pump-pulley.glb'):
  pref='camshaft_timing_pulley_13523_11020_visual' if 'cam' in name else 'oil_pump_drive_pulley_13524_11020_visual'
  for suffix in ['.toothed_wheel','.stepped_open_hub']:
   assert not ray(pref+suffix,(-.05,0,0),(1,0,0))[0],'timing pulley hub bore blocked'
 if name in ('timing-idler-one.glb','timing-idler-two.glb'):
  pref='timing_idler_no1' if 'one' in name else 'timing_idler_no2'
  for suffix in ['.smooth_bearing_outer_race','.independent_open_bearing_in']:
   o=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith(pref) and suffix in o.name)
   assert not ray(o.name,(-.05,0,0),(1,0,0))[0],'idler bore blocked'
 if name=='timing-cover-upper.glb':
  hit,pt=ray('timing_cover_upper_11302_11100_visual.moulded_shell',(-.03,0,.320),(1,0,0))
  assert hit and pt.x>.012,'upper timing cover back not hollow'
 if name=='timing-cover-lower.glb':
  assert not ray('timing_cover_lower_11303_11031_visual.moulded_shell',(-.04,0,0),(1,0,0))[0],'lower timing cover shaft opening blocked'
 if name=='oilpump-housing.glb':
  assert not ray('oilpump.casting.hollow_irregular_body',(-.06,0,0),(1,0,0))[0],'crankshaft bore blocked'
  assert not ray('oilpump.casting.hollow_irregular_body',(-.06,-.08766877,.035),(1,0,0))[0],'drive shaft bore blocked'
  hit,pt=ray('oilpump.casting.hollow_irregular_body',(-.06,-.071,.035),(1,0,0))
  assert hit and pt.x>-.037,'rotor pocket not hollow'
 if name=='oilpump-rotor-inner.glb':
  assert not ray('oilpump.inner_rotor.four_rounded_lobes',(-.02,0,0),(1,0,0))[0],'rotor square drive hole blocked'
 if name=='oilpump-rotor-outer.glb':
  assert not ray('oilpump.outer_rotor.five_lobed_open_bore',(-.02,0,0),(1,0,0))[0],'outer rotor cavity blocked'
 if name=='oilpump-strainer-cup.glb':
  assert not ray('oilpump.pickup_cup.hollow_pressed_shell',(0,0,-.03),(0,0,1))[0],'pickup inlet blocked'
 if name=='oilpump-strainer-screen.glb':
  assert len([o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith('oilpump.pickup_screen.woven_wire')])==54
 if name=='oilpump-strainer-tube.glb':
  hit,pt=ray('oilpump.pickup_tube.open_bent_pipe',(0,0,.01),(0,0,-1))
  assert not hit or pt.z<-.012,'pickup pipe inlet blocked'

 if name=='cooling-pump-coupling.glb':
  assert not ray('cooling.pump.coupling_hollow_volute',(-.06,0,0),(1,0,0))[0], 'pump inlet or chamber blocked'
  hit,pt=ray('cooling.pump.coupling_hollow_volute',(.01,.025,0),(-1,0,0))
  assert hit and pt.x<-.021,'impeller pocket filled'
  assert not ray('cooling.pump.coupling_hollow_volute',(-.02,0,.08),(0,0,-1))[0] or ray('cooling.pump.coupling_hollow_volute',(-.02,0,.08),(0,0,-1))[1].z<.01,'discharge closed'
 if name=='cooling-pump-front.glb':
  assert not ray('cooling.pump.front_casting',(.06,0,0),(-1,0,0))[0],'bearing passage blocked'
  for y,z in [(-.048,-.025),(-.047,.030),(.012,.047),(.048,.015),(.035,-.038)]:
   assert not ray('cooling.pump.front_casting',(.06,y,z),(-1,0,0))[0],'mount hole blocked'
 if name=='cooling-pump-impeller.glb':
  assert not ray('cooling.pump.impeller.backplate_and_open_hub',(.02,0,0),(-1,0,0))[0],'shaft bore blocked'
  o=next(o for o in bpy.context.scene.objects if o.name.startswith('cooling.pump.impeller.seven_curved_vanes'))
  assert len(o.data.polygons)>500,'curved vanes absent'
 if name=='cooling-pump-pulley.glb':
  assert not ray('cooling.pump.pulley.pressed_grooved_rim',(.03,0,0),(-1,0,0))[0],'hub bore blocked'
 if name=='cooling-thermostat-housing.glb':
  assert not ray('cooling.thermostat.housing_casting',(-.05,0,0),(1,0,0))[0],'coolant inlet closed'
 if name=='cooling-thermostat-inlet.glb':
  assert not ray('cooling.thermostat.inlet_cast_flange',(.05,0,0),(-1,0,0))[0],'thermostat inlet blocked'
 if name=='cooling-thermostat-frame.glb':
  obj=next(o for o in bpy.context.scene.objects if o.name.startswith('cooling.thermostat.frame_flange_48mm'))
  v=[obj.matrix_world@p.co for p in obj.data.vertices]
  assert abs(max(math.hypot(p.y,p.z) for p in v)*2000-48)<.06,'equivalent flange diameter not 48 mm'
  assert not ray(obj.name,(.02,0,0),(-1,0,0))[0],'valve opening closed'
 if name=='cooling-inlet-pipe.glb':
  hit,pt=ray('cooling.inlet_pipe.open_bent_steel_pipe',(-.02,0,0),(1,0,0))
  assert not hit or pt.x>.018,'pipe inlet blocked'
 if name=='cooling-bypass-hose.glb':
  hit,pt=ray('cooling.bypass_hose.open_moulded_hose',(-.02,0,0),(1,0,0))
  assert not hit or pt.x>.022,'hose inlet blocked'

 if name=='radiator-tube.glb':
  assert abs(dims[1]-26)<.15 and abs(dims[2]-325)<.15
  assert not ray('radiator.core.open_flat_coolant_tube',(0,0,.18),(0,0,-1))[0],'flat tube lumen blocked'
 if name=='radiator-header-plate.glb':
  for j in range(70):
   x=(-312.4+j*((628-3.2)/69))*.001
   assert not ray('radiator.core.header_plate_open_tube_slots',(x,0,.008),(0,0,-1))[0],'header tube slot blocked'
 if name in ('radiator-upper-tank.glb','radiator-lower-tank.glb'):
  prefix='radiator.'+name.replace('radiator-','').replace('.glb','')+'.hollow_moulded_shell'
  hit,pt=ray(prefix,(0,0,-.016),(0,0,1));assert hit and pt.z>.025,'tank cavity filled'
  x=-.190 if 'upper' in name else .210
  hit,pt=ray(prefix,(x,.065,.020),(0,-1,0));assert hit and pt.y<0,'tank hose neck blocked'
 if name=='radiator-fan-shroud.glb':
  assert not ray('radiator.shroud.open_rectangular_frame',(-.185,.05,.05),(0,-1,0))[0],'shroud aperture blocked'
 if name=='radiator-motor-can.glb':
  assert not ray('radiator.motor.bearing_open_boss',(0,-.03,0),(0,1,0))[0],'bearing bore blocked'
 if name=='radiator-reserve-tank.glb':
  hit,pt=ray('radiator.reserve_tank.hollow_moulded_shell',(0,0,.18),(0,0,-1))
  assert hit and pt.z<.03,'reserve tank neck/cavity blocked'

 if name in ('manifold-intake-casting.glb','manifold-intake-gasket.glb','manifold-exhaust-casting.glb','manifold-exhaust-gasket.glb'):
  prefix={'manifold-intake-casting.glb':'intake.manifold.machined_four_port_flange','manifold-intake-gasket.glb':'intake.gasket.open_four_port_graphite','manifold-exhaust-casting.glb':'exhaust.manifold.machined_four_port_flange','manifold-exhaust-gasket.glb':'exhaust.gasket.open_stainless_gasket'}[name]
  for x in [-.132,-.044,.044,.132]:
   assert not ray(prefix,(x,-.03,0),(0,1,0))[0],'manifold port blocked'
 if name=='manifold-intake-casting.glb':
  assert not ray('intake.manifold.machined_throttle_flange',(-.18,.105,.144),(1,0,0))[0],'throttle flange blocked'
  hit,pt=ray('intake.manifold.hollow_cast_plenum',(-.18,.105,.144),(1,0,0))
  assert hit and pt.x>.10,'intake plenum cavity blocked'
  assert len([o for o in bpy.context.scene.objects if o.name.startswith('intake.manifold.hollow_curved_runner')])==4
 if name=='manifold-exhaust-casting.glb':
  assert not ray('exhaust.manifold.hollow_merge_collector',(.012,-.104,-.18),(0,0,1))[0],'collector open outlet blocked'
  assert len([o for o in bpy.context.scene.objects if o.name.startswith('exhaust.manifold.hollow_cast_runner')])==4
 if name=='manifold-heat-shield.glb':
  for x,z in [(-.073,.024),(.073,.024),(0,-.009)]:
   assert not ray('exhaust.heat_shield.pressed_face',(x,-.03,z),(0,1,0))[0],'heat shield vent obstructed'
 if name in ('air-hardware-inlet-bracket.glb','air-hardware-connector-bracket.glb'):
  obj='inlet_bracket.formed_z_profile' if 'inlet' in name else 'connector_bracket.stamped_offset'
  for x in [0,.048 if 'inlet' in name else .033]:
   assert not ray(obj,(x,0,.05),(0,0,-1))[0], (name,'mount hole blocked')
  assert ray(obj,(.007,.006,.05),(0,0,-1))[0], (name,'metal mounting plate absent')
 if name=='air-hardware-nut-m6.glb':
  assert not ray('mount_nut.hex_shell',(0,0,-.01),(0,0,1))[0]
  assert not ray('mount_nut.flanged_bearing_face',(0,0,-.01),(0,0,1))[0]
 if name=='manifold-throttle-housing.glb':
  assert not ray('throttle.body.machined_cast_flange',(-.09,0,0),(1,0,0))[0],'throttle bore blocked'
  assert not ray('throttle.body.machined_cast_flange',(-.033,0,.07),(0,0,-1))[0],'shaft passage blocked'
  assert not ray('throttle.body.open_inlet_retention_bead',(-.08,0,0),(1,0,0))[0], 'inlet bead bore closed'
  hit,pt=ray('throttle.body.open_inlet_retention_bead',(-.062,.05,0),(0,-1,0))
  assert hit and .031 < pt.y <.032, ('visual inlet bead radius',pt)
 if name=='manifold-throttle-gasket.glb':
  assert not ray('throttle.gasket.open_mating_flange',(-.02,0,0),(1,0,0))[0],'throttle gasket closed'
 if name=='fuel-filter-shell.glb':
  assert abs(dims[0]-56)<.1
  hit,pt=ray('filter.shell.open_stamped_cylinder',(0.018,0,-.065),(0,0,1))
  assert hit and pt.z>.034, 'filter shell not hollow'
 if name=='fuel-filter-base.glb':
  assert abs(max(dims[:2])-71)<.1
  assert not ray('filter.base.lower_crimped_cap',(0,0,-.07),(0,0,1))[0], 'filter base inlet closed'
 if name=='fuel-filter-outlet.glb':
  assert not ray('filter.outlet.open_hex_adapter',(0,0,.03),(0,0,1))[0], 'filter outlet bore closed'
 if name=='fuel-filter-union-bolt.glb':
  assert not ray('filter.union.hollow_shank',(0,0,-.035),(0,0,1))[0], 'union passage blocked'
  assert not ray('filter.union.hollow_shank',(-.012,0,-.006),(1,0,0))[0], 'union cross bore closed'
 if name=='fuel-filter-gasket.glb':
  assert not ray('filter.copper_crush_ring',(0,0,-.01),(0,0,1))[0], 'gasket hole closed'
 if name=='fuel-filter-supply-hose.glb':
  assert not ray('filter.supply_hose.filter_banjo_eye',(0,0,.040),(0,0,1))[0], 'filter eye closed'
  assert not ray('filter.supply_hose.rail_banjo_eye',(.210,-.185,.173),(1,0,0))[0], 'rail eye closed'
 if name=='fuel-pump-shell.glb':
  assert not ray('pump.shell.open_metal_sleeve',(0,0,-.06),(0,0,1))[0], 'pump shell blocked'
 if name=='fuel-pump-impeller.glb':
  assert not ray('pump.impeller.hub_disc',(0,0,-.05),(0,0,1))[0], 'impeller shaft bore blocked'
  assert len([o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith('pump.impeller.curved_vane')])==24
 if name=='fuel-pump-valve-seat.glb':
  assert not ray('pump.outlet.check_valve_open_seat',(0,0,-.01),(0,0,1))[0], 'valve seat blocked'
 if name=='fuel-pump-strainer.glb':
  assert not ray('pump.strainer.open_neck',(0,0,-.02),(0,0,1))[0], 'strainer neck blocked'
 if name=='manifold-fuel-rail.glb':
  assert not ray('fuel.rail.hollow_delivery_pipe',(-.18,0,0),(1,0,0))[0],'fuel delivery pipe bore obstructed'
  assert len([o for o in bpy.context.scene.objects if o.name.startswith('fuel.rail.open_injector_cup')])==4

 if name in ('accessory-alternator-belt.glb','accessory-ac-ps-belt.glb'):
  assert abs(dims[0]-14.24)<.06,'4PK nominal width incorrect'
  o=next(o for o in bpy.context.scene.objects if o.name=='accessory.'+name.replace('accessory-','').replace('.glb','')+'.continuous_four_rib_loop')
  v=[o.matrix_world@p.co for p in o.data.vertices]
  # Four distinct rib crowns on actual mesh, not a texture: each crown spans
  # two X levels centered at ±1.78 and ±5.34 mm.
  for centre in [-5.34,-1.78,1.78,5.34]:
   assert any(abs(1000*x.x-(centre-.52))<.05 for x in v),'rib crown profile missing'
 if name in ('shortblock-crank-pulley.glb','shortblock-crank-pulley-secondary.glb','cooling-pump-pulley.glb','alternator-pulley.glb'):
  prefix={'shortblock-crank-pulley.glb':'shortblock.crank_pulley.visual_poly_v_track','shortblock-crank-pulley-secondary.glb':'shortblock.crank_pulley2.open_four_pk_cup','cooling-pump-pulley.glb':'cooling.pump.pulley.pressed_grooved_rim','alternator-pulley.glb':'alternator.pulley.visual_poly_v_grooves'}[name]
  root={'shortblock-crank-pulley.glb':.053,'shortblock-crank-pulley-secondary.glb':.053,'cooling-pump-pulley.glb':.052,'alternator-pulley.glb':.026}[name]
  for centre in [-.00534,-.00178,.00178,.00534]:
   if name.startswith('alternator'):hit,pt=ray(prefix,(.075,0,centre),(-1,0,0));rad=pt.x if hit else 0
   else:hit,pt=ray(prefix,(centre,.075,0),(0,-1,0));rad=pt.y if hit else 0
   assert hit and abs(rad-root)<.00025,(name,centre,rad)
 if name=='accessory-adjusting-bar.glb':
  assert not ray('accessory.adjuster.stamped_curved_bar',(0,-.024,0),(0,1,0))[0],'pivot eye blocked'
  for x,z in [(.014,.085),(.0195,.115),(.025,.145)]:
   assert not ray('accessory.adjuster.stamped_curved_bar',(x,-.024,z),(0,1,0))[0],'adjuster slot blocked'
 if name=='accessory-alternator-bracket.glb':
  for x in [-.021,.021]:
   assert not ray('accessory.bracket.cast_mounting_flange',(x,.135,0),(0,-1,0))[0],'bracket flange bore blocked'
  for o in bpy.context.scene.objects:
   if o.name.startswith('accessory.bracket.pivot_machined_eye'):
    assert not ray(o.name,(-.055,0,0),(1,0,0))[0],'pivot bracket eye blocked'
print('ALL_IMPORTED_AND_BOUNDS_CHECKED',flush=True)
