# Cut the coil at the centre tap (north, x=0) and see which crossover underpasses belong to the P1 half and to the P2 half
import sys, klayout.db as db
f=sys.argv[1]; cut=[float(x) for x in sys.argv[2].split(',')]  # x0,y0,x1,y1 region to cut out of all metal
ly=db.Layout(); ly.read(f); t=ly.top_cells()[0]; dbu=ly.dbu
LY=dict(M3=(42,0),V3=(40,0),M4=(46,0),V4=(41,0),M5=(81,0))
cutbox=db.Region(db.DBox(*cut).to_itype(dbu))
ly2=db.Layout(); ly2.dbu=dbu; t2=ly2.create_cell('X')
for k,(l,d) in LY.items():
    r=db.Region(t.begin_shapes_rec(ly.find_layer(l,d)))-cutbox
    if k in ("M3","V3"): r=db.Region()
    t2.shapes(ly2.layer(l,d)).insert(r)
l2n=db.LayoutToNetlist(db.RecursiveShapeIterator(ly2,t2,[]))
rl={k:l2n.make_layer(ly2.layer(l,d),k) for k,(l,d) in LY.items()}
seq=['M3','V3','M4','V4','M5']
for k in seq: l2n.connect(rl[k])
for a,b in zip(seq,seq[1:]): l2n.connect(rl[a],rl[b])
l2n.extract_netlist(); c=l2n.netlist().circuit_by_name('X')
for n in c.each_net():
    m5=l2n.shapes_of_net(n,rl['M5'],True); m4=l2n.shapes_of_net(n,rl['M4'],True); v4=l2n.shapes_of_net(n,rl['V4'],True)
    print('net',n.cluster_id,'M5 area %.0f'%(m5.area()*dbu*dbu),'M5 bbox',m5.bbox().to_dtype(dbu),'| M4 area %.0f'%(m4.area()*dbu*dbu),'V4 n=%d'%v4.count())
    for p in m4.merged().each(): print('    M4 poly bbox',p.bbox().to_dtype(dbu),'area %.0f'%(p.area()*dbu*dbu))
