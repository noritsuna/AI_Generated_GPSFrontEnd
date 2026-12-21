"""Phase 3 top-level analog macro assembly, power_mesh2, export, DRC, LVS, MSLOT, IR-drop, and top-wire coupling."""
import os, sys, re, json, time, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
MAG = os.path.join(PROJ, "layout", "mag")
TOP = "gnss_afe_analog_r5"

# Reuse all already-verified Phase 2B sub-modules from layout/mag
os.environ.setdefault(
    "REUSE",
    ",".join([
        "cdm_clamp", "bgr_bias", "r2r_buf", "cp_r5", "loop_filter_r5", "refbuf_r5", "vc_win_r5",
        "vco_replica", "lo_diff2se", "vco_maneatis4", "div48_r5", "pfd_r5", "pll_core_r5",
        "lna_nc_r5", "rf_gm", "pmix_iq", "tia_if",
        "cbpf_biquad1", "cbpf_biquad2", "gm_master_r5", "vga_r5", "vga_fix_r5", "vga_chain_r5", "if_complex_r5",
        "sa_comp_r5", "adc2b_r5", "afc_dac_r5", "decap", "decap_vco", "inv_dig", "inv_lo2",
    ])
)

import auto_r5 as auto
import lvs, mag, power_mesh2, export_macro


def add_south_guard_band(m):
    """Add continuous south double guard band (p+ VSS inner + nwell/n+ VDD outer, ~6 um total)
    shielding the analog macro from the south digital baseband / SPI logic."""
    ox1, oy1, ox2, oy2 = m.outline
    # Place clear of bottom VSS rail inside the south outline margin
    x1, x2 = ox1 + 4000, ox2 - 4000
    # Inner p+ (VSS) substrate guard bar
    y_p1, y_p2 = oy1 + 1000, oy1 + 2200
    m.rect("pwell", x1 - 200, y_p1 - 200, x2 + 200, y_p2 + 200)
    m.rect("psd", x1, y_p1, x2, y_p2)
    m.rect("psc", x1 + 200, y_p1 + 200, x2 - 200, y_p2 - 200)
    m.rect("m1", x1 + 150, y_p1 + 150, x2 - 150, y_p2 - 150)
    # Tap to left VSS spine via M1/V1/M2/V2
    vss_sp = [r for n, r in m.spines if n == "VSS"]
    if vss_sp:
        sp = vss_sp[0]
        tx1, tx2 = max(x1 + 200, sp[0]), min(x2 - 200, sp[2])
        if tx2 - tx1 >= 600:
            m.rect("v1", tx1 + 100, y_p1 + 200, tx2 - 100, y_p2 - 200)
            m.rect("m2", tx1, y_p1 + 150, tx2, max(y_p2, sp[1] + 800))
            m.rect("v2", tx1 + 100, sp[1] + 100, tx2 - 100, sp[1] + 700)


def extract_top_wires(m):
    """Extract top-level inter-block signal wire R, C_gnd, and C_coupling (top_wires.json)."""
    RSH = {"metal2": 0.09, "metal3": 0.09, "metal4": 0.09}
    SUPPLY = {"VDD", "VSS", "VDDV"}
    em = m.router.emitted
    c = mag.Cell("top_wires_flat")
    res = {}
    for net, lst in em.items():
        if net is None or net in SUPPLY:
            continue
        r = 0.0
        for l, rr in lst:
            c.rect(l, *rr)
            if l in RSH:
                w, h = rr[2] - rr[0], rr[3] - rr[1]
                r += RSH[l] * max(w, h) / max(1, min(w, h)) if max(w, h) > 2 * min(w, h) else 0.0
            c.label(l, *rr, net, port=False)
        res[net] = dict(r=r, c=0.0, cc={})
    c.write(MAG)
    tcl = """set cell $env(CELL)
cd $env(DIR)
load ${cell}_flat
select top cell
extract do capacitance
extract do coupling
extract halo 2um
extract all
ext2spice lvs
ext2spice format ngspice
ext2spice cthresh 0.001
ext2spice subcircuit top on
ext2spice hierarchy off
ext2spice -o $cell.c.spice
quit -noprompt
"""
    lvs.magic(tcl, MAG, dict(CELL="top_wires", DIR=MAG), timeout=1800)
    for l in open(os.path.join(MAG, "top_wires.c.spice")):
        p = l.split()
        if not p or p[0][0] != "C":
            continue
        a, b = p[1], p[2]
        v = float(re.sub(r"f$", "e-15", p[3].lower()).replace("p", "e-12")) if not re.match(r"^[\d.eE+-]+$", p[3]) else float(p[3])
        gnd = lambda n: n in ("0", "VSS", "GND", "VSUBS") or n.lower() in ("vsubs", "gnd", "0")
        if gnd(b) and a in res:
            res[a]["c"] += v
        elif gnd(a) and b in res:
            res[b]["c"] += v
        elif a in res and b in res:
            res[a]["cc"][b] = res[a]["cc"].get(b, 0.0) + v
            res[b]["cc"][a] = res[b]["cc"].get(a, 0.0) + v
    outp = os.path.join(MAG, "top_wires.json")
    json.dump(res, open(outp, "w"), indent=1)
    print("\n=== TOP-LEVEL SIGNAL WIRE PARASITICS (top 20 by C) ===", flush=True)
    for net in sorted(res, key=lambda n: -res[n]["c"])[:20]:
        q = res[net]
        top3 = sorted(q["cc"].items(), key=lambda kv: -kv[1])[:3]
        print("  %-10s C=%6.1f fF  R=%5.1f ohm  cc: %s" % (
            net, q["c"] * 1e15, q["r"], " ".join("%s:%.2ffF" % (k, v * 1e15) for k, v in top3)), flush=True)
    return res


def write_block_currents():
    """Write schematic-verified rev.5 hybrid DC supply currents (A) for ir_drop.py."""
    cur = {
        "_note": "rev.5 hybrid worst-case FF/TT operating currents (A) for static IR-drop & EM mesh verification",
        "gnss_lna_nc_r5#1": {"VDD": 0.0180},   # 2026-11-29: 15.9 mA (TT) with the regulated M2 bias; worst corner 17 mA (was 0.0250: FF with the old mirror)
        "gnss_rf_gm#1": {"VDD": 0.0042},
        "gnss_tia_if#1": {"VDD": 0.0031},
        "gnss_tia_if#2": {"VDD": 0.0031},
        "gnss_vco_maneatis4#1": {"VDDV": 0.0270},   # 2026-11-29: VCO PEX at lock incl. LO buffers 24.9 / 21.2 / 27.0 mA (TT / SS / FF); was 0.0180
        "gnss_refbuf_r5#1": {"VDDV": 0.0005},
        "gnss_r2r_buf#1": {"VDDV": 0.0003},
        "gnss_vc_win_r5#1": {"VDDV": 0.0002},
        "gnss_pll_core_r5#1": {"VDD": 0.0025},
        "gnss_if_complex_r5#1": {"VDD": 0.0157},   # 2026-11-28: PEX operating point 14.0 / 15.6 / 14.4 mA (FF / TT / SS) with the pre-amplifiers; was 0.0045
        "gnss_gm_master_r5#1": {"VDD": 0.0006},
        "gnss_bgr_bias#1": {"VDD": 0.0008},
        "gnss_adc2b_r5#1": {"VDD": 0.0005},
        "gnss_adc2b_r5#2": {"VDD": 0.0005},
        "gnss_afc_dac_r5#1": {"VDD": 0.0004},
    }
    p = os.path.join(PROJ, "layout", "block_currents.json")
    json.dump(cur, open(p, "w"), indent=2)
    return p


def main():
    t0 = time.time()
    auto.FLOOR_SIDE[TOP] = int(os.environ.get("SIDE", "5600"))
    auto.ROUTE_OPTS[TOP] = dict(log=lambda s: print(s, flush=True), patience=8, max_exp=12000000, hweight=2.5)
    print(f"=== Building top-level analog macro: {TOP} ===", flush=True)
    m = auto.build(TOP)
    b = m.outline
    w_um = (b[2] - b[0]) / 1000.0
    h_um = (b[3] - b[1]) / 1000.0
    print(f"Macro routed: ok={m.route_ok} size={w_um:.1f} x {h_um:.1f} um (slot 0p5x0p5 limit 1022.4 x 1500.5 um)", flush=True)
    # Extract top-level signal wires BEFORE power_mesh2 adds M5 stripes
    extract_top_wires(m)
    # Add power_mesh2 supply mesh
    print("=== Applying power_mesh2 (M5 stripes + bridges + widened M4 bus) ===", flush=True)
    power_mesh2.mesh(m, verbose=True)
    # Shift lower-left to (0, 0) and set FIXED_BBOX so LEF ORIGIN=(0,0) and GDS PR_bndry (0/0) match
    bb = m.bbox()
    dx, dy = -bb[0], -bb[1]
    if dx or dy:
        m.rects = {l: [(a + dx, b + dy, c + dx, d + dy) for a, b, c, d in rs] for l, rs in m.rects.items()}
        m.uses = [(c, i, x + dx, y + dy, o) for c, i, x, y, o in m.uses]
        m.labels = [(l, (r[0] + dx, r[1] + dy, r[2] + dx, r[3] + dy), t, p, dr) for l, r, t, p, dr in m.labels]
    bb2 = m.bbox()
    m.outline = (0, 0, bb2[2], bb2[3])
    # Flush any north-side Metal3 signal port (e.g. REFIN) to m.outline[3] so OpenROAD DRT has a clean boundary access point
    for idx, (lay, r, t, p, dr) in enumerate(m.labels):
        if lay == "metal3" and p and t == "REFIN" and r[3] < m.outline[3] and m.outline[3] - r[3] <= 2000:
            nr = (r[0], r[1], r[2], m.outline[3])
            m.labels[idx] = (lay, nr, t, p, dr)
            m.rects["metal3"] = [nr if q == r else q for q in m.rects.get("metal3", [])]
    m.props["FIXED_BBOX"] = "%d %d %d %d" % tuple(v // 5 for v in m.outline)
    m.write(MAG)
    # Magic DRC on top macro
    drc_n, drc_e = lvs.drc(TOP, MAG)
    print(f"Top Magic DRC: count={drc_n}", flush=True)
    for e in drc_e[:10]:
        print("  DRC:", e, flush=True)
    # Netgen LVS on top macro (note: before VDD->VDDA rename!)
    ok, last, rpt = lvs.lvs(TOP, MAG)
    print(f"Top Netgen LVS: ok={ok} last={last}", flush=True)
    if not ok:
        print(open(rpt).read()[-1200:], flush=True)
    # Export GDS / LEF / SPICE (renaming top VDD -> VDDA for chip-top integration)
    print("=== Exporting GDS / LEF / SPICE ===", flush=True)
    export_macro.export()
    gds = os.path.join(PROJ, "layout", "gds", TOP + ".gds")
    # MSLOT.1 check
    print("=== Running MSLOT.1 wide-metal check ===", flush=True)
    r_ms = subprocess.run([sys.executable, os.path.join(HERE, "mslot_check.py"), gds], capture_output=True, text=True)
    print(r_ms.stdout + r_ms.stderr, flush=True)
    # Static IR-drop & M4/M5 EM check (ENTRY=pins, RSH5=0.049, GRID=1.0)
    print("=== Running static IR-drop & M4/M5 EM check (ENTRY=pins, RSH5=0.049) ===", flush=True)
    cur_p = write_block_currents()
    env_ir = dict(os.environ, ENTRY="pins", RSH5="0.049", GRID="2.0")
    r_ir = subprocess.run([sys.executable, os.path.join(HERE, "ir_drop.py"), gds, cur_p], env=env_ir, capture_output=True, text=True)
    print(r_ir.stdout + r_ir.stderr, flush=True)
    print(f"=== Phase 3 top_build_r5 complete in {time.time()-t0:.1f}s ===", flush=True)


if __name__ == "__main__":
    main()
