import sys, glob, klayout.db as db
for f in sorted(glob.glob('/home/noritsuna/GPS/inductor/teg_7pad/*/*.gds'))+['/home/noritsuna/GPS/inductor/teg_7pad/teg7p_cal_open_short.gds']:
    ly=db.Layout(); ly.read(f); t=ly.top_cells()[0]; dbu=ly.dbu
    R=lambda l,d: db.Region(t.begin_shapes_rec(ly.find_layer(l,d))) if ly.find_layer(l,d) is not None else db.Region()
    pad=R(37,0).merged(); m5=R(81,0).merged(); m1=R(34,0).merged()
    pads=sorted([p.bbox() for p in pad.each()],key=lambda b:b.left)
    # M5 pad squares: M5 polygons interacting with pad openings
    m5p=sorted([p.bbox() for p in m5.interacting(pad).each()],key=lambda b:b.left)
    s=[f'{b.width()*dbu:.0f}x{b.height()*dbu:.0f}' for b in m5p]
    o=[f'{b.width()*dbu:.0f}x{b.height()*dbu:.0f}' for b in pads]
    gaps=[ (m5p[i+1].left-m5p[i].right)*dbu for i in range(len(m5p)-1)]
    enc=min(min(pb.left-mb.left,mb.right-pb.right,pb.bottom-mb.bottom,mb.top-pb.top) for pb in pads for mb in m5p if mb.contains(pb.center()))*dbu
    # guard gap: distance coil(M5 in IND_MK) to M1 guard
    ind=R(151,5).merged()
    coil=m5 & ind
    gg=None
    if not m1.is_empty() and 'nogr' not in f and 'cal' not in f:
        ring=m1.not_interacting(pad.sized(5000))
        for d in [45,42,40,39,38,35,30,25,20,15]:
            if coil.separation_check(ring, int(d/dbu)).count()==0: gg=d; break
    print(f.split('/')[-1][:30].ljust(30),'M5pads',s if len(set(s))>1 else s[0]+'x%d'%len(s),'open',o[0],'x%d'%len(o),'gaps',sorted(set(round(g,1) for g in gaps)),'enc %.1f'%enc,'coil-guard>=',gg)
