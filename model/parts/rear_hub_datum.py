"""Rear drum/hub educational datum, X outward from the wheel-end flange.
Axes reflect actual earlier common rear spindle; unmeasured axial placement."""
from rear_beam_datum import REAR_ORIGIN,HUB_ROOT
ROOT=HUB_ROOT+4
# Bearing reference envelopes from catalogues, axial locations illustrative.
INNER_DIAMETER=29.0
INNER_OD=50.5
INNER_WIDTH=14.7
OUTER_DIAMETER=17.46
OUTER_OD=39.878
OUTER_WIDTH=14.61
INNER_X=25.1
OUTER_X=52.3
SEAL_X=11.5
FRICTION_DIAMETER=200.0
DRUM_MOUNT_FACE_X=54.0
PCD=100.0
LOCK_NUT_X=67.0
LOCK_CAP_X=70.5
COTTER_X=75.0
DUST_CAP_X=58.0
def hub_pos(side):
 sg=-1 if side=='lh' else 1
 return (REAR_ORIGIN[0]+sg*ROOT,REAR_ORIGIN[1],REAR_ORIGIN[2])
