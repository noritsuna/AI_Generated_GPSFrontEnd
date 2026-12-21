import sys, json, glob; sys.path.insert(0,'/home/noritsuna/GPS/inductor/verify_20261212/scripts')
import klayout.db as db
from rdc import solve
rs11={'M3':0.09,'M4':0.09,'M5':0.040}; rs30={'M3':0.09,'M4':0.09,'M5':0.011}
out='/home/noritsuna/GPS/inductor/out/'
for n in ['vco_oct_sym_3t','test_oct_sym_2t','test_oct_sym_4t','test_sq_sym_3t']:
    p=json.load(open(out+n+'.json'))['ports_um']
    T={k:('M5',*p[k]['box']) for k in ['P1','P2','CT']}
    r=[solve(out+n+'.gds',T[a],T['CT'],rs) for rs in (rs11,rs30) for a in ('P1','P2')]
    print(f"{n:22s} 11K P1-CT {r[0]:.3f} P2-CT {r[1]:.3f} ({(r[1]/r[0]-1)*100:+.1f}%) | 30K P1-CT {r[2]:.3f} P2-CT {r[3]:.3f} ({(r[3]/r[2]-1)*100:+.1f}%)")
for f in sorted(glob.glob('/home/noritsuna/GPS/inductor/teg_7pad/with_guard_open/*.gds')):
    ly=db.Layout(); ly.read(f); t=ly.top_cells()[0]
    pads=sorted([p.bbox().to_dtype(ly.dbu) for p in db.Region(t.begin_shapes_rec(ly.find_layer(37,0))).merged().each()],key=lambda b:b.left)
    # VSS pad may be split; take the 6 rightmost
    pads=pads[-6:]
    T=[('M5',b.left,b.bottom,b.right,b.top) for b in pads]
    for side,(a,b,c) in (('A',T[0:3]),('B',T[3:6])):
        r=[solve(f,x,c,rs) for rs in (rs11,rs30) for x in (a,b)]
        print(f"{f.split('/')[-1][:24]:24s} {side} 11K P1-CT {r[0]:.3f} P2-CT {r[1]:.3f} ({(r[1]/r[0]-1)*100:+.1f}%) | 30K {r[2]:.3f} / {r[3]:.3f} ({(r[3]/r[2]-1)*100:+.1f}%)")
