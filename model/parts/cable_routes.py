"""Estimated visual cable routes in glTF world millimetres, not routing instructions.
3 parking cables and accelerator cable identified in EXZ10 EPC.
Actual body clips, cable lengths, attachment and heat clearance are unmeasured.
"""
# The first and second control points of each run are the exposed terminal,
# last two the opposing terminal. The jacket starts/ends at indices 1/-2.
ROUTES = {
 'parking-one': [(270,402,-675),(280,402,-675),(280,390,-700),(280,365,-735),(300,300,-770),(300,160,-815),(320,70,-960),(320,35,-1180),(310,25,-1430),(280,25,-1620),(245,28,-1750),(210,42,-1810),(200,39,-1853)],
 'parking-two': [(180,35,-1910),(180,35,-1940),(180,35,-1967),(80,80,-1990),(-135,105,-2060),(-460,100,-2130),(-615,145,-2280),(-610,145,-2400),(-610,140,-2490),(-610,120,-2580),(-610,50,-2610),(-610,-130,-2630),(-665,-165,-2650),(-700,-143,-2660),(-720,-136.3,-2675.6),(-740,-133.3,-2675.6),(-754.05,-126.3,-2675.6)],
 'parking-three': [(220,35,-1910),(220,35,-1940),(220,35,-1967),(302,60,-2020),(340,45,-2190),(400,0,-2390),(447,-150,-2520),(465,-155,-2620),(490,-143,-2660),(510,-136.3,-2675.6),(533,-133.3,-2675.6),(547.15,-126.3,-2675.6)],
 'accelerator': [(560,401,-635),(560,421,-616),(585,465,-590),(585,580,-530),(515,655,-480),(300,690,-430),(20,685,-375),(-106,640,-310),(-209,540,-250),(-225,450,-204),(-222,438,-198),(-213,435,-198)],
}
# This lookup is shared by geometry and instance transforms; values are
# estimated placements in an incomplete floor/bulkhead reconstruction.
FIXTURES = {
 'parking-one': [(320,70,-960),(310,25,-1430),(245,28,-1750)],
 'parking-two': [(-135,105,-2060),(-615,145,-2280)],
 'parking-three': [(340,45,-2190),(447,-150,-2520)],
 'accelerator': [(515,655,-480)],
}

# Jacket boundaries as route point indices; exposed cores continue to anchors.
JACKET_RANGE={'parking-one':(3,-2),'parking-two':(1,-3),'parking-three':(1,-3),'accelerator':(1,-3)}
