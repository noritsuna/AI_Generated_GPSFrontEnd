import sys, klayout.db as db
a,b=sys.argv[1],sys.argv[2]
la=db.Layout(); la.read(a); lb=db.Layout(); lb.read(b); ta=la.top_cells()[0]; tb=lb.top_cells()[0]
for l in [(42,0),(40,0),(46,0),(41,0),(81,0),(34,0),(22,0),(33,0)]:
    ra=db.Region(ta.begin_shapes_rec(la.find_layer(*l))) if la.find_layer(*l) is not None else db.Region()
    rb=db.Region(tb.begin_shapes_rec(lb.find_layer(*l))) if lb.find_layer(*l) is not None else db.Region()
    x=ra^rb
    print(l,'xor area %.2f um2'%(x.area()*la.dbu**2))
