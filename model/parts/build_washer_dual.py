"""EXZ10 front/rear shared washer pump, original approximate educational model.
The manual pp. 168,171 shows one pump, two opposed output fittings, 3 terminals.
Aftermarket 85330-10290 equivalent photo informs external form only."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_washer.py').read_text().split('# A structured rounded-rectangle')[0])
poly=mat('Moulded charcoal washer pump polymer',(.034,.041,.046),.03,.51)
rub=mat('Black EPDM',(.027,.031,.035),0,.72)
contact=mat('Copper alloy socket terminals',(.52,.42,.25),.78,.32)
zinc=mat('Zinc plated tank mounting fastener',(.56,.60,.63),.73,.31)
# Same inlet and delivery reference as the existing front-only illustration
# so the one-port reservoir, grommet and front hose retain their exact datums.
# The round rear wall and flat front face are photo-based estimates.
motor=block('washer_dual.motor_rounded_rectangular_body',(0,-24,27.0),(27.8,30.2,39.0),poly,3.8)
top=block('washer_dual.rounded_motor_top',(0,-24,46.0),(29.2,31.2,4.2),poly,1.6)
# Lower pump chamber has an actual inlet and two opposed open passages.
lower=cylinder('washer_dual.lower_pump_chamber',14.4,12.4,(0,-24,1.3),poly,verts=96)
cut(lower,cylinder('_suction_port_real_passage',4.6,30,(0,-12,0),poly,axis='Y',verts=72))
cut(lower,cylinder('_two_delivery_port_passage',1.55,45,(0,-24,4),poly,axis='X',verts=64))
cut(lower,cylinder('_illustrative_open_interconnect',5.0,7,(0,-24,1.6),poly,verts=64))
# Actual hollow inlet neck, same local insertion datum as earlier pump.
inlet=lathe('washer_dual.open_suction_stem',[(4.6,-26),(8.9,-26),(9.0,-16),(8.0,-13),(7.0,-8),(6.2,-4),(6.2,0),(4.6,0)],poly,axis='Y',n=80)
# Open connecting passage where the inlet neck overlaps the lower chamber.
cut(inlet,cylinder('_inner_delivery_cross_clearance',1.55,26,(0,-24,4),poly,axis='X',verts=64))
# Separate molded barbs point left/right on the same lower housing. Their
# lumens are physically open. No internal flow/switching validation.
positive=lathe('washer_dual.front_open_delivery_barb',[(1.55,10),(3.1,10),(3.1,14),(3.0,17),(3.4,19),(3.2,22),(2.8,24),(1.55,24)],poly,centre=(0,-24,4),axis='X',n=64)
negative=lathe('washer_dual.rear_open_delivery_barb',[(1.55,-24),(2.8,-24),(3.2,-22),(3.4,-19),(3.0,-17),(3.1,-14),(3.1,-10),(1.55,-10)],poly,centre=(0,-24,4),axis='X',n=64)
# Three contacts in the open upper keyed connector per repair manual.
# Contact assignment and geometry not asserted as a wiring diagram.
plug=block('washer_dual.three_contact_socket',(0,-24,53.0),(24.0,15.4,17.0),poly,2.2)
cut(plug,block('_socket_open_keyed_cavity',(0,-24,58.4),(19.1,10.6,13.0),poly,1.1))
latch=block('washer_dual.connector_retaining_latch',(0,-32,50),(11,3.9,4.4),poly,.75)
pins=[block('washer_dual.visible_terminal_'+str(i+1),(x,-24,56.0),(2.75,.72,6.8),contact,.12) for i,x in enumerate((-6.0,0,6.0))]
rib1=block('washer_dual.reinforcing_rib_lh',(-13.7,-24,20),(2.6,3.2,26),poly,.6)
rib2=block('washer_dual.reinforcing_rib_rh',(13.7,-24,20),(2.6,3.2,26),poly,.6)
seam=lathe('washer_dual.lower_moulded_seam',[(13.75,5.8),(14.75,5.8),(15.0,6.7),(14.3,7.6),(13.75,7.6)],poly,centre=(0,-24,0),n=96)
group('raum_shared_washer_pump_8533010290',[motor,top,lower,inlet,positive,negative,plug,latch,*pins,rib1,rib2,seam],'washer-dual-pump.glb')
# Reusable real mounting fastener shape, one model for three attachment ears.
shank=cylinder('washer_tank_mount.M6_shank_visual',2.9,12,(0,0,-6),zinc,verts=64)
flange=cylinder('washer_tank_mount.integral_flange',6.4,1.6,(0,0,.8),zinc,verts=64)
head=cylinder('washer_tank_mount.hex_head',5.65,4.0,(0,0,3.6),zinc,verts=6)
group('raum_washer_tank_mount_bolt_9011906419',[shank,flange,head],'washer-tank-mount-bolt.glb')
print('WASHER_DUAL_ASSETS 2')
