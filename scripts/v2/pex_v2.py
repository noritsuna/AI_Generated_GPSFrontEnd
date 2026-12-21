"""PEX of the v2 blocks (magic, scripts/layout/pex.tcl: flat cell, halo 2 um, supplies not in extresist).
usage: pex_v2.py [cell ...]     default: if_iq rc_cal vc_win     -> layout/mag/<cell>.pex.spice
then:  IFIQ_PEX=1 ifiq_ac.py <case>   (IF chain), rccal.py / vcwin.py with PEX=1
log: doc/v2/pex_v2.log"""
import os, re, sys, time
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "layout"))
os.environ.setdefault("PDK", "gf180mcuD"); os.environ.setdefault("PDK_ROOT", os.path.expanduser("~/pdk"))
import lvs, pexsim


def one(c):
    t = time.time(); f, out = lvs.pex(c, pexsim.MAG); s = open(f).read()
    n = lambda k: len(re.findall(r"^%s" % k, s, re.M))
    ct = sum(float(x) for x in re.findall(r"^C\S+ \S+ \S+ ([\d.e+-]+)f", s, re.M | re.I))
    return "%-8s %4.0f s: %d devices, %d R, %d C (sum %.1f pF), %s" % (c, time.time() - t, n("X"), n("R"), n("C"), ct / 1e3, " ".join(re.findall(r"PEXRTHRESH.*", out)))


if __name__ == "__main__":
    cells = sys.argv[1:] or ["if_iq", "rc_cal", "vc_win"]
    with ThreadPoolExecutor(len(cells)) as ex:
        for r in ex.map(one, cells):
            print(r, flush=True)
