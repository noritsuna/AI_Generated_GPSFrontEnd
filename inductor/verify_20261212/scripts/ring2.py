import sys, klayout.db as db
for f in sys.argv[1:]:
    ly=db.Layout(); ly.read(f); t=ly.top_cells()[0]
    cs=[p.bbox().center() for p in db.Region(t.begin_shapes_rec(ly.find_layer(151,5))).merged().each()]
    # guard net = VSS: everything on M1 (no coil on M1) connected... approximate by union of all ring layers on M1/M2/M3 footprint plus M4/M5 parts overlapping M1 ring
    m1=db.Region(t.begin_shapes_rec(ly.find_layer(34,0)))
    u=m1.dup()
    for l in [(36,0),(42,0),(46,0),(81,0),(22,0)]:
        li=ly.find_layer(*l)
        if li is None: continue
        r=db.Region(t.begin_shapes_rec(li))
        u+= r.interacting(m1)   # only shapes touching the M1 guard footprint
    u=u.merged()
    print(f.split('/')[-1], ['CLOSED' if any(db.Polygon(list(p.each_point_hole(h))).inside(c) for p in u.each() for h in range(p.holes())) else 'open' for c in cs])
