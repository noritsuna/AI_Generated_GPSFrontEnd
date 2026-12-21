# Redraw out/_verify_layouts.png (6 configurations) after the 2026-12-13 crossover fix
import klayout.db as db, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
cols=[((34,0),'#9467bd',0.25),((81,0),'#d4a017',0.55),((46,0),'#1f77b4',0.7),((42,0),'#2ca02c',0.7),((41,0),'k',0.9),((40,0),'r',0.9)]
names=['vco_oct_sym_3t','test_oct_sym_2t','test_oct_sym_4t','test_sq_sym_3t','lna_oct_single_3t','test_sq_single_3t']
fig,axs=plt.subplots(2,3,figsize=(18,12))
for ax,n in zip(axs.flat,names):
    ly=db.Layout(); ly.read(f'/home/noritsuna/GPS/inductor/out/{n}.gds'); t=ly.top_cells()[0]
    for (l,d),c,a in cols:
        li=ly.find_layer(l,d)
        if li is None: continue
        for p in db.Region(t.begin_shapes_rec(li)).merged().each():
            ax.add_patch(Polygon([(q.x*ly.dbu,q.y*ly.dbu) for q in p.to_simple_polygon().each_point()],fc=c,ec='k',lw=0.2,alpha=a))
    b=t.dbbox(); ax.set_xlim(b.left,b.right); ax.set_ylim(b.bottom,b.top); ax.set_aspect('equal'); ax.set_title(n); ax.grid(alpha=0.3)
fig.suptitle('out/ inductors (M5 gold, M4 blue, M3 green, M1 guard purple) - symmetric crossovers fixed 2026-12-13')
plt.savefig('/home/noritsuna/GPS/inductor/out/_verify_layouts.png',dpi=80,bbox_inches='tight')
