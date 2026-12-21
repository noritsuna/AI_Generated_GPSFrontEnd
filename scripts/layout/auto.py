"""Automatic module layout from the schematic netlist.

Device grouping (layout techniques):
  * MOS with the same model / L / finger width / gate / source / bulk  -> one common-centroid
    array (current mirrors, tail sources), drain strips interleaved symmetrically.
  * Two MOS with the same model / L / finger width / fingers / source / bulk but different
    gates -> common-centroid differential pair (gates strapped top / bottom).
  * Resistors of one width -> one array of unit segments; equal-value resistors interleaved.
  * Each MIM capacitor -> unit-cell array.
  * Sub-circuits -> sub-modules (built once, reused).
"""
import math, re, collections, os
from module import Module
from lib import mos, cc_multi, rchain, interleave, cap, nm, UM, seg
from devices import res_array, mos_rows
import lvs
# quarter-slot compaction (shelf packing, flattened small logic, quarter floorplan); PACK=0: 0p5x1 layout
PACK = os.environ.get("PACK", "1") == "1"
MAGDIR = os.path.join(lvs.PROJ, "layout", "mag")

MOS = ("nfet_03v3", "pfet_03v3")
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
            elif cur and t[0] in ("*.ipin", "*.opin", "*.iopin"):
                _dirs[cur][t[1]] = t[0][2:]
    return _cells, _dirs


def parse(cell):
    cells, dirs = netlist()
    lines = cells[cell]
    ports = lines[0].split()[2:]
    devs = []
    for l in lines[1:]:
        t = lvs.clean(l).split()
        if not t or t[0][0] not in "Xx":
            continue
        pos = [w for w in t[1:] if "=" not in w]
        kv = dict(w.split("=", 1) for w in t[1:] if "=" in w)
        model = pos[-1]; nets = pos[:-1]
        devs.append(dict(name=t[0][1:], model=model, nets=nets, kv=kv))
    return ports, dirs.get(cell, {}), devs, cells


def _mos_info(d):
    kv = d["kv"]
    W = nm(kv["W"]); nf = int(kv.get("nf", 1)); m = int(kv.get("m", 1))
    return dict(dn=d["nets"][0], g=d["nets"][1], s=d["nets"][2], b=d["nets"][3],
                typ="n" if d["model"] == "nfet_03v3" else "p", L=kv["L"], Wf=W // nf, F=nf * m,
                name=d["name"], W=W, nf=nf, m=m)


# devices that must stay single (placed next to the node they load, not matched as a group)
NOGROUP = {"vco_core": {"MK%d" % k for k in range(1, 5)} | {"MKD%d" % k for k in range(1, 5)}}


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
            nmn = "%s_%s_%s" % (cell, a["name"], b["name"])
            h = a["F"] // 2
            from lib import cc_seq
            sq = cc_seq(h, h)
            strips = [a["s"]]; gates = []
            for q in sq:
                dv = a if q == "A" else b
                strips += [dv["dn"], a["s"]]
                gates += [dv["g"], dv["g"]]
            dev = mos_rows(nmn, k[0], nm(k[1]), k[2], [dict(strips=strips, gates=gates, top=a["g"], bot=b["g"])], k[5])
            out.append((dev, "X%s_%s" % (a["name"], b["name"]), k[0]))
            used.update((a["name"], b["name"]))
    # 3. the rest
    used -= NOGROUP.get(cell, set())
    for i in infos:
        if i["name"] in used:
            continue
        dev = mos("%s_%s" % (cell, i["name"]), i["typ"], i["L"], "%gu" % (i["W"] / 1000.0),
                  i["nf"], i["m"], i["dn"], i["g"], i["s"], i["b"])
        out.append((dev, "X" + i["name"], i["typ"]))
    return out


# resistors drawn upside down (first net on the top pad) / with heavy (two-row) heads: see em_fix.py
RES_FLIP = {"lna_nc": {"RS"}}
RES_HEAVY = {"lna_nc": {"R2"}, "mixer_iq": {"RL1I", "RL2I", "RL1Q", "RL2Q"},
             "vga": {"RL1", "RL2"}, "vga_fix": {"RL1", "RL2"}}
# v2 gain stages: load resistors 2 x (2 units in parallel), up to 0.54 mA per unit
_V2VGA = ("vgab", "vgac", "vgab_fix", "vgac_fix")
for _c in _V2VGA:
    RES_HEAVY[_c] = {"RL%d%s_%d" % (i, ab, k) for i in (1, 2) for ab in "AB" for k in (0, 1)}


def group_res(cell, devs):
    rs = []
    for d in devs:
        if d["model"] != "ppolyf_u_1k":
            continue
        m = int(float(d["kv"].get("m", 1)))        # m > 1: that many unit resistors in parallel
        rs += [d] if m == 1 else [dict(d, name="%s_%d" % (d["name"], k)) for k in range(m)]
    byw = collections.defaultdict(list)
    for d in rs:
        byw[d["kv"]["r_width"]].append(d)
    out = []
    for W, lst in byw.items():
        chains = []
        done = set()
        byL = collections.defaultdict(list)
        for d in lst:
            byL[d["kv"]["r_length"]].append(d)
        for L, ds in byL.items():
            while len(ds) >= 2:
                a, b = ds[0], ds[1]; ds = ds[2:]
                pair = interleave([rchain(a["nets"][0], a["nets"][1], L), rchain(b["nets"][0], b["nets"][1], L)])
                if {a["name"], b["name"]} & RES_HEAVY.get(cell, set()):
                    for ch in pair:
                        ch["heavy"] = True
                chains += pair
            for d in ds:
                a, b = d["nets"][0], d["nets"][1]
                if d["name"] in RES_FLIP.get(cell, ()):
                    a, b = b, a
                chains.append(rchain(a, b, L))
                if d["name"] in RES_HEAVY.get(cell, ()):
                    chains[-1]["heavy"] = True
        # renumber slots so interleaved groups follow each other; split long arrays
        arrays, cur, nseg = [], [], 0
        for ch in chains:
            cur.append(ch); nseg += ch["n"]
        k = 0
        # keep interleaved pairs together
        i = 0
        groups = []
        while i < len(chains):
            if chains[i].get("slots") and i + 1 < len(chains) and chains[i + 1].get("slots"):
                groups.append([chains[i], chains[i + 1]]); i += 2
            else:
                groups.append([chains[i]]); i += 1
        arr, cnt = [], 0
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
        from lib import merge_factor, cap_parts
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
# analog macro placement in the chip (chip/librelane/macros/macros_gnss.yaml) and the core-side
# M2 pins of the north pads above it: the macro gets M2 landing pins right under them for straight
# chip-level straps.  The pad frame is the fixed 56-pad frame of the wafer.space template (104 um
# pitch on the north side), and the macro is placed mirrored in x (FN), so that the LNA (west end
# of the floorplan) sits under the analog pad block at the east end of the north side.
MACRO_X = 459.4                         # v2: right edge kept at 1481.8 (v1: 452.0 + 1029.8), so the pad pins stay where they were
MACRO_W = 1022.4                        # outline width (v1: 1029.8)
PAD_X = 930.5                           # analog pad block gf180mcu_gnss_io__afe_rf (FS)
_PWR = [(1.36, 10.86), (13.76, 24.01), (25.61, 35.86), (39.14, 49.39), (50.99, 61.24), (64.14, 73.64)]
# block: VDDV(0) | VSS(104) VDDA(208) VSS(312) RF(416) VSS(520), 75 um cells on the 104 um pitch
_PAD_M2 = {
    "VDD": [(208 + a, 208 + b) for a, b in _PWR],
    "VSS": [(o + a, o + b) for o in (104, 312, 520) for a, b in _PWR],
    "RFIN": [(416 + 15.34, 416 + 59.66)],
    # VCO supply pad (its own ring section)
    "VDDV": list(_PWR),
}
# analog pads (asig_5p0, FS; core pins: 2.54 um fingers at +15.34 ... +59.66 um), 10 um landing
# pins (chip x): REFIN at x = 410.5 (the pad overhangs the macro's west edge: pin on its east
# fingers), AFCOUT at 514.5, VCTRL at 826.5
_SIG = [("REFIN", 460.5), ("AFCOUT", 514.5 + 42.5), ("VCTRL", 826.5 + 42.5)]
def _mx(a, b):
    """chip x range -> dx range from the left outline edge of the (mirrored) macro, nm"""
    return int(round((MACRO_X + MACRO_W - b) * 1000)), int(round((MACRO_X + MACRO_W - a) * 1000))
EDGE_PINS = {"gnss_afe_analog": [(net,) + _mx(PAD_X + a, PAD_X + b) for net, segs in _PAD_M2.items() for a, b in segs] +
             [(net,) + _mx(c - 5, c + 5) for net, c in _SIG]}
# NMOS devices of these cells get a double guard ring (outer n-well ring to the given net)
RING2_CELLS = {"lna_nc": "VDD"}
# high-current nets routed at full width everywhere, with via arrays at the pins (em_fix.py)
NONECK = {"mixer_iq": {"tI", "tQ", "xpI", "xnI", "xpQ", "xnQ", "IFIP", "IFIN", "IFQP", "IFQN"}
                       | {"m%s%s%s" % (x, ab, ch) for x in "pn" for ab in "ab" for ch in "IQ"},
          "vco_ring4": {"VR", "nb1", "nb0"},
          "vga": {"OUTP", "OUTN", "s1", "s2"}, "vga_fix": {"OUTP", "OUTN", "s1", "s2"}, "divbuf": {"b"}}
NONECK.update({_c: {"OUTP", "OUTN", "l1", "l2", "s1", "s2"} for _c in _V2VGA})
# ... except next to the pins of these instances (name prefixes), which carry no DC current on that net
# (vgac: s1 / s2 reach the degeneration resistors and the gain switches with one track; with a neck at the pair or the tail
# all of the tail current, up to 2.2 mA, went through a single via - em_net.py, layout/em/vgac.v2.log)
NECK_OK = {_c: {"s1": ("XR1u", "XMS"), "s2": ("XR1u", "XMS")} for _c in ("vgac", "vgac_fix")}

# RF / low-impedance nets routed with several parallel tracks (k x k footprint)
NET_WIDTHS = {
    "lna_nc": {"RFIN": 3, "OUTP": 3, "OUTN": 3, "op_i": 2, "on_i": 2, "g2": 3, "vb1": 3, "vb2": 2, "s1r": 2},
    # 0.3-0.5 mA DC per net: 2 x 2 vias instead of a single one (electromigration margin)
    "vga": {"OUTP": 2, "OUTN": 2, "s1": 2, "s2": 2},
    "vga_fix": {"OUTP": 2, "OUTN": 2, "s1": 2, "s2": 2},
    "divbuf": {"b": 2},
    "mixer_iq": dict({"RFP": 3, "RFN": 3, "xpI": 3, "xnI": 3, "xpQ": 3, "xnQ": 3, "tI": 4, "tQ": 4,
                      "IFIP": 2, "IFIN": 2, "IFQP": 2, "IFQN": 2},
                     **{"m%s%s%s" % (x, ab, ch): 2 for x in "pn" for ab in "ab" for ch in "IQ"}),
    # ring supply: ~15 mA from the mirror (bottom) to the core (top); 2 tracks dropped 0.4 V (SS PEX)
    "vco_ring4": {"VR": 5, "nb1": 4, "nb0": 3},
    # CP output -> loop filter: the CP current pulses dropped ~0.4 kohm of 1-track wiring (PEX)
    "pll_core": {"vcp": 3},
    "loop_filter": {"VC": 3},
    "gnss_afe_analog": {"RFIN": 4, "rfp": 3, "rfn": 3},
}
# v2 gain stages (constant-gm x R tails): up to 1.23 mA (vgab) / 2.15 mA (vgac) per side at slow MOS, low resistance, 85 C;
# through the load resistors up to 1.07 mA.  3 x 3 vias: 5.2 mA at 85 C, 2.5 mA at 110 C
NET_WIDTHS.update({_c: {"OUTP": 2, "OUTN": 2, "s1": 2, "s2": 2, "l1": 2, "l2": 2} for _c in _V2VGA})
# v2d: vgac / vgac_fix (first and last stage, 14 pair units, 1/gm ~ 15 ohm per side): the source nets s1 / s2 and the outputs lost
# 0.1-0.16 dB of gain each to wire resistance (IF chain PEX -1.85 dB, 1.3 dB of it wire resistance; scripts/v2/ifiq_ac.py with
# one net's resistors scaled at a time)
# if_iq top level: first gain stage -> filter input resistors (about 40 ohm of 1-track wire in series with them: -0.16 dB per side)
NET_WIDTHS["if_iq"] = {n: 4 for n in ("a1ip", "a1in", "a1qp", "a1qn")}
# (vgac, with the gain switches on s1 / s2, did not route with 3 tracks on s1 / s2 or on the outputs, also not with a wider row gap)
NET_WIDTHS["vgac_fix"] = {"OUTP": 2, "OUTN": 2, "s1": 3, "s2": 3, "l1": 2, "l2": 2}
# v2 CBPF op-amps (flattened into cbpf_a/b/c): the output stage carries 0.57 mA at TT between MP3/MP4 and M3/M4 (the op-amp
# output nets Y..), the tail 0.44 mA (AI_t / AQ_t).  With one track that was a single via at 98 % of the 85 C limit and
# 1.9 mA/um in a 0.3 um wire (em_net.py, layout/em/cbpf_a.v2b.log); the bias goes up to +30 % at slow / hot.  2 tracks,
# 2 x 2 vias, no neck except at the resistors and capacitors (no DC there)
_CBPF = ("cbpf_a", "cbpf_b", "cbpf_c")
_CBY = ("YIP", "YIN", "YQP", "YQN")
NET_WIDTHS.update({_c: dict({n: 2 for n in _CBY}, AI_t=2, AQ_t=2) for _c in _CBPF})
NONECK.update({_c: set(_CBY) | {"AI_t", "AQ_t"} for _c in _CBPF})
NECK_OK.update({_c: {n: ("XR", "XC", "XAI_R", "XAI_C", "XAQ_R", "XAQ_C") for n in _CBY} for _c in _CBPF})
# finished sub-modules read back from layout/mag instead of being rebuilt
REUSE = set(os.environ.get("REUSE", "").split(",")) - {""}

# analog top macro: port sides / order (north = towards the analog pads, west -> east
# in the pad order RF, VCTRL, AFCOUT, REFIN) and a hand floorplan (rows bottom -> top)
_LOV = ("L1P", "L1N", "L4P", "L4N", "L2P", "L2N", "L3P", "L3N")     # VCO core column order
PORT_SIDES = {"vco_ring4": dict({n: "N" for n in _LOV}, VCTRL="S", B0="S", B1="S", NB="S", CK="S", VR="E"),
              # the mixer sits right above the VCO: LO phases enter from the south in the same order
              "mixer_iq": dict({n: "S" for n in _LOV}, RFP="W", RFN="W", NB="W",
                               IFIP="E", IFIN="E", IFQP="E", IFQN="E"),
              "vco_core": {"kh": "S", "p1": "S", "n1": "S", "kl": "S", "p2": "S", "n2": "S",
                            "p4": "N", "n4": "N", "p3": "N", "n3": "N"},
              # inputs on top (first stages, mixer side), outputs at the bottom (last stages, ADC side)
              "if_iq": dict({n: "N" for n in ("INIP", "ININ", "INQP", "INQN")}, **{n: "S" for n in ("OUTIP", "OUTIN", "OUTQP", "OUTQN")}),
              "gnss_afe_analog": {"RFIN": "N", "VCTRL": "N", "AFCOUT": "N", "REFIN": "N"}}
PORT_ORDER = {"vco_ring4": list(_LOV), "mixer_iq": list(_LOV),
              "vco_core": ["kh", "p1", "n1", "kl", "p2", "n2", "p4", "n4", "p3", "n3"],
              "gnss_afe_analog": ["RFIN", "VCTRL", "AFCOUT", "REFIN"]}
TOP_RAILS = {"gnss_afe_analog": ("VDDV", "VSS")}   # top edge (upwards): VDD, VDDV, VSS rails for the pad straps
# rows on their own supply: the VCO (VDDV pin, separate low-noise supply: pushing ~45 MHz/V)
# and the reference buffer (its threshold moves with the supply: REFCK edge jitter)
ROW_VDD = {"gnss_afe_analog": {4: "VDDV"}}
# row wrap width (nm) instead of sqrt(2 x area): pll_core shares a top row with afc_dac inside the
# 1052 um core; the 4 pF C3 tipped the default wrap to 861 um wide
ROW_WIDTH = {} if os.environ.get("PACK", "1") == "1" else {
             "pll_core": 600000,
             # VDD decap: one cap per row, a tall column right of the AFC DAC
             "decap": 115000}
CENTER_ROWS = {"vco_ring4", "vco_core"}
FLOOR_GAP = {"vco_core": 5600}     # int, or a per-row list
FLOOR_GAP.update({_c: 4000 for _c in _V2VGA})
FLOOR_GAP["if_iq"] = 2000          # filter stage row: 3 stages + bias within the 991 um of the v1 IF area
FLOOR_CHAN = {}
FLOOR_SIDE = {}                    # clearance spine <-> devices (nm)                    # per-row routing channel above each row (nm)
ROUTE_OPTS = {}                    # cell -> Router settings (log, patience, max_exp)
# clock nets kept away from the mixer IF outputs (aggressor -> (victims, tracks, cost per step)):
# fs ran next to mqn for ~1 mm (48.5 fF, 16.368 MHz into the Q channel)
_MIXOUT = ("mip", "min", "mqp", "mqn")
_PLLDIG = ("FS", "FB", "REFCK", "refck_i", "ck", "up", "upb", "dn", "dnb")
# and the Q mixer outputs off the I ones (mqn ran beside mip: 38.6 fF I/Q crosstalk after the pll_core resize)
_TOPCK = ("fs", "fsb", "CLKOUT", "ckr", "REFIN", "refck")
# vctrl both ways (the cost only sees nets routed before the aggressor): fs ran 4.2 fF beside it
SEP = {"gnss_afe_analog": dict({a: (_MIXOUT + ("vctrl",), 3, 3.0) for a in _TOPCK},
                               **{a: (("mip", "min", "vctrl"), 3, 3.0) for a in ("mqp", "mqn")},
                               vctrl=(_TOPCK + _MIXOUT, 3, 3.0)),
       # VCO tuning pin (behind the 1 kohm tap of the loop filter): FS / FB / REFCK coupled ~14 fF
       # into it, a kick every half reference period (-22 dBc reference spur, PEX)
       # (both ways: the cost only sees nets routed before, so FB routed first still ran beside it, 14.9 fF)
       # LO (VCO clock into divbuf) too: in the compact quarter layout REFCK ran beside it (1.4 fF,
       # -23 dBc reference spur at FF in the closed-loop PEX); both ways
       # NB / PB (CP and VCO bias, into vco_ring4): FS ran beside NB for 22 fF, a fref-rate kick on the
       # ring current (-29 dBc at the LO fundamental, FF PEX) that VCTRL does not show; both ways
       "pll_core": dict({a: (("VCTRL", "LO", "NB", "PB"), 3, 3.0) for a in _PLLDIG},
                        **{a: (_PLLDIG, 3, 3.0) for a in ("VCTRL", "LO", "NB", "PB")})}     # device spacing in a row: room for the 10-pin ring nets
# refck (refbuf in the VCO row -> pll_core) ran beside AFCOUT down the east side (32 fF, 16 MHz
# square wave onto the TCXO tuning pin); both ways
SEP["gnss_afe_analog"]["refck"] = (_MIXOUT + ("vctrl", "AFCOUT", "pb", "nb"), 3, 3.0)
# quarter floorplan: refck (VCO row -> PLL row) ran beside the bias line pb (4.6 fF), and vctrl
# beside the LO phase wires (up to 1.8 fF) -- keep them apart, both ways
_LOW = ("l1p", "l1n", "l2p", "l2n", "l3p", "l3n", "l4p", "l4n")
SEP["gnss_afe_analog"]["vctrl"] = (SEP["gnss_afe_analog"]["vctrl"][0] + _LOW, 3, 3.0)
for _n in ("pb", "nb"):
    SEP["gnss_afe_analog"][_n] = (("refck", "fs", "fsb", "CLKOUT", "REFIN"), 3, 3.0)
for _n in _LOW:
    SEP["gnss_afe_analog"].setdefault(_n, (("vctrl",), 3, 3.0))
SEP["gnss_afe_analog"]["AFCOUT"] = (("refck", "REFIN", "fs", "fsb", "CLKOUT"), 3, 3.0)
# quarter floorplan: the mixer outputs (IF chain inputs) ran beside the IF chain outputs (mip <-> aip
# 17.6 fF, mip <-> aqn 10 fF): a path from the 60 dB IF output back to its own / the other chain's
# input (loop gain about -1 to -6 dB). Also the bias lines nb / pb beside them (up to 29 fF). Both ways.
_IFOUT = ("aip", "ain", "aqp", "aqn")


# mixer_iq (v2d): the LO gate lines (gl..) kept away from the nodes between the lower and the upper switches (m..).  A coupling
# from the lower-switch LO into such a node is commutated by the upper switches straight to DC: about 6 mV at the mixer output
# per fF of imbalance between the P and N side (the Q half had +3.9 mV with an ideal LO, 0.2 mV without these couplings;
# scripts/layout/mix_leak.py)
_MIXGL = tuple("gl%d%s" % (k, p) for k in (1, 2, 3, 4) for p in "pn")
_MIXM = tuple("m%s%s%s" % (x, ab, ch) for x in "pn" for ab in "ab" for ch in "IQ")
SEP["mixer_iq"] = dict({n: (_MIXGL, 6, 10.0) for n in _MIXM}, **{n: (_MIXM, 6, 10.0) for n in _MIXGL})


def _sep_add(net, victims):
    old = SEP["gnss_afe_analog"].get(net, ((), 3, 3.0))
    SEP["gnss_afe_analog"][net] = (tuple(dict.fromkeys(old[0] + tuple(victims))), old[1], old[2])


# v2: strobes of the RC calibration (one edge per measurement) away from the mixer outputs and the VCO tuning line
for _n in ("CAL_CK", "CAL_EN", "CAL_OUT"):
    SEP["gnss_afe_analog"][_n] = (_MIXOUT + ("vctrl",), 3, 3.0)
for _n in _MIXOUT:
    _sep_add(_n, _IFOUT + ("nb", "pb"))
for _n in _IFOUT + ("nb", "pb"):
    _sep_add(_n, _MIXOUT)
# v2c: the IF outputs ran beside the bias line nb (aqp 11.1 fF, aip 5.2 fF; pb 1.2 fF): the IF output tone came back
# through the bias into the mixer outputs as an image (negative sequence 37 uV beside 87 uV wanted, macro_spice.py
# pex against pex_xnb / pex_xa). Both ways.
for _n in _IFOUT:
    _sep_add(_n, ("nb", "pb"))
for _n in ("nb", "pb"):
    _sep_add(_n, _IFOUT)
# and the I outputs off the Q outputs (after the rule above ain ran beside aqp: 4.1 -> 16.7 fF)
for _n in ("aip", "ain"):
    _sep_add(_n, ("aqp", "aqn"))
for _n in ("aqp", "aqn"):
    _sep_add(_n, ("aip", "ain"))
FLOOR = {
    # the clamp / threshold devices sit together next to the divider buffer (a clamp device alone at the far end of
    # the block row left an 870 um gate-only wire: KLayout antenna ANT.16)
    "pll_core": [["XDB", "XMCLP", "XMCLN", "XMTX", "XMTHI", "XMTLO", "XR2u_0"], ["XPFD", "XDIV", "XLF", "XCP"]],
    # ring core (auto fallback; cells.vco_core is the custom layout in use): stages in the folded order 1 4 2 3 (every hop spans <= 2 stage pitches),
    # NMOS row below / PMOS row above
    "vco_core": [["XMK1", "XMNa1_MNb1", "XMNc1", "XMNd1", "XMKD1", "XMK4", "XMNa4_MNb4", "XMNc4", "XMNd4", "XMKD4",
                  "XMK2", "XMNa2_MNb2", "XMNc2", "XMNd2", "XMKD2", "XMK3", "XMNa3_MNb3", "XMNc3", "XMNd3", "XMKD3"],
                 ["XMPa1_MPb1", "XMPc1", "XMPd1", "XMPa4_MPb4", "XMPc4", "XMPd4",
                  "XMPa2_MPb2", "XMPc2", "XMPd2", "XMPa3_MPb3", "XMPc3", "XMPd3"]],
    # quarter slot: 3 rows (the mirror row sets the width; the narrow rows above were mostly empty)
    "vco_ring4": [["XMPD_MPO_MPB0_MPB1", "XMSB0", "XMSB1", "XB0", "XB1"],
                  ["XSUA", "XSUB", "XSUAD1", "XSUBD1", "XSUAD4", "XSUBD4", "XSUAD3", "XSUBD3",
                   "XSUA1", "XSUA2", "XSUB1", "XSUB2"],
                  # core on top: the 8 phases leave straight north to the mixer above
                  ["XCVR", "XMVI", "XMMIN", "XR2u_0", "XR1u_0", "XCORE", "XCSUA", "XCSUB"]],
    # I/Q mixer, mirrored I | Q (shelf packing had put an I lower switch among the caps and a Q upper
    # quad among the trims: 2.4 dB / 4.5 deg I/Q imbalance with an ideal LO, PEX). LO coupling caps in
    # the bottom row under the south LO pins, switch row with the LO trims at both ends, Gm + tails,
    # then the bias / IF load caps
    # (the coupling caps sit right above their LO pins, which follow the VCO order 1 4 2 3 at a 46.9 um
    # pitch: in pin-number order L2 / L4 ran 150-180 um sideways, 75-90 ohm on two phases only)
    "mixer_iq": [[20000, "XCACL1P", 13000, "XCACL1N", 13000, "XCACL4P", 13000, "XCACL4N", 13000,
                  "XCACL2P", 13000, "XCACL2N", 13000, "XCACL3P", 13000, "XCACL3N"],
                 # v2d: I and Q mirrored about the tail devices.  Before, the Q transconductor sat 80-130 um from its lower
                 # switches (I: 0-50 um): xpQ / xnQ 36 fF against 20 fF, tQ 94 fF against 69 fF, and with them the LO leak of
                 # the Q half into the RF port was less than half that of the I half (output DC -13.9 / -5.6 mV, macro PEX)
                 ["XMCTL1P", "XMCTL1N", "XMCTL3P", "XMCTL3N",
                  # each lower pair between its two upper quads: both nodes between them (m.a / m.b) are one cell pitch long
                  "XMU1pI_MU2pI", "XMLApI_MLBpI", "XMU3pI_MU4pI", "XMU1nI_MU2nI", "XMLAnI_MLBnI", "XMU3nI_MU4nI",
                  5000, "XR4u_0", 5000,
                  "XMU3nQ_MU4nQ", "XMLAnQ_MLBnQ", "XMU1nQ_MU2nQ", "XMU3pQ_MU4pQ", "XMLApQ_MLBpQ", "XMU1pQ_MU2pQ",
                  "XMCTL4N", "XMCTL4P", "XMCTL2N", "XMCTL2P"],
                 # v2e: the tail unit now holds the replica (MTR) as well; the replica cascode MGR sits on the Q side with a
                 # blank of its width on the I side, so the Gm pairs stay mirrored about the tails
                 ["XR1u_0", 9000, "XMG1I_MG2I", "XMTR_MTI_MTQ", "XMG1Q_MG2Q", "XMGR", "XR1u_1"],
                 # v2e: amplifier of the replica tail bias (its own row, away from the LO and the switches)
                 ["XR1u_2", "XMPB", "XMPT", "XMO1_MO2", "XMON1_MON2", "XMNB"],
                 ["XCL1I", "XCL2I", "XCLOU", "XCBRF", "XCLOL", "XCL1Q", "XCL2Q", "XCRF"]],
    # StrongARM comparator, mirrored about the tail: x1 / on side (M4 M1, M11 M5, M9 M7, I2, S2) left,
    # x2 / op side right. The packed layout loaded op 1.3 fF more than on (10 %): +40 mV offset (PEX)
    "sa_comp": [["XM4", "XM1", "XMT", "XM2", "XM3"],
                ["XM11", "XM5", 5020, "XM6", "XM12"],
                ["XM9", "XM7", 5020, "XM8", "XM10"],
                ["XI2_MN", "XI2_MP", 5020, "XI1_MP", "XI1_MN"],
                ["XS2_MN1", "XS2_MN2", "XS2_MP1", "XS2_MP2", 5020, "XS1_MP2", "XS1_MP1", "XS1_MN2", "XS1_MN1"]],
    # LNA: output coupling caps right next to the M1/M2 drains and the east (output) ports
    # fixed-gain IF stage: two rows like the custom vga (caps + tail, then the small devices)
    "vga_fix": [["XCC1", "XCC2", "XMT1_MT2"],
                ["XM1", "XM2", "XR10p6u_0", "XR2u_0", "XR1u_1", "XR1u_0", "XCCM"]],
    "vmon_buf": [["XMT", "XM1_M2"], ["XMP1_MP2"]],
    "lna_nc": [["XCC2", "XCB1", "XCB2"],
               ["XM1", "XM2", "XM1R", "XM2R", "XCOP", "XCON"],
               ["XR10u_0", "XR1u_0", "XR30u_0", "XMP1_MP2"]],
    "gnss_afe_analog": [                       # bottom -> top, core width 1052 um
    ["XADI", "XADQ", "XCKO1", "XCKO2", "XBIAS"],
    ["XIFQ"],
    ["XIFI"],
    ["XPLL", "XAFC", "XDEC"],
    # VCO right below the mixer (blank = LNA width + gap): 8 short, equal LO phase wires;
    # the reference buffer (on VDDV like the VCO) right under the REFIN pin
    [228000, "XVCO", "XRB"],
    ["XLNA", "XMIX", "XR1u_0"],                # next to the RF pad
]}
if PACK:
    # quarter slot (0p5x0p5, core 1052 x 1647 um): the two IF chains side by side, the ADCs and the
    # small blocks in one row below them, the PLL (full width) above, then the VCO row (VDDV) and the
    # LNA / mixer / VDD decap row under the analog pads as before (mixer right above the VCO)
    FLOOR["gnss_afe_analog"] = [
        ["XADI", "XADQ", "XBIAS", "XAFC", "XCKO1", "XCKO2"],
        ["XIF"],
        ["XPLL"],
        # VCTRL monitor buffer on VDDV beside the reference buffer
        # v2: the VCTRL window comparators (VDDV like the monitor buffer) in the blank left of the VCO
        ["XWIN", 130800, "XVCO", "XRB", "XMON"],
        # v2: the RC calibration replica between the mixer and the (smaller) decap
        ["XLNA", "XMIX", "XR1u_0", "XCAL", "XDEC"],
    ]
    ROW_VDD["gnss_afe_analog"] = {3: "VDDV"}
    # v2 IF block in the area of the two v1 chains (991 x 593 um): last stages at the bottom (outputs to the ADCs below), the three
    # filter stages and the bias in the middle, first stages on top (inputs from the mixer; 238 um away from the 66 dB larger outputs)
    FLOOR["if_iq"] = [["XV5I", "XV4I", "XV3I", "XF_CCM", "XV4Q", "XV5Q"],
                      ["XF_S0", "XF_S1", "XF_S2", "XB"],
                      ["XV1I", "XV1Q", "XR1u_0", "XV2I", "XV2Q", "XV3Q"]]


# compact placement (quarter slot): mixed-kind shelf packing at the row width that gives the
# smallest module, instead of one kind (caps / nmos / res / pmos / subs) per row at sqrt(2 x area)
ROW_OVH = 14000          # per row: VSS rail + gaps + VDD rail + channel (module.floor)
SIDE_OVH = 22000         # spines + side clearance + routing margin


# row width (nm) for the shelf packing where the top floorplan needs a given shape
SHAPE_W = {"afc_dac": 50000, "vmon_buf": 50000, "if_chain": 500000, "adc2b": 330000, "pll_core": 966000, "div48": 112000, "mixer_iq": 400000, "decap": 340000, "loop_filter": 650000} if PACK else {}
if PACK:      # v2 gain stages: shapes that route and give rows of one height (about 150 um)
    SHAPE_W.update({"vgac": 190000, "vgac_fix": 190000, "vgab_fix": 170000, "cbpf_c": 250000, "bias_iq": 120000, "rc_cal": 150000, "decap": 130000})


def shelf_pack(allit, gap=4000, width=None):
    """First-fit decreasing height shelves; returns floor rows (dev, inst, 'N', netmap)."""
    its = sorted(allit, key=lambda it: -(it[0].outline[3] - it[0].outline[1]))
    wd = lambda it: it[0].outline[2] - it[0].outline[0]
    ht = lambda it: it[0].outline[3] - it[0].outline[1]
    wmax = max(wd(it) for it in its)
    tot = sum(wd(it) * ht(it) for it in its)
    best = None
    for f in ([None] if width else [0.6 + 0.15 * k for k in range(14)]):
        W = max(wmax, width or int(math.sqrt(tot) * f))
        rows = []                        # [items, used width]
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


# quarter slot: small logic gates inside these cells are expanded into their transistors (one
# module per gate costs rails, spines and routing margins: a 4-transistor NAND2 took 35 x 35 um)
# (div48: TSPC /2 /3 stages flattened too -- re-check the dividers at speed in the PLL PEX)
# sa_comp stays a module of its own (its gates expanded inside): expanded into adc2b, the three
# StrongARM latches packed into each other and the PEX thresholds moved by up to 150 mV (CLK and the
# neighbouring comparator coupled into one latch node only)
# cbank (v2) into the filter stages and the RC replica: a module per bank cost 12.5k um^2 for 2.9k um^2 of plates
FLAT_PARENTS = {"pfd", "div48", "afc_dac", "adc2b", "sa_comp", "cbpf_a", "cbpf_b", "cbpf_c", "rc_cal", "if_iq", "bias_iq"} if PACK else set()
FLAT_CELLS = {"dff_r", "nand2", "nand3", "nor2", "inv_dig", "div2", "div3", "tspc_dff", "inv_lo1", "inv_lo2",
              "inv_dac", "cbank", "opamp_fd"}
# the filter amplifiers too (opamp_fd: 5.5k um^2 of devices in a 17.4k um^2 module; only the filter stages hold them)
# the filter wrapper is expanded in if_iq (its three stages are placed there) and the two bias cells in bias_iq (one module)
FLAT_IN = {"cbpf": ("if_iq",), "bias_if": ("bias_iq",), "bias_vga": ("bias_iq",)} if PACK else {}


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
    items += group_res(cell, devs)
    subs = []
    import cells as custom
    for d in devs:
        if d["model"] in cells:
            if d["model"] in custom.BUILD:
                if d["model"] not in _built:
                    cm = custom.BUILD[d["model"]]()
                    import build as B
                    cm.strict = set(NET_WIDTHS.get(d["model"], {}))
                    cm.noneck = NONECK.get(d["model"], set())
                    cm.route_ok = cm.route(widths=B.WIDTHS.get(d["model"], {}), verbose=verbose)
                    _built[d["model"]] = cm
                sm = _built[d["model"]]
            elif d["model"] in REUSE and os.path.exists(os.path.join(MAGDIR, d["model"] + ".mag")):
                import magload
                sm = magload.load(d["model"], MAGDIR)
            else:
                sm = build(d["model"], verbose=verbose)
            sp = cells[d["model"]][0].split()[2:]
            subs.append((sm, "X" + d["name"], "s", dict(zip(sp, d["nets"]))))
    side = {"ipin": "W", "opin": "E", "iopin": "N"}
    if cell in PORT_SIDES:
        sides = PORT_SIDES[cell]
        plist = [(p, sides.get(p, "S")) for p in ports if p not in SUPPLY]
        order = {p: k for k, p in enumerate(PORT_ORDER.get(cell, []))}
        plist.sort(key=lambda t: order.get(t[0], 999))
        m = Module(cell, plist)
    else:
        m = Module(cell, [(p, side.get(dirs.get(p, "iopin"), "N")) for p in ports if p not in SUPPLY])
    # rows: caps | nmos | resistors | pmos | sub-modules, each wrapped to a target width
    def area(dv):
        b = dv.outline
        return (b[2] - b[0]) * (b[3] - b[1])
    allit = [(it[0], it[1], it[2], it[3] if len(it) > 3 else None) for it in items + subs]
    tot = sum(area(it[0]) for it in allit)
    wmax = max(it[0].outline[2] - it[0].outline[0] for it in allit)
    target = max(wmax, ROW_WIDTH.get(cell, int(math.sqrt(tot * 2.0))))
    rows = []
    if os.environ.get("AUTO_NAMES"):      # list the placed units (merged devices) of a cell with their sizes, then stop
        print("UNITS", cell, " ".join("%s:%dx%d" % (it[1], (it[0].outline[2] - it[0].outline[0]) // 1000, (it[0].outline[3] - it[0].outline[1]) // 1000) for it in allit)); raise SystemExit
    if cell in FLOOR:
        byinst = {it[1]: (it[0], it[1], "N", it[3]) for it in allit}
        # a number in a FLOOR row is a blank of that width (nm)
        blank = lambda i: isinstance(i, (int, float))
        rows = [[i if blank(i) else byinst[i] for i in row if blank(i) or i in byinst] for row in FLOOR[cell]]
        left = [v for k, v in byinst.items() if not any(k in row for row in FLOOR[cell])]
        if left:
            rows.insert(0, left)
    if PACK and cell not in FLOOR and cell not in ROW_WIDTH:
        rows = shelf_pack(allit, width=SHAPE_W.get(cell))
    for kind in (() if cell in FLOOR or rows else ("c", "n", "r", "p", "s")):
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
    # supply rails: VDD if the cell has it, else the PMOS bulk net (e.g. VR), else none
    pb = collections.Counter(d["nets"][3] for d in devs if d["model"] == "pfet_03v3")
    vdd = "VDD" if "VDD" in ports else (pb.most_common(1)[0][0] if pb else None)
    vss = "VSS" if "VSS" in ports else None
    import em_fix
    m.em_hook = em_fix.HOOK.get(cell)
    m.floor(rows, vdd=vdd, vss=vss, top_rails=TOP_RAILS.get(cell, ()), center=cell in CENTER_ROWS, row_vdd=ROW_VDD.get(cell),
            gap=FLOOR_GAP.get(cell, 4000), **({"chan": FLOOR_CHAN[cell]} if cell in FLOOR_CHAN else {}), side=FLOOR_SIDE.get(cell, 2000))
    if cell in SEP:
        m.rt_sep = SEP[cell]
    for a, v in ROUTE_OPTS.get(cell, {}).items():
        setattr(m, "rt_" + a, v)
    if ROUTE_OPTS.get(cell, {}).get("log"):
        ROUTE_OPTS[cell]["log"]("floor %s: rows %s" % (cell, " ".join("%.0f-%.0f" % (a / 1e3, b / 1e3) for a, b in m.row_spans)))
    wd = {"VDD": 2, "VSS": 2, "VR": 2}
    wd.update(NET_WIDTHS.get(cell, {}))
    wd.update(widths or {})
    m.strict = set(NET_WIDTHS.get(cell, {}))
    m.noneck = NONECK.get(cell, set())
    m.neck_ok = NECK_OK.get(cell, {})
    m.edge_pins = EDGE_PINS.get(cell, [])
    ok = m.route(widths=wd, verbose=verbose)
    m.route_ok = ok
    _built[cell] = m
    return m
