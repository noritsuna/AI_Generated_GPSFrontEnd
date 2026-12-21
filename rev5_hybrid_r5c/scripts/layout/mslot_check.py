"""MSLOT.1 of the PDK's KLayout deck (no metal 30 um wide in both directions without slots) on the macro GDS, M2 .. M5:
the check LibreLane's KLayout DRC applies, here in a few seconds.  usage: mslot_check.py [gds]"""
import os, sys
import klayout.db as db
PROJ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
ly = db.Layout(); ly.read(sys.argv[1] if len(sys.argv) > 1 else os.path.join(PROJ, "layout", "gds", "gnss_afe_analog.gds")); top = ly.top_cell()
h = int(15 / ly.dbu); bad = 0
for nm, L, vias in (("M2", (36, 0), ((35, 0), (38, 0))), ("M3", (42, 0), ((38, 0), (40, 0))), ("M4", (46, 0), ((40, 0), (41, 0))), ("M5", (81, 0), ((41, 0),))):
    m = db.Region(top.begin_shapes_rec(ly.find_layer(*L))).merged()
    big = m.sized(0, -h, 2).sized(-h, 0, 2).sized(0, h, 2).sized(h, 0, 2)
    for v in vias:
        big -= db.Region(top.begin_shapes_rec(ly.find_layer(*v))).sized(int(0.2 / ly.dbu))
    if nm == "M5" and ly.find_layer(37, 0) is not None:      # top metal under a pad opening (+ 5 um) is exempt (probe pads)
        big -= (m & db.Region(top.begin_shapes_rec(ly.find_layer(37, 0)))).sized(int(5 / ly.dbu))
    if nm == "M4":      # bottom plates under MIM top plates are exempt
        big -= (m & db.Region(top.begin_shapes_rec(ly.find_layer(75, 0)))).sized(int(5 / ly.dbu))
    res = big.sized(0, -h, 2).sized(-h, 0, 2).sized(0, h, 2).sized(h, 0, 2)
    print("%s: %d regions wider than 30 um %s" % (nm, res.count(), [str(p.bbox().to_dtype(ly.dbu)) for p in res.each()][:6])); bad += res.count()
sys.exit(1 if bad else 0)
