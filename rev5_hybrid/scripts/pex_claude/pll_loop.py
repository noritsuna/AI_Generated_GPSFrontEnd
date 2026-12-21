"""PLL loop gain and automatic band selection from the VCO PEX tuning curves (v3_<corner>.json) and the window
comparator thresholds (w1.py) (2026-11-30).
Loop: PFD + charge pump (100 uA, 200 uA with ICP2), filter RZ 10k + C1 59.3p, C2 4.9p, RVT 2k + C3 0.97p, divider 48.
Phase margin from the sampled-data model of pll_z.py (one charge packet per reference period).
Band selection (chip_core.sv): start in band 0; VC_HI on two successive ticks -> band + 1 (in band 3: ICP2 = 1);
VC_LO on two ticks -> band - 1.  VC_HI = VBP below the lower threshold (VCO asked to run faster)."""
import json, numpy as np, os
HERE = os.path.dirname(os.path.abspath(__file__)); F0 = 785.664; FREF = 16.368e6; N = 48
WIN = {"tt": (1.00, 1.98, 3.3), "ss": (0.96, 1.90, 3.135), "ff": (1.10, 2.08, 3.465)}       # w1.py: VC_HI below / VC_LO above, VDD
RZ, C1, C2, R3, C3 = 10e3, 5*77*77*2e-15, 49.5*49.5*2e-15, 2e3, 22*22*2e-15
import pll_z
def loop(kv, icp):
    """-> (unity-gain frequency, phase margin) of the sampled-data model (pll_z.py)"""
    fu, pm, pk = pll_z.margins(kv, icp); return fu, pm
for c in ("tt", "ss", "ff"):
    d = json.load(open(f"{HERE}/v3_{c}.json")); lo, hi, vdd = WIN[c]; lock = {}
    print(f"== {c} (VDD {vdd} V): window VBP {lo:.2f} .. {hi:.2f} V")
    for b in range(4):
        v = np.array([p[0] for p in d[str(b)] if p[1] > 0]); f = np.array([p[1] for p in d[str(b)] if p[1] > 0])
        fmax, fmin = f.max(), f.min()
        if fmin < F0 < fmax:
            k = np.flatnonzero((f[:-1] - F0)*(f[1:] - F0) <= 0)[0]; vl = v[k] + (F0 - f[k])*(v[k+1] - v[k])/(f[k+1] - f[k]); kv = abs((f[k+1] - f[k])/(v[k+1] - v[k]))
            st = "inside the window" if lo < vl < hi else ("VC_HI" if vl <= lo else "VC_LO"); lock[b] = (vl, st)
            fu, pm = loop(kv*1e6, 100e-6); fu2, pm2 = loop(kv*1e6, 200e-6)
            print(f"  band {b}: f {fmin:.0f} .. {fmax:.0f} MHz, lock at VBP {vl:.3f} V ({st}), K_VCO {kv:.0f} MHz/V; "
                  f"ICP 100 uA: bandwidth {fu/1e6:.2f} MHz (fref/{FREF/fu:.1f}), PM {pm:.0f} deg; ICP 200 uA: {fu2/1e6:.2f} MHz, PM {pm2:.0f} deg")
        else:
            lock[b] = (None, "VC_HI" if fmax < F0 else "VC_LO")
            print(f"  band {b}: f {fmin:.0f} .. {fmax:.0f} MHz, no lock ({'too slow' if fmax < F0 else 'too fast'} -> {lock[b][1]})")
    b = 0; icp = 0; path = []
    for step in range(8):
        st = lock[b][1]; path.append(f"band {b}" + (" ICP2" if icp else "") + f": {st}")
        if st == "VC_HI":
            if b < 3: b += 1
            elif not icp: icp = 1
            else: break
        elif st == "VC_LO":
            if b > 0: b -= 1
            else: break
        else: break
    print("  automatic selection from band 0: " + " -> ".join(path) + ("  => locked" if lock[b][1].startswith("inside") else "  => NOT settled"))
