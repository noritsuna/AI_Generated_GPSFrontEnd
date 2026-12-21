import sys, klayout.db as db
for f in sys.argv[1:]:
    ly=db.Layout(); ly.read(f); top=ly.top_cells()
    print("==",f.split('/')[-1],"dbu",ly.dbu,"tops",[c.name for c in top],"ncells",ly.cells())
    t=top[0]
    print(" bbox um",t.dbbox())
    for li in ly.layer_indexes():
        info=ly.get_info(li); r=db.Region(t.begin_shapes_rec(li))
        texts=[]
        it=t.begin_shapes_rec(li)
        while not it.at_end():
            s=it.shape()
            if s.is_text(): texts.append(s.text_string)
            it.next()
        print(f"  {info.layer}/{info.datatype}: polys={r.count()} merged={r.merged().count()} area={r.area()*ly.dbu**2:.1f} bbox={r.bbox().to_dtype(ly.dbu)} texts={texts[:8]}")
