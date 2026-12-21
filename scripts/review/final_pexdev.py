"""Final check, part 7b (v2): device totals of the PEX netlists used by chip_spice.py (layout/mag/<block>.pex.spice) against the schematic
(the LVS reference netlist of the block, lvs.ref_netlist).  FETs: total gate width per (type, L); resistors: total squares per width; MIM: total area.
usage: final_pexdev.py -> layout/review/final_v2/pexdev.log (stdout)"""
import os, re, sys, collections
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "final_lvsum.py")).read()
exec(src[src.index("U = {"):src.index("lay, lc = total(")])      # num(), total() of final_lvsum.py
sys.path.insert(0, os.path.join(ROOT, "scripts", "layout")); import chip_spice, lvs
D = os.path.join(ROOT, "layout/review/final_v2/pexref"); os.makedirs(D, exist_ok=True)
print("device totals of the PEX netlists (layout/mag/<block>.pex.spice) against the schematic; dummies and decoupling inside a block are in both")
for c in chip_spice.PEXCELLS:
    lay, _ = total(os.path.join(ROOT, "layout/mag", c + ".pex.spice"), c + "_flat"); ref, _ = total(lvs.ref_netlist(c, os.path.join(D, c + ".ref.spice")), c)
    s = lambda d, f: sum(v for k, v in d.items() if f(k[0]))
    bad = [k for k in sorted(set(lay) | set(ref)) if abs(lay.get(k, 0) - ref.get(k, 0)) > 0.005 * max(ref.get(k, 0), 1e-9)]
    print("%-10s groups %d, FET width %.1f / %.1f um, resistor squares %.2f / %.2f, MIM %.0f / %.0f um2, mismatching groups: %s" % (
        c, len(set(lay) | set(ref)), s(lay, lambda k: "fet" in k), s(ref, lambda k: "fet" in k), s(lay, lambda k: k.startswith("ppolyf")), s(ref, lambda k: k.startswith("ppolyf")),
        s(lay, lambda k: k.startswith("cap")), s(ref, lambda k: k.startswith("cap")), bad or "none"))
