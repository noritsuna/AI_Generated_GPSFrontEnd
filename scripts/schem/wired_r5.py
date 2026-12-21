"""Wire-connected schematic drawings of the rev.5b cells (rev5_hybrid_r5b/xschem) -> doc/sch_wired_r5/<cell>.png/.svg
usage: python3 scripts/schem/wired_r5.py [cell ...]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wired
R5 = os.environ.get("R5") or os.path.join(wired.ROOT, "rev5_hybrid_r5b")   # rev.5b (2026-12-11, PDK 18519922)
wired.XS = os.path.join(R5, "xschem"); wired.SYMDIRS[0] = wired.XS
wired.OUT = os.path.join(wired.ROOT, "doc", "sch_wired_r5")
if __name__ == "__main__":
    import traceback
    for c in sys.argv[1:] or wired.all_cells():
        try:
            bad, n, W, H = wired.render(c)
            print("%-20s %4d inst  %5.0f x %5.0f  %s" % (c, n, W, H, "OK" if not bad else "%d problems: %s" % (len(bad), bad[:4])), flush=True)
        except Exception as e:
            print("%-20s FAILED %s: %s" % (c, type(e).__name__, str(e)[:200]), flush=True)
