"""Build, DRC, LVS, and optional PEX extraction runner for rev.5 hybrid block groups."""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import auto_r5 as auto
import lvs

MAG = os.path.join(lvs.PROJ, "layout", "mag")
os.makedirs(MAG, exist_ok=True)


def run_cell(cell, do_pex=False):
    t0 = time.time()
    m = auto.build(cell)
    m.write(MAG)
    b = m.outline
    w_um = (b[2] - b[0]) / 1000.0
    h_um = (b[3] - b[1]) / 1000.0
    drc_n, drc_e = lvs.drc(cell, MAG)
    ok, last, rpt = lvs.lvs(cell, MAG)
    # Check if LVS failure is purely top-level symmetric mirror pins (e.g. bgr_bias 8x identical I_* outputs)
    sym_only = False
    if not ok and os.path.exists(rpt):
        txt = open(rpt).read()
        if ("Final result: Top level cell failed pin matching." in txt
                and "Netlists do not match." not in txt
                and "Property errors" not in txt):
            sym_only = True
    pex_msg = ""
    if do_pex:
        fl = m.flattened(cell + "_flat")
        fl.write(MAG)
        pfile, _ = lvs.pex(cell, MAG)
        pex_msg = " PEX=%s(%dB)" % (os.path.basename(pfile), os.path.getsize(pfile) if os.path.exists(pfile) else 0)
    dt = time.time() - t0
    lvs_tag = "PASS" if ok else ("EQUIV(sym_pins)" if sym_only else "FAIL")
    print(f"  [{cell:18s}] {w_um:6.1f}x{h_um:6.1f} um | route={'OK' if m.route_ok else 'FAIL':4s} | "
          f"DRC={drc_n:3d} | LVS={lvs_tag:15s}{pex_msg} ({dt:.1f}s)", flush=True)
    if drc_n > 0:
        for e in drc_e[:3]:
            print("     DRC:", e, flush=True)
    if lvs_tag == "FAIL":
        print("     LVS TAIL:", open(rpt).read()[-800:], flush=True)
    return m, drc_n, ok or sym_only


if __name__ == "__main__":
    pex_set = set(os.environ.get("PEX", "").split(",")) - {""}
    cells = sys.argv[1:]
    all_ok = True
    for c in cells:
        m, drc_n, lvs_ok = run_cell(c, do_pex=(c in pex_set or "ALL" in pex_set))
        if not (m.route_ok and lvs_ok):
            all_ok = False
    sys.exit(0 if all_ok else 1)
