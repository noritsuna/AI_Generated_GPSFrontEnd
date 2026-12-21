import sys, klayout.db as db
for f in sys.argv[1:]:
    ly=db.Layout(); ly.read(f); t=ly.top_cells()[0]; dbu=ly.dbu
    print('==',f.split('/')[-1])
    for name,l in [('Via4',(41,0)),('Via3',(40,0))]:
        li=ly.find_layer(*l)
        if li is None: continue
        r=db.Region(t.begin_shapes_rec(li))
        cl=r.sized(int(0.2/dbu)).merged()
        for c in cl.each():
            n=r.interacting(db.Region(c)).count(); b=c.bbox().to_dtype(dbu)
            print(f'   {name} array @({b.center().x:7.1f},{b.center().y:7.1f}) {b.width():.1f}x{b.height():.1f}um  n={n:4d}  R={4.5/n*1000:.1f} mOhm')
