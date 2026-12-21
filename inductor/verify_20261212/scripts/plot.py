import sys, klayout.db as db, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
cols={(81,0):('#d4a017',0.5),(46,0):('#1f77b4',0.6),(42,0):('#2ca02c',0.6),(41,0):('k',0.9),(40,0):('r',0.9),(34,0):('#9467bd',0.25),(36,0):('c',0.3),(37,0):('m',0.3),(151,5):('none',0)}
f,out=sys.argv[1],sys.argv[2]
win=[float(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else None
ly=db.Layout(); ly.read(f); t=ly.top_cells()[0]
fig,ax=plt.subplots(figsize=(12,12))
for (l,d),(c,a) in cols.items():
    li=ly.find_layer(l,d)
    if li is None: continue
    r=db.Region(t.begin_shapes_rec(li)).merged()
    if (l,d) in [(41,0),(40,0)]: r=r.sized(0)  
    for p in r.each():
        pts=[(pt.x*ly.dbu,pt.y*ly.dbu) for pt in p.to_simple_polygon().each_point()]
        ax.add_patch(Polygon(pts,fc=c,ec='k' if c!='none' else 'r',lw=0.3 if c!='none' else 1,alpha=a if c!='none' else 1, fill=c!='none',ls='--' if c=='none' else '-'))
b=t.dbbox(); ax.set_xlim(b.left,b.right); ax.set_ylim(b.bottom,b.top)
if win: ax.set_xlim(win[0],win[1]); ax.set_ylim(win[2],win[3])
ax.set_aspect('equal'); ax.grid(alpha=0.3); ax.set_title(f.split('/')[-1])
plt.savefig(out,dpi=90,bbox_inches='tight')
