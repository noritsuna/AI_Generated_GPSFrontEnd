"""PEX of one cell from the current layout/mag (the cell itself is not rewritten).  usage: pexcell.py cell [load]"""
import os, sys, time
R5 = os.environ.get("R5") or os.path.expanduser("~/GPS/rev5_hybrid"); sys.path.insert(0, R5 + "/scripts/layout")
cell = sys.argv[1]; load = len(sys.argv) > 2
import auto_r5 as auto, lvs
MAG = os.path.join(lvs.PROJ, "layout", "mag")
t0 = time.time()
if load:
    import magload
    m = magload.load(cell, MAG)
else:
    m = auto.build(cell)
b = m.outline; print(cell, "outline %.1f x %.1f" % ((b[2]-b[0])/1000, (b[3]-b[1])/1000), "route_ok", getattr(m, "route_ok", None), flush=True)
fl = m.flattened(cell + "_flat"); fl.write(MAG)
p, out = lvs.pex(cell, MAG)
print(cell, "PEX", p, os.path.getsize(p) if os.path.exists(p) else 0, "%.0fs" % (time.time()-t0), flush=True)
