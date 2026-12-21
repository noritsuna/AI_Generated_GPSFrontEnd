"""Build one cell from the schematic, write it, magic DRC + netgen LVS.  usage: cellcheck.py cell [REUSE list via env]"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import auto_r5 as auto, lvs
MAG = os.path.join(lvs.PROJ, "layout", "mag")
for cell in sys.argv[1:]:
    t0 = time.time(); m = auto.build(cell); b = m.outline
    m.write(MAG)
    n, e = lvs.drc(cell, MAG); ok, last, rpt = lvs.lvs(cell, MAG)
    print("%s: %.1f x %.1f um, route_ok %s, DRC %d, LVS %s (%.0f s)" % (cell, (b[2]-b[0])/1e3, (b[3]-b[1])/1e3, m.route_ok, n, ok, time.time()-t0), flush=True)
    for x in e[:6]: print("   DRC:", x)
    if not ok: print("   LVS:", last)
