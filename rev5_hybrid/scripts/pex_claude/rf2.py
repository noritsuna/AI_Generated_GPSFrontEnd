import sys, itertools
from rf import *
lbw, lg = float(sys.argv[1]), float(sys.argv[2]); rows = []
for lext, cext in itertools.product((2.7, 3.0, 3.3, 3.6, 3.9), (1.5, 1.8, 2.0, 2.2)):
    r = {c: case(c, lbw, cext, lext, lg, tag=f"rf2_{lbw}_{lg}") for c in ("tt", "ss", "ff")}
    rows.append((max(r[c]["s11f"] for c in r), lext, cext, r))
rows.sort(key=lambda x: x[0])
for w, lext, cext, r in rows[:3]:
    print(f"Lbw {lbw} nH, ground wire {lg} nH: shunt C {cext} pF + series L {lext} nH -> S11 TT {r['tt']['s11f']:+.1f} / SS {r['ss']['s11f']:+.1f} / FF {r['ff']['s11f']:+.1f} dB (worst {w:+.1f}); LNA out {r['tt']['vgf']:+.2f} / {r['ss']['vgf']:+.2f} / {r['ff']['vgf']:+.2f} dB", flush=True)
