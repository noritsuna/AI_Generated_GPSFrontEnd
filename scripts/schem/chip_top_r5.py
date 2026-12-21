"""Whole-chip schematic of the rev.5 chip (slot 0p5x1): pad frame + digital core + analog macro, wire connected.

  chip_top_r5.png   pads, ring-break / supply fill cells, digital core (chip_core.sv) and the analog macro as one box
  chip_all_r5.png   the same with the analog macro opened: every top-level cell of gnss_afe_analog_r5 on the same sheet

Sources: doc/bonding_0p5x1.csv (72 pads, physical order), rev5_hybrid/chip/src/chip_top.sv, chip_core.sv and
rev5_hybrid/xschem/gnss_afe_analog_r5.sch.  The cells of the macro are drawn one by one by wired_r5.py.
usage: python3 scripts/schem/chip_top_r5.py   -> doc/sch_wired_r5/chip_top_r5.png/.svg, chip_all_r5.png/.svg
"""
import csv, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wired, wired_r5, chip_top as ct
mksym = ct.mksym
ROOT = wired.ROOT
wired.SUPPLY_POS |= {"DVDD_S"}; wired.SUPPLY_NEG |= {"DVSS_S"}; wired.SUPPLY |= {"DVDD_S", "DVSS_S"}

GAIN = ["IG1A", "IG1B", "IG2A", "IG2B", "IG3A", "IG3B"]
CTL = GAIN + ["B0", "B1"] + ["AFC%d" % k for k in range(8)] + ["ICP2", "BWK", "BWN", "TA0", "TA1", "TA2", "AM0", "AM1", "AM2", "AM3"]
DIG = dict(DVDD="DVDD", DVSS="DVSS", VDD="DVDD", VSS="DVSS")


def build(expand):
    insts, ports = [], []
    sup = [("DVDD", "inout"), ("DVSS", "inout")]
    S = dict(
        in_s=mksym("r5_in_s", [("PAD", "inout")], [("Y", "out"), ("PU", "in"), ("PD", "in")] + sup, ["gf180mcu_fd_io__in_s", "(Schmitt input)"]),
        in_c=mksym("r5_in_c", [("PAD", "inout")], [("Y", "out"), ("PU", "in"), ("PD", "in")] + sup, ["gf180mcu_fd_io__in_c", "(CMOS input)"]),
        bi=mksym("r5_bi", [("A", "in"), ("OE", "in"), ("SL", "in"), ("CS", "in"), ("IE", "in"), ("PU", "in"), ("PD", "in")],
                 [("PAD", "inout"), ("Y", "out")] + sup, ["gf180mcu_fd_io__bi_24t", "(used as output)"]),
        asig=mksym("r5_asig", [("PAD", "inout")], [("ASIG5V", "inout")] + sup, ["gf180mcu_fd_io__asig_5p0", "(analog: ESD only,", "PAD = ASIG5V)"]),
        dvdd=mksym("r5_dvdd", [("PAD", "inout")], sup, ["gf180mcu_fd_io__dvdd", "supply pad: PAD = DVDD", "(ring + core VDD)"]),
        dvss=mksym("r5_dvss", [("PAD", "inout")], sup, ["gf180mcu_fd_io__dvss", "ground pad: PAD = DVSS", "(ring + core VSS)"]),
        vddx=mksym("r5_vddx", [("PAD", "inout")], [("VSS", "inout")], ["gf180mcu_gnss_io__vddx", "COB supply position:", "pad kept, cut off the", "ring (fill10_noVDD", "on both sides)"]),
        afe=mksym("r5_afe_n", [("PAD_REFIN", "inout"), ("PAD_AFCOUT", "inout"), ("PAD_VDDV", "inout"), ("PAD_VSS_41", "inout"), ("PAD_VDDC", "inout"),
                               ("PAD_VDDA", "inout"), ("PAD_RF", "inout"), ("PAD_VSS_37", "inout")],
                  [("REFIN", "inout"), ("AFCOUT", "inout"), ("RF", "inout"), ("VDDV", "inout"), ("VDDA", "inout"), ("VSS", "inout")],
                  ["gf180mcu_gnss_io__afe_n", "north pad block (8 pads)", "ESD clamps to VDDV / VDDA,", "PAD_x = x (same node);", "PAD_VDDC: COB supply", "position, cut off"]),
        nc=mksym("r5_nc", [("PAD", "inout")], [("DVDD_S", "inout"), ("DVSS_S", "inout")],
                 ["gf180mcu_fd_io__asig_5p0 x28", "south part of the die:", "pads without core", "connection (for the", "other design)"]),
        sdv=mksym("r5_sdvdd", [("PAD", "inout")], [("DVDD_S", "inout"), ("DVSS_S", "inout")], ["gf180mcu_fd_io__dvdd x3", "south part (COB supply", "rails; own ring section)"]),
        sds=mksym("r5_sdvss", [("PAD", "inout")], [("DVDD_S", "inout"), ("DVSS_S", "inout")], ["gf180mcu_fd_io__dvss x5", "south part (COB GND)"]),
        brk=mksym("r5_brk", [], [("DVSS", "inout"), ("VSS", "inout")],
                  ["fill10_noVDD x12", "ring breaks: DVDD / VDD", "rails cut, DVSS / VSS pass", "brk_w, brk_e, zone_brk_w/e,", "cobvdd[3:0].brk_a / brk_b"]),
        supf=mksym("r5_supf", [], [("DVDD", "inout"), ("DVSS", "inout"), ("VSS", "inout")],
                   ["fill10_supplyVDD x4", "+ fill10_supplyDVDD x4", "sup_vdd / sup_dvdd wa/wb/ea/eb:", "feed the I/O ring pieces", "between the breaks"]),
        ring=mksym("r5_ring", [], [("DVDD", "inout"), ("DVSS", "inout")],
                   ["pad ring (not drawn as devices):", "gf180mcu_fd_io__cor x4,", "fill1 / fill5 / fill10 / fillnc,", "seal ring, wafer.space ID cells", "VDD = DVDD, VSS = DVSS"]),
        core=mksym("r5_core", [("SCLK", "in"), ("SDI", "in"), ("CS_N", "in"), ("RST_N", "in"), ("FS", "in"), ("I_SIGN", "in"), ("I_MAG", "in"), ("Q_SIGN", "in"), ("Q_MAG", "in"), ("VC_HI", "in"), ("VC_LO", "in")],
                   [(c, "out") for c in CTL] + [("I_SIGN_O", "out"), ("I_MAG_O", "out"), ("Q_SIGN_O", "out"), ("Q_MAG_O", "out"), ("SDO", "out"), ("SDO_OE", "out"), ("TCK_OE", "out"), ("PU_CSN", "out"), ("VDD", "inout"), ("VSS", "inout")],
                   ["chip_core.sv (rev.5b, synthesized,", "gf180mcu_fd_sc_mcu7t5v0)", "SPI: 24-bit word, mode 0,", "latched at CS_N rise, rst 0x008000", "ctl[5:0] gain, [7:6] band,", "[15:8] AFC DAC, [16] ICP2,", "[18:17] filter trim, [21:19] test",
                    "(111 clamps AM0=1 -> VCM_BG)", "[22] man gain, [23] man band", "inv_8 ant-guards: VC_LO, I/Q ADC", "auto AGC (I/Q_MAG), auto VCO band", "(VC_HI/LO), 1 step / 16383 FS", "readback on SDO"]),
    )

    def P(name, d):
        ports.append((name, d)); return name
    rows = list(csv.DictReader(open(os.path.join(ROOT, "doc", "bonding_0p5x1.csv"))))
    sig = {"clk_pad": "sclk", "rst_n_pad": "rst_n", "inputs[0].pad": "sdi", "inputs[1].pad": "cs_n"}
    bout = {0: "i_sign_o", 1: "i_mag_o", 2: "q_sign_o", 3: "q_mag_o", 4: "CLKOUT", 5: "sdo", 6: "REFT", 7: "FBT"}
    ana = {"vctrl_pad": "VCTRL", "tpad[0].pad": "ATI", "tpad[1].pad": "ATQ", "tpad[2].pad": "AMUX", "tpad[3].pad": "VBGT", "tpad[4].pad": "IBIAS"}
    afe = {}
    for r in rows:
        inst, cell, no, side = r["instance"], r["cell"], r["no"], r["side"]
        short = re.split(r" \(|,| 3\.3| 16\.", r["signal"])[0].strip()
        pn = "%s [%s%s]" % (short, side, no)
        if inst.startswith("nc[") or "south part" in r["signal"]:
            continue
        if inst.startswith("afe_n_pad"):
            k = int(re.search(r"\[(\d)\]", inst).group(1))
            pin = ["PAD_REFIN", "PAD_AFCOUT", "PAD_VDDV", "PAD_VSS_41", "PAD_VDDC", "PAD_VDDA", "PAD_RF", "PAD_VSS_37"][k]
            d = {"PAD_AFCOUT": "out"}.get(pin, "in")
            afe[pin] = P(("COB supply, cut off [N%s]" % no) if pin == "PAD_VDDC" else pn, d)
        elif cell.endswith("__in_s") or cell.endswith("__in_c"):
            insts.append((inst, S["in_s" if cell.endswith("_s") else "in_c"], {},
                          dict(PAD=P(pn, "in"), Y=sig[inst], PU="pu_csn" if inst == "inputs[1].pad" else "DVSS", PD="DVSS", **{k: DIG[k] for k in ("DVDD", "DVSS")})))
        elif cell.endswith("__bi_24t"):
            k = int(re.search(r"\[(\d)\]", inst).group(1))
            oe = "DVDD" if k < 5 else ("sdo_oe" if k == 5 else "tck_oe")
            insts.append((inst, S["bi"], {}, dict(A=bout[k], OE=oe, SL="DVDD", CS="DVSS", IE="DVSS", PU="DVSS", PD="DVSS" if k < 5 else "DVDD",
                                                  PAD=P(pn, "out"), Y="bidir_in%d" % k, DVDD="DVDD", DVSS="DVSS")))
        elif cell.endswith("__asig_5p0"):
            insts.append((inst, S["asig"], {}, dict(PAD=P(pn, "out"), ASIG5V=ana[inst], DVDD="DVDD", DVSS="DVSS")))
        elif cell.endswith("__dvdd"):
            insts.append((inst, S["dvdd"], {}, dict(PAD=P(pn, "in"), DVDD="DVDD", DVSS="DVSS")))
        elif cell.endswith("__dvss"):
            insts.append((inst, S["dvss"], {}, dict(PAD=P(pn, "in"), DVDD="DVDD", DVSS="DVSS")))
        elif cell.endswith("__vddx"):
            insts.append((inst, S["vddx"], {}, dict(PAD=P("%s cut off [%s%s]" % (r["cob_net"], side, no), "in"), VSS="VSS")))
        else:
            raise ValueError(r)
    insts.append(("afe_n_pad", S["afe"], {}, dict(REFIN="REFIN", AFCOUT="AFCOUT", RF="RFIN", VDDV="VDDV", VDDA="VDDA", VSS="VSS", **afe)))
    insts.append(("nc[27:0].pad", S["nc"], {}, dict(PAD=P("28 unused pads (south part)", "in"), DVDD_S="DVDD_S", DVSS_S="DVSS_S")))
    insts.append(("dvdd_pads[6:4].pad", S["sdv"], {}, dict(PAD=P("VDD_IO_0 / VDD_IO_3 / VDD_CORE_1 (south part)", "in"), DVDD_S="DVDD_S", DVSS_S="DVSS_S")))
    insts.append(("dvss_pads[6:2].pad", S["sds"], {}, dict(PAD=P("GND x5 (south part)", "in"), DVDD_S="DVDD_S", DVSS_S="DVSS_S")))
    insts.append(("ring breaks", S["brk"], {}, dict(DVSS="DVSS", VSS="VSS")))
    insts.append(("ring supply fills", S["supf"], {}, dict(DVDD="DVDD", DVSS="DVSS", VSS="VSS")))
    insts.append(("pad ring", S["ring"], {}, dict(DVDD="DVDD", DVSS="DVSS")))
    insts.append(("i_chip_core", S["core"], {}, dict(SCLK="sclk", SDI="sdi", CS_N="cs_n", RST_N="rst_n", FS="CLKOUT",
                                                    I_SIGN="I_SIGN", I_MAG="I_MAG", Q_SIGN="Q_SIGN", Q_MAG="Q_MAG",
                                                    I_SIGN_O="i_sign_o", I_MAG_O="i_mag_o", Q_SIGN_O="q_sign_o", Q_MAG_O="q_mag_o",
                                                    VC_HI="VC_HI", VC_LO="VC_LO",
                                                    SDO="sdo", SDO_OE="sdo_oe", TCK_OE="tck_oe", PU_CSN="pu_csn", VDD="DVDD", VSS="DVSS", **{c: c for c in CTL})))
    # analog macro: its pins keep their names as chip nets; its VDD pin is the VDDA net of the chip
    _, mports, minsts = wired.read_sch("gnss_afe_analog_r5")
    ren = lambda n: "VDDA" if n == "VDD" else n
    if expand:
        for name, sym, pr, nets in minsts:
            insts.append((name, sym, pr, {p: ren(n) for p, n in nets.items()}))
    else:
        insts.append(("i_afe", "gnss_afe_analog_r5.sym", {}, {p: ren(p) for p, _ in mports}))
    return insts, ports


if __name__ == "__main__":
    notes = ["Chip pins: <signal> [<side><pad number of doc/bonding_0p5x1.csv>]. Pad cells: gf180mcu_fd_io + gf180mcu_gnss_io__afe_n / __vddx, fill10_noVDD, fill10_supplyVDD / fill10_supplyDVDD.",
             "Supplies: DVDD / DVSS = digital core and I/O ring (VDD = DVDD, VSS = DVSS inside foundry pads); VDDA = analog, VDDV = VCO / PLL; VSS of macro = DVSS (joined in pad ring). RFIN requires external DC-block cap.",
             "DVDD_S / DVSS_S: ring section of the south part of the die (other design), cut off by fill10_noVDD. rev.5b (2026-12-11, PDK 18519922): inv_8 antenna guards on VC_LO & I/Q ADC outputs, AM0=1 clamp in TEST_SEL=111."]
    for expand, cell, title in ((False, "chip_top_r5", "GNSS AFE rev.5b chip_top (slot 0p5x1): pad frame + digital core + analog macro (macro as one block)"),
                                (True, "chip_all_r5", "GNSS AFE rev.5b whole chip (slot 0p5x1): pad frame + digital core + all cells of the analog macro gnss_afe_analog_r5")):
        insts, ports = build(expand)
        bad, n, W, H = wired.render(cell, title, ports, insts, notes=notes + (["The cells of the macro are drawn at transistor level in <cell>.png of this folder."] if expand else
                                                                             ["The macro is opened in chip_all_r5.png and gnss_afe_analog_r5.png."]), opts={"elk.direction": "RIGHT"})
        print(cell, n, W, H, "OK" if not bad else bad[:5], flush=True)
