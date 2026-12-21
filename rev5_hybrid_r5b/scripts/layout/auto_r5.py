"""Automatic module layout from the rev.5 hybrid schematic netlist.

Extends Claude's auto.py engine with:
  * Foundry vertical PNP 3x3 common-centroid arrays (pnp_05p00x05p00)
  * GF180MCU 3.3 V ESD diodes (diode_nd2ps_03v3, diode_pd2nw_03v3)
  * Independent Deep N-Well (DNWELL) triple-well islands (DNW_LNA, DNW_RFGM, DNW_TIA, DNW_VCO, DNW_IF)
  * Strict 5x5 um unit MIM preservation on precision filter/SC/TIA/VCO caps
  * High-current 110 C EM NET_WIDTHS / NONECK & bidirectional SEP rules
  * Fixed 56-pad COB slot 0p5x0p5 north EDGE_PINS alignment
"""
import math, re, collections, os
from module import Module
from lib import mos, cc_multi, cc_seq, rchain, interleave, cap, nm, UM, seg, merge_factor, cap_parts
import devices
from devices import res_array, mos_rows, esd_diode, pnp_array, wrap_dnwell
import lvs

PACK = os.environ.get("PACK", "1") == "1"
MAGDIR = os.path.join(lvs.PROJ, "layout", "mag")

MOS = ("nfet_03v3", "pfet_03v3")
DIODES = ("diode_nd2ps_03v3", "diode_pd2nw_03v3")
PNPS = ("pnp_05p00x05p00",)
SUPPLY = ("VDD", "VSS", "VDDV")
_cells = None
_dirs = None


def netlist():
    global _cells, _dirs
    if _cells is None:
        _cells = lvs.subckts()
        _dirs = {}
        cur = None
        for l in open(lvs.SRC):
            t = l.split()
            if not t:
                continue
            if t[0].lower() == ".subckt":
                cur = t[1]; _dirs[cur] = {}
            elif t[0].lower() == ".ends":
                cur = None
            elif t[0] in ("*.ipin", "*.opin", "*.iopin"):
                _dirs.setdefault(cur or "gnss_afe_analog_r5", {})[t[1]] = t[0][2:]
    return _cells, _dirs


def parse(cell):
    cells, dirs = netlist()
    lines = cells[cell]
    ports = lines[0].split()[2:]
    devs = []
    for l in lines[1:]:
        t = lvs.clean(l).split()
        if not t or t[0][0] not in "XxDdQq":
            continue
        pos = [w for w in t[1:] if "=" not in w]
        kv = dict(w.split("=", 1) for w in t[1:] if "=" in w)
        model = pos[-1]; nets = pos[:-1]
        devs.append(dict(name=t[0][1:] if t[0][0] in "Xx" else t[0], model=model, nets=nets, kv=kv))
    return ports, dirs.get(cell, {}), devs, cells


def _mos_info(d):
    kv = d["kv"]
    W = nm(kv["W"]); nf = int(kv.get("nf", 1)); m = int(kv.get("m", 1))
    return dict(dn=d["nets"][0], g=d["nets"][1], s=d["nets"][2], b=d["nets"][3],
                typ="n" if d["model"] == "nfet_03v3" else "p", L=kv["L"], Wf=W // nf, F=nf * m,
                name=d["name"], W=W, nf=nf, m=m)


NOGROUP = {
    "refbuf_r5": {"M1", "M2", "MP1", "MP2"},
    "lo_diff2se": {"IP1N", "IN1N", "IP1P", "IN1P", "XX1P", "XX2P", "XX3P", "XX4P",
                   # skewed last two stages (inv_lo2n / inv_lo3p): P path and N path stay separate, mirror symmetric
                   "IP2_MN", "IN2_MN", "IP2_MP", "IN2_MP", "IP3_MN", "IN3_MN", "IP3_MP", "IN3_MP",
                   "CKP_MN", "CKP_MP", "CKN_MN", "CKN_MP"},
    "vco_maneatis4": ({f"S{k}_MTAIL" for k in range(1, 5)}
                      | {f"S{k}_MP{j}B" for k in range(1, 5) for j in (1, 2)}
                      | {f"S{k}_SWB{b}" for k in range(1, 5) for b in (0, 1)}),
}


def group_mos(cell, devs):
    infos = [_mos_info(d) for d in devs if d["model"] in MOS]
    used = set(NOGROUP.get(cell, ()))
    out = []
    # 1. mirrors: same gate+source
    key = collections.defaultdict(list)
    for i in infos:
        if i["name"] in used:
            continue
        key[(i["typ"], i["L"], i["Wf"], i["g"], i["s"], i["b"])].append(i)
    for k, lst in key.items():
        lst = [i for i in lst if i["dn"] != i["s"]]
        if len(lst) >= 2 and all(i["F"] % 2 == 0 for i in lst) and len(set(i["dn"] for i in lst)) == len(lst):
            rows = 2 if sum(i["F"] for i in lst) > 40 and all(i["F"] % 4 == 0 for i in lst) else 1
            nmn = "%s_%s" % (cell, "_".join(i["name"] for i in lst))[:60]
            dev = cc_multi(nmn, k[0], k[1], "%gu" % (k[2] / 1000.0), [(i["dn"], i["F"]) for i in lst], k[4], k[3], k[5], rows=rows)
            out.append((dev, "X" + "_".join(i["name"] for i in lst)[:40], k[0]))
            used.update(i["name"] for i in lst)
    # 2. differential pairs: same source, different gates
    key = collections.defaultdict(list)
    for i in infos:
        if i["name"] in used:
            continue
        key[(i["typ"], i["L"], i["Wf"], i["F"], i["s"], i["b"])].append(i)
    for k, lst in key.items():
        while len(lst) >= 2:
            a, b = lst[0], lst[1]
            lst = lst[2:]
            if a["g"] == b["g"] or a["F"] % 2 or a["dn"] == b["dn"] or a["s"] in (a["g"], b["g"]):
                continue
            nmn = "%s_%s_%s" % (cell, a["name"], b["name"])[:60]
            h = a["F"] // 2
            sq = cc_seq(h, h)
            strips = [a["s"]]; gates = []
            for q in sq:
                dv = a if q == "A" else b
                strips += [dv["dn"], a["s"]]
                gates += [dv["g"], dv["g"]]
            dev = mos_rows(nmn, k[0], nm(k[1]), k[2], [dict(strips=strips, gates=gates, top=a["g"], bot=b["g"])], k[5])
            out.append((dev, "X%s_%s" % (a["name"], b["name"]), k[0]))
            used.update((a["name"], b["name"]))
    # 3. single MOS devices
    used -= NOGROUP.get(cell, set())
    for i in infos:
        if i["name"] in used:
            continue
        dev = mos("%s_%s" % (cell, i["name"])[:60], i["typ"], i["L"], "%gu" % (i["W"] / 1000.0),
                  i["nf"], i["m"], i["dn"], i["g"], i["s"], i["b"])
        out.append((dev, "X" + i["name"], i["typ"]))
    return out


def group_diodes(cell, devs):
    out = []
    for d in devs:
        if d["model"] not in DIODES:
            continue
        typ = "n" if d["model"] == "diode_nd2ps_03v3" else "p"
        area = float(d["kv"].get("area", 8e-12))
        # Default 4u x 2u when area == 8e-12, else aspect 2:1
        if abs(area - 8e-12) < 1e-13:
            W, L = 4000, 2000
        else:
            L = max(1000, int(round(math.sqrt(area / 2.0) * 1e9 / 10.0)) * 10)
            W = max(1000, int(round((area * 1e18 / L) / 10.0)) * 10)
        anode, cathode = d["nets"][0], d["nets"][1]
        dev = esd_diode("%s_%s" % (cell, d["name"])[:60], typ, W, L, anode, cathode)
        out.append((dev, "X" + d["name"], typ))
    return out


def group_pnps(cell, devs):
    ps = [d for d in devs if d["model"] in PNPS]
    if not ps:
        return []
    # Collect total PNP units (C, B, E pin order in xschem: VSS VSS emitter)
    units = []
    base = ps[0]["nets"][1]
    coll = ps[0]["nets"][0]
    for d in ps:
        m = int(float(d["kv"].get("m", 1)))
        units.append((d["nets"][2], m))
    tot = sum(m for _, m in units)
    if tot == 9 and len(units) == 2 and sorted(m for _, m in units) == [1, 8]:
        # Classic 3x3 common-centroid 1:8 bandgap PNP array (1x in center, 8x around perimeter)
        e1 = [e for e, m in units if m == 1][0]
        e8 = [e for e, m in units if m == 8][0]
        grid = [[e8, e8, e8], [e8, e1, e8], [e8, e8, e8]]
    else:
        ncols = max(1, int(math.ceil(math.sqrt(tot))))
        flat = [e for e, m in units for _ in range(m)]
        grid = [flat[i:i + ncols] for i in range(0, len(flat), ncols)]
    dev = pnp_array("%s_PNP" % cell, grid, base=base, coll=coll)
    return [(dev, "XPNP", "n")]


RES_FLIP = {"lna_nc_r5": {"RS"}}
RES_HEAVY = {"lna_nc_r5": {"R1", "RS"}}  # rev.5b: R2 is 32x 2u/4.63u unit resistors (0.40 mA each -> standard pin fits cleanly beside RR/RF)


def group_res(cell, devs):
    rs = []
    for d in devs:
        if d["model"] != "ppolyf_u_1k":
            continue
        m = int(float(d["kv"].get("m", 1)))
        rs += [d] if m == 1 else [dict(d, name="%s_%d" % (d["name"], k)) for k in range(m)]
    byw = collections.defaultdict(list)
    for d in rs:
        byw[d["kv"]["r_width"]].append(d)
    out = []
    for W, lst in byw.items():
        chains = []
        byL = collections.defaultdict(list)
        for d in lst:
            byL[d["kv"]["r_length"]].append(d)
        for L, ds in byL.items():
            heavy_set = RES_HEAVY.get(cell, set())
            while len(ds) >= 2:
                a, b = ds[0], ds[1]; ds = ds[2:]
                pair = interleave([rchain(a["nets"][0], a["nets"][1], L), rchain(b["nets"][0], b["nets"][1], L)])
                if {a["name"].split("_")[0], b["name"].split("_")[0]} & heavy_set:
                    for ch in pair:
                        ch["heavy"] = True
                chains += pair
            for d in ds:
                a, b = d["nets"][0], d["nets"][1]
                if d["name"] in RES_FLIP.get(cell, ()):
                    a, b = b, a
                chains.append(rchain(a, b, L))
                if d["name"].split("_")[0] in heavy_set:
                    chains[-1]["heavy"] = True
        i = 0
        groups = []
        while i < len(chains):
            if chains[i].get("slots") and i + 1 < len(chains) and chains[i + 1].get("slots"):
                groups.append([chains[i], chains[i + 1]]); i += 2
            else:
                groups.append([chains[i]]); i += 1
        arrays, arr, cnt = [], [], 0
        for g in groups:
            n = sum(c["n"] for c in g)
            if arr and cnt + n > 24:
                arrays.append(arr); arr, cnt = [], 0
            arr.append(g); cnt += n
        if arr:
            arrays.append(arr)
        for ai, arr in enumerate(arrays):
            base = 0
            chs = []
            for g in arr:
                if len(g) == 2:
                    n = g[0]["n"]
                    g[0]["slots"] = [base + 2 * q for q in range(n)]
                    g[1]["slots"] = [base + 2 * q + 1 for q in range(n)]
                    base += 2 * n
                else:
                    g[0]["slots"] = list(range(base, base + g[0]["n"])); base += g[0]["n"]
                chs += g
            dev = res_array("%s_R%s_%d" % (cell, W.replace(".", "p"), ai), nm(W), chs)
            out.append((dev, "XR%s_%d" % (W.replace(".", "p"), ai), "r"))
    return out


def group_cap(cell, devs):
    out = []
    for d in devs:
        if d["model"] != "cap_mim_2f0_m4m5_noshield":
            continue
        kv = d["kv"]
        f = merge_factor(cell, d["name"])
        if f is not None:
            parts = cap_parts("%s_%s" % (cell, d["name"]), d["nets"][0], d["nets"][1], kv["c_width"], kv["c_length"],
                              int(kv.get("m", 1)), f)
            for i, dev in enumerate(parts):
                out.append((dev, "X" + d["name"] + ("" if len(parts) == 1 else "_%d" % i), "c"))
            continue
        dev = cap("%s_%s" % (cell, d["name"]), d["nets"][0], d["nets"][1], kv["c_width"], kv["c_length"],
                  int(kv.get("m", 1)))
        out.append((dev, "X" + d["name"], "c"))
    return out


_built = {}

# Slot 0p5x1 (72-pad COB frame): the 8 north pads are on a 138 um pitch (bond pads at x = 485 + 138 k).
# One pad block (gf180mcu_gnss_io__afe_n, chip x = 447.5 .. 1488.5), west -> east:
#   REFIN | AFCOUT | VDDV | VSS | [break] COB VDD pad (cut off, no macro pin) [break] | VDDA | RF | VSS
#   (REFIN, AFCOUT: ESD to VDDV; RF: ESD to VDDA)
# 2026-11-29: VDDV and the VSS next to it swapped (was VSS | VDDV | VSS | VDDA).  On the wafer.space run-2 0p5x1 COB
# mezzanine (pad ring U102) the north pads are an_5 an_4 an_3 GND VDD_IO_1 an_2 an_1 an_0 (west -> east): the pad at
# x = 899 um is wired to GND and the one at 1037 um to a supply rail.  The COB supply rails are not used (user, 2026-11-29):
# 899 um is VSS, the pad at 1037 um is cut off the ring, and VDDV moved to 761 um (a signal position of the COB board).
# VDDA is where it was in the 0p5x0p5 macro (301 um from the macro's LNA edge: power_mesh2 is tuned for it, the LNA
# takes 25 mA), VDDV 69 um further west, the VSS pads at 25 / 439 / 715 um.  RF has VSS on one side, VDDA on the other.
# The macro is placed FN (mirrored in x); its east edge in the chip is MACRO_X + MACRO_W - 4.5 um for any built
# width (the placement in macros_gnss_r5_0p5x1.yaml follows from the built width): 1476.5 um.
# (slot 0p5x0p5 values, 104 um pitch: backup_pre_0p5x1_20261128/scripts_layout_0p5x1/auto_r5.py)
MACRO_X = 459.5
MACRO_W = 1021.5
PAD_X = 447.5          # west edge of the pad block
PAD_PITCH = 138.0
_PWR = [(1.36, 10.86), (13.76, 24.01), (25.61, 35.86), (39.14, 49.39), (50.99, 61.24), (64.14, 73.64)]
_PAD_M2 = {
    "VDDV": [(2 * PAD_PITCH + a, 2 * PAD_PITCH + b) for a, b in _PWR],
    "VDD": [(5 * PAD_PITCH + a, 5 * PAD_PITCH + b) for a, b in _PWR],
    # the east VSS pad overhangs the macro edge: its first four fingers only
    "VSS": [(o * PAD_PITCH + a, o * PAD_PITCH + b) for o in (3,) for a, b in _PWR]
           + [(7 * PAD_PITCH + a, 7 * PAD_PITCH + b) for a, b in _PWR[:4]],
    "RFIN": [(6 * PAD_PITCH + 15.34, 6 * PAD_PITCH + 59.66)],
}
# signal pins (chip x of the centre): REFIN and AFCOUT under their pads, VCTRL (monitor, pad on the west side)
# in the filler gap between the REFIN and AFCOUT pads
_SIG = [("REFIN", PAD_X + 37.5), ("AFCOUT", PAD_X + PAD_PITCH + 37.5), ("VCTRL", PAD_X + 106.5)]


def _mx(a, b):
    return int(round((MACRO_X + MACRO_W - b) * 1000)), int(round((MACRO_X + MACRO_W - a) * 1000))


EDGE_PINS = {
    "gnss_afe_analog_r5": [(net,) + _mx(PAD_X + a, PAD_X + b) for net, segs in _PAD_M2.items() for a, b in segs]
                          + [(net,) + _mx(c - 5, c + 5) for net, c in _SIG]
}

# Deep N-Well (DNWELL) triple-well isolated blocks -> {cell: vdd_net}
DNWELL_CELLS = {
    "lna_nc_r5": "VDD",
    "rf_gm": "VDD",
    "pmix_iq": "VDD",         # P2-3: triple-well isolation for 25% passive sub-harmonic mixer
    "tia_if": "VDD",
    "vco_maneatis4": "VDD",   # VDD port inside vco_maneatis4 connects to VDDV at macro top
    "refbuf_r5": "VDD",       # P2-3: triple-well isolation for 16.368 MHz differential reference buffer (VDDV)
    "if_complex_r5": "VDD",
}

RING2_CELLS = {}  # DNWELL triple-well supersedes RING2 on sensitive blocks

# High-current / RF nets: multiple parallel tracks + via arrays (110 C EM <= 1.0 mA/um)
NET_WIDTHS = {
    "lna_nc_r5": {"RFIN": 3, "op_i": 3, "on_i": 3, "OUTP": 3, "OUTN": 3, "g2": 2, "vb1": 2, "vb2": 2},
    "rf_gm": {"INP": 3, "INN": 3, "OUTP": 3, "OUTN": 3, "op_i": 3, "on_i": 3, "gnp": 2, "gnn": 2, "gpp": 2, "gpn": 2},
    "pmix_iq": {"RFP": 2, "RFN": 2, "IFIP": 2, "IFIN": 2, "IFQP": 2, "IFQN": 2},
    "tia_if": {"INP": 2, "INN": 2, "OUTP": 2, "OUTN": 2, "t1": 2},
    "maneatis_cell": {"OUTP": 2, "OUTN": 2, "t": 3},
    "vco_replica": {"vrep": 2, "t": 3},
    "vco_maneatis4": {"vbn": 2, "S1_t": 3, "S2_t": 3, "S3_t": 3, "S4_t": 3,
                      "P0": 2, "P1": 2, "P2": 2, "P3": 2, "P4": 2, "P5": 2, "P6": 2, "P7": 2},
    "pll_core_r5": {"VBP": 2},
    "loop_filter_r5": {"VC": 2},
    "vga_r5": {"OUTP": 2, "OUTN": 2, "t": 2},
    "vga_fix_r5": {"OUTP": 2, "OUTN": 2, "t": 2},
    "gnss_afe_analog_r5": {"RFIN": 4, "lna_p": 3, "lna_n": 3, "gm_p": 3, "gm_n": 3},
}

NONECK = {
    "lna_nc_r5": {"RFIN", "op_i", "OUTP", "OUTN"},  # rev.5b: on_i keeps 3-track trunk and necks cleanly at each 0.40 mA unit R2 pin
    "maneatis_cell": {"t"},
    "vco_replica": {"t"},
    "vco_maneatis4": {"S1_t", "S2_t", "S3_t", "S4_t"},
}
NECK_OK = {}

# Symmetric 8-phase LO port ordering (N on VCO, S on pmix_iq)
_LOPH = ("P0", "P4", "P1", "P5", "P2", "P6", "P3", "P7")
PORT_SIDES = {
    "maneatis_cell": {"INP": "W", "INN": "W", "OUTP": "E", "OUTN": "E", "VBP": "S", "VBN": "S", "B0N": "S", "B1N": "S"},
    "lo_diff2se": {"IP": "S", "IN": "S", "VBN": "S", "OP": "N", "ON": "N", "CKO": "S"},
    "vco_maneatis4": dict({p: "N" for p in _LOPH}, VBP="S", IREF="S", B0="S", B1="S", CK_DIV="S"),
    "pmix_iq": dict({p: "S" for p in _LOPH}, RFP="W", RFN="W", IFIP="E", IFIN="E", IFQP="E", IFQN="E"),
    "lna_nc_r5": {"RFIN": "N", "IREF": "S", "OUTP": "E", "OUTN": "E"},
    "rf_gm": {"INP": "W", "INN": "W", "IREF": "S", "OUTP": "E", "OUTN": "E"},
    "tia_if": {"INP": "W", "INN": "W", "IREF": "S", "VCM": "S", "OUTP": "E", "OUTN": "E"},
    "cbpf_biquad1": {"INIP": "N", "ININ": "N", "INQP": "N", "INQN": "N",
                     "OUTIP": "E", "OUTIN": "E", "OUTQP": "E", "OUTQN": "E", "VTN": "S", "VCM": "S"},
    "cbpf_biquad2": {"INIP": "W", "ININ": "W", "INQP": "W", "INQN": "W",
                     "OUTIP": "S", "OUTIN": "S", "OUTQP": "S", "OUTQN": "S", "VTN": "S", "VCM": "S"},
    "if_complex_r5": dict({n: "N" for n in ("INIP", "ININ", "INQP", "INQN")},
                          **{n: "S" for n in ("OUTIP", "OUTIN", "OUTQP", "OUTQN",
                                              "G1A", "G1B", "G2A", "G2B", "G3A", "G3B", "IREF_VGA", "VTN")}),
    "test_r5": dict({n: "N" for n in ("TIP", "TIN", "TQP", "TQN", "VIP", "VIN", "VQP", "VQN", "LIP", "LIN", "LQP", "LQN",
                                      "A0", "A1", "A2", "A3", "TA0", "TA1", "TA2", "AM0", "AM1", "AM2", "AM3", "IREF", "IREF_AM", "VBT")},
                    **{n: "S" for n in ("PIP", "PIN", "PQP", "PQN", "AMO")}, BI="E", BQ="E"),
    # test pins for the bond pads: the macro is placed FN, so its west edge faces the east pads of the chip.
    # AMUX / VBGT / IBIAS -> east pads (macro W), ATI / ATQ -> west pads (macro E); FBT / REFT and the selects: south (core)
    "gnss_afe_analog_r5": {"RFIN": "N", "VCTRL": "N", "AFCOUT": "N", "REFIN": "N",
                           "AMUX": "W", "VBGT": "W", "IBIAS": "W", "ATI": "E", "ATQ": "E"},
}
PORT_ORDER = {
    "vco_maneatis4": list(_LOPH),
    "pmix_iq": list(_LOPH),
    "gnss_afe_analog_r5": ["RFIN", "VCTRL", "AFCOUT", "REFIN"],
}

# probe pads (80 um, 100 um pitch) in the bottom row of the macro.  The macro is placed FN (mirrored in x), so the list
# is east -> west on the chip: seen on the chip, west -> east, the row is VSS | I+ | I- | Q+ | Q- | AMUX | VBGT
# (probe card: left end pad = VSS).
PROBE_PADS = {"gnss_afe_analog_r5": ["VBGT", "AMUX", "pp_qn", "pp_qp", "pp_in", "pp_ip", "VSS"]}
TOP_RAILS = {"gnss_afe_analog_r5": ("VDDV", "VSS")}
ROW_VDD = {"gnss_afe_analog_r5": {3: "VDDV"}}
CENTER_ROWS = {"vco_maneatis4", "maneatis_cell"}
FLOOR_GAP = {
    "vco_maneatis4": 2000, "if_complex_r5": 4500, "gnss_afe_analog_r5": 1200,
    "gm_unit_r5": 1200, "gm_sub_r5": 1200, "gm_unit_nc_r5": 1200, "gm_sub_nc_r5": 1200, "cbpf_biquad1": 1600, "cbpf_biquad2": 1600,
    "pll_core_r5": 1800, "vga_chain_r5": 2000, "sa_comp_r5": 1200,
    "rf_gm": 3000, "pmix_iq": 2500, "tia_if": 1000, "cp_r5": 1400, "decap": 1500, "bgr_bias": 1200, "r2r_buf": 1400,
    "inv_dig": 1200, "inv_lo2": 1200, "cdm_clamp": 2000, "cdm_clamp_hf": 2000,
}
FLOOR_CHAN = {
    "vco_maneatis4": 2500, "if_complex_r5": 6000,
    "gnss_afe_analog_r5": [4000, 4000, 4000, 4000, 4000, 4000, 4000, 5600, 3600],
    "gm_unit_r5": 1400, "gm_sub_r5": 1400, "gm_unit_nc_r5": 1400, "gm_sub_nc_r5": 1400, "cbpf_biquad1": 3600, "cbpf_biquad2": 4800,
    "pll_core_r5": 2200, "vga_chain_r5": 2500, "sa_comp_r5": 1800,
    "rf_gm": 5500, "pmix_iq": 4500, "tia_if": 3000, "adc2b_r5": 2400, "cp_r5": 2400, "decap": 2000,
    "inv_dig": 1500, "inv_lo2": 1500, "cdm_clamp": 2000, "cdm_clamp_hf": 2000,
}
FLOOR_SIDE = {"maneatis_cell": 1400, "lo_diff2se": 1400, "gm_unit_r5": 1000, "gm_sub_r5": 1000, "gm_unit_nc_r5": 1000, "gm_sub_nc_r5": 1000, "if_complex_r5": 3500,
              "rf_gm": 4000, "pmix_iq": 5500, "sa_comp_r5": 1200, "tia_if": 1000,
              "inv_dig": 1000, "inv_lo2": 1000, "cdm_clamp": 1800, "cdm_clamp_hf": 1800}
FLOOR_MARGIN = {"if_complex_r5": 4500, "gnss_afe_analog_r5": 4500,
                "gm_unit_r5": 2000, "gm_sub_r5": 2000, "gm_unit_nc_r5": 2000, "gm_sub_nc_r5": 2000, "cdm_clamp": 2200, "cdm_clamp_hf": 2200, "sa_comp_r5": 1800,
                "inv_dig": 1600, "inv_lo2": 1600, "tia_if": 2400, "cp_r5": 2500, "adc2b_r5": 3500,
                "r2r_buf": 2500, "cbpf_biquad1": 3200, "cbpf_biquad2": 3200}
ROUTE_OPTS = {
    "if_complex_r5": dict(log=lambda s: print(s, flush=True), patience=6, max_exp=3000000, hweight=2.5),
    "vga_chain_r5": dict(patience=5, max_exp=3000000, hweight=2.5),
    "cbpf_biquad1": dict(patience=5, max_exp=3000000, hweight=2.5),
    "cbpf_biquad2": dict(patience=5, max_exp=3000000, hweight=2.5),
    "pll_core_r5": dict(patience=5, max_exp=3000000, hweight=2.5),
    "tia_if": dict(patience=4, max_exp=2000000, hweight=2.5),
}

# Bidirectional aggressor <-> victim separation rules
_PLLDIG = ("FS", "FB", "REFCK", "REFCK_O", "LO_CK", "up", "upb", "dn", "dnb")
_MIXOUT = ("mix_ip", "mix_in", "mix_qp", "mix_qn", "tia_ip", "tia_in", "tia_qp", "tia_qn")
_IFOUT = ("aip", "ain", "aqp", "aqn")
_TOPCK = ("fs", "fsb", "CLKOUT", "ck_div", "REFIN", "refck", "refck_a", "fb")
_LOW = ("p0", "p1", "p2", "p3", "p4", "p5", "p6", "p7")

SEP = {
    "pll_core_r5": dict({a: (("VBP", "vcp", "IREF"), 3, 3.0) for a in _PLLDIG},
                        **{a: (_PLLDIG, 3, 3.0) for a in ("VBP", "vcp", "IREF")}),
    "gnss_afe_analog_r5": {},
}
def _sep_pair(cell, grp_a, grp_b, tracks=3, cost=3.0):
    d = SEP.setdefault(cell, {})
    for a in grp_a:
        old = d.get(a, ((), tracks, cost))
        d[a] = (tuple(dict.fromkeys(old[0] + tuple(grp_b))), max(old[1], tracks), max(old[2], cost))
    for b in grp_b:
        old = d.get(b, ((), tracks, cost))
        d[b] = (tuple(dict.fromkeys(old[0] + tuple(grp_a))), max(old[1], tracks), max(old[2], cost))

# 2026-11-30: fb (now routed to the test block) added to the clocks; vcm_gm (2.5 pF node behind 22 kohm: clock coupling
# shifts the tuning voltage), the bias lines of the IF path and the test taps added to the victims
_sep_pair("gnss_afe_analog_r5", _TOPCK, _MIXOUT + _IFOUT + ("vbp", "AFCOUT", "vtn", "vmon", "VCTRL", "vcm_gm", "vcm_bg", "i_cbpf", "i_tiai", "i_tiaq", "i_vm", "i_cp", "i_vco"))
_sep_pair("gnss_afe_analog_r5", ("vbp", "VCTRL", "AFCOUT"), _LOW + _MIXOUT + _IFOUT)
_sep_pair("gnss_afe_analog_r5", _MIXOUT, _IFOUT)
_sep_pair("gnss_afe_analog_r5", ("aip", "ain"), ("aqp", "aqn"))
_sep_pair("gnss_afe_analog_r5", ("mix_ip", "mix_in", "tia_ip", "tia_in"), ("mix_qp", "mix_qn", "tia_qp", "tia_qn"))
# P1-2: Separate analog bias / monitor wires from quiet control & VCO current mirrors
_sep_pair("gnss_afe_analog_r5", ("i_win",), ("vmon", "VCTRL"))
_sep_pair("gnss_afe_analog_r5", ("i_gm",), ("i_vco",))
# 2026-12-11 rev.5b: separate DC bias distribution lines (especially i_rb, i_gm) from TIA & VGA differential IF outputs
_sep_pair("gnss_afe_analog_r5", ("i_rb", "i_gm", "i_lna", "i_aux", "i_ai", "i_aq", "i_vga"), _MIXOUT + _IFOUT)

# Flatten leaf logic gates inside parent blocks (saves massive rail/spine overhead)
FLAT_CELLS = {
    "inv_dig", "inv_lo1", "inv_lo2", "inv_lo2n", "inv_lo3p", "inv_ck", "inv_dac", "inv_dac2", "inv_dac4",
    "nand2", "nand3", "nor2", "dff_r", "dff_st_r5", "div2_r5", "div3_r5",
}
FLAT_PARENTS = {
    "pfd_r5", "div48_r5", "cp_r5", "afc_dac_r5", "adc2b_r5", "sa_comp_r5",
    "vc_win_r5", "refbuf_r5", "gm_master_r5", "vco_maneatis4", "lo_diff2se",
    "pll_core_r5", "vga_chain_r5",
}
FLAT_IN = {
    "maneatis_cell": ("vco_maneatis4",),
    "vga_r5": ("vga_chain_r5",),
    "vga_fix_r5": ("vga_chain_r5",),
}

FLOOR = {
    # test block (2026-11-30): the eight TIA / VGA taps and the DC mux buffer in one row, everything else above
    "test_r5": [
        ["XTIP", "XTIN", "XTQP", "XTQN", "XVIP", "XVIN", "XVQP", "XVQN", "XAB", "XCBT", "XNO", "XNA"],
        ["XMTIP_MTIN_MTQP_MTQN_MNB", "XMPB_MCIP_MCQP", "XMN_LOC", "XMGN", "XMGP", "XMGD", "XMFIP", "XMFQP",
         "XR10u_0", "XR1u_0", "XR1u_1", "XR1u_2", "XMAN0", "XMAP0", "XMAN1", "XMAP1", "XMAN2", "XMAP2", "XMAN3", "XMAP3",
         "XI0", "XI2", "XIA", "XIM0", "XIM1", "XIM2", "XIM3"],
    ],
    "if_pre_r5": [
        ["XCC1", "XCC2", "XCPBV", "XMN_LOC_MTR", "XMPR", "XR1u_0", "XP1", "XP2"],
    ],
    "gm_unit_nc_r5": [
        ["XMT1_MT2", "XMDEG1", "XMDEG2", "XM1", "XM2"],
        ["XMP1_MP2"],
    ],
    "gm_sub_nc_r5": [
        ["XMT1", "XMT2", "XM1", "XM2", "XMDEG1A", "XMDEG1B", "XMDEG1C", "XMDEG1D", "XMDEG2A", "XMDEG2B"],
        ["XMP1", "XMP2", "XMDEG2C", "XMDEG2D"],
    ],
    # Vertical 4-row VDDA decap (~115x175 um, 38.4 pF -> slots right into Row 1 beside ADCs/BGR/AFC, saving an entire row!)
    "decap": [["XMD0"], ["XMD1"], ["XMD2"], ["XMD3"]],
    # Vertical 2-row VDDV decap (~113x92 um -> frees +106 um width in Row 4 for refbuf DNWELL + VCO P1-1!)
    "decap_vco": [["XMD0"], ["XMD1"], ["XMD2"], ["XMD3"]],    # 4 rows (~113 x 177 um, 38 pF) since 2026-11-29 (was 2)
    # Compact 2-row gm_unit_r5 & 3-row gm_sub_r5 (4-series matched W=1u/L=2u MDEG1A..D / MDEG2A..D)
    "gm_unit_r5": [
        ["XMT1_MT2_MCT1_MCT2", "XMDEG1", "XMDEG2", "XM1", "XM2"],
        ["XMP1_MP2_MPCML", "XMC1A", "XMC2A", "XMC1B", "XMC2B"],
    ],
    "gm_sub_r5": [
        ["XMT1", "XMT2", "XM1", "XM2", "XMDEG1A", "XMDEG1B", "XMDEG1C", "XMDEG1D", "XMDEG2A", "XMDEG2B"],
        ["XMP1", "XMP2", "XMPCML", "XMCT1", "XMCT2", "XMDEG2C", "XMDEG2D", "XMC1A", "XMC2A", "XMC1B", "XMC2B"],
    ],
    # Compact 2-row r2r_buf (~115x64 um -> BOTH narrow for Row 4 AND short for cp_r5/pll_core_r5!)
    "r2r_buf": [
        ["XMP1_MP2", "XMPL1_MPL2", "XMN1_MN2", "XMNL1_MNL2"],
        ["XCOUT", "XMN_LOC_MN_P1_MNT", "XMP_LOC_MPT"],
    ],
    # Compact 4-row PMOS-input tia_if (rev.5b: all 5 PMOS bias mirrors L=1u 8u/finger merged into one common-centroid strip!)
    "tia_if": [
        ["XMN_LOC_MN_P1", "XM2R_N", "XMC1A_MC1B", "XMNC1A_MNC1B", "XMC2A_MC2B", "XMNC2A_MNC2B",
         "XCC_CM1", 2000, "XCC_P", 2000, "XCC_N"],
        ["XMP_LOC_MT1_M2R_P_MC1T_MC2T", "XM1P_M1N"],
        ["XCLEAD1", 2000, "XCLEAD2", "XML1P_ML1N", "XM2P_M2N", "XMP2P_MP2N_MPCML", "XR1u_0"],
        ["XCBP_P", "XCF_P", "XR4u_0", "XCF_N", "XCBP_N"],
    ],
    # Compact 1-row loop_filter_r5 (~445x110 um -> enables 2-row pll_core_r5 ~660x235 um!)
    "loop_filter_r5": [
        ["XC1_0", "XC1_1", "XC2", "XC3", "XR1u_0", "XR2u_0"],
    ],
    # Compact 3-row adc2b_r5 (~270x162 um -> saves ~60 um in Row 1!)
    "adc2b_r5": [
        ["XCS", "XCH", "XCL"],
        ["XCC1", "XCC2", "XCT1", "XCT2", "XCT3"],
        ["XR1u_0", "XR2u_0", "XMN_LOC", "XM_MN1", "XM_MN2", "XM_MP1", "XM_MP2"],
    ],
    # Noise-cancelling LNA (rev.5b: XCOP/XCON stacked on East edge -> zero OUTP/OUTN crossing; M2 directly above R2 banks!)
    "lna_nc_r5": [
        ["XMN_LOC_MN_P1_MNR_MFS", "XMP_LOC_MP1", "XM1R", "XM2R", "XMF"],
        ["XCB1", 2000, "XCB2", 2000, "XCC"],
        ["XMOT", "XMOA", "XMOB", "XMOP1", "XMOP2", "XR2u_0", "XR2u_1"],
        ["XM2", 4000, "XR1u_0", 4000, "XCON"],
        ["XCC2", 4000, "XM1", 4000, "XR10u_0", 4000, "XCOP"],
    ],
    # RF Gm: strict left-to-right RF signal flow (rev.5b: 12.5 uA 4u/2u nf=2 CMFB OTA for >62 deg true total-loop PM)
    "rf_gm": [
        ["XMN_LOC_MN_R1", "XMCMT", "XMP_R1_MP_NR", "XMN_NR", "XR1u_0"],
        ["XMCM1_MCM2", "XMPCM1_MPCM2", "XMN_P_MN_N", "XMP_P_MP_N"],
        ["XCBN", "XCN_P", "XCP_P", "XCMIXP", "XCM_P"],
        ["XCN_N", "XCP_N", "XCMIXN", "XCM_N"],
    ],
    # Compact 5-row bgr_bias (rev.5b: 2-row W=64u nf=8 PMOS cascode mirrors + RVCM/RVBG etch dummies XR2u_0..2)
    "bgr_bias": [
        ["XMP1_MP2_MOT_MP_S2_MP_MON_MPV1_MPV2_MPD_0", "XMN_CB", "XMP_CB"],
        ["XMP1C", "XMP2C", "XMPV1C", "XMPV2C", "XMPDC_0", "XMPDC_1", "XMPDC_2", "XMPDC_3", "XR2u_2"],
        ["XMPDC_4", "XMPDC_5", "XMPDC_6", "XMPDC_7", "XMN_S2", "XMN_MON", "XMSN_SU", "XMSU", "XMO1_MO2"],
        ["XMSP_SU", "XMOL1_MOL2", "XR2u_1"],
        ["XCC_BG", "XCVCM", "XPNP", "XR2u_0"],
    ],
    # Passive 25% sub-harmonic I/Q mixer: 4 matched rows (IP, QN, IN, QP), West RF -> East IF (+ DNWELL tie decap on row 5)
    "pmix_iq": [
        ["XMS_IP_PA0_MS_IP_PA1", "XMS_IP_NA0_MS_IP_NA1", "XMS_IP_PB0", "XMS_IP_PB1", "XMS_IP_NB0", "XMS_IP_NB1"],
        ["XMS_QN_PA0_MS_QN_PA1", "XMS_QN_NA0_MS_QN_NA1", "XMS_QN_PB0", "XMS_QN_PB1", "XMS_QN_NB0", "XMS_QN_NB1"],
        ["XMS_IN_PA0_MS_IN_PA1", "XMS_IN_NA0_MS_IN_NA1", "XMS_IN_PB0", "XMS_IN_PB1", "XMS_IN_NB0", "XMS_IN_NB1"],
        ["XMS_QP_PA0_MS_QP_PA1", "XMS_QP_NA0_MS_QP_NA1", "XMS_QP_PB0", "XMS_QP_PB1", "XMS_QP_NB0", "XMS_QP_NB1"],
        ["XM_DNW_CAP"],
    ],
    # Symmetrical 4-row StrongARM + preamp + matched 2-inv buffers + NAND SR comparator (rev.5b: <1 mV hyst, zero crossover!)
    "sa_comp_r5": [
        ["XMP1_MP2", "XMPT", "XMP3_MP4", "XM1", "XMT", "XM2", "XR1u_0"],
        ["XM11", "XM9", "XM7", "XM5", 2000, "XM6", "XM8", "XM10", "XM12"],
        ["XBN2_MN", "XBN2_MP", "XBN1_MN", "XBN1_MP", 2000, "XBP1_MP", "XBP1_MN", "XBP2_MP", "XBP2_MN"],
        ["XS1_MN1", "XS1_MN2", "XS1_MP1", "XS1_MP2", 2000, "XS2_MP2", "XS2_MP1", "XS2_MN2", "XS2_MN1"],
    ],
    # Compact 4-row mirror-symmetric 50%-duty cross-coupled LO buffer (~68 x 78 um -> compact VCO!)
    "lo_diff2se": [
        ["XM1A_M1B", "XMT1_MT2", "XM2A_M2B"],
        ["XMP1A_MP1B", "XIP1N", "XIP1P", "XIN1P", "XIN1N", "XMP2A_MP2B"],
        ["XCKP_MN", "XCKP_MP", "XXX1N", "XXX1P", "XXX3N", "XXX3P", "XXX4P", "XXX4N", "XXX2P", "XXX2N", "XCKN_MP", "XCKN_MN"],
        ["XIP2_MN", "XIP2_MP", "XIP3_MN", "XIP3_MP", 4000, "XIN3_MP", "XIN3_MN", "XIN2_MP", "XIN2_MN"],
    ],
    # VCO: ultra-compact 2x2 quad ring (~415x257 um -> fits Row 4 <= 960 um & height <= 258 um, short DC switch wires!)
    "vco_maneatis4": [
        ["XCB0", "XCB1", "XIB0_MN", "XIB0_MP", "XIB1_MN", "XIB1_MP", "XREP", "XR1u_0", "XCDC"],
        ["XS4_MP_DC0A", "XS4_MP_DC0B", "XS4_MN_DC0A", "XS4_MN_DC0B", "XS4_MP_DC1A", "XS4_MP_DC1B", "XS4_MN_DC1A", "XS4_MN_DC1B",
         "XS4_MTAIL", "XS4_SWB0", "XS4_SWB1", "XS4_CB0A", "XS4_CB0B", "XS4_CB1A", "XS4_CB1B",
         "XS4_MP1B", "XS4_MP2B", "XS4_MP1D_S4_MP2D", "XS4_MN1_S4_MN2", 4000,
         "XS3_MN1_S3_MN2", "XS3_MP1D_S3_MP2D", "XS3_MP2B", "XS3_MP1B",
         "XS3_CB1B", "XS3_CB1A", "XS3_CB0B", "XS3_CB0A", "XS3_SWB1", "XS3_SWB0", "XS3_MTAIL",
         "XS3_MN_DC1B", "XS3_MN_DC1A", "XS3_MP_DC1B", "XS3_MP_DC1A", "XS3_MN_DC0B", "XS3_MN_DC0A", "XS3_MP_DC0B", "XS3_MP_DC0A"],
        ["XS1_MP_DC0A", "XS1_MP_DC0B", "XS1_MN_DC0A", "XS1_MN_DC0B", "XS1_MP_DC1A", "XS1_MP_DC1B", "XS1_MN_DC1A", "XS1_MN_DC1B",
         "XS1_MTAIL", "XS1_SWB0", "XS1_SWB1", "XS1_CB0A", "XS1_CB0B", "XS1_CB1A", "XS1_CB1B",
         "XS1_MP1B", "XS1_MP2B", "XS1_MP1D_S1_MP2D", "XS1_MN1_S1_MN2", 4000,
         "XS2_MN1_S2_MN2", "XS2_MP1D_S2_MP2D", "XS2_MP2B", "XS2_MP1B",
         "XS2_CB1B", "XS2_CB1A", "XS2_CB0B", "XS2_CB0A", "XS2_SWB1", "XS2_SWB0", "XS2_MTAIL",
         "XS2_MN_DC1B", "XS2_MN_DC1A", "XS2_MP_DC1B", "XS2_MP_DC1A", "XS2_MN_DC0B", "XS2_MN_DC0A", "XS2_MP_DC0B", "XS2_MP_DC0A"],
        ["XB1", "XB2", "XB3", "XB4"],
        ["XDT_P0_MN", "XDT_P0_MP", "XDT_P4_MN", "XDT_P4_MP", "XDT_P1_MN", "XDT_P1_MP", "XDT_P5_MN", "XDT_P5_MP",
         "XDT_P2_MN", "XDT_P2_MP", "XDT_P6_MN", "XDT_P6_MP", "XDT_P3_MN", "XDT_P3_MP", "XDT_P7_MN", "XDT_P7_MP"],
    ],
    # Compact 3-row cp_r5 (~242x145 um including XBUF -> keeps pll_core_r5 <= 685x275 um!)
    "cp_r5": [
        ["XBUF", "XCVD", "XMP_LOC_MP_BUF_MPC_MPC2"],
        ["XMN_LOC_MN_P1_MNC_MNC2", "XMPCC", "XMPCC2", "XMP_LOCC", "XMP_NC", "XMN_LOCC", "XMN_P1C", "XMNCC", "XMNCC2"],
        ["XMN_WS", "XMN_SU", "XMN_PC", "XMP_WS", "XMPS_MPD", "XMPS2_MPD2", "XMPE2", "XMNE2", "XMP_DUM", "XMNS", "XMN_DUM",
         "XMND", "XMNS2", "XMND2", "XUD_MN", "XUD_MP", "XHI_MN", "XHI_MP"],
    ],
    # Complex BPF biquads: compact 4-row matched I/Q floorplan (~475 x 210 um, gaps around MIM caps for clean M2/M3)
    "cbpf_biquad1": [
        ["XG1_I", "XG2_I", "XG3_I", "XG4_I", "XS1_QI_0"],
        ["XG1_Q", "XG2_Q", "XG3_Q", "XG4_Q", "XS1_IQ_0"],
        ["XS1_QI_1", "XS1_IQ_1", "XS1_QI_2", "XS1_IQ_2", "XS2_QI_0", "XS2_IQ_0"],
        ["XC1P_I", "XC1N_I", "XC1A_I", "XC1B_I", "XC2P_I", "XC2N_I", "XC2A_I", "XC2B_I", 5000,
         "XC1P_Q", "XC1N_Q", "XC1A_Q", "XC1B_Q", "XC2P_Q", "XC2N_Q", "XC2A_Q", "XC2B_Q", 5000, "XCPBL", "XMBT", "XMBC", "XMBP"],
    ],
    "cbpf_biquad2": [
        ["XG1_I", "XG2_I", "XG3_I", "XG4_I", "XS1_QI_0", "XS2_QI_1"],
        ["XG1_Q", "XG2_Q", "XG3_Q", "XG4_Q", "XS1_IQ_0", "XS2_IQ_1"],
        ["XSS1_QI_0", "XS2_QI_0", "XS2_IQ_0", "XSS1_IQ_0", "XCPBL", "XMBT", "XMBC", "XMBP"],
        ["XC1P_I", "XC1N_I", "XC1A_I", "XC1B_I", "XC2P_I", "XC2N_I", "XC2A_I", "XC2B_I", 5000,
         "XC1P_Q", "XC1N_Q", "XC1A_Q", "XC1B_Q", "XC2P_Q", "XC2N_Q", "XC2A_Q", "XC2B_Q"],
    ],
    # Complex IF: VGA chains on bottom, mirrors+resistors+AC caps in middle (mirrors on left keep x=110..150 clear of MIM!), CBPF on top
    "if_complex_r5": [
        ["XVGA_I", "XMV_LOC_MV_P1", "XMP_V0_MP_PI_MP_PQ_MP_VI_MP_VQ", "XVGA_Q"],
        # slot 0p5x1: BF1 above BF2 (the two side by side were 1063 um wide, the macro is 1005 um); the height is free
        [420000, "XBF2"],
        ["XBF1", "XCAC1_I", "XCAC2_I", "XR1u_1", "XCVCM", "XR1u_0", "XR1u_2", "XCAC1_Q", "XCAC2_Q"],
        ["XPRE_I", "XPRE_Q"],
    ],
    # PLL core: compact 2-row (~690 x 266 um); XDIV on left of Row 0 directly above XCL + XLB1/2 on left of Row 1 (<15 um LO_CK wire!)
    "pll_core_r5": [
        ["XDIV", "XPFD", "XCP"],
        ["XCL", "XLB1_MN", "XLB1_MP", "XLB2_MN", "XLB2_MP", "XCR", "XRO1_MN", "XRO1_MP", "XRO2_MN", "XRO2_MP", "XLF"],
    ],
    # Top-level analog macro: ALL 46 units explicitly placed in 6 compact rows (fits <= 1022.4 x 1500.5 um!)
    # Row 4 is VDDV (ROW_VDD={4: "VDDV"}): ONLY VDDV-domain blocks sit in Row 4!
    "gnss_afe_analog_r5": [
        # bottom row: the small top-level devices with the CDM clamps of the control inputs right above their pins on
        # the south edge (2026-11-30: below the test rows, otherwise 300 um of unprotected wire: antenna ANT.16)
        ["XMAUX_N_MAUX_P", "XMPAUX0_MPAUX_RB_MPAUX_VM_MPAUX_WN_MPAUX_",
         "XMTIA_N_MTIA_P", "XMPTIA0_MPTIA_I_MPTIA_Q", "XR1u_0", "XCGM_V",
         "XC_IG1A", "XC_IG1B", "XC_IG2A", "XC_IG2B", "XC_IG3A", "XC_IG3B",
         "XC_AFC0", "XC_AFC1", "XC_AFC2", "XC_AFC3", "XC_AFC4", "XC_AFC5", "XC_AFC6", "XC_AFC7",
         "XC_ICP2", "XC_BWK", "XC_BWN", "XC_VCHI", "XC_VCLO", "XVH1", "XVH2", "XVL1", "XVL2"],
        # antenna diodes of the clamped control nets (2026-11-30): a row of their own, the bottom row is full
        ["XDA_IG1A", "XDA_IG1B", "XDA_IG2A", "XDA_IG2B", "XDA_IG3A", "XDA_IG3B",
         "XDA_AFC0", "XDA_AFC1", "XDA_AFC2", "XDA_AFC3", "XDA_AFC4", "XDA_AFC5", "XDA_AFC6", "XDA_AFC7",
         "XDA_ICP2", "XDA_BWK", "XDA_BWN",
         "XDA_TA0", "XDA_TA1", "XDA_TA2", "XDA_AM0", "XDA_AM1", "XDA_AM2", "XDA_AM3"],
        # test row (2026-11-30): probe pads + test block
        ["XPP_VBGT", "XPP_AMUX", "XPP_pp_qn", "XPP_pp_qp", "XPP_pp_in", "XPP_pp_ip", "XPP_VSS",
         "XC_TA0", "XC_TA1", "XC_TA2", "XC_AM0", "XC_AM1", "XC_AM2", "XC_AM3", "XFB1", "XRF1", "XDAFB", "XDARF"],
        ["XTEST", "XCKO1", "XCKO2"],      # the CLKOUT inverters moved here: the row above grew with the test mirrors and resistors
        ["XBGR", "XADI", "XADQ", "XAFC", "XDEC"],
        ["XIF"],
        ["XPLL", "XGM"],
        ["XWIN", "XVCO", "XRB", "XVMON", "XDECV"],
        ["XLNA", "XRFGM", "XPMIX", "XTIA_I", "XTIA_Q"],
    ],
}

ROW_VDD = {"gnss_afe_analog_r5": {7: "VDDV"}}      # 7 since the two test rows and the diode row were added below (was 4)

ROW_OVH = 14000
SIDE_OVH = 22000
SHAPE_W = {
    "gm_unit_r5": 120000,
    "gm_sub_r5": 120000,
    "lna_nc_r5": 180000,
    "rf_gm": 180000,
    "tia_if": 248000,
    "vco_replica": 185000,
    "pfd_r5": 120000,
    "cp_r5": 235000,
    "afc_dac_r5": 115000,
    "adc2b_r5": 270000,
    "bgr_bias": 175000,
    "r2r_buf": 95000,
    "refbuf_r5": 115000,
    "gm_master_r5": 245000,
    "loop_filter_r5": 450000,
    "pll_core_r5": 700000,
    "div48_r5": 242000,
    "decap": 500000,
    "decap_vco": 240000,
    "cbpf_biquad1": 465000,
    "cbpf_biquad2": 465000,
    "vga_chain_r5": 435000,
}
ROW_WIDTH = {}
REUSE = set(os.environ.get("REUSE", "").split(",")) - {""}


def shelf_pack(allit, gap=4000, width=None):
    its = sorted(allit, key=lambda it: -(it[0].outline[3] - it[0].outline[1]))
    wd = lambda it: it[0].outline[2] - it[0].outline[0]
    ht = lambda it: it[0].outline[3] - it[0].outline[1]
    wmax = max(wd(it) for it in its)
    tot = sum(wd(it) * ht(it) for it in its)
    best = None
    for f in ([None] if width else [0.6 + 0.15 * k for k in range(14)]):
        W = max(wmax, width or int(math.sqrt(tot) * f))
        rows = []
        for it in its:
            for r in rows:
                if r[1] + gap + wd(it) <= W:
                    r[0].append(it); r[1] += gap + wd(it)
                    break
            else:
                rows.append([[it], wd(it)])
        w = max(r[1] for r in rows) + SIDE_OVH
        h = sum(max(ht(i) for i in r[0]) + ROW_OVH for r in rows) + 12000
        a = w * h * (1.15 if max(w, h) > 3 * min(w, h) else 1.0)
        if best is None or a < best[0]:
            best = (a, rows)
    return [[(it[0], it[1], "N", it[3]) for it in r[0]] for r in best[1]][::-1]


def flatten(devs, cells, parent=None):
    out = []
    for d in devs:
        if (d["model"] in FLAT_CELLS or parent in FLAT_IN.get(d["model"], ())) and d["model"] in cells:
            ports = cells[d["model"]][0].split()[2:]
            m = dict(zip(ports, d["nets"]))
            _, _, sdevs, _ = parse(d["model"])
            for sd in flatten(sdevs, cells):
                nd = dict(sd)
                nd["name"] = d["name"] + "_" + sd["name"]
                nd["nets"] = [m.get(n, d["name"] + "_" + n) for n in sd["nets"]]
                out.append(nd)
        else:
            out.append(d)
    return out


def build(cell, widths=None, verbose=True):
    if cell in _built:
        return _built[cell]
    ports, dirs, devs, cells = parse(cell)
    if cell in FLAT_PARENTS:
        devs = flatten(devs, cells, cell)
    items = []
    items += group_cap(cell, devs)
    import devices
    devices.RING2 = RING2_CELLS.get(cell)
    items += group_mos(cell, devs)
    devices.RING2 = None
    items += group_diodes(cell, devs)
    items += group_pnps(cell, devs)
    items += group_res(cell, devs)
    for net in PROBE_PADS.get(cell, []):
        items.append((devices.probe_pad("%s_pp_%s" % (cell, net), net), "XPP_" + net, "c"))
    subs = []
    for d in devs:
        if d["model"] in cells:
            if d["model"] in REUSE and os.path.exists(os.path.join(MAGDIR, d["model"] + ".mag")):
                import magload
                sm = magload.load(d["model"], MAGDIR)
            else:
                sm = build(d["model"], verbose=verbose)
            sp = cells[d["model"]][0].split()[2:]
            subs.append((sm, "X" + d["name"], "s", dict(zip(sp, d["nets"]))))
    pb = collections.Counter(d["nets"][3] for d in devs if d["model"] == "pfet_03v3")
    vdd = "VDD" if "VDD" in ports else (pb.most_common(1)[0][0] if pb else None)
    vss = "VSS" if "VSS" in ports else None
    sup_skip = {n for n in (vdd, vss) if n} | set(TOP_RAILS.get(cell, ())) | set(ROW_VDD.get(cell, {}).values())
    side = {"ipin": "W", "opin": "E", "iopin": "N"}
    if cell in PORT_SIDES:
        sides = PORT_SIDES[cell]
        plist = [(p, sides.get(p, "S")) for p in ports if p not in sup_skip]
        order = {p: k for k, p in enumerate(PORT_ORDER.get(cell, []))}
        plist.sort(key=lambda t: order.get(t[0], 999))
        m = Module(cell, plist)
    else:
        m = Module(cell, [(p, side.get(dirs.get(p, "iopin"), "N")) for p in ports if p not in sup_skip])
    def area(dv):
        b = dv.outline
        return (b[2] - b[0]) * (b[3] - b[1])
    allit = [(it[0], it[1], it[2], it[3] if len(it) > 3 else None) for it in items + subs]
    if os.environ.get("AUTO_NAMES"):
        print("UNITS", cell, " ".join("%s:%dx%d" % (it[1], (it[0].outline[2] - it[0].outline[0]) // 1000,
                                                    (it[0].outline[3] - it[0].outline[1]) // 1000) for it in allit))
        raise SystemExit
    rows = []
    if cell in FLOOR:
        byinst = {it[1]: (it[0], it[1], "N", it[3]) for it in allit}
        blank = lambda i: isinstance(i, (int, float))
        rows = [[i if blank(i) else byinst[i] for i in row if blank(i) or i in byinst] for row in FLOOR[cell]]
        rows = [r for r in rows if r]
        placed_keys = {i for row in FLOOR[cell] for i in row if not blank(i)}
        left = [v for k, v in byinst.items() if k not in placed_keys]
        if left:
            rows.insert(0, left)
    if PACK and not rows:
        rows = shelf_pack(allit, width=SHAPE_W.get(cell))
    if not rows:
        tot = sum(area(it[0]) for it in allit)
        wmax = max(it[0].outline[2] - it[0].outline[0] for it in allit)
        target = max(wmax, ROW_WIDTH.get(cell, int(math.sqrt(tot * 2.0))))
        for kind in ("c", "n", "r", "p", "s"):
            cur, w = [], 0
            for dv, inst, k, nmap in allit:
                if k != kind:
                    continue
                dw = dv.outline[2] - dv.outline[0]
                if cur and w + dw > target:
                    rows.append(cur); cur, w = [], 0
                cur.append((dv, inst, "N", nmap)); w += dw + 4000
            if cur:
                rows.append(cur)
    pb = collections.Counter(d["nets"][3] for d in devs if d["model"] == "pfet_03v3")
    vdd = "VDD" if "VDD" in ports else (pb.most_common(1)[0][0] if pb else None)
    vss = "VSS" if "VSS" in ports else None
    m.floor(rows, vdd=vdd, vss=vss, top_rails=TOP_RAILS.get(cell, ()), center=cell in CENTER_ROWS,
            row_vdd=ROW_VDD.get(cell), gap=FLOOR_GAP.get(cell, 4000),
            **({"chan": FLOOR_CHAN[cell]} if cell in FLOOR_CHAN else {}),
            side=FLOOR_SIDE.get(cell, 2000))
    if cell in SEP:
        m.rt_sep = SEP[cell]
    for a, v in ROUTE_OPTS.get(cell, {}).items():
        setattr(m, "rt_" + a, v)
    wd = {"VDD": 2, "VSS": 2, "VDDV": 2}
    wd.update(NET_WIDTHS.get(cell, {}))
    wd.update(widths or {})
    m.strict = set(NET_WIDTHS.get(cell, {}))
    m.noneck = NONECK.get(cell, set())
    m.neck_ok = NECK_OK.get(cell, {})
    m.edge_pins = EDGE_PINS.get(cell, [])
    m.keep_south_track = cell == "gnss_afe_analog_r5"      # 2026-11-30: no wires below the south pin row
    if cell == "gnss_afe_analog_r5":
        m.rt_no_m4_suffix = "_c"      # clamp outputs (xxx_c): metal2 / metal3 only, see router.route_net
    ok = m.route(margin=FLOOR_MARGIN.get(cell, 6000), widths=wd, verbose=verbose)
    m.route_ok = ok
    # Apply Deep N-Well (DNWELL) triple-well island after routing (clear of all internal metal/vias)
    if cell in DNWELL_CELLS:
        wrap_dnwell(m, vdd_net=DNWELL_CELLS[cell])
    _built[cell] = m
    return m
