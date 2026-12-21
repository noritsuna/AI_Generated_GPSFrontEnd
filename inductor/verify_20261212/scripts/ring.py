import sys, klayout.db as db
LY=dict(COMP=(22,0),M1=(34,0),M2=(36,0),M3=(42,0),M4=(46,0),M5=(81,0))
for f in sys.argv[1:]:
    ly=db.Layout(); ly.read(f); t=ly.top_cells()[0]; dbu=ly.dbu
    # coil centres from IND_MK boxes
    cs=[p.bbox().center() for p in db.Region(t.begin_shapes_rec(ly.find_layer(151,5))).merged().each()]
    res=[]
    for k,(l,d) in LY.items():
        li=ly.find_layer(l,d)
        if li is None: continue
        r=db.Region(t.begin_shapes_rec(li)).merged()
        enc=[]
        for c in cs:
            # does any merged polygon have a hole containing the coil centre? (=closed loop around coil)
            hit=False
            for p in r.each():
                for h in range(p.holes()):
                    hp=db.Polygon(list(p.each_point_hole(h)))
                    if hp.inside(c) : hit=True
            enc.append('CLOSED' if hit else 'open')
        res.append(f"{k}:{'/'.join(enc)}")
    print(f.split('/')[-1], ' '.join(res))
