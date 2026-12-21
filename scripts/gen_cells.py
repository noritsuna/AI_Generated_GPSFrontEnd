"""Generate all GNSS AFE xschem cells (GF180MCU, 3.3 V devices).

Run:  python3 scripts/gen_cells.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xsch import Sch

P = dict(VDD="VDD", VSS="VSS")
SUP = [("VDD", "inout"), ("VSS", "inout")]
KICK_W = "8u"  # VCO cell start-up kick NMOS (ON -> VSS)

# ---------------------------------------------------------------- digital
def inv(name="inv_lo", wn="2u", wp="4u", nfn=1, nfp=1, vdd="VDD"):
    """Static inverter (supply pin named VDD so it can be tied to VR)."""
    s = Sch(name, [("A", "in"), ("Y", "out")] + SUP, title="%s: CMOS inverter" % name)
    s.nmos("MN", "Y", "A", "VSS", W=wn, nf=nfn)
    s.pmos("MP", "Y", "A", "VDD", W=wp, nf=nfp)
    s.save(); s.save_sym()


def nand2(name="nand2", wn="2u", wp="2u"):
    s = Sch(name, [("A", "in"), ("B", "in"), ("Y", "out")] + SUP, title="NAND2")
    s.nmos("MN1", "Y", "A", "n1", W=wn)
    s.nmos("MN2", "n1", "B", "VSS", W=wn)
    s.pmos("MP1", "Y", "A", "VDD", W=wp)
    s.pmos("MP2", "Y", "B", "VDD", W=wp)
    s.save(); s.save_sym()


def nor2(name="nor2", wn="1u", wp="4u"):
    s = Sch(name, [("A", "in"), ("B", "in"), ("Y", "out")] + SUP, title="NOR2")
    s.nmos("MN1", "Y", "A", "VSS", W=wn)
    s.nmos("MN2", "Y", "B", "VSS", W=wn)
    s.pmos("MP1", "n1", "A", "VDD", W=wp)
    s.pmos("MP2", "Y", "B", "n1", W=wp)
    s.save(); s.save_sym()


def tspc_dff(name="tspc_dff", w=1.0):
    """True single-phase-clock positive-edge DFF (Yuan-Svensson 9T) + output
    inverter -> Q (non-inverted) and QB."""
    W = lambda x: "%gu" % (x * w)
    s = Sch(name, [("D", "in"), ("CK", "in"), ("Q", "out"), ("QB", "out")] + SUP,
            title="TSPC positive-edge DFF (9T) for 1.6 GHz prescaler")
    s.newrow("stage 1 (p-latch)")
    s.pmos("MP1", "a1", "D", "VDD", W=W(2))
    s.pmos("MP2", "x", "CK", "a1", W=W(2))
    s.nmos("MN1", "x", "D", "VSS", W=W(1))
    s.newrow("stage 2 (precharge)")
    s.pmos("MP3", "y", "CK", "VDD", W=W(2))
    s.nmos("MN2", "y", "x", "b2", W=W(1.5))
    s.nmos("MN3", "b2", "CK", "VSS", W=W(1.5))
    s.newrow("stage 3 (evaluate)")
    s.pmos("MP4", "QB", "y", "VDD", W=W(3))
    s.nmos("MN4", "QB", "CK", "c3", W=W(1.5))
    s.nmos("MN5", "c3", "y", "VSS", W=W(1.5))
    s.newrow("output inverter")
    s.pmos("MP5", "Q", "QB", "VDD", W=W(2))
    s.nmos("MN6", "Q", "QB", "VSS", W=W(1))
    s.save(); s.save_sym()


# ---------------------------------------------------------------- VCO
LOPH = ("L1P", "L1N", "L2P", "L2N", "L3P", "L3N", "L4P", "L4N")
VCO_LR = "0.28u"  # ring device L (0.35u: SS PEX tops out below 1.5 GHz LO with the strong latch)


def vco_core():
    """The 4 ring stages in one cell (devices of vco_cell/vco_cellk inlined) so the layout
    can put all NMOS in one row and all PMOS in one row: the ring nodes stay short."""
    st = [("1", "p4", "n4", "p1", "n1", "kh"), ("2", "p1", "n1", "p2", "n2", "kl"),
          ("3", "p2", "n2", "p3", "n3", None), ("4", "p3", "n3", "n4", "p4", None)]
    pins = [(n, "out") for n in LOPH] + [("CK", "out")] + [("ckd" + n, "out") for n in ("n1", "p2", "n2", "p3", "n3", "p4", "n4")] + \
           [("kh", "in"), ("kl", "in"), ("VR", "inout"), ("VSS", "inout")]
    s = Sch("vco_core", pins, cols=4, dx=300,
            title="VCO ring core: 4 delay cells (inverter pair + latch) + tap buffers + phase drivers")
    for k, ip, inn, op, on, fk in st:
        s.newrow("stage %s" % k)
        s.nmos("MNa" + k, on, ip, "VSS", W="16u", nf=4, L=VCO_LR)
        s.nmos("MNb" + k, op, inn, "VSS", W="16u", nf=4, L=VCO_LR)
        s.pmos("MPa" + k, on, ip, "VR", b="VR", W="24u", nf=8, L=VCO_LR)
        s.pmos("MPb" + k, op, inn, "VR", b="VR", W="24u", nf=8, L=VCO_LR)
        # cross-coupled latch: ~3/8 of the main inverter; weaker (1/8 at L=0.35u, 1/4 at L=0.28u)
        # the ring can lock into a mode with p/n not in antiphase when started from the DC
        # operating point (seen in TT/SS, B=0, VCTRL >= 2 V)
        s.nmos("MNc" + k, on, op, "VSS", W="6u", nf=2, L=VCO_LR)
        s.nmos("MNd" + k, op, on, "VSS", W="6u", nf=2, L=VCO_LR)
        s.pmos("MPc" + k, on, op, "VR", b="VR", W="12u", nf=4, L=VCO_LR)
        s.pmos("MPd" + k, op, on, "VR", b="VR", W="12u", nf=4, L=VCO_LR)
    # first tap buffer of every ring node inside the core (the ring nodes never leave it):
    # a<n> = !n, same size as inv_lo1
    # + the phase driver (L<k><P|N> = ring node <k><p|n>) right next to it: identical short tap
    # nets for all 8 phases (each mixer commutation is timed by one tap -> driver path)
    s.newrow("tap buffers + phase drivers")
    for n in ("p1", "n1", "p2", "n2", "p3", "n3", "p4", "n4"):
        L = "L" + n[1] + n[0].upper()
        s.nmos("MBN" + n, "a" + n, n, "VSS", W="2u")
        s.pmos("MBP" + n, "a" + n, n, "VR", b="VR", W="4u")
        s.nmos("MDN" + n, L, "a" + n, "VSS", W="12u", nf=4)
        s.pmos("MDP" + n, L, "a" + n, "VR", b="VR", W="24u", nf=8)
        # divider clock: a small inverter on L1P drives the long wire to the PLL divider; the same
        # inverter on the other seven phases keeps the 8 phase loads identical
        ck = "CK" if n == "p1" else "ckd" + n
        s.nmos("MCN" + n, ck, L, "VSS", W="2u")
        s.pmos("MCP" + n, ck, L, "VR", b="VR", W="4u")
    # kick devices last: listed between stages they would pair up with the main inverters
    s.newrow("start-up kick (stages 1/2) + balancing dummies")
    # every stage carries the same kick-sized drain load: each mixer commutation is timed by a
    # single stage, so unequal stage delays would show up directly as I/Q error
    for k, ip, inn, op, on, fk in st:
        s.nmos("MK" + k, on, fk or "VSS", "VSS", W="16u", nf=4, L=VCO_LR)
        s.nmos("MKD" + k, op, "VSS", "VSS", W="16u", nf=4, L=VCO_LR)
    s.save(); s.save_sym()


def vco_ring4():
    """Current-controlled 4-stage differential ring with 8 output phases.
    VCTRL -> NMOS V/I (source degenerated) -> PMOS mirror -> VR (ring supply).
    B0/B1 add binary-weighted coarse current (band select, active high)."""
    s = Sch("vco_ring4", [("VCTRL", "in"), ("B0", "in"), ("B1", "in"), ("NB", "in")] + [(n, "out") for n in LOPH] +
            [("CK", "out"), ("VR", "out")] + SUP, cols=6,
            title="VCO: 4-stage ring at fLO/2 = 785.664 MHz, 8 phases (45 deg) for the sub-harmonic mixer")
    s.newrow("V/I converter + PMOS mirror (ring is supplied by current)")
    s.nmos("MVI", "ng", "VCTRL", "ns", W="20u", nf=4, L="0.5u")
    s.rpoly("RDEG", "ns", "VSS", W="2u", L="4u")
    # supply pushing: L = 0.56u mirror (was 0.28u) and the minimum current from NB instead of a
    # 2.5 kohm VDD -> VR resistor: 184 / 243 -> ~45 / 40 MHz/V (TT / FF, tb_vco)
    s.pmos("MPD", "ng", "ng", "VDD", W="80u", L="0.56u", nf=16)
    s.pmos("MPO", "VR", "ng", "VDD", W="80u", L="0.56u", nf=16, m=16)
    s.nmos("MMIN", "ng", "NB", "VSS", W="12u", L="2u", nf=2)
    s.newrow("coarse band: 1x and 2x extra mirror branches")
    s.sub("inv_dig", "XB0", dict(A="B0", Y="b0n", **P))
    s.sub("inv_dig", "XB1", dict(A="B1", Y="b1n", **P))
    # mirror units 16 (base) + 12 (B0) + 24 (B1): bands 16/28/40/52, B=3 reaches 1.57 GHz in SS PEX
    s.pmos("MPB0", "nb0", "ng", "VDD", W="80u", L="0.56u", nf=16, m=12)
    s.pmos("MSB0", "VR", "b0n", "nb0", W="40u", nf=8, m=12)
    s.pmos("MPB1", "nb1", "ng", "VDD", W="80u", L="0.56u", nf=16, m=24)
    s.pmos("MSB1", "VR", "b1n", "nb1", W="40u", nf=8, m=24)
    s.cmim("CVR", "VR", "VSS", W="30e-6", L="30e-6")
    s.newrow("ring: 4 stages, wrap-around inversion")
    # the core drives the 8 phases (VR domain) to the sub-harmonic mixer, which makes the 1571 MHz
    # I/Q LO with stacked switches: no logic runs at 1.57 GHz
    ckd = {"ckd" + n: "ckd" + n for n in ("n1", "p2", "n2", "p3", "n3", "p4", "n4")}
    s.sub("vco_core", "XCORE", dict(kh="kh", kl="kl", CK="CK", VR="VR", VSS="VSS", **ckd, **{n: n for n in LOPH}))
    # The common mode sees 4 inversions around the ring -> a stable non-oscillating DC state exists
    # (p1=n1=p3=n3 high, p2=n2=p4=n4 low, or the inverse) at every VCTRL in TT/SS; a stronger
    # cross-coupled latch does not remove it. Start-up: detect p2==n2 for > ~5 ns from the stage-2
    # buffers and pull ONE node low hard (n1 when p1=n1 high, n2 when p2=n2 high), which makes that
    # stage strongly differential; the kick ends as soon as the raw detector deasserts. Releasing a
    # footer instead lets the stuck node rise only through the weak latch, and the slow transition
    # flips the whole common mode into the opposite latched state (relaxation between the two).
    # During oscillation dD0/dD1 are complementary, so the RC-filtered detectors stay inactive.
    s.newrow("start-up: common-mode latch detector -> kick (VR domain)")
    VR = dict(VDD="VR", VSS="VSS")
    # inputs: the core's divider-clock inverter outputs ck<n> = !n (CK = ckdp1), so the 8 phase
    # outputs carry no load besides the mixer
    s.sub("nand2", "XSUA", dict(A="ckdp2", B="ckdn2", Y="sua", **VR))   # low when p2=n2 low
    s.sub("nor2", "XSUB", dict(A="ckdp2", B="ckdn2", Y="sub", **VR))    # high when p2=n2 high (p1=n1 low)
    for k in ("1", "3", "4"):                                          # identical loads on the other ck<n>
        cp = "CK" if k == "1" else "ckdp" + k
        s.sub("nand2", "XSUAD" + k, dict(A=cp, B="ckdn" + k, Y="suad" + k, **VR))
        s.sub("nor2", "XSUBD" + k, dict(A=cp, B="ckdn" + k, Y="subd" + k, **VR))
    for nm, a in (("A", "sua"), ("B", "sub")):
        s.rpoly("RSU" + nm, a, "f" + a, W="1u", L="100u")
        s.cmim("CSU" + nm, "f" + a, "VSS", W="5e-6", L="5e-6")
    # slow to assert (RC ~5 ns), released as soon as the raw detector deasserts
    s.sub("nor2", "XSUA1", dict(A="sua", B="fsua", Y="kh", **VR))       # kh = latched (p2=n2 low)
    s.sub("inv_dig", "XSUA2", dict(A="kh", Y="khn", **VR))             # khn: matches kl loading
    s.sub("nand2", "XSUB1", dict(A="sub", B="fsub", Y="kln", **VR))
    s.sub("inv_dig", "XSUB2", dict(A="kln", Y="kl", **VR))             # kl = latched (p2=n2 high)
    s.save(); s.save_sym()


# ---------------------------------------------------------------- bias
def bias_gen():
    """Constant-gm (beta-multiplier) reference with start-up.
    Distributed (low-Vov) units: NB -> 50 uA per NMOS 16u/2u, PB -> 50 uA per PMOS 32u/2u."""
    s = Sch("bias_gen", [("NB", "out"), ("PB", "out")] + SUP, title="Constant-gm bias, 50 uA unit")
    s.newrow("core")
    s.nmos("MN1", "nbc", "nbc", "VSS", W="4u", L="2u")
    s.nmos("MN2", "pbc", "nbc", "nr", W="16u", L="2u", nf=2)
    s.rpoly("RB", "nr", "VSS", W="1u", L="4.6u")
    s.pmos("MP1", "nbc", "pbc", "VDD", W="8u", L="2u")
    s.pmos("MP2", "pbc", "pbc", "VDD", W="8u", L="2u")
    s.newrow("start-up")
    s.pmos("MSP", "st", "VSS", "VDD", W="1u", L="20u")
    s.nmos("MSN", "st", "nbc", "VSS", W="2u", L="1u")
    s.nmos("MSU", "pbc", "st", "VSS", W="1u", L="1u")
    s.newrow("low-Vov distribution diodes")
    s.pmos("MP3", "NB", "pbc", "VDD", W="8u", L="2u")
    s.nmos("MN3", "NB", "NB", "VSS", W="16u", L="2u", nf=2)
    s.nmos("MN4", "PB", "nbc", "VSS", W="4u", L="2u")
    s.pmos("MP4", "PB", "PB", "VDD", W="32u", L="2u", nf=4)
    s.cmim("CNB", "NB", "VSS", W="20e-6", L="20e-6")
    s.cmim("CPB", "VDD", "PB", W="20e-6", L="20e-6")
    s.save(); s.save_sym()



# ---------------------------------------------------------------- LNA
def lna_nc():
    """Inductorless noise-cancelling CG-CS balun LNA (single-ended 50 ohm in, differential out).
    M1 (CG) matches the input (gm1+gmb1+1/RS = 1/50 ohm); its channel noise appears in phase at X and
    OUTP_i, M2 (CS, gm2 = n*gm1) inverts the X voltage so the M1 noise cancels in OUTP-OUTN when
    gm2*R2 = R1/Rs.  Both devices are biased from scaled replicas fed by PB-mirrored currents."""
    s = Sch("lna_nc", [("RFIN", "in"), ("PB", "in"), ("OUTP", "out"), ("OUTN", "out")] + SUP, cols=5, dx=280,
            title="Noise-cancelling CG-CS balun LNA (no inductor): 50 ohm SE in, differential out")
    s.newrow("CG matching device M1 + source resistor RS (300 ohm) + load R1 (200 ohm)")
    s.nmos("M1", "op_i", "vb1", "RFIN", W="40u", nf=8, m=3)
    s.rpoly("RS", "RFIN", "VSS", W="10u", L="3u")
    s.rpoly("R1", "VDD", "op_i", W="10u", L="2u")
    s.newrow("CS noise-cancelling device M2 (AC-coupled gate) + load R2 = R1/n")
    s.cmim("CC2", "RFIN", "g2", W="45e-6", L="45e-6")
    s.rpoly("RB2", "g2", "vb2", W="1u", L="10u")
    s.nmos("M2", "on_i", "g2", "VSS", W="40u", nf=8, m=8)
    s.rpoly("R2", "VDD", "on_i", W="30u", L="2.17u")       # 64 poly contacts for 13.2 mA (W 15u / L 1u had 32: 0.41 mA each)
    s.newrow("replica bias: M1r = M1/10 with RS*10, M2r = M2/40 (PB mirrors 300 uA / 250 uA)")
    s.pmos("MP1", "vb1", "PB", "VDD", W="32u", L="2u", nf=4, m=6)
    s.nmos("M1R", "vb1", "vb1", "s1r", W="12u", nf=2)
    s.rpoly("RSR", "s1r", "VSS", W="1u", L="3u")
    s.pmos("MP2", "vb2", "PB", "VDD", W="32u", L="2u", nf=4, m=5)
    s.nmos("M2R", "vb2", "vb2", "VSS", W="8u", nf=2)
    s.newrow("bias decoupling + output AC coupling to the mixer")
    s.cmim("CB1", "vb1", "VSS", W="50e-6", L="50e-6")
    s.cmim("CB2", "vb2", "VSS", W="50e-6", L="50e-6")
    s.cmim("COP", "op_i", "OUTP", W="45e-6", L="45e-6")
    s.cmim("CON", "on_i", "OUTN", W="45e-6", L="45e-6")
    s.save(); s.save_sym()


# ---------------------------------------------------------------- mixer
# trim NMOS width (um, L = 2 um) per LO phase: equal LO pin load after PEX (layout/lo_trim.py).
# 0p5x1 layout: {"L1P": 0.8, "L1N": 2.65, "L2P": 1.95, "L2N": 2.1, "L3P": 1.0, "L3N": 1.1, "L4P": 4.05, "L4N": 4.05}
# v2d (mixer I | Q mirrored, lower pair between its upper quads): retuned with scripts/layout/lo_trim.py
LO_TRIM = {"L1P": 5.42, "L1N": 5.79, "L2P": 2.99, "L2N": 3.8, "L3P": 1.76, "L3N": 0.89, "L4P": 1.48, "L4N": 0.8}


def mixer_iq():
    """I/Q double-balanced sub-harmonic mixers (stacked switches) sharing a 100-ohm differential RF
    termination. The LO is the 8-phase ring at fLO/2: per mixer a lower switch pair driven by phase
    k+2 (90 deg at fLO/2) and an upper quad driven by phase k multiply the RF current by
    XOR(p_k, p_k+2) = a 50 % square wave at fLO. No 1.57 GHz LO signal exists on the chip."""
    s = Sch("mixer_iq", [("RFP", "in"), ("RFN", "in")] + [(n, "in") for n in LOPH] + [("NB", "in"),
                         ("IFIP", "out"), ("IFIN", "out"), ("IFQP", "out"), ("IFQN", "out")] + SUP,
            title="I/Q sub-harmonic Gilbert mixer, RF 1575.42 MHz, LO 2 x 785.664 MHz, 2 mA/mixer, driven by lna_nc")
    s.newrow("RF input bias (LNA drives the mixer: 5 kohm to VBRF) + bias divider")
    s.rpoly("RT1", "RFP", "vbrf", W="1u", L="5u")
    s.rpoly("RT2", "RFN", "vbrf", W="1u", L="5u")
    s.rpoly("RBA", "VDD", "vbrf", W="1u", L="20u")
    s.rpoly("RBB", "vbrf", "VSS", W="1u", L="13u")
    s.cmim("CBRF", "vbrf", "VSS", W="46e-6", L="46e-6")      # v2e: 46 um (was 70) so that the mixer with its bias row is not taller than the row of the macro
    # LO phases are AC-coupled onto fixed gate biases (the phase drivers swing 0..VR, and VR tracks the
    # VCO corner): 1.8 V for the upper quads, 1.2 V for the lower pairs (keeps the Gm pair saturated).
    s.newrow("LO AC coupling (2 pF) + 20 kohm to the switch-gate biases (upper 1.8 V, lower 1.2 V)")
    s.rpoly("RLUA", "VDD", "vlou", W="1u", L="47u")
    s.rpoly("RLUB", "vlou", "VSS", W="1u", L="56u")
    s.cmim("CLOU", "vlou", "VSS", W="46e-6", L="46e-6")
    s.rpoly("RLLA", "VDD", "vlol", W="1u", L="65u")
    s.rpoly("RLLB", "vlol", "VSS", W="1u", L="37u")
    s.cmim("CLOL", "vlol", "VSS", W="46e-6", L="46e-6")
    for lo in LOPH:
        g = "g" + lo.lower()
        s.cmim("CAC" + lo, lo, g, W="31.6e-6", L="31.6e-6")
        s.rpoly("RAC" + lo, g, "vlou" if lo[1] in "12" else "vlol", W="1u", L="20u")
    # LO load trim: the layout leaves the 8 phases unequally loaded (pin + gate-side wiring
    # 137..164 fF, L4 lightest), which skews the ring phases (LO I/Q +2.7 deg after PEX).  An NMOS
    # gate cap on each switch-gate node (biased in inversion, ~4.3 fF/um2) evens out the load seen by
    # the VCO (pin C + ~0.8 x gate-side C through CAC).
    s.newrow("LO load trim (NMOS gate caps on the switch-gate nodes, sized from the PEX loads)")
    for lo in LOPH:
        s.nmos("MCT" + lo, "VSS", "g" + lo.lower(), "VSS", W="%gu" % LO_TRIM[lo], L="2u")
    # Tail bias (v2e, 2026-11-26).  Until v2d the tails were mirrored from NB of bias_gen (constant gm): the current rises with
    # temperature (+23 % at 85 C), the drop across the loads with it, and the stacked switches run out of headroom (conversion
    # gain 13.1 dB at 27 C, 8.1 dB at 85 C, 3.4 dB at 125 C).  Now a replica (tail / 4 with a cascode at the bias of the Gm
    # gates, 3 load-resistor units = 1.5 x the drop of the real loads) is regulated by a small amplifier to a fraction of VDD,
    # so the drop across the loads (I x R = 0.385 VDD = 1.27 V) does not depend on temperature or on the resistor value.
    s.newrow("tail bias: replica (tail / 4, 3 load units) regulated to 0.423 VDD -> load drop 0.385 VDD")
    s.nmos("MTR", "tr", "nbm", "VSS", W="40u", L="2u", nf=4, m=4)
    s.nmos("MGR", "rr0", "vbrf", "tr", W="40u", nf=8)
    for k in range(3):
        s.rpoly("RR%d" % k, "VDD" if k == 2 else "rr%d" % (k + 1), "rr%d" % k, W="4u", L="5u")
    s.rpoly("RFA", "VDD", "vrf", W="1u", L="38u")
    s.rpoly("RFB", "vrf", "VSS", W="1u", L="27.8u")
    s.cmim("CRF", "vrf", "VSS", W="20e-6", L="20e-6")
    s.nmos("MNB", "pbm", "NB", "VSS", W="4u", L="2u")
    s.pmos("MPB", "pbm", "pbm", "VDD", W="8u", L="2u")
    s.pmos("MPT", "ot", "pbm", "VDD", W="16u", L="2u", nf=2)
    s.pmos("MO1", "o1", "rr0", "ot", W="20u", L="1u", nf=2)
    s.pmos("MO2", "nbm", "vrf", "ot", W="20u", L="1u", nf=2)
    s.nmos("MON1", "o1", "o1", "VSS", W="8u", L="2u", nf=2)
    s.nmos("MON2", "nbm", "o1", "VSS", W="8u", L="2u", nf=2)
    # I: out+ = p1.n3 + n1.p3 (upper phase 1, lower phase 3); Q: phases 2 / 4 (45 deg later = 90 deg at fLO)
    for ch, u, l, op, on in (("I", "1", "3", "IFIP", "IFIN"), ("Q", "2", "4", "IFQP", "IFQN")):
        s.newrow("%s mixer: Gm pair, lower switch pairs, upper switch quads, RC load" % ch)
        s.nmos("MT" + ch, "t" + ch, "nbm", "VSS", W="40u", L="2u", nf=4, m=16)
        s.nmos("MG1" + ch, "xp" + ch, "RFP", "t" + ch, W="80u", nf=16)
        s.nmos("MG2" + ch, "xn" + ch, "RFN", "t" + ch, W="80u", nf=16)
        gpu, gnu, gpl, gnl = "gl%sp" % u, "gl%sn" % u, "gl%sp" % l, "gl%sn" % l
        for x, P_, N_ in (("p", op, on), ("n", on, op)):
            xx = "x%s%s" % (x, ch)
            ma, mb = "m%sa%s" % (x, ch), "m%sb%s" % (x, ch)
            s.nmos("MLA%s%s" % (x, ch), ma, gnl, xx, W="40u", nf=8)
            s.nmos("MLB%s%s" % (x, ch), mb, gpl, xx, W="40u", nf=8)
            s.nmos("MU1%s%s" % (x, ch), P_, gpu, ma, W="20u", nf=4)
            s.nmos("MU2%s%s" % (x, ch), N_, gnu, ma, W="20u", nf=4)
            s.nmos("MU3%s%s" % (x, ch), N_, gpu, mb, W="20u", nf=4)
            s.nmos("MU4%s%s" % (x, ch), P_, gnu, mb, W="20u", nf=4)
        s.rpoly("RL1" + ch, "VDD", op, W="4u", L="5u")
        s.rpoly("RL2" + ch, "VDD", on, W="4u", L="5u")
        s.cmim("CL1" + ch, op, "VSS", W="45e-6", L="45e-6")
        s.cmim("CL2" + ch, on, "VSS", W="45e-6", L="45e-6")
    s.save(); s.save_sym()


# ---------------------------------------------------------------- IF chain
VGA_PC = dict(W="5u", L="1.5u", m=16)    # common-mode current source of the v2 stages with a fixed output level (per output); bias_vga holds half


# v2 stages: pair = VGA_M x 40u / 0.28u and tail = VGA_M x 40u / 2u per side (v1: pair 2, tail 8).  The wide pair is in weak / moderate inversion,
# where gm x R = constant needs a current that changes x 1.5 from -20 to 85 C and about as 1 / R (in strong inversion: x 1.7 and 1 / R^2).
#   "b": output level free (VDD - I RL = 1.1 ... 2.0 V): stages that drive an AC-coupled stage.  Largest current = that of the loads at 0.36 VDD.
#   "c": output level 0.36 VDD (stages that drive the filter and the ADC): 1.75 x "b" (the smallest current, cold at 3.465 V, is still that of
#        the loads), the PMOS sources of vga_pc supply the difference.
VGA_M = {"b": 8, "c": 14}
VGA_RU = dict(W="1u", L="2u")            # resistor unit of the v2 stages (2.23 kohm): loads, degeneration and the bias resistor are all made of it,
                                         # so that the gain is a ratio of counts (the end resistance changes the ratio of unlike resistors by 4 % over the corners)


def vga_rl(s):
    """load of a v2 stage: 2 x 2 units per side (= 1 unit, 0.5 mA per um of width as before)"""
    for k, o in (("1", "OUTN"), ("2", "OUTP")):
        s.rpoly("RL%sA" % k, "VDD", "l" + k, mult=2, **VGA_RU)
        s.rpoly("RL%sB" % k, "l" + k, o, mult=2, **VGA_RU)


def vga_pc(s):
    """v2 stages (vgac, vgac_fix): the tails carry the constant-gm x R current of bias_vga, the loads still carry 0.64 VDD / RL.
    The difference comes from one PMOS source per output (gate PC, set by the replica loop of bias_vga), so the output level stays 0.36 VDD."""
    s.newrow("common-mode current sources (tail current - load current), gate PC from the replica loop of bias_vga")
    s.pmos("MPC1", "OUTN", "PC", "VDD", **VGA_PC)
    s.pmos("MPC2", "OUTP", "PC", "VDD", **VGA_PC)


# coupling capacitor side and bias resistor length: 5 pF / 100 kohm.  (Half the capacitor with twice the resistor in the vgab
# cells was tried for area: 0.5 dB more loss per stage into the gate capacitance, and the cell came out 4 rows high instead of 3
# with the longer resistor, 145 x 161 um instead of 167 x 147 um: no gain, dropped.)
VGA_CC = {False: ("50e-6", "100u"), True: ("50e-6", "100u")}


def vga(cm=""):
    """AC-coupled degenerated differential amplifier with 2-bit gain control.
    HPF ~0.3 MHz (5 pF / 100 kohm) removes DC offset + 1/f (no signal near DC
    because GPS/GAL IF = 4.092 MHz, GLONASS IF = 26.7..34.6 MHz).
    cm = "b" / "c": cells vgab / vgac of the v2 chain (see VGA_M and vga_pc)."""
    s = Sch("vga" + cm, [("INP", "in"), ("INN", "in"), ("GA", "in"), ("GB", "in"), ("NB", "in")] + ([("PC", "in")] if cm == "c" else []) +
            [("OUTP", "out"), ("OUTN", "out")] + SUP,
            title="VGA: AC coupled, switched source degeneration (per stage ~2/6/10/11.5 dB)" + (", constant-gm x R tails" if cm else ""))
    s.newrow("AC coupling + input common mode (1.4 V)")
    cc, rb = VGA_CC[cm == "b"]
    s.cmim("CC1", "INP", "gp", W=cc, L=cc)
    s.cmim("CC2", "INN", "gn", W=cc, L=cc)
    s.rpoly("RB1", "gp", "vcm", W="1u", L=rb)
    s.rpoly("RB2", "gn", "vcm", W="1u", L=rb)
    s.rpoly("RCA", "VDD", "vcm", W="1u", L="34u")
    s.rpoly("RCB", "vcm", "VSS", W="1u", L="25u")
    s.cmim("CCM", "vcm", "VSS", W="30e-6", L="30e-6")
    s.newrow("diff pair, per-side tail (1 mA), loads 2 kohm (low Rout to drive the Sallen-Key)")
    s.nmos("M1", "OUTN", "gp", "s1", W="40u", nf=8, m=VGA_M[cm] if cm else 2)
    s.nmos("M2", "OUTP", "gn", "s2", W="40u", nf=8, m=VGA_M[cm] if cm else 2)
    s.nmos("MT1", "s1", "NB", "VSS", W="40u", L="2u", nf=4, m=VGA_M[cm] if cm else 8)
    s.nmos("MT2", "s2", "NB", "VSS", W="40u", L="2u", nf=4, m=VGA_M[cm] if cm else 8)
    if cm:
        vga_rl(s)
    else:
        s.rpoly("RL1", "VDD", "OUTN", W="2u", L="4.23u")
        s.rpoly("RL2", "VDD", "OUTP", W="2u", L="4.23u")
    s.newrow("degeneration network (s1-s2)")
    s.nmos("MSA", "s1", "GA", "da", W="20u", nf=4)
    s.nmos("MSB", "s1", "GB", "db", W="40u", nf=8)
    if cm:                                                   # 1 unit | switch + 1.5 units | switch + 0.5 unit
        s.rpoly("RD0", "s1", "s2", **VGA_RU)
        s.rpoly("RDA1", "da", "dam", **VGA_RU)
        s.rpoly("RDA2", "dam", "s2", mult=2, **VGA_RU)
        s.rpoly("RDB", "db", "s2", mult=2, **VGA_RU)
    else:
        s.rpoly("RD0", "s1", "s2", W="1u", L="2u")
        s.rpoly("RDA", "da", "s2", W="1u", L="3u")
        s.rpoly("RDB", "db", "s2", W="2u", L="1.8u")
    if cm == "c":
        vga_pc(s)
    s.save(); s.save_sym()


VGA_FIX_RD = ("10.6u", "1u")       # (W, L) of the fixed degeneration: 2 stages = the 3 max-code VGAs (v1 chain)
VGA_FIXC_N = 5                   # v2 chain (vgac_fix): degeneration = this many units in parallel (gain range of the chain as in v1 with the filter gain of 3 x 2)
BV_RB_N = 3                      # bias_vga: resistor of the constant-gm x R loop = this many units in parallel


def vga_fix(cm=""):
    """Fixed-gain IF stage (quarter slot): the VGA without the gain switches and with a smaller
    fixed degeneration, so that two of them replace the three max-code VGA4..6 (same total gain,
    one AC-coupled stage less).  Bandwidth is set by the same 2 kohm loads.
    cm = "b" / "c": cells vgab_fix / vgac_fix of the v2 chain (see VGA_M and vga_pc)."""
    s = Sch("vga%s_fix" % cm, [("INP", "in"), ("INN", "in"), ("NB", "in")] + ([("PC", "in")] if cm == "c" else []) + [("OUTP", "out"), ("OUTN", "out")] + SUP,
            title="VGA_FIX: AC coupled, fixed source degeneration (~17 dB)" + (", constant-gm x R tails" if cm else ""))
    s.newrow("AC coupling + input common mode (1.4 V)")
    cc, rb = VGA_CC[cm == "b"]
    s.cmim("CC1", "INP", "gp", W=cc, L=cc)
    s.cmim("CC2", "INN", "gn", W=cc, L=cc)
    s.rpoly("RB1", "gp", "vcm", W="1u", L=rb)
    s.rpoly("RB2", "gn", "vcm", W="1u", L=rb)
    s.rpoly("RCA", "VDD", "vcm", W="1u", L="34u")
    s.rpoly("RCB", "vcm", "VSS", W="1u", L="25u")
    s.cmim("CCM", "vcm", "VSS", W="30e-6", L="30e-6")
    s.newrow("diff pair, per-side tail (1 mA), loads 2 kohm")
    s.nmos("M1", "OUTN", "gp", "s1", W="40u", nf=8, m=VGA_M[cm] if cm else 2)
    s.nmos("M2", "OUTP", "gn", "s2", W="40u", nf=8, m=VGA_M[cm] if cm else 2)
    s.nmos("MT1", "s1", "NB", "VSS", W="40u", L="2u", nf=4, m=VGA_M[cm] if cm else 8)
    s.nmos("MT2", "s2", "NB", "VSS", W="40u", L="2u", nf=4, m=VGA_M[cm] if cm else 8)
    if cm:
        vga_rl(s)
    else:
        s.rpoly("RL1", "VDD", "OUTN", W="2u", L="4.23u")
        s.rpoly("RL2", "VDD", "OUTP", W="2u", L="4.23u")
    s.newrow("fixed degeneration (s1-s2)")
    if cm:
        s.rpoly("RDF", "s1", "s2", mult=VGA_FIXC_N, **VGA_RU)
    else:
        s.rpoly("RDF", "s1", "s2", W=VGA_FIX_RD[0], L=VGA_FIX_RD[1])
    if cm == "c":
        vga_pc(s)
    s.save(); s.save_sym()


def sk_lpf(name, c1, c2):
    """Differential unity-gain Sallen-Key biquad with PMOS source followers
    (bulk tied to source -> A ~ 0.95).  C1: feedback (x->out), C2: y->VSS.
    C1/C2 are sized for the layout: the 5x5 um MIM units add their perimeter capacitance (+9.6 %)
    and the wiring loads the filter nodes, which put the PEX upper band edge at 5.75 MHz with the
    schematic sizes (47.6/51.2, 107.1/25.7 um).  80 % of that unit count restores ~7 MHz after
    extraction (the schematic alone then shows ~8 MHz).  The filter caps stay unit arrays in the
    quarter-slot layout (MIM_MERGE in scripts/layout/lib.py merges only bypass / loop-filter caps).
    Bandwidth trim (2026-11-13, review A-6): C2 = 0.64 C2 fixed + 0.36 C2 behind an NMOS switch (TW,
    on by default) + 0.60 C2 behind a second switch (TN, off by default): x0.64 / x1.0 / x1.24 / x1.6.
    Only C2 is switched (its bottom plate goes to VSS): f0 ~ 1/sqrt(C2), Q ~ 1/sqrt(C2)."""
    s = Sch(name, [("INP", "in"), ("INN", "in"), ("PB", "in"), ("TW", "in"), ("TN", "in"), ("OUTP", "out"), ("OUTN", "out")] + SUP,
            title="%s: Sallen-Key LPF, R1=1k (+2k VGA Rout), R2=3k, C1/C2 MIM side %s/%s um" % (name, c1, c2))
    for sd, i, o in (("P", "INP", "OUTP"), ("N", "INN", "OUTN")):
        s.newrow("side %s" % sd)
        s.rpoly("R1" + sd, i, "x" + sd, W="1u", L="1u")
        s.rpoly("R2" + sd, "x" + sd, "y" + sd, W="1u", L="3u")
        s.cmim("C1" + sd, "x" + sd, o, W="%se-6" % c1, L="%se-6" % c1)
        s.cmim("C2" + sd, "y" + sd, "VSS", W="%.2fe-6" % (c2 * 0.8), L="%.2fe-6" % (c2 * 0.8))
        s.cmim("C2W" + sd, "y" + sd, "w" + sd, W="%.2fe-6" % (c2 * 0.6), L="%.2fe-6" % (c2 * 0.6))
        s.cmim("C2N" + sd, "y" + sd, "n" + sd, W="%.2fe-6" % (c2 * 0.6 ** 0.5), L="%.2fe-6" % (c2 * 0.6 ** 0.5))
        s.nmos("MSW" + sd, "w" + sd, "TW", "VSS", W="8u", nf=2)
        s.nmos("MSN" + sd, "n" + sd, "TN", "VSS", W="8u", nf=2)
        s.pmos("MF" + sd, "VSS", "y" + sd, o, b=o, W="40u", nf=8)
        s.pmos("MI" + sd, o, "PB", "VDD", W="40u", L="2u", nf=4, m=16)
    s.save(); s.save_sym()


def bias_if():
    """Ratiometric tail bias for the IF VGAs: Iref = (a VDD) / RREF with RREF = 9 series copies of the
    VGA load unit (1u x 2u poly, end resistance included), so I_tail * RL = (20 a / 9) VDD = 0.64 VDD at
    every process / temperature corner (VGA output CM ~ 0.36 VDD = 1.19 V; FF needs >= 1.0 V because the
    low-Vt pair source sits at ~0.72 V).  The constant-gm NB (current x2 from
    -20 to 85 C, plus res_ss) pulled the VGA outputs to 0.53 V at SS 85 C 3.135 V (gain -35 dB).
    NBIF is a 16u/2u diode like NB, so a VGA tail (320u/2u) carries 20 x Iref (~1.1 mA).
    PBIF (32u/2u diode like PB) feeds the Sallen-Key follower sources: from the constant-gm PB they
    carried 2.2 mA at FF 85 C and went into triode at 3.135 V (IF gain -9 dB)."""
    s = Sch("bias_if", [("PB", "in"), ("NBIF", "out"), ("PBIF", "out")] + SUP, title="IF VGA tail bias: I = a VDD / Rpoly (ratiometric)")
    s.newrow("divider a = 28.3 / 98.3")
    s.rpoly("RDA", "VDD", "vdiv", W="1u", L="70u")
    s.rpoly("RDB", "vdiv", "VSS", W="1u", L="28.3u")
    s.newrow("PMOS-input OTA (50 uA tail from PB) forces v(x) = v(vdiv)")
    s.pmos("MOT", "ot", "PB", "VDD", W="32u", L="2u", nf=4)
    s.pmos("MI1", "o1", "vdiv", "ot", W="16u", L="1u", nf=2)
    s.pmos("MI2", "og", "x", "ot", W="16u", L="1u", nf=2)
    s.nmos("ML1", "o1", "o1", "VSS", W="4u", L="2u")
    s.nmos("ML2", "og", "o1", "VSS", W="4u", L="2u")
    s.cmim("CC", "og", "VSS", W="20e-6", L="20e-6")
    s.newrow("V-I: MV + RREF (9 x VGA load unit), PMOS mirror 1:1 -> NMOS diode NBIF")
    s.nmos("MV", "dp", "og", "x", W="20u", L="1u", nf=2)
    for k in range(9):
        s.rpoly("RREF%d" % k, "x" if k == 0 else "r%d" % k, "VSS" if k == 8 else "r%d" % (k + 1), W="1u", L="2u")
    s.pmos("MPD", "dp", "dp", "VDD", W="32u", L="2u", nf=4)
    s.pmos("MPM", "NBIF", "dp", "VDD", W="32u", L="2u", nf=4)
    s.nmos("MND", "NBIF", "NBIF", "VSS", W="16u", L="2u", nf=2)
    s.cmim("CNB", "NBIF", "VSS", W="20e-6", L="20e-6")
    s.newrow("PMOS bias for the Sallen-Key followers (same Iref)")
    s.nmos("MNP", "PBIF", "NBIF", "VSS", W="16u", L="2u", nf=2)
    s.pmos("MPP", "PBIF", "PBIF", "VDD", W="32u", L="2u", nf=4)
    s.cmim("CPB", "VDD", "PBIF", W="20e-6", L="20e-6")
    s.save(); s.save_sym()


def bias_vga():
    """Tail bias of the v2 VGAs: gm x R = constant, so that the stage gain RL / (1 / gm + Rd / 2) is a ratio of poly resistors.
    Core: beta multiplier made of the VGA pair device (MA = pair / 8, MB = 4 MA with RB in the source; MA2 / MCB keep both at the
    same drain voltage, near that of the pair in the stage).  gm(MA) = k / RB with k = 1 (strong inversion) ... ln 4 (weak inversion).
    NBV: diode 20u / 2u at half the core current -> a VGA tail (320u / 2u) carries 8 x the core current = pair at the current density of MA.
    The current now changes with temperature (about x 1.7 from -20 to 85 C) while the loads must keep 0.64 VDD / RL for the output
    level 0.36 VDD: each stage output has a PMOS source (gate PCM) for the difference.  PCM comes from a replica (1/8 of a stage half:
    tail, pair device, 8 x RL, one PMOS unit) whose output an OTA holds at 0.36 VDD.  If the tail current falls below the load current
    the sources switch off and the level rises (nothing else happens)."""
    s = Sch("bias_vga", [("NB", "in"), ("NBV", "out"), ("PCM", "out")] + SUP, title="VGA tail bias: gm x R = constant, and the common-mode sources for it")
    s.newrow("constant-gm x R core (VGA pair device), start-up")
    s.pmos("MPA", "a2", "pg", "VDD", W="32u", L="2u", nf=4, m=2)
    s.pmos("MPB", "pg", "pg", "VDD", W="32u", L="2u", nf=4, m=2)
    k = VGA_M["b"]                                           # MA = pair of a "b" stage / 8
    s.nmos("MA2", "a2", "a2", "a", W="%du" % (5 * k), nf=k)
    s.nmos("MA", "a", "a", "VSS", W="%du" % (5 * k), nf=k)
    s.nmos("MCB", "pg", "a2", "b", W="%du" % (5 * k), nf=k, m=4)
    s.nmos("MB", "b", "a", "r", W="%du" % (5 * k), nf=k, m=4)
    s.rpoly("RB", "r", "VSS", mult=BV_RB_N, **VGA_RU)
    s.pmos("MSP", "st", "VSS", "VDD", W="1u", L="20u")
    s.nmos("MSN", "st", "NBV", "VSS", W="8u", L="2u")        # mirror of the core current (NBV is held at 0 by its diode when there is none)
    s.nmos("MSU", "pg", "st", "VSS", W="1u", L="1u")
    s.cmim("CPG", "VDD", "pg", W="20e-6", L="20e-6")
    s.newrow("NBV: half the core current into a 20u / 2u diode")
    s.pmos("MPN", "NBV", "pg", "VDD", W="32u", L="2u", nf=4)
    s.nmos("MND", "NBV", "NBV", "VSS", W="20u", L="2u", nf=2)
    s.cmim("CNB", "NBV", "VSS", W="20e-6", L="20e-6")
    s.newrow("replica of a stage half (1/8) and the level reference 0.36 VDD")
    s.rpoly("RCA", "VDD", "vcm", W="1u", L="34u")
    s.rpoly("RCB", "vcm", "VSS", W="1u", L="25u")
    s.rpoly("RVA", "VDD", "vref", W="1u", L="64u")
    s.rpoly("RVB", "vref", "VSS", W="1u", L="36u")
    k = VGA_M["c"] // 2                                      # 1/2 of a "c" stage half
    s.nmos("MRT", "rs", "NBV", "VSS", W="40u", L="2u", nf=4, m=k)
    s.nmos("MRP", "ro", "vcm", "rs", W="40u", nf=8, m=k)
    for k in range(2):
        s.rpoly("RRL%d" % k, "VDD" if k == 0 else "rl%d" % k, "ro" if k == 1 else "rl%d" % (k + 1), **VGA_RU)
    s.pmos("MRC", "ro", "PCM", "VDD", W=VGA_PC["W"], L=VGA_PC["L"], m=VGA_PC["m"] // 2)
    s.newrow("OTA (NMOS input, 50 uA from NB): PCM so that the replica output = 0.36 VDD")
    s.nmos("MOT", "ot", "NB", "VSS", W="16u", L="2u", nf=2)
    s.nmos("MI1", "o1", "ro", "ot", W="16u", L="1u", nf=2)
    s.nmos("MI2", "PCM", "vref", "ot", W="16u", L="1u", nf=2)
    s.pmos("ML1", "o1", "o1", "VDD", W="8u", L="2u")
    s.pmos("ML2", "PCM", "o1", "VDD", W="8u", L="2u")
    s.cmim("CPC", "VDD", "PCM", W="30e-6", L="30e-6")
    s.save(); s.save_sym()


def if_chain():
    s = Sch("if_chain", [("INP", "in"), ("INN", "in"), ("G1A", "in"), ("G1B", "in"),
                         ("G2A", "in"), ("G2B", "in"), ("G3A", "in"), ("G3B", "in"), ("PB", "in"),
                         ("BWK", "in"), ("BWN", "in"), ("OUTP", "out"), ("OUTN", "out")] + SUP, cols=3, dx=400,
            title="IF chain (GPS/Galileo): VGA1 - SK LPF (Q=0.54) - VGA2 - SK LPF (Q=1.31) - VGA3 - VGA4..5 (fixed, vga_fix); BW ~0.8-7 MHz")
    s.sub("bias_if", "XBIF", dict(PB="PB", NBIF="nbif", PBIF="pbif", **P))
    s.sub("vga", "XV1", dict(INP="INP", INN="INN", GA="G1A", GB="G1B", NB="nbif", OUTP="a1p", OUTN="a1n", **P))
    # bandwidth trim: BWK = 0 opens the 0.36 C2 switches (wider, slow chips), BWN = 1 closes the
    # 0.60 C2 switches (narrower, fast chips); nominal = BWK 1, BWN 0 (BWK = not BWW, inverter at the top level)
    s.sub("sk_lpf1", "XF1", dict(INP="a1p", INN="a1n", PB="pbif", TW="BWK", TN="BWN", OUTP="f1p", OUTN="f1n", **P))
    s.sub("vga", "XV2", dict(INP="f1p", INN="f1n", GA="G2A", GB="G2B", NB="nbif", OUTP="a2p", OUTN="a2n", **P))
    s.newrow()
    s.sub("sk_lpf2", "XF2", dict(INP="a2p", INN="a2n", PB="pbif", TW="BWK", TN="BWN", OUTP="f2p", OUTN="f2n", **P))
    s.sub("vga", "XV3", dict(INP="f2p", INN="f2n", GA="G3A", GB="G3B", NB="nbif", OUTP="a3p", OUTN="a3n", **P))
    s.newrow("fixed gain stages (needed for 20 dB external LNA and 7.5 MHz noise bandwidth): 2 x vga_fix = 3 max-code VGAs")
    s.sub("vga_fix", "XV4", dict(INP="a3p", INN="a3n", NB="nbif", OUTP="a4p", OUTN="a4n", **P))
    s.sub("vga_fix", "XV5", dict(INP="a4p", INN="a4n", NB="nbif", OUTP="OUTP", OUTN="OUTN", **P))
    s.save(); s.save_sym()


# ---------------------------------------------------------------- v2: complex band-pass IF filter (active RC, calibrated)
CB_UNIT = 10.0                      # side of the MIM unit of the filter capacitors, um (0.2 pF)
CB_FIX = 14                         # units always connected; the 4 trim bits add 0..15 units (nominal code 6 = 20 units = 4 pF)
CB_NOM = 6
# per stage: input, feedback and cross-coupling resistor lengths (W = 1 um, ppolyf_u_1k), um
# pole of a stage: -1/(RF C) + j/(RC C); 3-pole Butterworth, centre 4.092 MHz, half width 3 MHz:
#   A  -3.0 + j4.092 MHz,  B  -1.5 + j6.690 MHz,  C  -1.5 + j1.494 MHz;  gain RF/RIN = 2 per stage
CBPF_R = {"A": (4.89, 13.84, 8.60), "B": (10.22, 20.61, 4.99), "C": (12.25, 24.67, 28.55)}
CBPF_ORDER = "ACB"


def opamp_fd():
    """Fully differential two-stage op amp for the active-RC filter.  PMOS input pair (virtual ground at the
    VGA output level, ~0.36 VDD), NMOS common-source second stage, Miller compensation with a zero resistor.
    Stage 1 has a self-biased load (ML gates at the mid point of 2 x 100 kohm between x1 and x2), so the
    second-stage NMOS mirrors the pair current (x 2.67) at every corner.
    Common mode: acts on the second-stage PMOS sources only, and these are fully controlled.  (A loop into
    stage 1 latches: outputs at VDD lift the virtual ground through the filter resistors above the range of
    the PMOS pair, and with the pair off nothing pulls the outputs back.)  The sense node cms is the mean of
    the outputs lifted by a third resistor to VDD (cms = (2 Vout + VDD) / 3) so that the NMOS error pair has
    headroom; the reference VCR = (2 x 0.36 + 1) / 3 VDD comes from a divider, the output level is 0.36 VDD.
    Bias: PB / NB are the ratiometric PBIF / NBIF of bias_if (I = a VDD / Rpoly, ~55 uA units): pair 2 x 220 uA,
    error pair 220 uA, outputs 2 x ~570 uA.  (From the constant-gm bias the filter drew 4.9 ... 26 mA over the
    corners; the response of the active-RC filter does not need a constant gm.)"""
    s = Sch("opamp_fd", [("INP", "in"), ("INN", "in"), ("VCR", "in"), ("PB", "in"), ("NB", "in"),
                         ("OUTP", "out"), ("OUTN", "out")] + SUP,
            title="fully differential two-stage op amp (PMOS input, Miller), 1.6 mA")
    s.newrow("stage 1: PMOS pair (2 x 200 uA), self-biased NMOS load")
    s.pmos("MT", "t", "PB", "VDD", W="32u", L="2u", nf=4, m=8)
    s.pmos("M1", "x1", "INP", "t", b="t", W="120u", L="0.5u", nf=12)
    s.pmos("M2", "x2", "INN", "t", b="t", W="120u", L="0.5u", nf=12)
    s.nmos("ML1", "x1", "ncm", "VSS", W="24u", L="0.5u", nf=3)
    s.nmos("ML2", "x2", "ncm", "VSS", W="24u", L="0.5u", nf=3)
    s.rpoly("RL1", "x1", "ncm", W="1u", L="100u")
    s.rpoly("RL2", "x2", "ncm", W="1u", L="100u")
    s.newrow("stage 2: NMOS common source (mirror of ML x 2.67), Miller 1.2 pF + zero resistor")
    s.nmos("M3", "OUTP", "x1", "VSS", W="64u", L="0.5u", nf=8)
    s.nmos("M4", "OUTN", "x2", "VSS", W="64u", L="0.5u", nf=8)
    s.pmos("MP3", "OUTP", "pcm", "VDD", W="80u", L="1u", nf=10)
    s.pmos("MP4", "OUTN", "pcm", "VDD", W="80u", L="1u", nf=10)
    s.cmim("CC1", "OUTP", "z1", W="24.5e-6", L="24.5e-6")
    s.cmim("CC2", "OUTN", "z2", W="24.5e-6", L="24.5e-6")
    s.rpoly("RZ1", "z1", "x1", W="4u", L="1u")
    s.rpoly("RZ2", "z2", "x2", W="4u", L="1u")
    s.newrow("common mode: sense (2 x 50 kohm + 50 kohm to VDD), NMOS error pair, PMOS diode -> MP3 / MP4 (x 5)")
    s.rpoly("RS1", "OUTP", "cms", W="1u", L="50u")
    s.rpoly("RS2", "OUTN", "cms", W="1u", L="50u")
    s.rpoly("RSU", "VDD", "cms", W="1u", L="50u")
    s.nmos("MTC", "tc", "NB", "VSS", W="64u", L="2u", nf=8)
    s.nmos("MC1", "pcm", "VCR", "tc", W="20u", L="0.5u", nf=2)
    s.nmos("MC2", "VDD", "cms", "tc", W="20u", L="0.5u", nf=2)
    s.pmos("MPD", "pcm", "pcm", "VDD", W="16u", L="1u", nf=2)
    s.save(); s.save_sym()


def cbank():
    """Filter capacitor with 4 trim bits: CB_FIX units fixed + 1 / 2 / 4 / 8 units behind NMOS switches.
    A = virtual-ground side (switches, MIM top plates), B = op amp output side."""
    s = Sch("cbank", [("A", "inout"), ("B", "inout")] + [("T%d" % k, "in") for k in range(4)] + [("VSS", "inout")],
            title="capacitor bank: %d + 0..15 units of %g x %g um MIM" % (CB_FIX, CB_UNIT, CB_UNIT))
    u = "%ge-6" % CB_UNIT
    s.cmim("CF", "A", "B", W=u, L=u, mult=CB_FIX)
    for k in range(4):
        s.cmim("C%d" % k, "n%d" % k, "B", W=u, L=u, mult=1 << k)
        s.nmos("MS%d" % k, "n%d" % k, "T%d" % k, "A", W="%du" % (4 << k), nf=1 << k)
    s.save(); s.save_sym()


def cbpf_stage(st):
    """One complex pole: two lossy integrators (I and Q) cross-coupled through RC.
    yI (sC + 1/RF) = -xI/RIN - yQ/RC,  yQ (sC + 1/RF) = -xQ/RIN + yI/RC  ->  pole -1/(RF C) + j/(RC C)
    (positive frequency: Q lags I by 90 deg for the wanted signal)."""
    rin, rf, rc = CBPF_R[st]
    T = {"T%d" % k: "T%d" % k for k in range(4)}
    s = Sch("cbpf_" + st.lower(), [(n, "in") for n in ("XIP", "XIN", "XQP", "XQN", "VCR", "PB", "NB", "T0", "T1", "T2", "T3")] +
            [(n, "out") for n in ("YIP", "YIN", "YQP", "YQN")] + SUP, cols=6,
            title="complex pole %s: RIN %.2f, RF %.2f, RC %.2f um (W 1 um)" % (st, rin, rf, rc))
    for ch, cp, cn in (("I", "YQP", "YQN"), ("Q", "YIN", "YIP")):
        s.newrow("%s integrator" % ch)
        s.sub("opamp_fd", "XA" + ch, dict(INP="g%sp" % ch, INN="g%sn" % ch, VCR="VCR", PB="PB", NB="NB",
                                          OUTP="Y%sP" % ch, OUTN="Y%sN" % ch, **P))
        for sd, o, x, c in (("P", "n", "X%sP" % ch, cp), ("N", "p", "X%sN" % ch, cn)):
            g = "g%s%s" % (ch, o); y = "Y%s%s" % (ch, sd)
            s.rpoly("RI%s%s" % (ch, sd), x, g, W="1u", L="%.2fu" % rin)
            s.rpoly("RF%s%s" % (ch, sd), y, g, W="1u", L="%.2fu" % rf)
            s.rpoly("RC%s%s" % (ch, sd), c, g, W="1u", L="%.2fu" % rc)
            s.sub("cbank", "XC%s%s" % (ch, sd), dict(A=g, B=y, VSS="VSS", **T))
    s.save(); s.save_sym()


def cbpf():
    T = {"T%d" % k: "T%d" % k for k in range(4)}
    s = Sch("cbpf", [(n, "in") for n in ("XIP", "XIN", "XQP", "XQN", "PB", "NB", "T0", "T1", "T2", "T3")] +
            [(n, "out") for n in ("YIP", "YIN", "YQP", "YQN")] + SUP, cols=3, dx=420,
            title="complex band-pass filter: 3 poles (Butterworth), 4.092 +- 3 MHz, gain 6 dB, order " + CBPF_ORDER)
    s.newrow("reference of the common-mode loops: (2 x 0.36 + 1) / 3 VDD (see opamp_fd), output level 0.36 VDD = the VGA output level")
    s.rpoly("RCA", "VDD", "vcr", W="1u", L="42.7u")
    s.rpoly("RCB", "vcr", "VSS", W="1u", L="57.3u")
    s.cmim("CCM", "vcr", "VSS", W="30e-6", L="30e-6")
    s.newrow()
    n = ["X"] + ["s%d" % k for k in range(1, len(CBPF_ORDER))] + ["Y"]
    for k, st in enumerate(CBPF_ORDER):
        a, b = n[k], n[k + 1]
        io = {}
        for ch in "IQ":
            for sd in "PN":
                io["X" + ch + sd] = (a + ch + sd) if a == "X" else (a + ch.lower() + sd.lower())
                io["Y" + ch + sd] = (b + ch + sd) if b == "Y" else (b + ch.lower() + sd.lower())
        s.sub("cbpf_" + st.lower(), "XS%d" % k, dict(VCR="vcr", PB="PB", NB="NB", **io, **T, **P))
    s.save(); s.save_sym()



def bias_iq():
    """The two bias cells of the v2 IF chain as one cell (one layout module: as two modules they did not fit beside the filter stages)."""
    s = Sch("bias_iq", [(n, "in") for n in ("PB", "NB")] + [(n, "out") for n in ("NBIF", "PBIF", "NBV", "PCM")] + SUP,
            title="IF bias: ratiometric (filter amplifiers) and constant gm x R (gain stages)")
    s.sub("bias_if", "XBIF", dict(PB="PB", NBIF="NBIF", PBIF="PBIF", **P))
    s.sub("bias_vga", "XBV", dict(NB="NB", NBV="NBV", PCM="PCM", **P))
    s.save(); s.save_sym()


def if_iq():
    """v2 IF chain, I and Q together: VGA1 - complex band-pass filter - VGA2 - VGA3 - VGA4..5 (fixed).
    The filter is DC coupled to the VGA1 outputs (2 kohm loads = part of the first filter resistors, level 0.36 VDD)
    and the op amps are biased from the same ratiometric bias as the VGAs."""
    g = ["G1A", "G1B", "G2A", "G2B", "G3A", "G3B"]; T = {"T%d" % k: "T%d" % k for k in range(4)}
    s = Sch("if_iq", [(n, "in") for n in ["INIP", "ININ", "INQP", "INQN"] + g + ["PB", "NB"] + list(T)] +
            [(n, "out") for n in ("OUTIP", "OUTIN", "OUTQP", "OUTQN")] + SUP, cols=4, dx=400,
            title="IF chain v2 (I and Q): VGA1 - complex band-pass 4.092 +- 3 MHz (calibrated) - VGA2 - VGA3 - VGA4..5 (fixed)")
    s.sub("bias_iq", "XB", dict(PB="PB", NB="NB", NBIF="nbif", PBIF="pbif", NBV="nbv", PCM="pcm", **P))
    for c in "IQ":
        s.sub("vgac", "XV1" + c, dict(INP="IN%sP" % c, INN="IN%sN" % c, GA="G1A", GB="G1B", NB="nbv", PC="pcm", OUTP="a1%sp" % c.lower(), OUTN="a1%sn" % c.lower(), **P))
    s.newrow()
    s.sub("cbpf", "XF", dict(XIP="a1ip", XIN="a1in", XQP="a1qp", XQN="a1qn", PB="pbif", NB="nbif",
                             YIP="fip", YIN="fin", YQP="fqp", YQN="fqn", **T, **P))
    for c in "iq":
        s.newrow("%s channel" % c.upper())
        s.sub("vgab", "XV2" + c.upper(), dict(INP="f%sp" % c, INN="f%sn" % c, GA="G2A", GB="G2B", NB="nbv", OUTP="a2%sp" % c, OUTN="a2%sn" % c, **P))
        s.sub("vgab", "XV3" + c.upper(), dict(INP="a2%sp" % c, INN="a2%sn" % c, GA="G3A", GB="G3B", NB="nbv", OUTP="a3%sp" % c, OUTN="a3%sn" % c, **P))
        s.sub("vgab_fix", "XV4" + c.upper(), dict(INP="a3%sp" % c, INN="a3%sn" % c, NB="nbv", OUTP="a4%sp" % c, OUTN="a4%sn" % c, **P))
        s.sub("vgac_fix", "XV5" + c.upper(), dict(PC="pcm", INP="a4%sp" % c, INN="a4%sn" % c, NB="nbv", OUTP="OUT%sP" % c.upper(), OUTN="OUT%sN" % c.upper(), **P))
    s.save(); s.save_sym()


RCCAL_SEG = (12, 13.68)             # replica resistor: segments x length (W = 1 um), um
RCCAL_N = 8                         # charging time in periods of the 16.368 MHz reference


def rc_cal():
    """Replica RC for the calibration of the filter capacitor banks.  EN = 0 holds x at VSS; after EN rises the
    replica resistor (same poly, segments as long as the filter resistors) charges a copy of the capacitor bank:
    x = VDD (1 - exp(-t / RC)).  CK rises RCCAL_N reference periods later and the comparator gives
    OUT = 1 while x is above VDD / 2 (RC too small: more capacitor units needed).  The digital core searches the
    smallest code with OUT = 0.  Everything is a ratio (resistor divider, VDD) or the crystal period.
    The bank is used upside down (A = VSS) so that its switches work at ground."""
    n, l = RCCAL_SEG
    T = {"T%d" % k: "T%d" % k for k in range(4)}
    s = Sch("rc_cal", [("EN", "in"), ("CK", "in")] + [("T%d" % k, "in") for k in range(4)] + [("OUT", "out")] + SUP, cols=4,
            title="RC calibration replica: %d x %.1f um poly + cbank, compared with VDD/2 after %d reference periods" % (n, l, RCCAL_N))
    s.newrow("replica resistor and capacitor bank, reset switch")
    for k in range(n):
        s.rpoly("RR%d" % k, "VDD" if k == 0 else "r%d" % k, "x" if k == n - 1 else "r%d" % (k + 1), W="1u", L="%.2fu" % l)
    s.sub("cbank", "XC", dict(A="VSS", B="x", VSS="VSS", **T))
    s.sub("inv_dig", "XEN", dict(A="EN", Y="enb", **P))
    s.nmos("MR", "x", "enb", "VSS", W="20u", nf=4)
    s.newrow("threshold VDD / 2 and comparator")
    s.rpoly("RTA", "VDD", "vth", W="1u", L="100u")
    s.rpoly("RTB", "vth", "VSS", W="1u", L="100u")
    s.cmim("CTH", "vth", "VSS", W="30e-6", L="30e-6")
    s.sub("sa_comp", "XCMP", dict(INP="x", INN="vth", REFP="vth", REFN="vth", CLK="CK", Q="OUT", QB="outb", **P))
    s.save(); s.save_sym()


# ---------------------------------------------------------------- ADC
def sa_comp():
    s = Sch("sa_comp", [("INP", "in"), ("INN", "in"), ("REFP", "in"), ("REFN", "in"), ("CLK", "in"),
                        ("Q", "out"), ("QB", "out")] + SUP,
            title="StrongARM comparator, decision sign[(INP-INN)-(REFP-REFN)] + SR latch")
    s.newrow("input pairs + tail")
    s.nmos("MT", "t", "CLK", "VSS", W="8u", nf=2)
    s.nmos("M1", "x1", "INP", "t", W="4u")
    s.nmos("M2", "x2", "INN", "t", W="4u")
    s.nmos("M3", "x2", "REFP", "t", W="4u")
    s.nmos("M4", "x1", "REFN", "t", W="4u")
    s.newrow("cross-coupled latch")
    s.nmos("M5", "on", "op", "x1", W="2u")
    s.nmos("M6", "op", "on", "x2", W="2u")
    s.pmos("M7", "on", "op", "VDD", W="2u")
    s.pmos("M8", "op", "on", "VDD", W="2u")
    s.newrow("reset switches")
    s.pmos("M9", "on", "CLK", "VDD", W="1u")
    s.pmos("M10", "op", "CLK", "VDD", W="1u")
    s.pmos("M11", "x1", "CLK", "VDD", W="1u")
    s.pmos("M12", "x2", "CLK", "VDD", W="1u")
    s.newrow("isolation inverters (state-independent load on op/on) + NOR SR latch")
    s.sub("inv_dig", "XI1", dict(A="op", Y="opb", **P))
    s.sub("inv_dig", "XI2", dict(A="on", Y="onb", **P))
    s.sub("nor2", "XS1", dict(A="opb", B="QB", Y="Q", **P))
    s.sub("nor2", "XS2", dict(A="onb", B="Q", Y="QB", **P))
    s.save(); s.save_sym()


def adc2b():
    s = Sch("adc2b", [("INP", "in"), ("INN", "in"), ("CLK", "in"), ("SIGN", "out"), ("MAG", "out")] + SUP,
            cols=4, dx=320,
            title="2-bit sign/magnitude ADC (MAX2769 compatible format), threshold +-0.15 V diff")
    s.newrow("threshold ladder (VCM = 0.363 VDD = 1.20 V = IF output CM, set by bias_if)")
    s.rpoly("RL0", "VDD", "thp", W="10u", L="40.1u")
    s.rpoly("RL1", "thp", "thm", W="10u", L="1.4u")
    s.rpoly("RL2", "thm", "thn", W="10u", L="1.4u")
    s.rpoly("RL3", "thn", "VSS", W="10u", L="22.3u")
    s.cmim("CT1", "thp", "VSS", W="50e-6", L="50e-6")
    s.cmim("CT2", "thm", "VSS", W="50e-6", L="50e-6")
    s.cmim("CT3", "thn", "VSS", W="50e-6", L="50e-6")
    s.newrow("comparators")
    s.sub("sa_comp", "XCS", dict(INP="INP", INN="INN", REFP="thm", REFN="thm", CLK="CLK", Q="SIGN", QB="sb", **P))
    s.sub("sa_comp", "XCH", dict(INP="INP", INN="INN", REFP="thp", REFN="thn", CLK="CLK", Q="qh", QB="qhb", **P))
    s.sub("sa_comp", "XCL", dict(INP="INP", INN="INN", REFP="thn", REFN="thp", CLK="CLK", Q="ql", QB="qlb", **P))
    s.newrow("MAG = (v > +Vth) OR (v < -Vth)")
    s.sub("nand2", "XM", dict(A="qhb", B="ql", Y="MAG", **P))
    s.save(); s.save_sym()


# ---------------------------------------------------------------- PLL
def nand3(name="nand3", wn="3u", wp="2u"):
    s = Sch(name, [("A", "in"), ("B", "in"), ("C", "in"), ("Y", "out")] + SUP, title="NAND3")
    s.nmos("MN1", "Y", "A", "n1", W=wn)
    s.nmos("MN2", "n1", "B", "n2", W=wn)
    s.nmos("MN3", "n2", "C", "VSS", W=wn)
    s.pmos("MP1", "Y", "A", "VDD", W=wp)
    s.pmos("MP2", "Y", "B", "VDD", W=wp)
    s.pmos("MP3", "Y", "C", "VDD", W=wp)
    s.save(); s.save_sym()


def dff_r():
    """74-style 6-NAND positive-edge DFF with active-low clear, D tied high."""
    s = Sch("dff_r", [("CK", "in"), ("RB", "in"), ("Q", "out")] + SUP, cols=3, dx=320,
            title="Edge DFF (D=1) with async clear for PFD")
    s.sub("nand2", "X1", dict(A="n4", B="n2", Y="n1", **P))
    s.sub("nand3", "X2", dict(A="n1", B="CK", C="RB", Y="n2", **P))
    s.sub("nand3", "X3", dict(A="n2", B="CK", C="n4", Y="n3", **P))
    s.sub("nand2", "X4", dict(A="n3", B="RB", Y="n4", **P))
    s.sub("nand2", "X5", dict(A="n2", B="qb", Y="Q", **P))
    s.sub("nand3", "X6", dict(A="Q", B="n3", C="RB", Y="qb", **P))
    s.save(); s.save_sym()


def pfd():
    s = Sch("pfd", [("REF", "in"), ("FB", "in"), ("UP", "out"), ("UPB", "out"), ("DN", "out"),
                    ("DNB", "out")] + SUP, cols=4, dx=300,
            title="Tri-state PFD with reset delay (anti dead-zone)")
    s.sub("dff_r", "XU", dict(CK="REF", RB="rb", Q="UP", **P))
    s.sub("dff_r", "XD", dict(CK="FB", RB="rb", Q="DN", **P))
    s.sub("nand2", "XR", dict(A="UP", B="DN", Y="r0", **P))
    s.sub("inv_dig", "XD1", dict(A="r0", Y="r1", **P))
    s.sub("inv_dig", "XD2", dict(A="r1", Y="r2", **P))
    s.sub("inv_dig", "XD3", dict(A="r2", Y="r3", **P))
    s.sub("inv_dig", "XD4", dict(A="r3", Y="rb", **P))
    s.sub("inv_dig", "XO1", dict(A="UP", Y="UPB", **P))
    s.sub("inv_dig", "XO2", dict(A="DN", Y="DNB", **P))
    s.save(); s.save_sym()


def cp():
    """HI = 1 adds an identical second leg (Icp x2) behind static enable switches.
    Used for band B=11 (SS): Kvco there drops to ~120 MHz/V, fc falls to 0.31 MHz near the
    loop-filter zero (257 kHz) and PM to 45 deg (38 deg with R/C spread); x2 restores ~55 deg.
    Current steering: while a switch is off its source current flows into vd, which a unity-gain
    buffer holds at OUT.  With plain switches nc fell to 0 V (pc rose to VDD) between pulses and
    charging it back from OUT took 55 fC (TT) / 123 fC (FF) per period -> static phase offset
    0.4-0.9 ns, the C2 ripple step and the reference spur (-37 dBc FF, PEX).
    The steering switch always toggles after the OUT switch (OUT one on first, off first): pc / nc
    excursions while both are off then empty into vd, not OUT.  PMOS: UPB -> inverter -> upd
    (driving the steer PMOS with UP itself let pc charge ~0.1 ns per pulse: +30 fC up);
    NMOS: DN -> DNB already lags by one inverter.
    PMOS switches 8u (MPE2 24u): with 4u they dropped ~0.4 V and at SS / HI = 1 Iup sagged to
    342 uA at VCTRL 2.5 V (0.28 ns offset); 12u fixes the sag but adds switch-charge offset."""
    s = Sch("cp", [("UPB", "in"), ("DN", "in"), ("DNB", "in"), ("PB", "in"), ("NB", "in"),
                   ("HI", "in"), ("OUT", "out")] + SUP,
            title="Current-steering charge pump, Icp = 100 uA (x2 when HI = 1), vd buffered to OUT")
    s.sub("inv_dig", "XUD", dict(A="UPB", Y="upd", **P))
    s.pmos("MPC", "pc", "PB", "VDD", W="32u", L="2u", nf=4, m=2)
    s.pmos("MPS", "OUT", "UPB", "pc", W="8u", nf=2)
    s.pmos("MPD", "vd", "upd", "pc", W="8u", nf=2)
    s.nmos("MNS", "OUT", "DN", "nc", W="2u")
    s.nmos("MND", "vd", "DNB", "nc", W="2u")
    s.nmos("MNC", "nc", "NB", "VSS", W="16u", L="2u", nf=2, m=2)
    s.newrow("boost leg (HI = 1)")
    s.sub("inv_dig", "XHI", dict(A="HI", Y="hib", **P))
    s.pmos("MPC2", "pc2", "PB", "VDD", W="32u", L="2u", nf=4, m=2)
    s.pmos("MPE2", "pe2", "hib", "pc2", W="24u", nf=4)
    s.pmos("MPS2", "OUT", "UPB", "pe2", W="8u", nf=2)
    s.pmos("MPD2", "vd", "upd", "pe2", W="8u", nf=2)
    s.nmos("MNS2", "OUT", "DN", "ne2", W="2u")
    s.nmos("MND2", "vd", "DNB", "ne2", W="2u")
    s.nmos("MNE2", "ne2", "HI", "nc2", W="4u", nf=2)
    s.nmos("MNC2", "nc2", "NB", "VSS", W="16u", L="2u", nf=2, m=2)
    s.newrow("unity-gain buffer vd = OUT (NMOS pair, 50 uA tail from NB): sinks / sources the up / down mismatch")
    s.nmos("MBT", "bt", "NB", "VSS", W="16u", L="2u", nf=2)
    s.nmos("MB1", "b1", "OUT", "bt", W="8u", L="1u", nf=2)
    s.nmos("MB2", "vd", "vd", "bt", W="8u", L="1u", nf=2)
    s.pmos("MBL1", "b1", "b1", "VDD", W="8u", L="1u", nf=2)
    s.pmos("MBL2", "vd", "b1", "VDD", W="8u", L="1u", nf=2)
    s.cmim("CVD", "vd", "VSS", W="32e-6", L="32e-6")
    s.save(); s.save_sym()


def loop_filter():
    s = Sch("loop_filter", [("VC", "inout"), ("VT", "out"), ("VSS", "inout")],
            title="2nd-order passive loop filter: R=10k, C1=60p, C2=5p (on-chip MIM); VCO tap VT from C2 via 2k / 0.75p")
    s.rpoly("RZ", "VC", "z", W="1u", L="10u")
    s.cmim("C1", "z", "VSS", W="77e-6", L="77e-6", mult=5)
    s.cmim("C2", "VC", "VSS", W="49.5e-6", L="49.5e-6")
    # the VCO tunes from C2's plate, not from the CP output: in the layout the CP current pulses
    # dropped ~0.4 kohm of wiring (260-440 mV spikes at the VCO pin, PEX).  Behind RVT the pin is
    # high-impedance: with 0.8 pF the ~14 fF from FS/FB/REFCK kicked it 20-30 mV every half
    # period (-22 dBc TT).  SEP now keeps them < 0.1 fF; 1.5 pF (pole ~100 MHz) costs FF ~1.5 deg PM
    # (4 pF: ~6 deg) and still damps the residual kicks.
    # Quarter slot: the whole filter at 2x impedance (R x2, C /2) with the CP current halved
    # (current-source m 4 -> 2): same loop, half the C1 area
    s.rpoly("RVT", "VC", "VT", W="2u", L="4u")
    s.cmim("C3", "VT", "VSS", W="19.45e-6", L="19.45e-6")
    s.save(); s.save_sym()


def selfbias_buf(name, cin, rf_len, wn, wp):
    s = Sch(name, [("IN", "in"), ("OUT", "out")] + SUP,
            title="%s: AC-coupled self-biased inverter (level restore to 3.3 V)" % name)
    s.cmim("CIN", "IN", "a", W="%se-6" % cin, L="%se-6" % cin)
    s.rpoly("RF", "a", "b", W="1u", L=rf_len)
    s.nmos("MN1", "b", "a", "VSS", W=wn)
    s.pmos("MP1", "b", "a", "VDD", W=wp)
    s.nmos("MN2", "OUT", "b", "VSS", W=wn)
    s.pmos("MP2", "OUT", "b", "VDD", W=wp)
    s.save(); s.save_sym()


def div2():
    s = Sch("div2", [("CK", "in"), ("Q", "out"), ("QB", "out")] + SUP, title="TSPC divide-by-2")
    s.sub("tspc_dff", "XF", dict(D="QB", CK="CK", Q="Q", QB="QB", **P))
    s.save(); s.save_sym()


def div3():
    s = Sch("div3", [("CK", "in"), ("Q", "out")] + SUP, title="Divide-by-3: D1=NOR(Q1,Q2), D2=Q1")
    s.sub("tspc_dff", "XF1", dict(D="d1", CK="CK", Q="Q", QB="q1b", **P))
    s.sub("tspc_dff", "XF2", dict(D="Q", CK="CK", Q="q2", QB="q2b", **P))
    s.sub("nor2", "XN", dict(A="Q", B="q2", Y="d1", **P))
    s.save(); s.save_sym()


def div48():
    s = Sch("div48", [("CK", "in"), ("FS", "out"), ("FB", "out")] + SUP, cols=4, dx=300,
            title="Fixed /48 = /2/2/2 (TSPC) /3 /2 from the 785.664 MHz ring phase. FB = FS = 16.368 MHz (PFD + ADC clock)")
    s.sub("div2", "XD1", dict(CK="CK", Q="c2", QB="c2b", **P))
    s.sub("div2", "XD2", dict(CK="c2", Q="c4", QB="c4b", **P))
    s.sub("div2", "XD3", dict(CK="c4", Q="c8", QB="c8b", **P))
    s.newrow("/3 is clocked from the lightly loaded c8 (TSPC needs sharp edges); FS = buffered FB")
    s.sub("div3", "XD5", dict(CK="c8", Q="c24", **P))
    s.sub("div2", "XD6", dict(CK="c24", Q="FB", QB="c48b", **P))
    s.sub("inv_lo1", "XFB1", dict(A="FB", Y="fbi", **P))
    s.sub("inv_lo2", "XFB2", dict(A="fbi", Y="FS", **P))
    s.save(); s.save_sym()


def pll_core():
    # the reference buffer (refbuf) is outside, on VDDV: its sine-input threshold follows its
    # supply, and VDD ripple moved the REFCK edges (x96 into the LO phase: -8 dBc at 20 mVp, 1 MHz)
    s = Sch("pll_core", [("REFCK", "in"), ("LO", "in"), ("NB", "in"), ("PB", "in"),
                         ("ICP2", "in"), ("VCTRL", "out"), ("FS", "out"), ("FB", "out")] + SUP,
            cols=4, dx=300,
            title="Integer-N PLL core: fREF = 16.368 MHz (TCXO), ring 785.664 MHz / 48 (LO = 2 x ring = 1571.328 MHz)")
    s.sub("divbuf", "XDB", dict(IN="LO", OUT="ck", **P))
    s.sub("div48", "XDIV", dict(CK="ck", FS="FS", FB="FB", **P))
    # REFCK comes from the VDDV domain (refbuf): series R + diode clamps to this domain's rails
    # in front of the PFD gates (CDM between the domains, which only share VSS); ~1 kohm x ~20 fF
    # (clamp gates from tie-high / tie-low devices, not the rails: a gate on the rail's M3 spine
    # alone failed the via3 antenna ratio, KLayout ANT.11.  MTX diode -> tx ~ 0: MTHI pulls thi
    # to VDD, MTLO pulls tlo to VSS; no second stable state)
    s.rpoly("RREF", "REFCK", "refck_i", W="2u", L="2u")
    s.nmos("MCLN", "refck_i", "tlo", "VSS", W="2u")
    s.pmos("MCLP", "refck_i", "thi", "VDD", W="2u")
    s.nmos("MTX", "tx", "tx", "VSS", W="1u")
    s.pmos("MTHI", "thi", "tx", "VDD", W="1u")
    s.nmos("MTLO", "tlo", "thi", "VSS", W="1u")
    s.newrow()
    s.sub("pfd", "XPFD", dict(REF="refck_i", FB="FB", UP="up", UPB="upb", DN="dn", DNB="dnb", **P))
    # ICP2 (SPI bit 16) is set by firmware, not tied to the band: B=11 is needed only by hot SS chips
    # (Kvco ~120 MHz/V); cold SS chips at B=11 have Kvco ~600 MHz/V, where Icp x2 would push fc to ~2 MHz.
    s.sub("cp", "XCP", dict(UPB="upb", DN="dn", DNB="dnb", PB="PB", NB="NB", HI="ICP2", OUT="vcp", **P))
    s.sub("loop_filter", "XLF", dict(VC="vcp", VT="VCTRL", VSS="VSS"))
    s.save(); s.save_sym()


# ---------------------------------------------------------------- supply decoupling
DECAP = (5, 22)                  # v2: units x fingers (v1: 13 x 16).  The RC calibration block took 171 um of the decap's place in the LNA row


def decap(n=DECAP[0], nf=DECAP[1]):
    """VDD - VSS decoupling: the chip's own supply current through the VDDA / VSS bond
    wires moved the on-chip VDD 72 mVpp with only the ~30 pF of parasitics.  NMOS gate capacitance
    (4.0 fF/um^2 in inversion, twice the MIM density; quarter slot) instead of 7 x 95 um MIM:
    n x nf fingers of 30 x 5 um (L = 5 um: finger RC ~0.2 ns, effective far above the 245 MHz
    bond-wire resonance).  v1: 13 x 16 fingers, ~125 pF; v2: 5 x 22 fingers, ~66 pF."""
    s = Sch("decap", SUP, title="VDD decoupling: %d x %d NMOS fingers 30/5 um (~%.0f pF)" % (n, nf, n * nf * 0.6))
    for k in range(n):
        s.nmos("MD%d" % k, "VSS", "VDD", "VSS", W="%du" % (30 * nf), L="5u", nf=nf)
    s.save(); s.save_sym()


# ---------------------------------------------------------------- AFC DAC
def vmon_buf():
    """Unity-gain buffer for the VCTRL monitor pin (5-transistor OTA, NMOS input, 50 uA tail from NB).
    Follows 0.8-2.9 V within 12 mV; the loop filter only sees the input gate (~30 fF, no DC path)."""
    s = Sch("vmon_buf", [("IN", "in"), ("NB", "in"), ("OUT", "out")] + SUP,
            title="VCTRL monitor buffer: unity-gain 5T OTA, 100 uA")
    s.nmos("MT", "t", "NB", "VSS", W="16u", L="2u", nf=2)
    s.nmos("M1", "x", "IN", "t", W="16u", L="1u", nf=2)
    s.nmos("M2", "OUT", "OUT", "t", W="16u", L="1u", nf=2)
    s.pmos("MP1", "x", "x", "VDD", W="8u", L="2u", nf=2)
    s.pmos("MP2", "OUT", "x", "VDD", W="8u", L="2u", nf=2)
    s.save(); s.save_sym()


VCW = dict(R1=28.8, R2=44.2, R3=22.3, HA=4.7, HB=1.9)     # resistor string of vc_win, um at W = 1 um (1.115 kohm / um)


def vc_win():
    """Window comparators on the (buffered) VCO control voltage for the automatic band / charge-pump selection in the digital core.
    HI = 1: IN above 0.712 VDD (2.35 V at 3.3 V): the band is too slow -> next band, or charge pump x 2 in the last band
    LO = 1: IN below 0.270 VDD (0.89 V): the band is too fast -> band before
    Thresholds from one resistor string on the VCO supply (the tuning range scales with it), hysteresis 45 mV each by switching a
    short piece at the bottom of the string (HA shorted while HI = 1, HB opened while LO = 1).
    HI: NMOS-input two-stage comparator; LO: PMOS-input (0.9 V is too low for an NMOS pair), its bias mirrored from NB inside the cell.
    Both outputs only move when the PLL leaves the window: nothing switches in normal operation."""
    s = Sch("vc_win", [("IN", "in"), ("NB", "in"), ("HI", "out"), ("LO", "out")] + SUP, title="VCTRL window comparators (band selection): HI > 0.712 VDD, LO < 0.27 VDD, hysteresis 45 mV")
    s.newrow("threshold string (112 kohm, 30 uA) with the hysteresis switches")
    s.rpoly("R1", "VDD", "th", W="1u", L="%.1fu" % VCW["R1"])
    s.rpoly("R2", "th", "tl", W="1u", L="%.1fu" % VCW["R2"])
    s.rpoly("R3", "tl", "ha", W="1u", L="%.1fu" % VCW["R3"])
    s.rpoly("RHA", "ha", "hb", W="1u", L="%.1fu" % VCW["HA"])
    s.rpoly("RHB", "hb", "VSS", W="1u", L="%.1fu" % VCW["HB"])
    s.nmos("MHA", "ha", "HI", "hb", W="8u", L="0.5u", nf=2)
    s.nmos("MHB", "hb", "lob", "VSS", W="8u", L="0.5u", nf=2)
    s.cmim("CTH", "th", "VSS", W="15e-6", L="15e-6")
    s.cmim("CTL", "tl", "VSS", W="15e-6", L="15e-6")
    s.newrow("HI comparator: NMOS input, PMOS second stage")
    s.nmos("MT1", "t1", "NB", "VSS", W="16u", L="2u", nf=2)
    s.nmos("M1A", "x1", "th", "t1", W="16u", L="1u", nf=2)
    s.nmos("M1B", "y1", "IN", "t1", W="16u", L="1u", nf=2)
    s.pmos("MP1A", "x1", "x1", "VDD", W="8u", L="2u", nf=2)
    s.pmos("MP1B", "y1", "x1", "VDD", W="8u", L="2u", nf=2)
    s.pmos("MP1C", "z1", "y1", "VDD", W="16u", L="0.5u", nf=2)
    s.nmos("MT1C", "z1", "NB", "VSS", W="4u", L="2u")
    s.sub("inv_dig", "XH1", dict(A="z1", Y="hib", **P))
    s.sub("inv_dig", "XH2", dict(A="hib", Y="HI", **P))
    s.newrow("LO comparator: PMOS input (bias mirrored from NB), NMOS second stage")
    s.nmos("MTM", "pbl", "NB", "VSS", W="16u", L="2u", nf=2)
    s.pmos("MPM", "pbl", "pbl", "VDD", W="16u", L="2u", nf=2)
    s.pmos("MT2", "t2", "pbl", "VDD", W="16u", L="2u", nf=2)
    s.pmos("M2A", "x2", "IN", "t2", b="t2", W="16u", L="1u", nf=2)
    s.pmos("M2B", "y2", "tl", "t2", b="t2", W="16u", L="1u", nf=2)
    s.nmos("MN2A", "x2", "x2", "VSS", W="8u", L="2u", nf=2)
    s.nmos("MN2B", "y2", "x2", "VSS", W="8u", L="2u", nf=2)
    s.nmos("MN2C", "z2", "y2", "VSS", W="8u", L="0.5u", nf=2)
    s.pmos("MT2C", "z2", "pbl", "VDD", W="4u", L="2u")
    s.sub("inv_dig", "XL1", dict(A="z2", Y="lob", **P))
    s.sub("inv_dig", "XL2", dict(A="lob", Y="LO", **P))
    s.save(); s.save_sym()


def afc_dac():
    pins = [("D%d" % i, "in") for i in range(8)] + [("OUT", "out")] + SUP
    s = Sch("afc_dac", pins, cols=4, dx=300,
            title="AFC DAC: 8-bit R-2R (R = 10 k) for VCTCXO steering (common clock-drift correction)")
    # 2026-11-13 (review A-7): W 1u -> 2u, L x2 (4x the area: sigma(dR/R) halves; with 2 %.um
    # matching the 127 -> 128 step was sigma 0.71 LSB and 8 % of the chips non-monotonic)
    s.rpoly("RT", "n0", "VSS", W="2u", L="40u")
    for i in range(8):
        s.newrow("bit %d" % i)
        s.sub("inv_dig", "XA%d" % i, dict(A="D%d" % i, Y="db%d" % i, **P))
        # ladder driver: Ron(N) ~ Ron(P) and << 2R, else the MSB step is off by several LSB
        s.sub("inv_dac", "XB%d" % i, dict(A="db%d" % i, Y="dr%d" % i, **P))
        node = lambda k: "OUT" if k == 7 else "n%d" % k
        s.rpoly("R2_%d" % i, "dr%d" % i, node(i), W="2u", L="40u")
        if i < 7:
            # L 20.1u (not 20u; 20.2u gives +0.75 LSB in PEX): cancels the driver Ron + wire resistance in series with each 2R leg
            # (PEX: 127 -> 128 step -0.76 LSB with 20u; 0.1u = 0.41 LSB, scripts/review/afc_geom.py)
            s.rpoly("R1_%d" % i, node(i), node(i + 1), W="2u", L="20.1u")
    s.save(); s.save_sym()



# ---------------------------------------------------------------- SPI
def tg(s, name, a, b, gn, gp):
    s.nmos(name + "N", a, gn, b, W="1u")
    s.pmos(name + "P", a, gp, b, W="2u")


def dffr_s():
    """Static master-slave positive-edge DFF with async active-high reset (Q=0)."""
    s = Sch("dffr_s", [("D", "in"), ("CK", "in"), ("RST", "in"), ("Q", "out")] + SUP, cols=4, dx=300,
            title="Static TG master-slave DFF, async reset (SPI shift register)")
    s.sub("inv_dig", "XCI", dict(A="CK", Y="ckb", **P))
    s.newrow("master (transparent CK=0)")
    tg(s, "T1", "D", "m", "ckb", "CK")
    s.sub("nor2", "XM", dict(A="m", B="RST", Y="mb", **P))
    s.sub("inv_dig", "XMF", dict(A="mb", Y="mf", **P))
    tg(s, "T2", "mf", "m", "CK", "ckb")
    s.newrow("slave (transparent CK=1)")
    tg(s, "T3", "mb", "sl", "CK", "ckb")
    s.sub("nor2", "XS", dict(A="sl", B="RST", Y="Q", **P))
    s.sub("inv_dig", "XSF", dict(A="Q", Y="sf", **P))
    tg(s, "T4", "sf", "sl", "ckb", "CK")
    s.save(); s.save_sym()


def latch_s():
    s = Sch("latch_s", [("D", "in"), ("EN", "in"), ("Q", "out")] + SUP,
            title="Static D latch, transparent when EN=1")
    s.sub("inv_dig", "XEI", dict(A="EN", Y="enb", **P))
    tg(s, "TI", "D", "l", "EN", "enb")
    s.sub("inv_dig", "X1", dict(A="l", Y="lb", **P))
    s.sub("inv_dig", "X2", dict(A="lb", Y="Q", **P))
    tg(s, "TF", "Q", "l", "enb", "EN")
    s.save(); s.save_sym()


SPI_MAP = ["IG1A", "IG1B", "IG2A", "IG2B", "IG3A", "IG3B", "B0", "B1"] + ["AFC%d" % i for i in range(8)] + ["ICP2"] + ["RCT%d" % i for i in range(4)]
SPI_INV = ("AFC7", "RCT1", "RCT2")      # outputs that are 1 after reset: AFC mid scale, filter capacitor code 6 (nominal)
SPI_BITS = 24   # frame length (3 bytes); bits 23..21 have no output latch here (chip: manual / automatic selection, chip_core.sv)


def spi_regs():
    """3-wire SPI (mode 0, MSB first, 24-bit frame, write only).
    reg[23:21] no latch (on the chip: manual instead of automatic for VCO / AGC / RC, see chip_core.sv),
    reg[20:17] = capacitor code of the IF filter XOR 6 (0 = nominal), reg[16] = ICP2 (charge pump x2),
    reg[15:8] = AFC code XOR 0x80 (0 = mid scale), reg[7:6] = B1,B0, reg[5:0] = IG3B..IG1A.
    Shift register clocked by SCLK while CS_N=0; output latches transparent while CS_N=1,
    so outputs update on the CS_N rising edge.  Power-on reset -> all register bits 0."""
    s = Sch("spi_regs", [("SCLK", "in"), ("SDI", "in"), ("CS_N", "in")] +
            [(n, "out") for n in SPI_MAP] + SUP, cols=4, dx=300,
            title="SPI register: 24 bit, mode 0, MSB first; POR defaults: gain min, band 00, AFC mid scale, Icp x1")
    s.newrow("CS_N pull-up, clock gating, power-on reset (RC 200k x 10p)")
    s.rpoly("RPU", "VDD", "CS_N", W="1u", L="100u")
    s.sub("inv_dig", "XSCB", dict(A="SCLK", Y="sclkb", **P))
    s.sub("nor2", "XSCG", dict(A="CS_N", B="sclkb", Y="sck", **P))
    s.rpoly("RPOR", "VDD", "pr", W="1u", L="200u")
    s.cmim("CPOR", "pr", "VSS", W="70e-6", L="70e-6")
    s.sub("inv_dig", "XP1", dict(A="pr", Y="por1", **P))
    s.sub("inv_dig", "XP2", dict(A="por1", Y="por2", **P))
    s.sub("inv_dig", "XP3", dict(A="por2", Y="rst", **P))
    for i in range(SPI_BITS):
        if i % 4 == 0:
            s.newrow("shift register stages %d-%d" % (i, i + 3))
        s.sub("dffr_s", "XR%d" % i, dict(D="SDI" if i == 0 else "r%d" % (i - 1), CK="sck", RST="rst",
                                         Q="r%d" % i, **P))
    s.newrow("output latches (after 16 clocks shift stage i holds frame bit i; MSB sent first)")
    for i in range(len(SPI_MAP)):
        out = SPI_MAP[i]
        if out in SPI_INV:
            s.sub("latch_s", "XL%d" % i, dict(D="r%d" % i, EN="CS_N", Q=out.lower() + "n", **P))
            s.sub("inv_dig", "X" + out, dict(A=out.lower() + "n", Y=out, **P))
        else:
            s.sub("latch_s", "XL%d" % i, dict(D="r%d" % i, EN="CS_N", Q=out, **P))
    s.save(); s.save_sym()


# ---------------------------------------------------------------- TOP
def top(name="gnss_afe_top", with_spi=True):
    """with_spi=False: the analog hard macro (gnss_afe_analog) for the wafer.space chip;
    the SPI registers are then standard-cell logic in chip_core and drive the 19 controls."""
    # v2: the macro also has the pins of the automatic adjustments in the digital core:
    #   RC calibration: CAL_EN, CAL_CK and the capacitor code of the replica CALT0..3 in, CAL_OUT back
    #                   (the replica has its own code, so that a measurement does not touch the filter)
    #   VCO band:       VC_HI, VC_LO = control voltage above / below the window (vc_win)
    # in the SPI variant (manual control only) the replica is off and the window comparators are left out
    CAL = ["CAL_EN", "CAL_CK"] + ["CALT%d" % k for k in range(4)]; MOUT = ["CAL_OUT", "VC_HI", "VC_LO"]
    ctl = [("SCLK", "in"), ("SDI", "in"), ("CS_N", "in")] if with_spi else [(n, "in") for n in SPI_MAP + CAL]
    pins = [("RFIN", "in"), ("REFIN", "in")] + ctl + [
            ("I_SIGN", "out"), ("I_MAG", "out"), ("Q_SIGN", "out"), ("Q_MAG", "out"),
            ("CLKOUT", "out"), ("AFCOUT", "out"), ("VCTRL", "out")] + ([] if with_spi else [(n, "out") for n in MOUT]) + [("VDDV", "inout")] + SUP
    s = Sch(name, pins, cols=3, dx=420, dy=260,
            title="GNSS AFE (GPS L1 C/A + Galileo E1) for GF180MCU - %s" %
                  ("top level, 15 pins, on-chip NC-LNA, SPI control" if with_spi else
                   "analog hard macro (SPI registers in the digital core)"))
    if with_spi:
        s.newrow("SPI control registers")
        d = {n: n for n in SPI_MAP}
        d.update(SCLK="SCLK", SDI="SDI", CS_N="CS_N", **P)
        s.sub("spi_regs", "XSPI", d)
    s.newrow("bias + LO generation")
    s.sub("bias_gen", "XBIAS", dict(NB="nb", PB="pb", **P))
    # macro: the VCTRL pin is a monitor behind 10 kohm (isolates the pad's ~0.9 pF ESD
    # capacitance and leakage from the loop filter)
    # 2026-11-13 (review A-2): a DC load on the pin still reached the loop filter through RMON
    # (10 Mohm probe: reference spur -39 dBc, 1 Mohm: -19 dBc) -> unity-gain buffer in front of RMON
    # (both top-level variants: the VCTRL pin is the buffered monitor, the loop node is vctrl)
    vc = "vctrl"
    # (on the VCO supply: sits in the VCO row, and the noisier VDD stays away from the loop node)
    s.sub("vmon_buf", "XMON", dict(IN="vctrl", NB="nb", OUT="vmon", VDD="VDDV", VSS="VSS"))
    s.rpoly("RMON", "VCTRL", "vmon", W="1u", L="10u")
    if not with_spi:
        s.sub("vc_win", "XWIN", dict(IN="vmon", NB="nb", HI="VC_HI", LO="VC_LO", VDD="VDDV", VSS="VSS"))
    lo = {n: n.lower() for n in LOPH}
    # the VCO runs from its own supply pin VDDV (external low-noise LDO): supply ripple on the
    # shared VDD (SPI, ADC, dividers) would phase-modulate the LO (pushing ~45 MHz/V)
    s.sub("vco_ring4", "XVCO", dict(VCTRL=vc, B0="B0", B1="B1", NB="nb", CK="ckr", VR="vr", **lo, VDD="VDDV", VSS="VSS"))
    # reference buffer on VDDV too (next to the REFIN pad, in the VCO row)
    s.sub("refbuf", "XRB", dict(IN="REFIN", OUT="refck", VDD="VDDV", VSS="VSS"))
    s.sub("pll_core", "XPLL", dict(REFCK="refck", LO="ckr", NB="nb", PB="pb", ICP2="ICP2", VCTRL=vc,
                                   FS="fs", FB="fb", **P))
    s.newrow("RF (single-ended 50 ohm) -> noise-cancelling LNA -> I/Q mixers")
    s.sub("lna_nc", "XLNA", dict(RFIN="RFIN", PB="pb", OUTP="rfp", OUTN="rfn", **P))
    s.sub("mixer_iq", "XMIX", dict(RFP="rfp", RFN="rfn", NB="nb", IFIP="mip", IFIN="min", IFQP="mqp",
                                   IFQN="mqn", **lo, **P))
    s.sub("if_iq", "XIF", dict(INIP="mip", ININ="min", INQP="mqp", INQN="mqn", G1A="IG1A", G1B="IG1B", G2A="IG2A", G2B="IG2B", G3A="IG3A", G3B="IG3B",
                               PB="pb", NB="nb", T0="RCT0", T1="RCT1", T2="RCT2", T3="RCT3", OUTIP="aip", OUTIN="ain", OUTQP="aqp", OUTQN="aqn", **P))
    c = dict(EN="VSS", CK="VSS", OUT="calo") if with_spi else dict(EN="CAL_EN", CK="CAL_CK", OUT="CAL_OUT")
    c.update({"T%d" % k: ("RCT%d" if with_spi else "CALT%d") % k for k in range(4)})
    s.sub("rc_cal", "XCAL", dict(**c, **P))
    s.newrow("2-bit ADCs (sampled at fLO/96 = 16.368 MHz), clock out, AFC DAC")
    s.sub("adc2b", "XADI", dict(INP="aip", INN="ain", CLK="fs", SIGN="I_SIGN", MAG="I_MAG", **P))
    s.sub("adc2b", "XADQ", dict(INP="aqp", INN="aqn", CLK="fs", SIGN="Q_SIGN", MAG="Q_MAG", **P))
    s.sub("inv_lo2", "XCKO1", dict(A="fs", Y="fsb", **P))
    s.sub("inv_lo2", "XCKO2", dict(A="fsb", Y="CLKOUT", **P))
    d = {"D%d" % i: "AFC%d" % i for i in range(8)}
    d.update(OUT="AFCOUT", **P)
    s.sub("afc_dac", "XAFC", d)
    s.sub("decap", "XDEC", dict(**P))
    s.save(); s.save_sym()


if __name__ == "__main__":
    inv("inv_dig", "1u", "2u")
    inv("inv_lo1", "2u", "4u", 1, 1)
    inv("inv_lo2", "6u", "12u", 2, 4)
    inv("inv_dac", "8u", "24u", 2, 4)
    nand2(); nor2(); nand3()
    tspc_dff()
    vco_core(); vco_ring4()
    bias_gen(); bias_if()
    lna_nc(); mixer_iq()
    vga(); vga_fix(); [f(k) for k in "bc" for f in (vga, vga_fix)]; bias_vga(); sk_lpf("sk_lpf1", 42.6, 45.8); sk_lpf("sk_lpf2", 95.8, 23.0); if_chain()
    opamp_fd(); cbank(); [cbpf_stage(k) for k in CBPF_R]; cbpf()
    bias_iq(); if_iq()
    sa_comp(); adc2b(); rc_cal()
    dff_r(); pfd(); cp(); loop_filter()
    selfbias_buf("refbuf", 20, "200u", "2u", "4u")
    selfbias_buf("divbuf", 12, "20u", "4u", "8u")
    div2(); div3(); div48(); pll_core()
    vmon_buf(); vc_win(); afc_dac(); decap()
    dffr_s(); latch_s(); spi_regs()
    top()
    top("gnss_afe_analog", with_spi=False)
    print("cells generated")
