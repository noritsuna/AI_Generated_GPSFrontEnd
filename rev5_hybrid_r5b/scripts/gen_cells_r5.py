"""Generate all GNSS AFE rev.5 xschem cells (GF180MCU, 3.3 V devices, slot 0p5x0p5).

Key rev.5 architectural upgrades (from doc/design_rev5_0p5x0p5.md):
  1. bgr_bias       : Parasitic vertical PNP (pnp_05p00x05p00, 1:8) Bandgap Reference +
                      8-channel wide-swing cascode 50 uA current distribution + VCM_BG (1.15 V).
  2. vco_maneatis4  : 4-stage Maneatis symmetric-load differential ring VCO (785.664 MHz, 8 phases)
                      + half-replica bias servo (supply pushing < 5 MHz/V, no startup kick needed)
                      + symmetric differential-to-CMOS LO buffers (lo_buf8).
  3. lna_nc_r5      : Inductorless NC balun LNA with local current mirror (I_LNA) + DNW_LNA.
  4. rf_gm          : Complementary Class-AB RF transconductor (Vds=1.65 V headroom, no triode drop).
  5. pmix_iq        : Zero-DC-current 25% duty-cycle non-overlapping sub-harmonic passive I/Q mixer.
  6. tia_if         : Fully differential virtual-ground TIA (Rf=1k // Cf=8p, Zin~16 ohm, VCM=1.15 V).
  7. gm_unit_r5     : Linear-MOS source-degenerated Gm cell + unconditionally stable 2-diff-pair CMFB.
  8. cbpf_iq        : 4th-order Butterworth Complex Polyphase Gm-C BPF (+4.092 MHz, IRR > 30 dB,
                      5x5 um unit MIM capacitor arrays).
  9. gm_master_r5   : Parasitic-insensitive 4-switch differential SC master auto-tuner + 1/2 dummies.
 10. vga_r5         : 4-stage All-MOS resistor-free VGA + active low-frequency Gm-C DCOC loop.
 11. cp_r5 / r2r_buf: Wide-swing cascode current-steering CP + 1/2 dummy switches + Rail-to-Rail buffer.
 12. refbuf_r5      : Differential limiting reference buffer (PSRR > 35 dB, VDDV domain).
 13. div48_r5       : Soft-slew static TG DFF /48 divider (max |Vgd| < 3.63 V in FF +10%).
 14. adc2b_r5       : Preamp-isolated StrongARM 2-bit ADC (low kickback, low offset, < 3.63 V stress).
 15. afc_dac_r5     : Unit-resistor 1R/2R 8-bit DAC with weighted MSB drivers (FF DNL < 0.25 LSB).
 16. cdm_clamp      : Cross-domain 500 ohm series R + dual secondary ESD clamp diodes.

Run:  python3 rev5/scripts/gen_cells_r5.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xsch_r5 import Sch

P = dict(VDD="VDD", VSS="VSS")
SUP = [("VDD", "inout"), ("VSS", "inout")]
LOPH = ("P0", "P1", "P2", "P3", "P4", "P5", "P6", "P7")  # 8 phases (45 deg step @ 785.664 MHz)


# ---------------------------------------------------------------- basic logic & CDM clamp
def inv(name, wn="1u", wp="2u", L="0.28u", nfn=1, nfp=1):
    s = Sch(name, [("A", "in"), ("Y", "out")] + SUP, title="%s: CMOS inverter" % name)
    s.nmos("MN", "Y", "A", "VSS", W=wn, L=L, nf=nfn)
    s.pmos("MP", "Y", "A", "VDD", W=wp, L=L, nf=nfp)
    s.save(); s.save_sym()


def nand2(name="nand2", wn="2u", wp="2u", L="0.28u"):
    s = Sch(name, [("A", "in"), ("B", "in"), ("Y", "out")] + SUP, title="NAND2")
    s.nmos("MN1", "Y", "A", "n1", W=wn, L=L)
    s.nmos("MN2", "n1", "B", "VSS", W=wn, L=L)
    s.pmos("MP1", "Y", "A", "VDD", W=wp, L=L)
    s.pmos("MP2", "Y", "B", "VDD", W=wp, L=L)
    s.save(); s.save_sym()


def nor2(name="nor2", wn="1u", wp="4u", L="0.28u"):
    s = Sch(name, [("A", "in"), ("B", "in"), ("Y", "out")] + SUP, title="NOR2")
    s.nmos("MN1", "Y", "A", "VSS", W=wn, L=L)
    s.nmos("MN2", "Y", "B", "VSS", W=wn, L=L)
    s.pmos("MP1", "n1", "A", "VDD", W=wp, L=L)
    s.pmos("MP2", "Y", "B", "n1", W=wp, L=L)
    s.save(); s.save_sym()


def nand3(name="nand3", wn="3u", wp="2u", L="0.28u"):
    s = Sch(name, [("A", "in"), ("B", "in"), ("C", "in"), ("Y", "out")] + SUP, title="NAND3")
    s.nmos("MN1", "Y", "A", "n1", W=wn, L=L)
    s.nmos("MN2", "n1", "B", "n2", W=wn, L=L)
    s.nmos("MN3", "n2", "C", "VSS", W=wn, L=L)
    s.pmos("MP1", "Y", "A", "VDD", W=wp, L=L)
    s.pmos("MP2", "Y", "B", "VDD", W=wp, L=L)
    s.pmos("MP3", "Y", "C", "VDD", W=wp, L=L)
    s.save(); s.save_sym()


def cdm_clamp():
    """Cross-domain CDM protection cell: 500 ohm series poly R + dual secondary ESD diodes."""
    s = Sch("cdm_clamp", [("IN", "in"), ("OUT", "out")] + SUP,
            title="Cross-domain CDM protection: 500 ohm series R + secondary diodes to receiver rails")
    s.rpoly("RSER", "IN", "OUT", W="2u", L="1u")
    s.diode_n("DN", "VSS", "OUT", W="4u", L="2u")
    s.diode_p("DP", "OUT", "VDD", W="4u", L="2u")
    s.save(); s.save_sym()


def cdm_clamp_hf():
    """High-speed RF/LO cross-domain CDM protection: 100 ohm poly R + low-C secondary ESD diodes (>3 GHz BW)."""
    s = Sch("cdm_clamp_hf", [("IN", "in"), ("OUT", "out")] + SUP,
            title="High-speed CDM clamp (100 ohm R + low-C diodes for 785.664 MHz LO_CK)")
    s.rpoly("RSER", "IN", "OUT", W="10u", L="1u")
    s.diode_n("DN", "VSS", "OUT", W="2u", L="1u")
    s.diode_p("DP", "OUT", "VDD", W="2u", L="1u")
    s.save(); s.save_sym()


def dff_st_r5():
    """High-speed static master-slave TG DFF (L=0.28u clock buffers + widened forward TGs)
    verified > 1.0 GHz on SS 85C under Magic 8.3.709 RC PEX."""
    s = Sch("dff_st_r5", [("D", "in"), ("CK", "in"), ("Q", "out"), ("QB", "out")] + SUP, cols=4, dx=300,
            title="Static TG DFF rev.5 (zero floating nodes, high-speed Magic 8.3.709 PEX)")
    s.newrow("local complementary clock (L=0.28u inv_ck 4u/8u)")
    s.sub("inv_ck", "XCK1", dict(A="CK", Y="ckb", **P))
    s.sub("inv_ck", "XCK2", dict(A="ckb", Y="cki", **P))
    s.newrow("master latch")
    s.nmos("T1N", "D", "ckb", "m", W="3.0u", L="0.28u")
    s.pmos("T1P", "D", "cki", "m", W="4.0u", L="0.28u")
    s.sub("inv_ck", "XM1", dict(A="m", Y="mb", **P))
    s.sub("inv_dig", "XM2", dict(A="mb", Y="mf", **P))
    s.nmos("T2N", "mf", "cki", "m", W="0.7u", L="0.28u")
    s.pmos("T2P", "mf", "ckb", "m", W="1.0u", L="0.28u")
    s.newrow("slave latch")
    s.nmos("T3N", "mb", "cki", "sl", W="3.0u", L="0.28u")
    s.pmos("T3P", "mb", "ckb", "sl", W="4.0u", L="0.28u")
    s.sub("inv_ck", "XS1", dict(A="sl", Y="Q", **P))
    s.sub("inv_ck", "XS2", dict(A="Q", Y="QB", **P))
    s.nmos("T4N", "QB", "ckb", "sl", W="0.7u", L="0.28u")
    s.pmos("T4P", "QB", "cki", "sl", W="1.0u", L="0.28u")
    s.save(); s.save_sym()


# ---------------------------------------------------------------- BGR + 8-ch Current Distribution
I_CHANS = ("I_LNA", "I_GM", "I_TIA", "I_CBPF", "I_VGA", "I_VCO", "I_CP", "I_AUX")


def bgr_bias():
    """Parasitic vertical PNP (1:8 common-centroid) current-mode Bandgap Reference.
    2-stage OTA (PMOS diff stage keeping drains at ~0.9V -> NMOS driver MN_S2 -> diode MP_S2)
    ensures deep saturation & < 1 mV offset across all 5 PVT corners (TT/SS/FF/SF/FS).
    Generates zero-TC 50 uA unit current (R2/R1 = 9.26) + 8 wide-swing cascode copies + VCM_BG."""
    pins = [(c, "out") for c in I_CHANS] + [("VCM_BG", "out"), ("VBG_MON", "out")] + SUP
    s = Sch("bgr_bias", pins, cols=4, dx=320,
            title="Vertical-PNP (1:8) Bandgap Reference + 8-ch Wide-Swing Cascode 50uA Current Dist")
    s.newrow("BGR core: Q1(1x) // R2A(25k) vs R1(3.05k) + Q2(8x) // R2B(25k) -> 48 uA zero-TC (rev.5b)")
    s.pmos("MP1", "p1", "pb_bg", "VDD", W="64u", L="2u", nf=8)
    s.pmos("MP1C", "va", "pbc_bg", "p1", W="32u", L="1u", nf=4)
    s.pmos("MP2", "p2", "pb_bg", "VDD", W="64u", L="2u", nf=8)
    s.pmos("MP2C", "vb", "pbc_bg", "p2", W="32u", L="1u", nf=4)
    s.pnp("Q1", "VSS", "VSS", "va", m=1)
    s.rpoly("R2_DUM1", "VSS", "VSS", W="2u", L="50u")   # flanking etch dummy for R2A/R2B
    s.rpoly("R2A", "va", "VSS", W="2u", L="50u")        # 25.0 kohm -> CTAT
    s.rpoly("R2B", "vb", "VSS", W="2u", L="50u")        # matched 25.0 kohm
    s.rpoly("R2_DUM2", "VSS", "VSS", W="2u", L="50u")   # flanking etch dummy for R2A/R2B
    s.rpoly("R1_DUM1", "VSS", "VSS", W="2u", L="6.1u")  # flanking etch dummy for R1
    s.rpoly("R1", "vb", "ve2", W="2u", L="6.1u")        # 3.05 kohm -> -40..125C TC ~14 ppm/C (rev.5b)
    s.rpoly("R1_DUM2", "VSS", "VSS", W="2u", L="6.1u")  # flanking etch dummy for R1
    s.pnp("Q2", "VSS", "VSS", "ve2", m=8)
    s.newrow("2-Stage Error OTA (Stage 1 drains oa/ob ~ 0.9V -> Stage 2 MN_S2 -> diode MP_S2)")
    # Polarity: vb rises -> MO2 drops -> ob falls -> MN_S2 drops -> pb_bg rises -> I_BGR drops -> vb falls!
    s.pmos("MOT", "ot", "pb_bg", "VDD", W="64u", L="2u", nf=8)
    s.pmos("MO1", "oa", "va", "ot", W="32u", L="4u", nf=4)
    s.pmos("MO2", "ob", "vb", "ot", W="32u", L="4u", nf=4)
    s.nmos("MOL1", "oa", "oa", "VSS", W="8u", L="4u", nf=2)
    s.nmos("MOL2", "ob", "oa", "VSS", W="8u", L="4u", nf=2)
    s.nmos("MN_S2", "pb_bg", "ob", "VSS", W="16u", L="2u", nf=2)
    s.pmos("MP_S2", "pb_bg", "pb_bg", "VDD", W="64u", L="2u", nf=8)
    s.cmim("CC_BG", "ob", "VSS", W="40e-6", L="40e-6") # dominant pole at single high-Z node ob (3.20 pF, rev.5b)
    s.newrow("Wide-swing PMOS cascode bias (pbc_bg = VDD - Vthp - 2*Vov) + source-follower startup")
    s.pmos("MP_MON", "nb_mon", "pb_bg", "VDD", W="32u", L="2u", nf=4)   # 24 uA monitor branch
    s.nmos("MN_MON", "nb_mon", "nb_mon", "VSS", W="8u", L="2u", nf=2)
    s.nmos("MN_CB", "pbc_bg", "nb_mon", "VSS", W="4u", L="2u")          # 12 uA into wide-swing diode
    s.pmos("MP_CB", "pbc_bg", "pbc_bg", "VDD", W="2u", L="2u")          # wide-swing cascode bias (+188..233 mV sat margin)
    # Smooth analog source-follower startup into ob:
    # When nb_mon=0, st=VDD -> MSU pulls ob up smoothly -> I_BGR rises -> nb_mon rises to ~0.95 V ->
    # MSN_SU pulls st < 0.05 V -> Vgs(MSU) = st - ob < -0.9 V -> 100.00% OFF with ZERO ringing!
    s.pmos("MSP_SU", "st", "VSS", "VDD", W="1u", L="20u")               # ~3 uA weak pull-up
    # 2026-11-30: the start-up senses the OUTPUT VOLTAGE (VBG_MON), not the branch current.  With R2A / R2B to ground the
    # loop has a second stable state when the amplifier offset is negative (VA = VB = I x R2 with the PNPs off, VBG about
    # 0.3 V, 12 uA): the current sense (nb_mon) saw "started" there and switched the start-up off.  Mismatch Monte Carlo:
    # 16 of 40 (TT) did not start.  VBG_MON is 0.3 V in that state and 1.22 V when running, so MSN_SU (Vth about 0.7 V)
    # keeps the start-up on until the PNPs conduct; 0 of 210 fail (TT / SS / FF, -40 .. 125 C, 20 us and 10 ms ramps).
    s.nmos("MSN_SU", "st", "VBG_MON", "VSS", W="4u", L="2u")
    s.nmos("MSU", "VDD", "st", "ob", W="2u", L="2u")                    # source follower into ob (self-shutoff!)
    s.newrow("Zero-TC VCM_BG (~0.80 V) & VBG_MON (~1.22 V) + 8-ch 48uA wide-swing cascode outputs")
    s.pmos("MPV1", "pv1", "pb_bg", "VDD", W="64u", L="2u", nf=8)
    s.pmos("MPV1C", "VCM_BG", "pbc_bg", "pv1", W="32u", L="1u", nf=4)
    # 2026-11-29: 0.80 V (was L = 48u, 1.15 V).  VCM_BG is the common mode of the two TIAs = the source potential of the
    # mixer switches: with the real LO edges (137..233 ps on a 159 ps window) the lower potential gives +2.4..4.1 dB of
    # conversion gain, and the TIA keeps every device in saturation (doc/rev5_0p5x1_frame.md 7.6).
    s.rpoly("RVCM_DUM1", "VSS", "VSS", W="2u", L="34u")                 # flanking etch dummy for RVCM (rev.5b)
    s.rpoly("RVCM", "VCM_BG", "VSS", W="2u", L="34u")                   # 17.0 kohm * 47 uA = 0.800 V
    s.rpoly("RVCM_DUM2", "VSS", "VSS", W="2u", L="34u")                 # flanking etch dummy for RVCM (rev.5b)
    s.cmim("CVCM", "VCM_BG", "VSS", W="25e-6", L="25e-6")
    s.pmos("MPV2", "pv2", "pb_bg", "VDD", W="64u", L="2u", nf=8)
    s.pmos("MPV2C", "VBG_MON", "pbc_bg", "pv2", W="32u", L="1u", nf=4)
    s.rpoly("RVBG_DUM1", "VSS", "VSS", W="2u", L="52u")                 # flanking etch dummy for RVBG (rev.5b)
    s.rpoly("RVBG", "VBG_MON", "VSS", W="2u", L="52u")                  # 26.0 kohm * 47 uA ~ 1.222 V
    s.rpoly("RVBG_DUM2", "VSS", "VSS", W="2u", L="52u")                 # flanking etch dummy for RVBG (rev.5b)
    for idx, ch in enumerate(I_CHANS):
        if idx % 4 == 0:
            s.newrow("current distribution outputs %d-%d" % (idx, idx + 3))
        s.pmos("MPD_%d" % idx, "pd_%d" % idx, "pb_bg", "VDD", W="64u", L="2u", nf=8)
        s.pmos("MPDC_%d" % idx, ch, "pbc_bg", "pd_%d" % idx, W="32u", L="1u", nf=4)
    s.save(); s.save_sym()


# ---------------------------------------------------------------- Rail-to-Rail Unity-Gain Buffer
def r2r_buf():
    """Rail-to-Rail complementary-input unity-gain buffer (0.25 V .. VDD-0.25 V).
    Used for CP dummy node tracking (vd) and VCTRL monitor (vmon_buf_r5)."""
    s = Sch("r2r_buf", [("IN", "in"), ("IREF", "in"), ("OUT", "out")] + SUP, cols=4, dx=300,
            title="Rail-to-Rail complementary-input unity-gain buffer (0.25 V .. VDD-0.25 V)")
    s.newrow("local bias mirrors from 50 uA IREF")
    s.nmos("MN_LOC", "IREF", "IREF", "VSS", W="16u", L="2u", nf=2)      # nb = IREF (~0.95 V, 50 uA)
    s.nmos("MN_P1", "pb", "IREF", "VSS", W="16u", L="2u", nf=2)
    s.pmos("MP_LOC", "pb", "pb", "VDD", W="32u", L="2u", nf=4)          # pb (~2.05 V, 50 uA)
    s.newrow("PMOS input stage (active 0.0 V .. VDD-1.0 V, 100 uA) -> NMOS mirror load -> OUT")
    s.pmos("MPT", "pt", "pb", "VDD", W="64u", L="2u", nf=8)             # 100 uA
    s.pmos("MP1", "n1", "IN", "pt", W="48u", L="1u", nf=8)
    s.pmos("MP2", "OUT", "OUT", "pt", W="48u", L="1u", nf=8)
    s.nmos("MNL1", "n1", "n1", "VSS", W="16u", L="1u", nf=4)
    s.nmos("MNL2", "OUT", "n1", "VSS", W="16u", L="1u", nf=4)
    s.newrow("NMOS input stage (active 1.1 V .. VDD, 100 uA) -> PMOS mirror load -> OUT")
    s.nmos("MNT", "nt", "IREF", "VSS", W="32u", L="2u", nf=4)           # 100 uA
    s.nmos("MN1", "p1", "IN", "nt", W="24u", L="1u", nf=4)
    s.nmos("MN2", "OUT", "OUT", "nt", W="24u", L="1u", nf=4)
    s.pmos("MPL1", "p1", "p1", "VDD", W="32u", L="1u", nf=8)
    s.pmos("MPL2", "OUT", "p1", "VDD", W="32u", L="1u", nf=8)
    s.cmim("COUT", "OUT", "VSS", W="25e-6", L="25e-6")                  # 1.25 pF stabilization
    s.save(); s.save_sym()


# ---------------------------------------------------------------- Maneatis 4-Stage Ring VCO
def maneatis_cell():
    """Maneatis symmetric-load differential delay cell with fixed high-gain core (Av ~ 2.7 > sqrt(2))
    and 2-bit switched differential MIM capacitors for coarse band tuning (zero gain degradation!).
    B0N=1 / B1N=1 connects caps -> B=3 is fastest band, B=0 is slowest band.
    Includes high-R PMOS (to VDC=VDD/2) / NMOS (to VSS) DC-bias switches so c0a/c0b/c1a/c1b never float."""
    s = Sch("maneatis_cell",
            [("INP", "in"), ("INN", "in"), ("VBP", "in"), ("VBN", "in"), ("B0N", "in"), ("B1N", "in"),
             ("VDC", "in"), ("OUTP", "out"), ("OUTN", "out")] + SUP, cols=4, dx=300,
            title="Maneatis symmetric-load diff delay cell (fixed Av>2.5 + 2-bit switched MIM cap + DC bias)")
    s.newrow("NMOS diff pair + tail current source (high gm_P/C_N ratio for Magic 8.3.709 RC PEX SS > 860 MHz)")
    s.nmos("MTAIL", "t", "VBN", "VSS", W="192u", L="0.56u", nf=24)
    s.nmos("MN1", "OUTN", "INP", "t", W="32u", L="0.28u", nf=8)
    s.nmos("MN2", "OUTP", "INN", "t", W="32u", L="0.28u", nf=8)
    s.newrow("Fixed symmetric PMOS loads (diode // VBP-controlled)")
    s.pmos("MP1D", "OUTN", "OUTN", "VDD", W="14u", L="0.28u", nf=4)
    s.pmos("MP1B", "OUTN", "VBP", "VDD", W="14u", L="0.28u", nf=4)
    s.pmos("MP2D", "OUTP", "OUTP", "VDD", W="14u", L="0.28u", nf=4)
    s.pmos("MP2B", "OUTP", "VBP", "VDD", W="14u", L="0.28u", nf=4)
    s.newrow("2-bit switched differential unit-MIM cap bank + OFF/ON DC-bias switches (zero floating nodes)")
    # B0 cap: 1x 5x5u unit MIM per side (~25 fF diff / 50 fF SE) when B0N=1; BOTH OUTP & OUTN on low-C M5 top plate!
    s.cmim("CB0A", "OUTP", "c0a", W="5e-6", L="5e-6")
    s.nmos("SWB0", "c0a", "B0N", "c0b", W="12u", L="0.28u", nf=4)
    s.cmim("CB0B", "OUTN", "c0b", W="5e-6", L="5e-6")
    s.pmos("MP_DC0A", "c0a", "B0N", "VDC", W="0.5u", L="2u")
    s.pmos("MP_DC0B", "c0b", "B0N", "VDC", W="0.5u", L="2u")
    s.nmos("MN_DC0A", "c0a", "B0N", "VSS", W="1u", L="1u")
    s.nmos("MN_DC0B", "c0b", "B0N", "VSS", W="1u", L="1u")
    # B1 cap: 2x 5x5u unit MIM per side (~50 fF diff / 100 fF SE) when B1N=1; BOTH OUTP & OUTN on low-C M5 top plate!
    s.cmim("CB1A", "OUTP", "c1a", W="5e-6", L="5e-6", mult=2)
    s.nmos("SWB1", "c1a", "B1N", "c1b", W="16u", L="0.28u", nf=4)
    s.cmim("CB1B", "OUTN", "c1b", W="5e-6", L="5e-6", mult=2)
    s.pmos("MP_DC1A", "c1a", "B1N", "VDC", W="0.5u", L="2u")
    s.pmos("MP_DC1B", "c1b", "B1N", "VDC", W="0.5u", L="2u")
    s.nmos("MN_DC1A", "c1a", "B1N", "VSS", W="1u", L="1u")
    s.nmos("MN_DC1B", "c1b", "B1N", "VSS", W="1u", L="1u")
    s.save(); s.save_sym()


def vco_replica():
    """Half-replica bias generator for Maneatis ring VCO.
    Servos VBN so that the replica's full-tail-current output low level equals VBP,
    locking V_swing = VDD - VBP across all PVT corners (pushing < 5 MHz/V)."""
    s = Sch("vco_replica",
            [("VBP", "in"), ("IREF", "in"), ("VBN", "out")] + SUP,
            cols=4, dx=300,
            title="Maneatis half-replica bias servo (locks V_low = VBP across PVT)")
    s.newrow("local 50 uA bias mirror")
    s.nmos("MN_LOC", "IREF", "IREF", "VSS", W="16u", L="2u", nf=2)
    s.nmos("MN_P1", "pb", "IREF", "VSS", W="16u", L="2u", nf=2)
    s.pmos("MP_LOC", "pb", "pb", "VDD", W="32u", L="2u", nf=4)
    s.newrow("exact half-replica of maneatis_cell (one side fully ON: gate=VDD)")
    s.nmos("MTAIL", "t", "VBN", "VSS", W="192u", L="0.56u", nf=24)
    s.nmos("MN_ON", "vrep", "VDD", "t", W="32u", L="0.28u", nf=8)
    s.pmos("MPD", "vrep", "vrep", "VDD", W="14u", L="0.28u", nf=4)
    s.pmos("MPB", "vrep", "VBP", "VDD", W="14u", L="0.28u", nf=4)
    s.newrow("PMOS-input servo OTA (vrep > VBP -> oa falls -> VBN rises -> I_SS rises -> vrep drops)")
    s.pmos("MOT", "ot", "pb", "VDD", W="64u", L="2u", nf=8)             # 100 uA tail
    s.pmos("MO1", "oa", "vrep", "ot", W="32u", L="1u", nf=4)
    s.pmos("MO2", "VBN", "VBP", "ot", W="32u", L="1u", nf=4)
    s.nmos("MOL1", "oa", "oa", "VSS", W="12u", L="1u", nf=2)
    s.nmos("MOL2", "VBN", "oa", "VSS", W="12u", L="1u", nf=2)
    # Anti-stall 2-diode NMOS clamp on VBN (~1.65 V ceiling): zero current in normal operation
    # (VBN = 0.9..1.25 V), prevents VCO stall even if VBP momentarily hits 0 V!
    s.nmos("MCL1", "VBN", "VBN", "clm", W="8u", L="1u", nf=2)
    s.nmos("MCL2", "clm", "clm", "VSS", W="8u", L="1u", nf=2)
    s.cmim("CC_REP", "VBN", "VSS", W="15e-6", L="15e-6")                # 0.45 pF + 1.5 pF MTAIL gate cap
    s.save(); s.save_sym()


def lo_diff2se():
    """Symmetric differential-to-complementary 50%-duty rail-to-rail LO buffer (zero P/N skew).
    Low-capacitance 5u/0.28u input pairs minimize VCO ring loading; P-matched 5T-OTA loads +
    cross-coupled inverter pairs on bp/bn & cp/cn lock 48-50% duty and exact 180 deg P/N phase across PVT."""
    s = Sch("lo_diff2se", [("IP", "in"), ("IN", "in"), ("VBN", "in"), ("OP", "out"), ("ON", "out"), ("CKO", "out")] + SUP,
            cols=4, dx=300,
            title="Symmetric 50%-duty Cross-Coupled 2-phase LO buffer (785.664 MHz)")
    s.newrow("OP path: IP > IN -> ap drops -> bp rises -> cp drops -> OP rises")
    s.nmos("MT1", "t1", "VBN", "VSS", W="16u", L="0.56u", nf=4)
    s.nmos("M1A", "d1a", "IN", "t1", W="5u", L="0.28u", nf=2)
    s.nmos("M1B", "ap", "IP", "t1", W="5u", L="0.28u", nf=2)
    s.pmos("MP1A", "d1a", "d1a", "VDD", W="5.2u", L="0.28u", nf=2)
    s.pmos("MP1B", "ap", "d1a", "VDD", W="5.2u", L="0.28u", nf=2)
    s.nmos("IP1N", "bp", "ap", "VSS", W="4u", L="0.28u", nf=2)
    s.pmos("IP1P", "bp", "ap", "VDD", W="14u", L="0.28u", nf=4)
    s.sub("inv_lo2n", "XIP2", dict(A="bp", Y="cp", **P))                # 2026-11-29: skewed pair (see __main__)
    s.sub("inv_lo3p", "XIP3", dict(A="cp", Y="OP", **P))
    s.newrow("ON path: IN > IP -> an drops -> ON rises (exact mirror)")
    s.nmos("MT2", "t2", "VBN", "VSS", W="16u", L="0.56u", nf=4)
    s.nmos("M2A", "d2a", "IP", "t2", W="5u", L="0.28u", nf=2)
    s.nmos("M2B", "an", "IN", "t2", W="5u", L="0.28u", nf=2)
    s.pmos("MP2A", "d2a", "d2a", "VDD", W="5.2u", L="0.28u", nf=2)
    s.pmos("MP2B", "an", "d2a", "VDD", W="5.2u", L="0.28u", nf=2)
    s.nmos("IN1N", "bn", "an", "VSS", W="4u", L="0.28u", nf=2)
    s.pmos("IN1P", "bn", "an", "VDD", W="14u", L="0.28u", nf=4)
    s.sub("inv_lo2n", "XIN2", dict(A="bn", Y="cn", **P))
    s.sub("inv_lo3p", "XIN3", dict(A="cn", Y="ON", **P))
    # 2026-11-29: divider clock tap in front of the skewed stages (bp: about 50 % duty; CKO = /bp = the polarity of the
    # old tap /OP).  With the tap on OP (58 % high at SS) the 2u/4u tap inverter gave a 24..35 % high pulse of reduced
    # swing and the divider stopped at 933 MHz (SS, PEX; 947 MHz was fine before).  Same inverter on bn for symmetry.
    s.sub("inv_ck", "XCKP", dict(A="bp", Y="CKO", **P))
    s.sub("inv_ck", "XCKN", dict(A="bn", Y="ckn", **P))
    s.newrow("Cross-coupled duty-cycle & 180-deg phase-locking inverters (bp<->bn, cp<->cn)")
    s.nmos("XX1N", "bp", "bn", "VSS", W="2u", L="0.28u", nf=1)
    s.pmos("XX1P", "bp", "bn", "VDD", W="5u", L="0.28u", nf=2)
    s.nmos("XX2N", "bn", "bp", "VSS", W="2u", L="0.28u", nf=1)
    s.pmos("XX2P", "bn", "bp", "VDD", W="5u", L="0.28u", nf=2)
    s.nmos("XX3N", "cp", "cn", "VSS", W="2u", L="0.28u", nf=1)
    s.pmos("XX3P", "cp", "cn", "VDD", W="5u", L="0.28u", nf=2)
    s.nmos("XX4N", "cn", "cp", "VSS", W="2u", L="0.28u", nf=1)
    s.pmos("XX4P", "cn", "cp", "VDD", W="5u", L="0.28u", nf=2)
    s.save(); s.save_sym()


def vco_maneatis4():
    """4-stage Maneatis differential ring VCO (f_VCO = 785.664 MHz, 8 phases 45 deg apart).
    Stage 4 output crosses back to Stage 1 for net inversion -> exact 45 deg per stage.
    CDM clamps on B0/B1 (VDD -> VDDV domain crossing). Zero startup kick needed."""
    pins = [("VBP", "in"), ("IREF", "in"), ("B0", "in"), ("B1", "in")] + \
           [(p, "out") for p in LOPH] + [("CK_DIV", "out")] + SUP
    s = Sch("vco_maneatis4", pins, cols=4, dx=320,
            title="4-stage Maneatis Diff Ring VCO (785.664 MHz, 8-phase, Replica Bias, pushing < 5 MHz/V)")
    s.newrow("CDM protection on cross-domain B0/B1 + replica bias")
    s.sub("cdm_clamp", "XCB0", dict(IN="B0", OUT="b0_i", **P))
    s.sub("cdm_clamp", "XCB1", dict(IN="B1", OUT="b1_i", **P))
    s.sub("inv_dig", "XIB0", dict(A="b0_i", Y="b0n", **P))
    s.sub("inv_dig", "XIB1", dict(A="b1_i", Y="b1n", **P))
    s.sub("vco_replica", "XREP", dict(VBP="VBP", IREF="IREF", VBN="vbn", **P))
    # Shared VDD/2 DC-bias reference for OFF-state switched-cap nodes (c0a/c0b/c1a/c1b)
    s.rpoly("RDC_H", "VDD", "vdc_cap", W="1u", L="50u")
    s.rpoly("RDC_L", "vdc_cap", "VSS", W="1u", L="50u")
    s.cmim("CDC", "vdc_cap", "VSS", W="15e-6", L="15e-6")
    s.newrow("4-stage differential ring (Stage 1->2->3->4, Stage 4 crossed to Stage 1)")
    # Phase progression: (o1p,o1n)=0/180, (o2p,o2n)=45/225, (o3p,o3n)=90/270, (o4p,o4n)=135/315
    # Check inversion: each maneatis_cell is inverting (INP -> OUTN, INN -> OUTP),
    # so 3 non-crossed + 1 crossed = 3 inversions = odd!
    # Wait: if each cell has OUTN = !INP and OUTP = !INN, then connecting OUTP->INP is NON-inverting!
    # Wait: let's verify! In maneatis_cell: MN1 has gate=INP, drain=OUTN; MN2 has gate=INN, drain=OUTP!
    # So INP rising pulls OUTN LOW and OUTP HIGH -> (OUTP - OUTN) has SAME sign as (INP - INN)!!
    # Therefore connecting (o1p->INP2, o1n->INN2) is POSITIVE gain (+A0), so 3 positive + 1 crossed (-A0)
    # gives net -A0^4 (180 deg DC inversion -> 45 deg lag per stage!!).
    # Wait: let's check phase of each stage with +A0/(1+s/w0):
    # Stage 1: o1 = +1/(1+j) * (-o4) -> 45 deg lag from (-o4)
    # Stage 2: o2 lags o1 by 45 deg -> P1 = 45 deg after P0!
    # Stage 3: o3 lags o2 by 45 deg -> P2 = 90 deg after P0!
    # Stage 4: o4 lags o3 by 45 deg -> P3 = 135 deg after P0!
    # Crossed feedback (-o4) lags o4 by 180 deg -> total 315 + 45 = 360 deg! EXACT!
    s.sub("maneatis_cell", "XS1", dict(INP="o4n", INN="o4p", VBP="VBP", VBN="vbn", B0N="b0n", B1N="b1n", VDC="vdc_cap", OUTP="o1p", OUTN="o1n", **P))
    s.sub("maneatis_cell", "XS2", dict(INP="o1p", INN="o1n", VBP="VBP", VBN="vbn", B0N="b0n", B1N="b1n", VDC="vdc_cap", OUTP="o2p", OUTN="o2n", **P))
    s.sub("maneatis_cell", "XS3", dict(INP="o2p", INN="o2n", VBP="VBP", VBN="vbn", B0N="b0n", B1N="b1n", VDC="vdc_cap", OUTP="o3p", OUTN="o3n", **P))
    s.sub("maneatis_cell", "XS4", dict(INP="o3p", INN="o3n", VBP="VBP", VBN="vbn", B0N="b0n", B1N="b1n", VDC="vdc_cap", OUTP="o4p", OUTN="o4n", **P))
    s.newrow("4 symmetric diff-to-CMOS LO buffers -> P0..P7 (0, 45, 90, 135, 180, 225, 270, 315 deg)")
    # divider clock: tap inside the first buffer (CKO, in front of the duty-skewed stages); the other three buffers
    # have the same tap, unused (matched loads).  The inv_lo1 taps on P0..P7 are gone.
    s.sub("lo_diff2se", "XB1", dict(IP="o1p", IN="o1n", VBN="vbn", OP="P0", ON="P4", CKO="CK_DIV", **P))
    s.sub("lo_diff2se", "XB2", dict(IP="o2p", IN="o2n", VBN="vbn", OP="P1", ON="P5", CKO="ckd_2", **P))
    s.sub("lo_diff2se", "XB3", dict(IP="o3p", IN="o3n", VBN="vbn", OP="P2", ON="P6", CKO="ckd_3", **P))
    s.sub("lo_diff2se", "XB4", dict(IP="o4p", IN="o4n", VBN="vbn", OP="P3", ON="P7", CKO="ckd_4", **P))
    s.save(); s.save_sym()


# ---------------------------------------------------------------- LNA + Complementary RF Gm
def lna_nc_r5():
    """Inductorless noise-cancelling CG-CS balun LNA with local current mirror (IREF = 50 uA).
    Designed for DNW_LNA isolated P-well."""
    s = Sch("lna_nc_r5", [("RFIN", "in"), ("IREF", "in"), ("OUTP", "out"), ("OUTN", "out")] + SUP,
            cols=5, dx=280,
            title="Noise-cancelling CG-CS balun LNA rev.5 (local IREF mirror, DNW_LNA)")
    s.newrow("local 50 uA mirror -> PB_LNA (eliminates IR-drop current shift)")
    s.nmos("MN_LOC", "IREF", "IREF", "VSS", W="16u", L="2u", nf=2)
    s.nmos("MN_P1", "pb", "IREF", "VSS", W="16u", L="2u", nf=2)
    s.pmos("MP_LOC", "pb", "pb", "VDD", W="32u", L="2u", nf=4)
    s.newrow("CG matching M1 + RS (300 ohm) + R1 (200 ohm)")
    s.nmos("M1", "op_i", "vb1", "RFIN", W="40u", L="0.28u", nf=8, m=3)
    s.rpoly("RS", "RFIN", "VSS", W="10u", L="3u")
    s.rpoly("R1", "VDD", "op_i", W="10u", L="2u")
    s.newrow("CS noise-cancelling M2 + R2 (32 parallel exact 2u/4.63u unit resistors = 72.3 ohm, rev.5b)")
    s.cmim("CC2", "g2", "RFIN", W="45e-6", L="45e-6")
    s.rpoly("RB2", "g2", "vb2", W="1u", L="10u")
    s.nmos("M2", "on_i", "g2", "VSS", W="40u", L="0.28u", nf=8, m=8)
    s.rpoly("R2", "VDD", "on_i", W="2u", L="4.63u", mult=32)
    s.newrow("replica bias + decoupling + AC coupling out (exact 5u/finger & unit-resistor matching, rev.5b)")
    s.pmos("MP1", "vb1", "pb", "VDD", W="32u", L="2u", nf=4, m=5)
    s.nmos("M1R", "vb1", "vb1", "s1r", W="10u", L="0.28u", nf=2)         # exact 1:12 (5u fingers as M1)
    s.rpoly("RSR", "s1r", "VSS", W="1u", L="3.6u")                       # exact 12 x RS (300 ohm)
    # 2026-12-11 rev.5b: exact 1:32 unit-resistor (2u/4.63u) & finger-width (5u) matching between M2/R2 and M2R/RR/RF
    # eliminates end-effect & short-channel delta-W tracking error (on_i - d2r = +0.00 mV across all PVT corners).
    s.nmos("M2R", "d2r", "vb2", "VSS", W="10u", L="0.28u", nf=2)         # exact 1:32 (5u fingers as M2)
    s.rpoly("RR", "VDD", "d2r", W="2u", L="4.63u")                       # exact 32 x R2 unit resistor
    s.rpoly("RF", "VDD", "rr", W="2u", L="4.63u")                        # exact 32 x R2 unit resistor
    s.nmos("MNR", "rr", "IREF", "VSS", W="128u", L="2u", nf=16)          # 8.0 x IREF (8u fingers as MN_LOC)
    s.newrow("M2 bias loop: V(d2r) = V(rr)")
    s.nmos("MOT", "ot", "IREF", "VSS", W="2u", L="2u")
    s.nmos("MOA", "o1", "d2r", "ot", W="2u", L="4u")
    s.nmos("MOB", "o2", "rr", "ot", W="2u", L="4u")
    s.pmos("MOP1", "o1", "o1", "VDD", W="4u", L="2u")
    s.pmos("MOP2", "o2", "o1", "VDD", W="4u", L="2u")
    s.cmim("CC", "o2", "VSS", W="45e-6", L="45e-6")
    s.nmos("MF", "VDD", "o2", "vb2", W="4u", L="0.6u")
    s.nmos("MFS", "vb2", "IREF", "VSS", W="16u", L="2u", nf=2)
    s.cmim("CB1", "vb1", "VSS", W="50e-6", L="50e-6")
    s.cmim("CB2", "vb2", "VSS", W="50e-6", L="50e-6")
    s.cmim("COP", "OUTP", "op_i", W="32e-6", L="32e-6")
    s.cmim("CON", "OUTN", "on_i", W="32e-6", L="32e-6")
    s.save(); s.save_sym()


def rf_gm():
    """Complementary Class-AB (current-reuse NMOS+PMOS) RF transconductor driving the passive mixer.
    2-device stack (Vds ~ 1.65 V > 4*Vdsat in all corners) eliminates rev.4b triode collapse.
    Provides gm_eff = gm_n + gm_p ~ 18 mS at 4 mA total with Rout > 1.4 kohm."""
    s = Sch("rf_gm", [("INP", "in"), ("INN", "in"), ("IREF", "in"), ("OUTP", "out"), ("OUTN", "out")] + SUP,
            cols=4, dx=300,
            title="Complementary Class-AB RF Transconductor (Vds=1.65V headroom, Rout>1.4k, AC out)")
    s.newrow("local replica bias for 2 mA/branch NMOS+PMOS Class-AB (Vcm_out = VDD/2)")
    s.nmos("MN_LOC", "IREF", "IREF", "VSS", W="16u", L="2u", nf=2)       # 50 uA
    s.nmos("MN_R1", "pbr", "IREF", "VSS", W="16u", L="2u", nf=2)
    s.pmos("MP_R1", "pbr", "pbr", "VDD", W="32u", L="2u", nf=4)
    # 1:16 scaled NMOS replica (125 uA -> vbn_gm)
    s.pmos("MP_NR", "vbn_gm", "pbr", "VDD", W="80u", L="2u", nf=10)      # 125 uA
    s.nmos("MN_NR", "vbn_gm", "vbn_gm", "VSS", W="3u", L="0.35u", nf=1)  # 1/16 of 48u/0.35u -> 2.0 mA
    s.cmim("CBN", "vbn_gm", "VSS", W="25e-6", L="25e-6")
    s.newrow("RF AC coupling to PMOS/NMOS gates (M4 bottom plate on low-Z input)")
    s.rpoly("RBN_P", "gnp", "vbn_gm", W="1u", L="20u")
    s.rpoly("RBN_N", "gnn", "vbn_gm", W="1u", L="20u")
    s.rpoly("RBP_P", "gpp", "vbp_gm", W="1u", L="20u")
    s.rpoly("RBP_N", "gpn", "vbp_gm", W="1u", L="20u")
    s.cmim("CN_P", "gnp", "INP", W="25e-6", L="25e-6")                   # 1.25 pF (low bottom-plate C)
    s.cmim("CN_N", "gnn", "INN", W="25e-6", L="25e-6")
    s.cmim("CP_P", "gpp", "INP", W="25e-6", L="25e-6")
    s.cmim("CP_N", "gpn", "INN", W="25e-6", L="25e-6")
    s.newrow("Complementary Class-AB differential Gm core (L=0.35u for high Rout)")
    s.nmos("MN_P", "on_i", "gnp", "VSS", W="48u", L="0.35u", nf=12)      # 2.0 mA
    s.pmos("MP_P", "on_i", "gpp", "VDD", W="128u", L="0.35u", nf=32)     # 2.0 mA
    s.nmos("MN_N", "op_i", "gnn", "VSS", W="48u", L="0.35u", nf=12)      # 2.0 mA
    s.pmos("MP_N", "op_i", "gpn", "VDD", W="128u", L="0.35u", nf=32)     # 2.0 mA
    s.newrow("Resistive CM sensing (20k+20k) + CMFB OTA -> vbp_gm locks Vcm_out = VDD/2")
    s.rpoly("RCM1", "op_i", "vcm_o", W="1u", L="20u")
    s.rpoly("RCM2", "on_i", "vcm_o", W="1u", L="20u")
    s.rpoly("RVH", "VDD", "vcm_ref", W="1u", L="50u")
    s.rpoly("RVL", "vcm_ref", "VSS", W="1u", L="50u")
    # Negative feedback: vcm_o rises -> vbp_gm must RISE (less PMOS current) ->
    # NMOS-input OTA: M1(G=vcm_ref) -> diode oa; M2(G=vcm_o) -> drain=vbp_gm? No:
    # vcm_o rises -> M2 pulls vbp_gm DOWN! So put M1(G=vcm_o)->oa, M2(G=vcm_ref)->vbp_gm!
    # Check: vcm_o rises -> M1 draws more -> oa drops -> PMOS load MP_CM2 draws MORE -> vbp_gm RISES! Exact!
    # 2026-12-11 rev.5b: reduced CMFB OTA gm (12.5 uA, 4u/2u input pair -> >+140 mV sat margin at SS 85C) pushes UGF
    # cleanly below RBP*CP (6.4 MHz) non-dominant pole -> true total-loop PM 62.5..68.8 deg all PVT (0 dB RF loss!).
    s.nmos("MCMT", "cmt", "IREF", "VSS", W="4u", L="2u")                 # 12.5 uA
    s.nmos("MCM1", "cmoa", "vcm_o", "cmt", W="8u", L="4u", nf=2)         # 4u/finger common-centroid (W/L=2)
    s.nmos("MCM2", "vbp_gm", "vcm_ref", "cmt", W="8u", L="4u", nf=2)
    s.pmos("MPCM1", "cmoa", "cmoa", "VDD", W="8u", L="1u", nf=2)
    s.pmos("MPCM2", "vbp_gm", "cmoa", "VDD", W="8u", L="1u", nf=2)
    # 2026-12-07: the common-mode loop oscillated (phase margin -23 to -34 deg) with CC_CM = 25 um MIM from vbp_gm to VDD.
    # CC_CM removed; 10 kohm + 35 um MIM from each internal output to vbp_gm instead (phase margin 77 deg or more).
    s.rpoly("RM_P", "on_i", "mil_p", W="1u", L="10u")
    s.rpoly("RM_N", "op_i", "mil_n", W="1u", L="10u")
    s.cmim("CM_P", "mil_p", "vbp_gm", W="35e-6", L="35e-6")
    s.cmim("CM_N", "mil_n", "vbp_gm", W="35e-6", L="35e-6")
    s.newrow("AC coupling to passive mixer (2 pF, M4 bottom on rf_gm drains -> low parasitic C, zero DC in switches)")
    s.cmim("CMIXP", "OUTP", "op_i", W="32e-6", L="32e-6")
    s.cmim("CMIXN", "OUTN", "on_i", W="32e-6", L="32e-6")
    s.save(); s.save_sym()


# ---------------------------------------------------------------- 25% Passive Sub-Harmonic Mixer + TIA
def pmix_iq():
    """Zero-DC-current 25% duty-cycle non-overlapping 4-phase sub-harmonic passive I/Q mixer.
    Driven by 8-phase 785.664 MHz 50% LO (P0..P7) via 2-series NMOS switches -> exact 25%
    non-overlapping switching at 2*f_VCO = 1571.328 MHz, zero 1/f noise, zero headroom loss.
    Q outputs wired so I + jQ puts RF(1575.42) > LO(1571.328) at +4.092 MHz directly.
    Includes VDD port + small PMOS decap (M_DNW_CAP) for DNWELL triple-well isolation ring tie."""
    pins = [("RFP", "in"), ("RFN", "in")] + [(p, "in") for p in LOPH] + \
           [("IFIP", "out"), ("IFIN", "out"), ("IFQP", "out"), ("IFQN", "out"), ("VDD", "inout"), ("VSS", "inout")]
    s = Sch("pmix_iq", pins, cols=4, dx=300,
            title="25% Non-Overlapping Sub-Harmonic Passive I/Q Mixer (DC=0, DNWELL, 8-phase 785.664 MHz)")
    # Switching intervals over 360 deg of 785.664 MHz (= 2 periods of 1571.328 MHz):
    #   S_I+ : (P0 & P5) | (P4 & P1) -> [0,45) U [180,225)   (0 deg @ fLO)
    #   S_Q- : (P1 & P6) | (P5 & P2) -> [45,90) U [225,270)  (90 deg @ fLO -> sin -> -sin gives +fIF!)
    #   S_I- : (P2 & P7) | (P6 & P3) -> [90,135) U [270,315) (180 deg @ fLO)
    #   S_Q+ : (P3 & P0) | (P7 & P4) -> [135,180) U [315,360)(270 deg @ fLO -> -sin -> +sin gives +fIF!)
    branches = [
        ("IP", "IFIP", "IFIN", [("P0", "P5"), ("P4", "P1")]),
        ("QN", "IFQN", "IFQP", [("P1", "P6"), ("P5", "P2")]),
        ("IN", "IFIN", "IFIP", [("P2", "P7"), ("P6", "P3")]),
        ("QP", "IFQP", "IFQN", [("P3", "P0"), ("P7", "P4")]),
    ]
    for tag, dst_p, dst_n, pairs in branches:
        s.newrow("Phase %s: RFP->%s, RFN->%s" % (tag, dst_p, dst_n))
        for k, (ga, gb) in enumerate(pairs):
            # RFP side: 2 series NMOS W=12u, L=0.28u, nf=4
            mp = "m_%s_p%d" % (tag, k)
            s.nmos("MS_%s_PA%d" % (tag, k), mp, ga, "RFP", W="12u", L="0.28u", nf=4)
            s.nmos("MS_%s_PB%d" % (tag, k), dst_p, gb, mp, W="12u", L="0.28u", nf=4)
            # RFN side: identical 2 series NMOS
            mn = "m_%s_n%d" % (tag, k)
            s.nmos("MS_%s_NA%d" % (tag, k), mn, ga, "RFN", W="12u", L="0.28u", nf=4)
            s.nmos("MS_%s_NB%d" % (tag, k), dst_n, gb, mn, W="12u", L="0.28u", nf=4)
    # Clean VDD/NWELL anchor for DNWELL triple-well ring tie (LVS-clean PMOS gate decap)
    s.pmos("M_DNW_CAP", "VDD", "VSS", "VDD", W="2u", L="2u")
    s.save(); s.save_sym()


def tia_if():
    """Fully differential virtual-ground Transimpedance Amplifier (TIA) for passive mixer.
    PMOS-input 2-stage Miller-compensated op-amp (1.85 V headroom at VCM=1.15 V, 100% ON at cold start,
    zero startup deadlock, low 1/f noise, Zin ~ 7 ohm) + RC-compensated Stage-1 CMFB (PM > 57 deg)
    + diode-clamped lead-compensated Stage-2 CMFB (PM > 68 deg across all 5 PVT corners + PEX).
    Feedback: Rf = 8.0 kohm // Cf = 1.5 pF (pole 13.4 MHz) + RF bypass Cbp = 4.0 pF at summing nodes."""
    s = Sch("tia_if", [("INP", "in"), ("INN", "in"), ("IREF", "in"), ("VCM", "in"),
                       ("OUTP", "out"), ("OUTN", "out")] + SUP, cols=4, dx=320,
            title="Virtual-Ground Differential TIA (PMOS-in, Rf=8k//Cf=1.5p, Diode CMFB, VCM=1.15V)")
    s.newrow("local bias mirrors from 50 uA IREF (all PMOS mirrors L=1u, 8u/finger matched, rev.5b)")
    s.nmos("MN_LOC", "IREF", "IREF", "VSS", W="16u", L="2u", nf=2)       # nb = IREF (50 uA)
    s.nmos("MN_P1", "pb", "IREF", "VSS", W="16u", L="2u", nf=2)
    s.pmos("MP_LOC", "pb", "pb", "VDD", W="16u", L="1u", nf=2)
    s.newrow("Stage 1: PMOS diff pair (1.6 mA tail, >0.8 V headroom at VCM=0.80V, 100% ON at 0V) + NMOS load")
    s.pmos("MT1", "t1", "pb", "VDD", W="128u", L="1u", nf=16, m=4)       # 512u/1u = 32 x MP_LOC (exact 8u/finger)
    s.pmos("M1P", "s1n", "INP", "t1", W="320u", L="0.5u", nf=16, m=2)    # wide low-noise PMOS input pair
    s.pmos("M1N", "s1p", "INN", "t1", W="320u", L="0.5u", nf=16, m=2)
    s.nmos("ML1P", "s1n", "vcm1", "VSS", W="128u", L="1u", nf=16)        # 0.8 mA/side
    s.nmos("ML1N", "s1p", "vcm1", "VSS", W="128u", L="1u", nf=16)
    # Stage-1 local CMFB (locks s1cm = vcm1_ref ~ 0.95 V -> sets exact 0.4 mA/branch in Stage-2 NMOS!)
    s.rpoly("RS1A", "s1p", "s1cm", W="1u", L="30u")
    s.rpoly("RS1B", "s1n", "s1cm", W="1u", L="30u")
    s.pmos("M2R_P", "vcm1_ref", "pb", "VDD", W="32u", L="1u", nf=4)      # 100 uA = 2 x MP_LOC (exact 8u/finger)
    s.nmos("M2R_N", "vcm1_ref", "vcm1_ref", "VSS", W="12u", L="0.35u", nf=4)  # 1/4 of 48u/0.35u
    # Stage-1 CMFB OTA: s1cm rises -> MC1A drops -> c1oa drops -> MNC1B drops -> vcm1 RISES -> ML1 sinks more!
    s.pmos("MC1T", "c1t", "pb", "VDD", W="16u", L="1u", nf=2)            # 50 uA = 1 x MP_LOC (exact 8u/finger)
    s.pmos("MC1A", "c1oa", "s1cm", "c1t", W="16u", L="1u", nf=4)
    s.pmos("MC1B", "vcm1", "vcm1_ref", "c1t", W="16u", L="1u", nf=4)
    s.nmos("MNC1A", "c1oa", "c1oa", "VSS", W="8u", L="1u", nf=2)
    s.nmos("MNC1B", "vcm1", "c1oa", "VSS", W="8u", L="1u", nf=2)
    s.rpoly("RCM1", "vcm1", "cm1z", W="1u", L="8u")                      # 4 kohm lead-zero resistor
    s.cmim("CC_CM1", "cm1z", "VSS", W="25e-6", L="25e-6")                # 1.25 pF -> CM1 PM > 57 deg
    s.newrow("Stage 2: CS NMOS output stage (0.4 mA/side) + PMOS loads + Miller RC compensation")
    # INP rises -> M1P drops -> s1n falls -> M2P drops -> OUTP rises! (Identical polarity: OUTN->INP, OUTP->INN)
    s.nmos("M2P", "OUTP", "s1n", "VSS", W="48u", L="0.35u", nf=12)
    s.nmos("M2N", "OUTN", "s1p", "VSS", W="48u", L="0.35u", nf=12)
    s.pmos("MP2P", "OUTP", "vcm2", "VDD", W="128u", L="1u", nf=16)       # 0.4 mA load controlled by Stage-2 CMFB
    s.pmos("MP2N", "OUTN", "vcm2", "VDD", W="128u", L="1u", nf=16)
    s.rpoly("RZ_P", "s1n", "mzp", W="4u", L="1.6u")                      # 400 ohm nulling R (>=1u HRES.3)
    s.cmim("CC_P", "OUTP", "mzp", W="24e-6", L="24e-6")                  # 1.2 pF Miller cap
    s.rpoly("RZ_N", "s1p", "mzn", W="4u", L="1.6u")
    s.cmim("CC_N", "OUTN", "mzn", W="24e-6", L="24e-6")
    s.newrow("Stage-2 Diode-Clamped CMFB + Lead Zero: locks OUTP/OUTN CM = VCM (PM > 68 deg all PVT + PEX)")
    s.rpoly("ROCM1", "OUTP", "ocm", W="1u", L="20u")
    s.rpoly("ROCM2", "OUTN", "ocm", W="1u", L="20u")
    s.cmim("CLEAD1", "OUTP", "ocm", W="15e-6", L="15e-6")                # 0.45 pF lead zero across ROCM1/2
    s.cmim("CLEAD2", "OUTN", "ocm", W="15e-6", L="15e-6")
    # Polarity: ocm rises -> I(MC2A) falls -> I(MNC2A/B) falls -> I(MPCML) falls -> vcm2 RISES -> MP2 drops -> OUT falls!
    # Cold start (ocm=0 < VCM=1.15): I(MC2A)=200 uA -> MP2P/N pull UP 800 uA > M2(400 uA) -> OUT rises straight to 1.15V!
    s.pmos("MC2T", "c2t", "pb", "VDD", W="64u", L="1u", nf=8)            # 200 uA = 4 x MP_LOC (exact 8u/finger)
    s.pmos("MC2A", "c2oa", "ocm", "c2t", W="16u", L="1u", nf=4)
    s.pmos("MC2B", "VSS", "VCM", "c2t", W="16u", L="1u", nf=4)
    s.nmos("MNC2A", "c2oa", "c2oa", "VSS", W="16u", L="1u", nf=2)
    s.nmos("MNC2B", "vcm2", "c2oa", "VSS", W="16u", L="1u", nf=2)
    s.pmos("MPCML", "vcm2", "vcm2", "VDD", W="32u", L="1u", nf=4)        # low-Z diode (1:4 to MP2P/N)
    s.newrow("TIA feedback (Rf=8k // Cf=1.5p unit MIM) + RF bypass Cbp=4p at virtual ground")
    # 2026-11-28 (doc/rev5_review_claude.md 5): Rf 1k -> 8k, Cf 8p -> 1.5p (27 units): +17.6 dB in front of the CBPF
    s.rpoly("RF_P", "INP", "OUTN", W="4u", L="32u")                      # 8.0 kohm
    s.rpoly("RF_N", "INN", "OUTP", W="4u", L="32u")                      # 8.0 kohm
    s.cmim("CF_P", "INP", "OUTN", W="5e-6", L="5e-6", mult=27)
    s.cmim("CF_N", "INN", "OUTP", W="5e-6", L="5e-6", mult=27)
    s.cmim("CBP_P", "INP", "VSS", W="45e-6", L="45e-6")                  # 4.0 pF
    s.cmim("CBP_N", "INN", "VSS", W="45e-6", L="45e-6")
    s.save(); s.save_sym()


# ---------------------------------------------------------------- High-Linearity Gm + Complex Polyphase BPF + SC Master
def gm_unit_r5():
    """High-linearity resistor-free Gm unit cell (nominal Gm_se ~ 27 uS at VTN ~ 1.0 V) with
    triode-MOS source degeneration and exact-ratio unconditionally stable 2-diff-pair CMFB."""
    s = Sch("gm_unit_r5", [("INP", "in"), ("INN", "in"), ("VTN", "in"), ("VCM", "in"),
                           ("OUTP", "out"), ("OUTN", "out")] + SUP, cols=4, dx=300,
            title="Linearized MOS-Degenerated Gm Cell + Exact-Ratio 2-Pair CMFB")
    s.newrow("Split tails (VTN-controlled, wide for deep saturation in SS 85C) + wide NMOS diff pair + triode MOS degeneration")
    s.nmos("MT1", "s1", "VTN", "VSS", W="20u", L="2u", nf=4)             # I_t/2 (low Vdsat -> sat in all corners!)
    s.nmos("MT2", "s2", "VTN", "VSS", W="20u", L="2u", nf=4)
    s.nmos("M1", "OUTN", "INP", "s1", W="12u", L="1u", nf=2)             # low Vov -> s1 > 0.17V in SS 85C!
    s.nmos("M2", "OUTP", "INN", "s2", W="12u", L="1u", nf=2)
    # Triode degeneration MOS pair (RF IC Design Fig. 6-15): expands linear range > +/-500 mV
    s.nmos("MDEG1", "s1", "INP", "s2", W="1u", L="2u")
    s.nmos("MDEG2", "s1", "INN", "s2", W="1u", L="2u")
    s.newrow("Pure PMOS current-source loads (no negative-R cross-couple!)")
    s.pmos("MP1", "OUTN", "vcmfb", "VDD", W="20u", L="2u", nf=4)
    s.pmos("MP2", "OUTP", "vcmfb", "VDD", W="20u", L="2u", nf=4)
    s.newrow("Exact-ratio 2-diff-pair CMFB: 0.5*(10u+10u)=10u into MPCML(10u) x2 -> MP1(20u) == MT1(20u)!")
    s.nmos("MCT1", "ct1", "VTN", "VSS", W="10u", L="2u", nf=2)           # exact 0.5 * MT1
    s.nmos("MCT2", "ct2", "VTN", "VSS", W="10u", L="2u", nf=2)
    s.nmos("MC1A", "VDD", "OUTP", "ct1", W="4u", L="1u")                 # wide CMFB pair -> ct1 > 0.19V in SS 85C!
    s.nmos("MC2A", "vcmfb", "VCM", "ct1", W="4u", L="1u")
    s.nmos("MC1B", "VDD", "OUTN", "ct2", W="4u", L="1u")
    s.nmos("MC2B", "vcmfb", "VCM", "ct2", W="4u", L="1u")
    s.pmos("MPCML", "vcmfb", "vcmfb", "VDD", W="10u", L="2u", nf=2)      # 1:2 mirror to MP1/MP2 -> zero CM error!
    s.save(); s.save_sym()


def gm_sub_r5():
    """Quarter-unit Gm cell (0.25 * Gm_se) with exact CMFB current balance & SS saturation headroom."""
    s = Sch("gm_sub_r5", [("INP", "in"), ("INN", "in"), ("VTN", "in"), ("VCM", "in"),
                          ("OUTP", "out"), ("OUTN", "out")] + SUP, cols=4, dx=300,
            title="0.25x Gm Sub-Unit (exact matched scaling for complex BPF cross-coupling)")
    s.nmos("MT1", "s1", "VTN", "VSS", W="5u", L="2u", nf=1)
    s.nmos("MT2", "s2", "VTN", "VSS", W="5u", L="2u", nf=1)
    s.nmos("M1", "OUTN", "INP", "s1", W="3u", L="1u", nf=1)
    s.nmos("M2", "OUTP", "INN", "s2", W="3u", L="1u", nf=1)
    # 4 series W=1u/L=2u units (identical unit geometry to gm_unit_r5 -> exact 0.250x ratio across PVT!)
    s.nmos("MDEG1A", "s1", "INP", "md1a", W="1u", L="2u")
    s.nmos("MDEG1B", "md1a", "INP", "md1b", W="1u", L="2u")
    s.nmos("MDEG1C", "md1b", "INP", "md1c", W="1u", L="2u")
    s.nmos("MDEG1D", "md1c", "INP", "s2", W="1u", L="2u")
    s.nmos("MDEG2A", "s1", "INN", "md2a", W="1u", L="2u")
    s.nmos("MDEG2B", "md2a", "INN", "md2b", W="1u", L="2u")
    s.nmos("MDEG2C", "md2b", "INN", "md2c", W="1u", L="2u")
    s.nmos("MDEG2D", "md2c", "INN", "s2", W="1u", L="2u")
    s.pmos("MP1", "OUTN", "vcmfb", "VDD", W="5u", L="2u", nf=1)
    s.pmos("MP2", "OUTP", "vcmfb", "VDD", W="5u", L="2u", nf=1)
    # Exact CMFB balance: 0.5*(5u+5u)=5u into MPCML(5u) x1 -> MP1(5u) == MT1(5u)!
    s.nmos("MCT1", "ct1", "VTN", "VSS", W="5u", L="2u", nf=1)
    s.nmos("MCT2", "ct2", "VTN", "VSS", W="5u", L="2u", nf=1)
    s.nmos("MC1A", "VDD", "OUTP", "ct1", W="2u", L="1u")
    s.nmos("MC2A", "vcmfb", "VCM", "ct1", W="2u", L="1u")
    s.nmos("MC1B", "VDD", "OUTN", "ct2", W="2u", L="1u")
    s.nmos("MC2B", "vcmfb", "VCM", "ct2", W="2u", L="1u")
    s.pmos("MPCML", "vcmfb", "vcmfb", "VDD", W="5u", L="2u", nf=1)
    s.save(); s.save_sym()


def gm_unit_nc_r5():
    """gm_unit_r5 without its own CMFB: the PMOS loads take the fixed bias PBL (replica in cbpf_biquad).
    2026-11-28 (doc/rev5_review_claude.md 6.5): every filter node keeps ONE Gm cell with CMFB (gm_unit_r5) and the
    other cells on the node are this cell, so the common-mode loop gain no longer grows with the number of cells."""
    s = Sch("gm_unit_nc_r5", [("INP", "in"), ("INN", "in"), ("VTN", "in"), ("PBL", "in"),
                              ("OUTP", "out"), ("OUTN", "out")] + SUP, cols=4, dx=300,
            title="Gm cell without CMFB (fixed-bias PMOS loads; one gm_unit_r5 per node keeps the CMFB)")
    s.nmos("MT1", "s1", "VTN", "VSS", W="20u", L="2u", nf=4)
    s.nmos("MT2", "s2", "VTN", "VSS", W="20u", L="2u", nf=4)
    s.nmos("M1", "OUTN", "INP", "s1", W="12u", L="1u", nf=2)
    s.nmos("M2", "OUTP", "INN", "s2", W="12u", L="1u", nf=2)
    s.nmos("MDEG1", "s1", "INP", "s2", W="1u", L="2u")
    s.nmos("MDEG2", "s1", "INN", "s2", W="1u", L="2u")
    s.pmos("MP1", "OUTN", "PBL", "VDD", W="20u", L="2u", nf=4)
    s.pmos("MP2", "OUTP", "PBL", "VDD", W="20u", L="2u", nf=4)
    s.save(); s.save_sym()


def gm_sub_nc_r5():
    """gm_sub_r5 (0.25 x Gm) without its own CMFB (fixed-bias loads from PBL)."""
    s = Sch("gm_sub_nc_r5", [("INP", "in"), ("INN", "in"), ("VTN", "in"), ("PBL", "in"),
                             ("OUTP", "out"), ("OUTN", "out")] + SUP, cols=4, dx=300,
            title="0.25x Gm cell without CMFB (fixed-bias PMOS loads)")
    s.nmos("MT1", "s1", "VTN", "VSS", W="5u", L="2u", nf=1)
    s.nmos("MT2", "s2", "VTN", "VSS", W="5u", L="2u", nf=1)
    s.nmos("M1", "OUTN", "INP", "s1", W="3u", L="1u", nf=1)
    s.nmos("M2", "OUTP", "INN", "s2", W="3u", L="1u", nf=1)
    for sd, g in (("1", "INP"), ("2", "INN")):
        s.nmos("MDEG%sA" % sd, "s1", g, "md%sa" % sd, W="1u", L="2u")
        s.nmos("MDEG%sB" % sd, "md%sa" % sd, g, "md%sb" % sd, W="1u", L="2u")
        s.nmos("MDEG%sC" % sd, "md%sb" % sd, g, "md%sc" % sd, W="1u", L="2u")
        s.nmos("MDEG%sD" % sd, "md%sc" % sd, g, "s2", W="1u", L="2u")
    s.pmos("MP1", "OUTN", "PBL", "VDD", W="5u", L="2u", nf=1)
    s.pmos("MP2", "OUTP", "PBL", "VDD", W="5u", L="2u", nf=1)
    s.save(); s.save_sym()


CG_SIDE = 24   # grounded unit MIMs per node side in the CBPF (common-mode stability, doc/rev5_review_claude.md 6.4-6.6)


def cbpf_biquad(name, c1_half, c2_half, s1_n, s2_n):
    """2nd-order Complex Polyphase Butterworth Gm-C biquad (I & Q channels cross-coupled).
    Real prototype (s -> s - j*w0):
      I: C1 dV_xI/dt = Gm*(V_inI - V_outI) - Gm_s1*V_xQ
      Q: C1 dV_xQ/dt = Gm*(V_inQ - V_outQ) + Gm_s1*V_xI
      I: C2 dV_outI/dt = Gm*(V_xI - V_outI) - Gm_s2*V_outQ
      Q: C2 dV_outQ/dt = Gm*(V_xQ - V_outQ) + Gm_s2*V_outI
    Check Gm polarity of gm_unit_r5: INP rises -> OUTN falls, OUTP rises? Wait!
      In gm_unit_r5: M1(G=INP, D=OUTN), M2(G=INN, D=OUTP):
      When (INP - INN) > 0, M1 pulls OUTN DOWN and M2 lets OUTP RISE -> I_out = I(OUTP) - I(OUTN) = +Gm*(INP - INN)!
      So connecting (INP=a_p, INN=a_n) -> (OUTP=b_p, OUTN=b_n) injects +Gm * V_a into V_b!
      Swapping (INP=a_n, INN=a_p) injects -Gm * V_a into V_b!
    All capacitors are 5x5 um unit MIM cells from each node to VSS (grounded: they also stabilise the common mode)."""
    pins = [("INIP", "in"), ("ININ", "in"), ("INQP", "in"), ("INQN", "in"),
            ("VTN", "in"), ("VCM", "in"),
            ("OUTIP", "out"), ("OUTIN", "out"), ("OUTQP", "out"), ("OUTQN", "out")] + SUP
    s = Sch(name, pins, cols=4, dx=320,
            title="%s: Complex Polyphase Gm-C Biquad (C1=%du, C2=%du, shift=%d/%d x 0.25Gm)"
                  % (name, 2 * c1_half, 2 * c2_half, s1_n, s2_n))
    for ch, ip, inn, xp, xn, op, on in (("I", "INIP", "ININ", "xip", "xin", "OUTIP", "OUTIN"),
                                        ("Q", "INQP", "INQN", "xqp", "xqn", "OUTQP", "OUTQN")):
        s.newrow("%s-channel real 2nd-order Butterworth core" % ch)
        # Integrator 1: +Gm*Vin - Gm*Vout into x
        s.sub("gm_unit_r5", "XG1_" + ch, dict(INP=ip, INN=inn, OUTP=xp, OUTN=xn, VTN="VTN", VCM="VCM", **P))
        s.sub("gm_unit_nc_r5", "XG2_" + ch, dict(INP=on, INN=op, OUTP=xp, OUTN=xn, VTN="VTN", PBL="pbl", **P))
        # 2026-11-28 (doc/rev5_review_claude.md 6.3): the integrating caps go from each node to VSS instead of between
        # the + and - nodes (4 * half units per side = the same differential capacitance).  With floating caps the nodes
        # had only parasitic capacitance to ground and the common mode of the filter oscillated (100 MHz, 2 V pp).
        # (area) CG_SIDE = 36 units per side to VSS on every node (= 9 units of each anti-parallel half), the rest floating
        s.cmim("C1P_" + ch, xp, "VSS", W="5e-6", L="5e-6", mult=CG_SIDE)
        s.cmim("C1N_" + ch, xn, "VSS", W="5e-6", L="5e-6", mult=CG_SIDE)
        if c1_half > CG_SIDE // 4:
            s.cmim("C1A_" + ch, xp, xn, W="5e-6", L="5e-6", mult=c1_half - CG_SIDE // 4)
            s.cmim("C1B_" + ch, xn, xp, W="5e-6", L="5e-6", mult=c1_half - CG_SIDE // 4)
        # Integrator 2: +Gm*Vx - Gm*Vout into out
        s.sub("gm_unit_r5", "XG3_" + ch, dict(INP=xp, INN=xn, OUTP=op, OUTN=on, VTN="VTN", VCM="VCM", **P))
        s.sub("gm_unit_nc_r5", "XG4_" + ch, dict(INP=on, INN=op, OUTP=op, OUTN=on, VTN="VTN", PBL="pbl", **P))
        s.cmim("C2P_" + ch, op, "VSS", W="5e-6", L="5e-6", mult=CG_SIDE)
        s.cmim("C2N_" + ch, on, "VSS", W="5e-6", L="5e-6", mult=CG_SIDE)
        if c2_half > CG_SIDE // 4:
            s.cmim("C2A_" + ch, op, on, W="5e-6", L="5e-6", mult=c2_half - CG_SIDE // 4)
            s.cmim("C2B_" + ch, on, op, W="5e-6", L="5e-6", mult=c2_half - CG_SIDE // 4)
    s.newrow("Complex frequency shift (+4.092 MHz): -Gm_s*Q -> I, +Gm_s*I -> Q")
    # Use integer gm_unit_r5 (4 sub-units) + gm_sub_r5 (1 sub-unit) for compact layout
    for nd, nsub, ip, inn, qp, qn in (("1", s1_n, "xip", "xin", "xqp", "xqn"),
                                      ("2", s2_n, "OUTIP", "OUTIN", "OUTQP", "OUTQN")):
        nfull, nrem = divmod(nsub, 4)
        for k in range(nfull):
            # -Gm*Q -> I  (INP=qn, INN=qp -> OUTP=ip, OUTN=inn)
            s.sub("gm_unit_nc_r5", "XS%s_QI_%d" % (nd, k), dict(INP=qn, INN=qp, OUTP=ip, OUTN=inn, VTN="VTN", PBL="pbl", **P))
            # +Gm*I -> Q  (INP=ip, INN=inn -> OUTP=qp, OUTN=qn)
            s.sub("gm_unit_nc_r5", "XS%s_IQ_%d" % (nd, k), dict(INP=ip, INN=inn, OUTP=qp, OUTN=qn, VTN="VTN", PBL="pbl", **P))
        for k in range(nrem):
            s.sub("gm_sub_nc_r5", "XSS%s_QI_%d" % (nd, k), dict(INP=qn, INN=qp, OUTP=ip, OUTN=inn, VTN="VTN", PBL="pbl", **P))
            s.sub("gm_sub_nc_r5", "XSS%s_IQ_%d" % (nd, k), dict(INP=ip, INN=inn, OUTP=qp, OUTN=qn, VTN="VTN", PBL="pbl", **P))
    s.newrow("PBL replica: tail (VTN) + input device at VCM -> PMOS diode = load bias of the cells without CMFB")
    s.nmos("MBT", "bs", "VTN", "VSS", W="20u", L="2u", nf=4)
    s.nmos("MBC", "pbl", "VCM", "bs", W="12u", L="1u", nf=2)
    s.pmos("MBP", "pbl", "pbl", "VDD", W="20u", L="2u", nf=4)
    s.cmim("CPBL", "pbl", "VDD", W="25e-6", L="25e-6")
    s.save(); s.save_sym()


def gm_master_r5():
    """Crystal-locked Parasitic-Insensitive 4-Switch Differential SC Master Auto-Tuning Loop.
    All reference capacitors use the EXACT same 5x5 um unit MIM cell as cbpf_iq (15 units nominal,
    +/-3 units trim via BWK/BWN). Includes 1/2-size dummy charge-injection cancellation switches."""
    s = Sch("gm_master_r5", [("REFCK", "in"), ("IREF", "in"), ("VCM", "in"), ("BWK", "in"), ("BWN", "in"),
                             ("VTN", "out")] + SUP, cols=4, dx=320,
            title="Parasitic-Insensitive 4-Switch SC Master Auto-Tuner (5x5u Unit MIM + 1/2 Dummies)")
    s.newrow("non-overlapping 2-phase clock generator (from 16.368 MHz REFCK)")
    s.sub("inv_dig", "XC0", dict(A="REFCK", Y="ckb", **P))
    s.sub("nor2", "XNA", dict(A="REFCK", B="p2b", Y="a1", **P))
    s.sub("inv_dig", "XA1", dict(A="a1", Y="a2", **P))
    s.sub("inv_dig", "XA2", dict(A="a2", Y="p1b", **P))
    s.sub("inv_dig", "XA3", dict(A="p1b", Y="p1", **P))
    s.sub("nor2", "XNB", dict(A="ckb", B="p1b", Y="b1", **P))
    s.sub("inv_dig", "XB1", dict(A="b1", Y="b2", **P))
    s.sub("inv_dig", "XB2", dict(A="b2", Y="p2b", **P))
    s.sub("inv_dig", "XB3", dict(A="p2b", Y="p2", **P))
    s.newrow("local 50 uA -> small-signal test current I0 = 1.56 uA (exact L=2u 4u-finger 1:4 x 1:8 = 1:32, rev.5b)")
    s.nmos("MN_LOC", "IREF", "IREF", "VSS", W="16u", L="2u", nf=4)       # 4 x 4u/2u
    s.nmos("MN_S1", "pb0", "IREF", "VSS", W="4u", L="2u")                # 12.5 uA (1:4 exact L=2u 4u-finger)
    s.pmos("MP_S1", "pb0", "pb0", "VDD", W="32u", L="2u", nf=8)          # 8 x 4u/2u (8:1 to MP_S2/MPSC, 4:1 to MPGM)
    s.pmos("MP_S2", "nb0", "pb0", "VDD", W="4u", L="2u")                 # 1.5625 uA
    s.nmos("MN_S2", "nb0", "nb0", "VSS", W="2u", L="2u")
    s.nmos("MN_P1", "pb_loc", "IREF", "VSS", W="16u", L="2u", nf=4)
    s.pmos("MP_P1", "pb_loc", "pb_loc", "VDD", W="32u", L="2u", nf=4)
    s.newrow("Branch 1: Diode-connected replica gm_unit_r5 driven by 2*I0 (3.12 uA -> Gm_se = 2*fREF*Csc)")
    # Floating diff cap sees i_c = Gm_se * V_d, while SC bank draws I_sc = fREF * C_sc * V_d!
    # Equating V_gm = (2*I0)/Gm_se = V_sc = I0/(fREF*C_sc) forces Gm_se = 2 * fREF * C_sc = 27.0 uS (gm = 54 uS)!
    s.sub("gm_unit_r5", "XGMREP", dict(INP="gn", INN="gp", OUTP="gp", OUTN="gn", VTN="VTN", VCM="VCM", **P))
    s.pmos("MPGM", "gp", "pb0", "VDD", W="8u", L="2u", nf=2)            # 2 * I0
    s.nmos("MNGM", "gn", "nb0", "VSS", W="4u", L="2u", nf=2)            # 2 * I0
    s.newrow("Branch 2: Parasitic-Insensitive 4-Switch Diff SC Resistor driven by I0 (1.56 uA)")
    s.sub("inv_dig", "XIBWK", dict(A="BWK", Y="bww", **P))
    s.sub("inv_dig", "XIBWN", dict(A="BWN", Y="bwnb", **P))
    s.pmos("MPSC", "sp", "pb0", "VDD", W="4u", L="2u")                  # 1 * I0
    s.nmos("MNSC", "sn", "nb0", "VSS", W="2u", L="2u")                  # 1 * I0
    s.cmim("CSP", "sp", "VCM", W="45e-6", L="45e-6")                    # 4 pF smoothing
    s.cmim("CSN", "sn", "VCM", W="45e-6", L="45e-6")
    # 4-switch parasitic-insensitive differential SC bank:
    # Base 12 units (always active) + 3 units (active when bwnb=1, i.e. BWN=0) + 3 units (active when bww=1, i.e. BWK=0)
    # Wait: nominal (BWK=1, BWN=0) -> 12 + 3 = 15 units! Wide (BWK=0) -> 18 units (+20%)! Narrow (BWN=1) -> 12 units (-20%)!
    # Differential SC equivalent conductance: during p1, top=sp, bot=sn -> Q = C*(sp - sn);
    # during p2, top=VCM, bot=VCM -> discharged completely (stray caps on BOTH plates do NOT transfer charge!).
    # Average current drawn from sp (and pushed into sn) = f_REF * C_sc * (sp - sn).
    # Since V_gm = (4*I0) / Gm and V_sc = I0 / (f_REF * C_sc), equating V_gm = V_sc forces:
    #   Gm = 4 * f_REF * C_sc !!  (With 15 unit caps, exact same formula!)
    def sc_bank(tag, n_units, p1_n, p1_p, p2_n, p2_p):
        ca, cb = "ca_" + tag, "cb_" + tag
        # Phi1: ca <-> sp, cb <-> sn (+ 1/2-size dummy charge-injection switches on ca/cb)
        s.nmos("S1AN_" + tag, "sp", p1_n, ca, W="2u")
        s.pmos("S1AP_" + tag, "sp", p1_p, ca, W="4u")
        s.nmos("D1AN_" + tag, ca, p1_p, ca, W="1u")
        s.pmos("D1AP_" + tag, ca, p1_n, ca, W="2u")
        s.nmos("S1BN_" + tag, "sn", p1_n, cb, W="2u")
        s.pmos("S1BP_" + tag, "sn", p1_p, cb, W="4u")
        s.nmos("D1BN_" + tag, cb, p1_p, cb, W="1u")
        s.pmos("D1BP_" + tag, cb, p1_n, cb, W="2u")
        # Phi2: ca <-> VCM, cb <-> VCM (+ 1/2-size dummies)
        s.nmos("S2AN_" + tag, ca, p2_n, "VCM", W="2u")
        s.pmos("S2AP_" + tag, ca, p2_p, "VCM", W="4u")
        s.nmos("D2AN_" + tag, ca, p2_p, ca, W="1u")
        s.pmos("D2AP_" + tag, ca, p2_n, ca, W="2u")
        s.nmos("S2BN_" + tag, cb, p2_n, "VCM", W="2u")
        s.pmos("S2BP_" + tag, cb, p2_p, "VCM", W="4u")
        s.nmos("D2BN_" + tag, cb, p2_p, cb, W="1u")
        s.pmos("D2BP_" + tag, cb, p2_n, cb, W="2u")
        # Anti-parallel 5x5 um unit MIM pair for exact top/bottom symmetry!
        nh = n_units // 2
        nr = n_units - nh
        s.cmim("CMA_" + tag, ca, cb, W="5e-6", L="5e-6", mult=nh)
        s.cmim("CMB_" + tag, cb, ca, W="5e-6", L="5e-6", mult=nr)

    # 2026-11-28 (doc/rev5_review_claude.md 6.6): 13 and 14 base units were tried and reverted.  With PEX the tuning voltage
    # moves by the equivalent of 2-3 units from one routing of this cell to the next, so the count cannot be fixed from
    # the schematic; use the SPI trim (and a finer trim is proposed).
    sc_bank("BASE", 12, "p1", "p1b", "p2", "p2b")
    # Gated phi1 for trim banks (when disabled, phi1=0, phi2=1 -> held permanently at VCM = zero stray load!)
    s.sub("nand2", "XN_TN", dict(A="p1", B="bwnb", Y="p1n_b", **P))
    s.sub("inv_dig", "XI_TN", dict(A="p1n_b", Y="p1n", **P))
    s.sub("nand2", "XN_TW", dict(A="p1", B="bww", Y="p1w_b", **P))
    s.sub("inv_dig", "XI_TW", dict(A="p1w_b", Y="p1w", **P))
    sc_bank("TRN", 3, "p1n", "p1n_b", "p2", "p2b")
    sc_bank("TRW", 3, "p1w", "p1w_b", "p2", "p2b")
    s.newrow("Differential-Difference Error OTA -> VTN (forces gp-gn = sp-sn)")
    # Check feedback polarity: if VTN is TOO LOW -> Gm too low -> (gp-gn) TOO LARGE!
    # Need VTN to RISE when (gp-gn) > (sp-sn)!
    # PMOS diff-diff pair: MEM1(G=gp) & MEM3(G=sn) -> eo1(diode); MEM2(G=sp) & MEM4(G=gn) -> VTN!
    # Check: (gp-gn) rises -> gp rises (MEM1 drops), gn falls (MEM4 rises) -> eo1 drops -> MEL2 drops -> VTN RISES! Exact!
    s.pmos("MEOT", "eot", "pb_loc", "VDD", W="16u", L="2u", nf=4)       # 25 uA
    s.pmos("MEM1", "eo1", "gp", "eot", W="16u", L="2u", nf=2)
    s.pmos("MEM2", "VTN", "sp", "eot", W="16u", L="2u", nf=2)
    s.pmos("MEM3", "eo1", "sn", "eot", W="16u", L="2u", nf=2)
    s.pmos("MEM4", "VTN", "gn", "eot", W="16u", L="2u", nf=2)
    s.nmos("MEL1", "eo1", "eo1", "VSS", W="8u", L="2u", nf=2)
    s.nmos("MEL2", "VTN", "eo1", "VSS", W="8u", L="2u", nf=2)
    s.cmim("CINT", "VTN", "VSS", W="50e-6", L="50e-6", mult=3)          # 15 pF integration + ripple filter
    s.save(); s.save_sym()


# ---------------------------------------------------------------- Resistor-Free VGA + Active DCOC
def vga_r5():
    """All-MOS resistor-free DC-coupled gain-switched VGA stage (3.6 / 6.0 / 9.1 / 14.2 dB).
    No giant inter-stage AC coupling caps (offset removed by active DCOC loop around VGA chain)."""
    s = Sch("vga_r5", [("INP", "in"), ("INN", "in"), ("GA", "in"), ("GB", "in"), ("NB", "in"), ("PBV", "in"),
                       ("OUTP", "out"), ("OUTN", "out")] + SUP, cols=4, dx=300,
            title="VGA rev.5: DC-coupled All-MOS resistor-free gain stage (~3.6/6.0/9.1/14.2 dB)")
    s.newrow("diff pair + 0.8 mA tail (16 x 50 uA from local NB; L=0.5u input pair for lower 1/f noise & offset, rev.5b)")
    s.nmos("MT", "t", "NB", "VSS", W="32u", L="2u", nf=4, m=8)
    s.nmos("M1", "OUTN", "INP", "t", W="48u", L="0.5u", nf=8)
    s.nmos("M2", "OUTP", "INN", "t", W="48u", L="0.5u", nf=8)
    s.newrow("PMOS Bank 0: 4 units always diode-connected")
    s.pmos("MP0N", "OUTN", "OUTN", "VDD", W="24u", L="0.56u", nf=4)
    s.pmos("MP0P", "OUTP", "OUTP", "VDD", W="24u", L="0.56u", nf=4)
    s.newrow("PMOS Bank A (4 units): GA=0 diode / GA=1 PBV current source")
    s.nmos("MGAN", "gab", "GA", "VSS", W="4u", L="1u")
    s.pmos("MGAP", "gab", "GA", "VDD", W="4u", L="1u")
    s.nmos("TGAN1", "gan", "gab", "OUTN", W="2u"); s.pmos("TGAP1", "gan", "GA", "OUTN", W="4u")
    s.nmos("TGAN2", "gan", "GA", "PBV", W="2u");   s.pmos("TGAP2", "gan", "gab", "PBV", W="4u")
    s.nmos("TGBN1", "gap", "gab", "OUTP", W="2u"); s.pmos("TGBP1", "gap", "GA", "OUTP", W="4u")
    s.nmos("TGBN2", "gap", "GA", "PBV", W="2u");   s.pmos("TGBP2", "gap", "gab", "PBV", W="4u")
    s.pmos("MPAN", "OUTN", "gan", "VDD", W="24u", L="0.56u", nf=4)
    s.pmos("MPAP", "OUTP", "gap", "VDD", W="24u", L="0.56u", nf=4)
    s.newrow("PMOS Bank B (8 units): GB=0 diode / GB=1 PBV current source")
    s.nmos("MGBN", "gbb", "GB", "VSS", W="4u", L="1u")
    s.pmos("MGBP", "gbb", "GB", "VDD", W="4u", L="1u")
    s.nmos("TGCN1", "gbn", "gbb", "OUTN", W="2u"); s.pmos("TGCP1", "gbn", "GB", "OUTN", W="4u")
    s.nmos("TGCN2", "gbn", "GB", "PBV", W="2u");   s.pmos("TGCP2", "gbn", "gbb", "PBV", W="4u")
    s.nmos("TGDN1", "gbp", "gbb", "OUTP", W="2u"); s.pmos("TGDP1", "gbp", "GB", "OUTP", W="4u")
    s.nmos("TGDN2", "gbp", "GB", "PBV", W="2u");   s.pmos("TGDP2", "gbp", "gbb", "PBV", W="4u")
    s.pmos("MPBN", "OUTN", "gbn", "VDD", W="48u", L="0.56u", nf=8)
    s.pmos("MPBP", "OUTP", "gbp", "VDD", W="48u", L="0.56u", nf=8)
    s.save(); s.save_sym()


def vga_fix_r5():
    """Fixed-gain (~14.2 dB) All-MOS resistor-free VGA stage."""
    s = Sch("vga_fix_r5", [("INP", "in"), ("INN", "in"), ("NB", "in"), ("PBV", "in"),
                           ("OUTP", "out"), ("OUTN", "out")] + SUP, cols=4, dx=300,
            title="VGA_FIX rev.5: DC-coupled All-MOS fixed-gain stage (~14.2 dB)")
    s.nmos("MT", "t", "NB", "VSS", W="32u", L="2u", nf=4, m=8)
    s.nmos("M1", "OUTN", "INP", "t", W="48u", L="0.5u", nf=8)
    s.nmos("M2", "OUTP", "INN", "t", W="48u", L="0.5u", nf=8)
    s.pmos("MPDN", "OUTN", "OUTN", "VDD", W="24u", L="0.56u", nf=4)
    s.pmos("MPDP", "OUTP", "OUTP", "VDD", W="24u", L="0.56u", nf=4)
    s.pmos("MPCN", "OUTN", "PBV", "VDD", W="72u", L="0.56u", nf=12)
    s.pmos("MPCP", "OUTP", "PBV", "VDD", W="72u", L="0.56u", nf=12)
    s.save(); s.save_sym()


def vga_chain_r5():
    """3-stage All-MOS VGA chain (3 programmable = 11..42 dB; the fixed gain is in if_pre_r5) with input AC coupling
    (level-shifts cbpf_iq CM=1.65 V -> PBV~2.15 V) and active low-frequency DCOC feedback loop."""
    s = Sch("vga_chain_r5", [("INP", "in"), ("INN", "in"), ("G1A", "in"), ("G1B", "in"),
                             ("G2A", "in"), ("G2B", "in"), ("G3A", "in"), ("G3B", "in"),
                             ("IREF", "in"), ("OUTP", "out"), ("OUTN", "out")] + SUP, cols=3, dx=380,
            title="3-Stage All-MOS VGA Chain + Active DCOC Loop (11..42 dB, zero inter-stage caps)")
    s.newrow("local NB + PBV (1:8 diode replica) from 50 uA IREF")
    s.nmos("MN_LOC", "IREF", "IREF", "VSS", W="16u", L="2u", nf=2)
    s.nmos("MTR", "pbv", "IREF", "VSS", W="16u", L="2u", nf=2)
    s.pmos("MPR", "pbv", "pbv", "VDD", W="12u", L="0.56u", nf=2)
    s.cmim("CPBV", "pbv", "VDD", W="35e-6", L="35e-6")
    s.newrow("input AC coupling (cbpf -> VGA1, f_hp ~ 300 kHz) + 3 DC-coupled VGA stages")
    s.cmim("CC1", "g1p", "INP", W="45e-6", L="45e-6")                    # 4 pF (M4 bottom on cbpf out)
    s.cmim("CC2", "g1n", "INN", W="45e-6", L="45e-6")
    s.rpoly("RB1", "g1p", "pbv", W="1u", L="120u")                       # 120 kohm
    s.rpoly("RB2", "g1n", "pbv", W="1u", L="120u")
    s.sub("vga_r5", "XV1", dict(INP="g1p", INN="g1n", GA="G1A", GB="G1B", NB="IREF", PBV="pbv", OUTP="a1p", OUTN="a1n", **P))
    s.sub("vga_r5", "XV2", dict(INP="a1p", INN="a1n", GA="G2A", GB="G2B", NB="IREF", PBV="pbv", OUTP="a2p", OUTN="a2n", **P))
    # 2026-11-28: the fixed stage (XV4) moved in front of the CBPF (if_pre_r5, 2 stages): the CBPF noise no longer sets the NF
    s.sub("vga_r5", "XV3", dict(INP="a2p", INN="a2n", GA="G3A", GB="G3B", NB="IREF", PBV="pbv", OUTP="OUTP", OUTN="OUTN", **P))
    s.newrow("Active DCOC feedback (RC LPF ~30 kHz + low-Gm feedback OTA into a1p/a1n)")
    # Senses OUTP-OUTN via 200k*10p LPF (f_p = 80 kHz) -> differential Gm cancels DC offset at XV1 output (a1p/a1n)!
    # Check polarity: XV2..XV4 have 3 stages (each non-inverting? Check vga_r5: M1(G=INP, D=OUTN), M2(G=INN, D=OUTP) ->
    # INP rises -> OUTN falls, OUTP rises -> NON-INVERTING (+Av)! So 3 stages = +Av^3!).
    # Therefore negative DCOC feedback must inject -Gm_dc*(OUTP - OUTN) into (a1p - a1n):
    # MN_DC1(G=dcp, D=a1p), MN_DC2(G=dcn, D=a1n)! Check: OUTP rises -> dcp rises -> MN_DC1 pulls a1p DOWN -> OUTP falls! Exact!
    s.rpoly("RDC1", "OUTP", "dcp", W="1u", L="200u")                     # 200 kohm
    s.rpoly("RDC2", "OUTN", "dcn", W="1u", L="200u")
    s.cmim("CDC1", "dcp", "dcn", W="50e-6", L="50e-6")                   # 5 pF diff = 10 pF single-ended (f_p ~ 80 kHz)
    s.cmim("CDC2", "dcn", "dcp", W="50e-6", L="50e-6")                   # total 20 pF eff -> f_p = 40 kHz!
    # 2026-11-28: stronger DCOC pair (was W/L = 2/4 um on 12.5 uA: loop gain 0.9 at the highest gain, mismatch gave an
    # output offset of 148 mV sigma there).  16/1 um on 100 uA: 17 mV sigma, gain -1.2 dB, low corner 710 kHz
    # (doc/rev5_0p5x1_frame.md 7.5).
    s.nmos("MDC_T", "dct", "IREF", "VSS", W="32u", L="2u", nf=4)         # 100 uA tail (2 x MN_LOC)
    s.nmos("MDC1", "a1p", "dcp", "dct", W="16u", L="1u", nf=2)
    s.nmos("MDC2", "a1n", "dcn", "dct", W="16u", L="1u", nf=2)
    s.save(); s.save_sym()


def if_pre_r5():
    """Fixed-gain low-noise pre-amplifier between the TIA and the complex BPF (2 x vga_fix_r5, about +27 dB).
    The Gm-C BPF has 175 nV/rtHz of input noise; with this gain in front (and Rf = 8k in the TIA) the noise
    referred to the TIA output is 9 nV/rtHz (doc/rev5_review_claude.md, section 5)."""
    s = Sch("if_pre_r5", [("INP", "in"), ("INN", "in"), ("IREF", "in"), ("OUTP", "out"), ("OUTN", "out")] + SUP,
            cols=3, dx=380, title="IF pre-amplifier in front of the CBPF (2 x fixed All-MOS stage, +27 dB)")
    s.newrow("local NB + PBV (1:8 diode replica) from 50 uA IREF")
    s.nmos("MN_LOC", "IREF", "IREF", "VSS", W="16u", L="2u", nf=2)
    s.nmos("MTR", "pbv", "IREF", "VSS", W="16u", L="2u", nf=2)
    s.pmos("MPR", "pbv", "pbv", "VDD", W="12u", L="0.56u", nf=2)
    s.cmim("CPBV", "pbv", "VDD", W="35e-6", L="35e-6")
    s.newrow("input AC coupling (TIA 1.15 V -> PBV, f_hp ~ 330 kHz) + 2 DC-coupled fixed stages")
    s.cmim("CC1", "g1p", "INP", W="45e-6", L="45e-6")                    # 4 pF (M4 bottom on the TIA output)
    s.cmim("CC2", "g1n", "INN", W="45e-6", L="45e-6")
    s.rpoly("RB1", "g1p", "pbv", W="1u", L="120u")                       # 120 kohm
    s.rpoly("RB2", "g1n", "pbv", W="1u", L="120u")
    s.sub("vga_fix_r5", "XP1", dict(INP="g1p", INN="g1n", NB="IREF", PBV="pbv", OUTP="p1p", OUTN="p1n", **P))
    s.sub("vga_fix_r5", "XP2", dict(INP="p1p", INN="p1n", NB="IREF", PBV="pbv", OUTP="OUTP", OUTN="OUTN", **P))
    s.save(); s.save_sym()


def if_complex_r5():
    """Complete rev.5 I/Q Complex IF Subsystem:
    4th-order Complex Polyphase Gm-C BPF (cbpf1 + cbpf2, centered +4.092 MHz, IRR > 30 dB)
    + two 4-stage All-MOS VGA+DCOC chains + local VCM_IF (1.65 V) generator."""
    pins = [("INIP", "in"), ("ININ", "in"), ("INQP", "in"), ("INQN", "in"),
            ("G1A", "in"), ("G1B", "in"), ("G2A", "in"), ("G2B", "in"), ("G3A", "in"), ("G3B", "in"),
            ("IREF_VGA", "in"), ("VTN", "in"),
            ("OUTIP", "out"), ("OUTIN", "out"), ("OUTQP", "out"), ("OUTQN", "out")] + SUP
    s = Sch("if_complex_r5", pins, cols=3, dx=400,
            title="Rev.5 Complex IF: 4th-Order Polyphase Gm-C BPF (+4.092 MHz) + I/Q VGA+DCOC")
    s.newrow("Local VCM_IF = 0.55 VDD (~1.82 V) + AC level-shift from TIA (0.80 V) into CBPF")
    # 2026-11-29 review: 0.55 VDD (was VDD/2).  The tail sources of the Gm cells (gate VTN) sit at VCM - VGS(input pair):
    # at VDD/2 they had no saturation margin at SS (-6 mV at 3.135 V / 85 C, -52 mV at 3.0 V).  Same ratio as RGM_H / RGM_L
    # of the macro (gm_master_r5), so that the master and the filter stay replicas of each other.
    # 2026-12-11 rev.5b: 38 / 50 um (50/88 = 0.568 VDD, ~1.875 V at 3.3 V) gives +87 mV tail saturation margin
    # even at SS 85 C 3.0 V (was -1.4 mV triode at 41/50 um). Matched to RGM_H / RGM_L at macro top.
    s.rpoly("RVH", "VDD", "vcm_if", W="1u", L="38u")
    s.rpoly("RVL", "vcm_if", "VSS", W="1u", L="50u")
    s.cmim("CVCM", "vcm_if", "VSS", W="35e-6", L="35e-6")
    s.newrow("IF pre-amplifiers (2 fixed stages, +27 dB) in front of the CBPF: the CBPF noise is divided by 23")
    s.nmos("MV_LOC", "IREF_VGA", "IREF_VGA", "VSS", W="16u", L="2u", nf=2)
    s.nmos("MV_P1", "pb_v", "IREF_VGA", "VSS", W="16u", L="2u", nf=2)
    s.pmos("MP_V0", "pb_v", "pb_v", "VDD", W="32u", L="2u", nf=4)
    s.pmos("MP_PI", "iref_pi", "pb_v", "VDD", W="32u", L="2u", nf=4)
    s.pmos("MP_PQ", "iref_pq", "pb_v", "VDD", W="32u", L="2u", nf=4)
    s.sub("if_pre_r5", "XPRE_I", dict(INP="INIP", INN="ININ", IREF="iref_pi", OUTP="pip", OUTN="pin", **P))
    s.sub("if_pre_r5", "XPRE_Q", dict(INP="INQP", INN="INQN", IREF="iref_pq", OUTP="pqp", OUTN="pqn", **P))
    s.newrow("AC level-shift from the pre-amplifier (PBV) into the CBPF (1.65 V)")
    for ch, ip, inn in (("I", "pip", "pin"), ("Q", "pqp", "pqn")):
        s.cmim("CAC1_" + ch, "ci" + ch + "p", ip, W="45e-6", L="45e-6")
        s.cmim("CAC2_" + ch, "ci" + ch + "n", inn, W="45e-6", L="45e-6")
        s.rpoly("RAC1_" + ch, "ci" + ch + "p", "vcm_if", W="1u", L="120u")
        s.rpoly("RAC2_" + ch, "ci" + ch + "n", "vcm_if", W="1u", L="120u")
    s.newrow("4th-Order Complex Polyphase Butterworth BPF (Q1=0.557, Q2=1.291, f0=+4.092 MHz)")
    s.sub("cbpf_biquad1", "XBF1", dict(INIP="ciIp", ININ="ciIn", INQP="ciQp", INQN="ciQn",
                                       VTN="VTN", VCM="vcm_if",
                                       OUTIP="b1ip", OUTIN="b1in", OUTQP="b1qp", OUTQN="b1qn", **P))
    s.sub("cbpf_biquad2", "XBF2", dict(INIP="b1ip", ININ="b1in", INQP="b1qp", INQN="b1qn",
                                       VTN="VTN", VCM="vcm_if",
                                       OUTIP="b2ip", OUTIN="b2in", OUTQP="b2qp", OUTQN="b2qn", **P))
    s.newrow("I & Q 3-stage Resistor-Free VGA + Active DCOC Chains (split 50 uA IREF_VGA)")
    s.pmos("MP_VI", "iref_vi", "pb_v", "VDD", W="32u", L="2u", nf=4)
    s.pmos("MP_VQ", "iref_vq", "pb_v", "VDD", W="32u", L="2u", nf=4)
    s.sub("vga_chain_r5", "XVGA_I", dict(INP="b2ip", INN="b2in", G1A="G1A", G1B="G1B", G2A="G2A", G2B="G2B",
                                         G3A="G3A", G3B="G3B", IREF="iref_vi", OUTP="OUTIP", OUTN="OUTIN", **P))
    s.sub("vga_chain_r5", "XVGA_Q", dict(INP="b2qp", INN="b2qn", G1A="G1A", G1B="G1B", G2A="G2A", G2B="G2B",
                                         G3A="G3A", G3B="G3B", IREF="iref_vq", OUTP="OUTQP", OUTN="OUTQN", **P))
    # No test taps on the CBPF output (tried 2026-11-30): at 66 dB the 300 um of extra wire on the four Gm-C nodes coupled
    # to the VGA outputs (about 1 fF) and the I / Q gains differed by 0.87 dB (0.05 dB without).  The filter response is
    # seen on the VGA tap at minimum gain instead.
    s.save(); s.save_sym()


# ---------------------------------------------------------------- PLL Core (Wide-Swing CP, Diff refbuf, Static div48)
def dff_r():
    s = Sch("dff_r", [("CK", "in"), ("RB", "in"), ("Q", "out")] + SUP, cols=3, dx=320,
            title="Edge DFF (D=1) with async clear for PFD")
    s.sub("nand2", "X1", dict(A="n4", B="n2", Y="n1", **P))
    s.sub("nand3", "X2", dict(A="n1", B="CK", C="RB", Y="n2", **P))
    s.sub("nand3", "X3", dict(A="n2", B="CK", C="n4", Y="n3", **P))
    s.sub("nand2", "X4", dict(A="n3", B="RB", Y="n4", **P))
    s.sub("nand2", "X5", dict(A="n2", B="qb", Y="Q", **P))
    s.sub("nand3", "X6", dict(A="Q", B="n3", C="RB", Y="qb", **P))
    s.save(); s.save_sym()


def pfd_r5():
    s = Sch("pfd_r5", [("REF", "in"), ("FB", "in"), ("UP", "out"), ("UPB", "out"),
                       ("DN", "out"), ("DNB", "out")] + SUP, cols=4, dx=300,
            title="Tri-state PFD with anti-deadzone reset delay")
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


def cp_r5():
    """Wide-swing cascode current-steering Charge Pump (Icp = 100 uA, x2 when HI=1) +
    1/2-size dummy charge-injection switches + Rail-to-Rail unity-gain buffer (r2r_buf).
    Eliminates IR-drop 9% UP/DOWN mismatch (local IREF mirror) and < 1.4 V buffer collapse."""
    s = Sch("cp_r5", [("UPB", "in"), ("DN", "in"), ("DNB", "in"),
                      ("IREF", "in"), ("HI", "in"), ("OUT", "out")] + SUP, cols=4, dx=300,
            title="Wide-Swing Cascode Current-Steering CP + 1/2 Dummies + Rail-to-Rail Buffer")
    s.newrow("local wide-swing cascode bias from 50 uA IREF (matched cascoded mirrors for <0.3% UP/DN match)")
    s.nmos("MN_LOCC", "IREF", "nbc", "nl0", W="16u", L="1u", nf=2)       # equalizes Vds(MN_LOC) == Vds(MN_P1) == Vds(MNC)!
    s.nmos("MN_LOC", "nl0", "IREF", "VSS", W="16u", L="2u", nf=2)        # nb = IREF (~0.95 V)
    s.nmos("MN_P1", "np1", "IREF", "VSS", W="16u", L="2u", nf=2)
    s.nmos("MN_P1C", "pb", "nbc", "np1", W="16u", L="1u", nf=2)
    s.pmos("MP_LOC", "pl0", "pb", "VDD", W="48u", L="2u", nf=6)          # matched PMOS wide-swing diode!
    s.pmos("MP_LOCC", "pb", "pbc", "pl0", W="48u", L="1u", nf=6)
    # Wide-swing NMOS cascode gate nbc (~Vthn + 2*Vov) & PMOS cascode gate pbc (~VDD - Vthp - 2*Vov)
    s.pmos("MP_NC", "nbc", "pb", "VDD", W="12u", L="2u", nf=2)           # 12.5 uA
    s.nmos("MN_WS", "nbc", "nbc", "VSS", W="1u", L="2u")                 # 1/4 aspect -> Vgs = Vthn + 2*Vov
    # Start-up (2026-12-01): with nbc = 0 no branch of this bias cell carries current and IREF sits at VDD (the source
    # is a PMOS mirror) - the PLL then waits for leakage (1 ms at 27 C, tens of ms at -40 C).  This follower lifts nbc
    # to IREF - Vth while IREF is high; in normal operation IREF (~1.0 V) < nbc (~1.3-1.5 V), so it is off.
    s.nmos("MN_SU", "VDD", "IREF", "nbc", W="2u", L="1u")
    s.nmos("MN_PC", "pbc", "IREF", "VSS", W="4u", L="2u")                # 12.5 uA
    s.pmos("MP_WS", "pbc", "pbc", "VDD", W="3u", L="2u")                 # 1/4 aspect -> Vsg = Vthp + 2*Vov
    # Feed r2r_buf with a local 50 uA copy
    s.pmos("MP_BUF", "iref_buf", "pb", "VDD", W="48u", L="2u", nf=6)
    s.sub("r2r_buf", "XBUF", dict(IN="OUT", IREF="iref_buf", OUT="vd", **P))
    s.cmim("CVD", "vd", "VSS", W="32e-6", L="32e-6")
    s.newrow("Main 100 uA wide-swing cascode current-steering leg + 1/2 dummy switches")
    s.sub("inv_dig", "XUD", dict(A="UPB", Y="upd", **P))
    s.pmos("MPC", "p1", "pb", "VDD", W="96u", L="2u", nf=12)             # 100 uA (wide for SS 2.5V headroom!)
    s.pmos("MPCC", "pc", "pbc", "p1", W="96u", L="1u", nf=12)            # wide-swing cascode
    s.pmos("MPS", "OUT", "UPB", "pc", W="8u", L="0.28u", nf=2)
    s.pmos("MP_DUM", "OUT", "upd", "OUT", W="4u", L="0.28u")             # 1/2 dummy charge cancel
    s.pmos("MPD", "vd", "upd", "pc", W="8u", L="0.28u", nf=2)
    s.nmos("MNC", "n1", "IREF", "VSS", W="32u", L="2u", nf=4)            # 100 uA
    s.nmos("MNCC", "nc", "nbc", "n1", W="32u", L="1u", nf=4)             # wide-swing cascode
    s.nmos("MNS", "OUT", "DN", "nc", W="3u", L="0.28u")
    s.nmos("MN_DUM", "OUT", "DNB", "OUT", W="1.5u", L="0.28u")           # 1/2 dummy charge cancel
    s.nmos("MND", "vd", "DNB", "nc", W="3u", L="0.28u")
    s.newrow("Boost leg (HI=1 adds +100 uA wide-swing cascode leg)")
    s.sub("inv_dig", "XHI", dict(A="HI", Y="hib", **P))
    s.pmos("MPC2", "p2", "pb", "VDD", W="96u", L="2u", nf=12)
    s.pmos("MPCC2", "pc2", "pbc", "p2", W="96u", L="1u", nf=12)
    s.pmos("MPE2", "pe2", "hib", "pc2", W="24u", L="0.28u", nf=4)
    s.pmos("MPS2", "OUT", "UPB", "pe2", W="8u", L="0.28u", nf=2)
    s.pmos("MPD2", "vd", "upd", "pe2", W="8u", L="0.28u", nf=2)
    s.nmos("MNC2", "n2", "IREF", "VSS", W="32u", L="2u", nf=4)
    s.nmos("MNCC2", "nc2", "nbc", "n2", W="32u", L="1u", nf=4)
    s.nmos("MNE2", "ne2", "HI", "nc2", W="6u", L="0.28u", nf=2)
    s.nmos("MNS2", "OUT", "DN", "ne2", W="3u", L="0.28u")
    s.nmos("MND2", "vd", "DNB", "ne2", W="3u", L="0.28u")
    s.save(); s.save_sym()


def loop_filter_r5():
    """3rd-order passive loop filter referenced to VREF_CAP (= VDDV for Maneatis dynamic supply
    noise rejection!). C1 = 60 pF, Rz = 10 kohm, C2 = 5 pF, Rvt = 2 kohm, C3 = 1.0 pF."""
    s = Sch("loop_filter_r5", [("VC", "inout"), ("VT", "out"), ("VREF_CAP", "inout"), ("VSS", "inout")],
            title="3rd-order passive loop filter (referenced to VDDV for Maneatis supply rejection)")
    s.rpoly("RZ", "VC", "z", W="1u", L="10u")
    s.cmim("C1", "z", "VREF_CAP", W="77e-6", L="77e-6", mult=5)
    s.cmim("C2", "VC", "VREF_CAP", W="49.5e-6", L="49.5e-6")
    s.rpoly("RVT", "VC", "VT", W="2u", L="4u")
    s.cmim("C3", "VT", "VREF_CAP", W="22e-6", L="22e-6")
    s.save(); s.save_sym()


def refbuf_r5():
    """Differential limiting reference buffer (16.368 MHz clipped sine -> rail-to-rail CMOS).
    PSRR > 35 dB (vs ~0 dB in single-ended self-biased inverter). Runs on VDDV (DNW_VCO)."""
    s = Sch("refbuf_r5", [("IN", "in"), ("IREF", "in"), ("OUT", "out")] + SUP, cols=4, dx=300,
            title="Differential Limiting Reference Buffer (16.368 MHz, PSRR > 35 dB, VDDV)")
    s.newrow("local bias + VCM = VDD/2 + AC coupling (M4 bottom on IN)")
    s.nmos("MN_LOC", "IREF", "IREF", "VSS", W="16u", L="2u", nf=2)
    s.rpoly("RVH", "VDD", "vcm", W="1u", L="50u")
    s.rpoly("RVL", "vcm", "VSS", W="1u", L="50u")
    s.cmim("CVCM", "vcm", "VSS", W="50e-6", L="50e-6")                   # 5 pF AC ground on ref side
    s.cmim("CIN", "ip", "IN", W="32e-6", L="32e-6")                      # 2 pF AC coupling
    s.rpoly("RIN", "ip", "vcm", W="1u", L="200u")                        # 200 kohm
    s.newrow("Differential limiting amplifier (200 uA tail) + AC-coupled self-biased CMOS slicer")
    s.nmos("MT", "t", "IREF", "VSS", W="64u", L="2u", nf=8)              # 200 uA
    s.nmos("M1", "d1", "vcm", "t", W="16u", L="0.5u", nf=4)
    s.nmos("M2", "ao", "ip", "t", W="16u", L="0.5u", nf=4)
    s.pmos("MP1", "d1", "d1", "VDD", W="24u", L="0.5u", nf=4)
    s.pmos("MP2", "ao", "d1", "VDD", W="24u", L="0.5u", nf=4)
    s.cmim("CSL", "ao_ac", "ao", W="25e-6", L="25e-6")                   # 1.25 pF centers slicer at exact 50% duty
    s.rpoly("RSL", "ao_ac", "bo", W="1u", L="200u")                      # 200 kohm self-bias -> exact trip point!
    s.sub("inv_lo1", "XS1", dict(A="ao_ac", Y="bo", **P))
    s.sub("inv_lo1", "XS2", dict(A="bo", Y="OUT", **P))
    s.save(); s.save_sym()


def div2_r5():
    s = Sch("div2_r5", [("CK", "in"), ("Q", "out"), ("QB", "out")] + SUP, title="Static TG /2 rev.5")
    s.sub("dff_st_r5", "XF", dict(D="QB", CK="CK", Q="Q", QB="QB", **P))
    s.save(); s.save_sym()


def div3_r5():
    s = Sch("div3_r5", [("CK", "in"), ("Q", "out")] + SUP, title="Static TG /3 rev.5")
    s.sub("dff_st_r5", "XF1", dict(D="d1", CK="CK", Q="Q", QB="q1b", **P))
    s.sub("dff_st_r5", "XF2", dict(D="Q", CK="CK", Q="q2", QB="q2b", **P))
    s.sub("nor2", "XN", dict(A="Q", B="q2", Y="d1", **P))
    s.save(); s.save_sym()


def div48_r5():
    s = Sch("div48_r5", [("CK", "in"), ("FS", "out"), ("FB", "out")] + SUP, cols=4, dx=300,
            title="Static TG /48 Divider rev.5 (785.664 MHz -> 16.368 MHz)")
    s.sub("div2_r5", "XD1", dict(CK="CK", Q="c2", QB="c2b", **P))
    s.sub("div2_r5", "XD2", dict(CK="c2", Q="c4", QB="c4b", **P))
    s.sub("div2_r5", "XD3", dict(CK="c4", Q="c8", QB="c8b", **P))
    s.newrow("/3 + /2 + FS buffer")
    s.sub("div3_r5", "XD5", dict(CK="c8", Q="c24", **P))
    s.sub("div2_r5", "XD6", dict(CK="c24", Q="FB", QB="c48b", **P))
    s.sub("inv_lo1", "XFB1", dict(A="FB", Y="fbi", **P))
    s.sub("inv_lo2", "XFB2", dict(A="fbi", Y="FS", **P))
    s.save(); s.save_sym()


def pll_core_r5():
    """Integer-N PLL core rev.5 for Maneatis VCO (negative Kvco wrt VBP -> PFD REF/FB swapped!).
    Check loop polarity: if fVCO < fREF -> FB lags REFCK -> PFD(REF=FB, FB=REFCK) pulses DN ->
    CP discharges VBP -> VBP falls -> VDDV - VBP rises -> fVCO RISES! Rock-solid lock!"""
    s = Sch("pll_core_r5", [("REFCK", "in"), ("LO_CK", "in"), ("IREF", "in"), ("ICP2", "in"),
                            ("VDDV", "inout"), ("VBP", "out"), ("FS", "out"), ("FB", "out"),
                            ("REFCK_O", "out")] + SUP, cols=4, dx=300,
            title="PLL Core rev.5 (Wide-Swing CP, R2R Buffer, VDDV-Ref Loop Filter, Static /48)")
    s.newrow("CDM clamps on VDDV->VDDA (REFCK, LO_CK) + buffered REFCK_O for gm_master")
    s.sub("cdm_clamp", "XCR", dict(IN="REFCK", OUT="refck_i", **P))
    s.sub("cdm_clamp_hf", "XCL", dict(IN="LO_CK", OUT="lock_i", **P))
    s.sub("inv_dig", "XRO1", dict(A="refck_i", Y="refck_b", **P))
    s.sub("inv_dig", "XRO2", dict(A="refck_b", Y="REFCK_O", **P))
    s.sub("inv_ck", "XLB1", dict(A="lock_i", Y="ck_b", **P))
    s.sub("inv_lo2", "XLB2", dict(A="ck_b", Y="ck", **P))
    s.sub("div48_r5", "XDIV", dict(CK="ck", FS="FS", FB="FB", **P))
    s.newrow("PFD (REF/FB swapped for Maneatis VBP) + Wide-Swing CP + VDDV-Ref Loop Filter")
    s.sub("pfd_r5", "XPFD", dict(REF="FB", FB="refck_i", UP="up", UPB="upb", DN="dn", DNB="dnb", **P))
    s.sub("cp_r5", "XCP", dict(UPB="upb", DN="dn", DNB="dnb", IREF="IREF", HI="ICP2", OUT="vcp", **P))
    s.sub("loop_filter_r5", "XLF", dict(VC="vcp", VT="VBP", VREF_CAP="VDDV", VSS="VSS"))
    s.save(); s.save_sym()


# ---------------------------------------------------------------- Preamp-Isolated StrongARM ADC & Unit R-2R DAC
def sa_comp_r5():
    """Preamp-isolated StrongARM comparator (Av_pre ~ 3x isolates kickback & cuts offset 3x).
    Weak PMOS bleeder on NOR SR latch internal node prevents 3.99 V capacitive overshoot."""
    s = Sch("sa_comp_r5", [("INP", "in"), ("INN", "in"), ("REFP", "in"), ("REFN", "in"),
                           ("CLK", "in"), ("NB", "in"), ("Q", "out"), ("QB", "out")] + SUP,
            cols=4, dx=300,
            title="Preamp-Isolated StrongARM Comparator rev.5 (low kickback, <3.63V stress)")
    s.newrow("Differential-difference preamp (Av ~ 3x, 60 uA tail -> blocks kickback & cuts offset 3x)")
    s.nmos("MPT", "pt", "NB", "VSS", W="16u", L="2u", nf=2)              # 50 uA
    s.nmos("MP1", "pn", "INP", "pt", W="8u", L="0.5u", nf=2)
    s.nmos("MP2", "pp", "INN", "pt", W="8u", L="0.5u", nf=2)
    s.nmos("MP3", "pp", "REFP", "pt", W="8u", L="0.5u", nf=2)
    s.nmos("MP4", "pn", "REFN", "pt", W="8u", L="0.5u", nf=2)
    # gm ~ 0.14 mS at 12.5 uA/device -> R = 20k -> Av = 2.8x, Vcm = VDD - 0.50 V = 2.80 V, 3dB BW ~ 265 MHz
    s.rpoly("RPL1", "VDD", "pn", W="1u", L="20u")
    s.rpoly("RPL2", "VDD", "pp", W="1u", L="20u")
    s.newrow("StrongARM dynamic latch (driven by preamp pp/pn)")
    s.nmos("MT", "t", "CLK", "VSS", W="8u", L="0.28u", nf=2)
    s.nmos("M1", "x1", "pp", "t", W="4u", L="0.28u")
    s.nmos("M2", "x2", "pn", "t", W="4u", L="0.28u")
    s.nmos("M5", "on", "op", "x1", W="2u", L="0.28u")
    s.nmos("M6", "op", "on", "x2", W="2u", L="0.28u")
    s.pmos("M7", "on", "op", "VDD", W="2u", L="0.28u")
    s.pmos("M8", "op", "on", "VDD", W="2u", L="0.28u")
    s.pmos("M9", "on", "CLK", "VDD", W="1u", L="0.28u")
    s.pmos("M10", "op", "CLK", "VDD", W="1u", L="0.28u")
    s.pmos("M11", "x1", "CLK", "VDD", W="1u", L="0.28u")
    s.pmos("M12", "x2", "CLK", "VDD", W="1u", L="0.28u")
    s.newrow("Matched 2-inv buffers + NAND SR latch (isolates op/on from state-dependent SR kickback -> <2 mV hyst, rev.5b)")
    # During reset (CLK=0), op=on=VDD -> on2=op2=VDD -> NAND SR latch HOLDS previous Q/QB!
    # During eval (CLK=1), one of op/on drops to 0 -> on2/op2 drops -> sets/resets NAND SR latch cleanly!
    # Two matched inv_dig buffers isolate StrongARM outputs op/on from asymmetric SR-latch loading (was +/-60 mV hyst),
    # while keeping active-low NAND2 (parallel PMOS to VDD -> ZERO 3.99 V boost at FF 3.63 V!).
    s.sub("inv_dig", "XBN1", dict(A="on", Y="on1", **P))
    s.sub("inv_dig", "XBN2", dict(A="on1", Y="on2", **P))
    s.sub("inv_dig", "XBP1", dict(A="op", Y="op1", **P))
    s.sub("inv_dig", "XBP2", dict(A="op1", Y="op2", **P))
    s.sub("nand2", "XS1", dict(A="on2", B="QB", Y="Q", **P))
    s.sub("nand2", "XS2", dict(A="op2", B="Q", Y="QB", **P))
    s.save(); s.save_sym()


def adc2b_r5():
    """2-bit sign/magnitude ADC rev.5 with preamp-isolated StrongARM comparators and zero-TC VCM."""
    s = Sch("adc2b_r5", [("INP", "in"), ("INN", "in"), ("CLK", "in"), ("IREF", "in"),
                         ("SIGN", "out"), ("MAG", "out")] + SUP, cols=4, dx=320,
            title="2-bit Sign/Magnitude ADC rev.5 (Preamp StrongARM, NAND SR Latch, <3.63V)")
    s.newrow("local 50 uA mirror for comparator preamps + input AC coupling to thm (~1.20 V)")
    s.nmos("MN_LOC", "IREF", "IREF", "VSS", W="16u", L="2u", nf=2)
    s.cmim("CC1", "inp_i", "INP", W="45e-6", L="45e-6")
    s.cmim("CC2", "inn_i", "INN", W="45e-6", L="45e-6")
    s.rpoly("RB1", "inp_i", "thm", W="1u", L="100u")
    s.rpoly("RB2", "inn_i", "thm", W="1u", L="100u")
    s.newrow("Unit-resistor threshold ladder (24 x identical 2u/4u = 2k units -> Vcm=1.18V, +/-157mV diff)")
    # RL0 = 13 series (26k), RL1 = 2 parallel (1k), RL2 = 2 parallel (1k), RL3 = 7 series (14k)
    # Total = 42k -> thm = 15/42 VDD (1.179V), thp - thn = 2/42 VDD (157mV)! Zero 0.14-sq end-effect error!
    for k in range(13):
        p_n = "VDD" if k == 0 else "rl0_%d" % k
        m_n = "thp" if k == 12 else "rl0_%d" % (k + 1)
        s.rpoly("RL0_%d" % k, p_n, m_n, W="2u", L="4u")
    s.rpoly("RL1", "thp", "thm", W="2u", L="4u", mult=2)
    s.rpoly("RL2", "thm", "thn", W="2u", L="4u", mult=2)
    for k in range(7):
        p_n = "thn" if k == 0 else "rl3_%d" % k
        m_n = "VSS" if k == 6 else "rl3_%d" % (k + 1)
        s.rpoly("RL3_%d" % k, p_n, m_n, W="2u", L="4u")
    s.cmim("CT1", "thp", "VSS", W="45e-6", L="45e-6")
    s.cmim("CT2", "thm", "VSS", W="45e-6", L="45e-6")
    s.cmim("CT3", "thn", "VSS", W="45e-6", L="45e-6")
    s.newrow("3 preamp-isolated StrongARM comparators + MAG logic")
    s.sub("sa_comp_r5", "XCS", dict(INP="inp_i", INN="inn_i", REFP="thm", REFN="thm", CLK="CLK", NB="IREF", Q="SIGN", QB="sb", **P))
    s.sub("sa_comp_r5", "XCH", dict(INP="inp_i", INN="inn_i", REFP="thp", REFN="thn", CLK="CLK", NB="IREF", Q="qh", QB="qhb", **P))
    s.sub("sa_comp_r5", "XCL", dict(INP="inp_i", INN="inn_i", REFP="thn", REFN="thp", CLK="CLK", NB="IREF", Q="ql", QB="qlb", **P))
    s.sub("nand2", "XM", dict(A="qhb", B="ql", Y="MAG", **P))
    s.save(); s.save_sym()


def afc_dac_r5():
    """8-bit Unit-Resistor R-2R AFC DAC with weighted MSB drivers (b7: 4x, b6: 2x, b5..0: 1x).
    Every 2R branch is constructed from two identical 1R units (W=2u, L=20u) -> FF DNL < 0.25 LSB."""
    pins = [("D%d" % i, "in") for i in range(8)] + [("OUT", "out")] + SUP
    s = Sch("afc_dac_r5", pins, cols=4, dx=300,
            title="8-bit Unit-Resistor R-2R AFC DAC (2R = 2x 1R, weighted MSB drivers)")
    s.newrow("Termination 2R (2x unit 1R)")
    s.rpoly("RTA", "n0", "nt0", W="2u", L="20u")
    s.rpoly("RTB", "nt0", "VSS", W="2u", L="20u")
    for i in range(8):
        s.newrow("bit %d (driver weight %dx)" % (i, 4 if i == 7 else (2 if i == 6 else 1)))
        s.sub("inv_dig", "XA%d" % i, dict(A="D%d" % i, Y="db%d" % i, **P))
        drv = "inv_dac4" if i == 7 else ("inv_dac2" if i == 6 else "inv_dac")
        s.sub(drv, "XB%d" % i, dict(A="db%d" % i, Y="dr%d" % i, **P))
        nd = "OUT" if i == 7 else "n%d" % i
        s.rpoly("R2A_%d" % i, "dr%d" % i, "m2_%d" % i, W="2u", L="20u")
        s.rpoly("R2B_%d" % i, "m2_%d" % i, nd, W="2u", L="20u")
        if i < 7:
            s.rpoly("R1_%d" % i, nd, "OUT" if i == 6 else "n%d" % (i + 1), W="2u", L="20u")
    s.save(); s.save_sym()


def vc_win_r5():
    """Maneatis VBP window comparator on VDDV for automatic VCO band / ICP2 selection.
    Because Maneatis fVCO increases as VBP FALLS (negative Kvco wrt VBP):
      HI = 1 when VBP < 0.29*VDDV (~0.96V) -> band too slow, step to faster band (B+1 / ICP2)
      LO = 1 when VBP > 0.60*VDDV (~1.98V) -> band too fast, step to slower band (B-1)
    Includes ~50 mV hysteresis on both thresholds; all bias/signal FETs deep in saturation."""
    s = Sch("vc_win_r5", [("IN", "in"), ("IREF", "in"), ("HI", "out"), ("LO", "out")] + SUP,
            cols=4, dx=320,
            title="Maneatis VBP Window Comparator (HI: VBP<0.29VDD, LO: VBP>0.60VDD, ~50mV hyst)")
    s.newrow("Local 50 uA mirror -> nb/pb + VDDV ratiometric threshold ladder with hysteresis")
    s.nmos("MN_LOC", "IREF", "IREF", "VSS", W="16u", L="2u", nf=2)
    s.nmos("MN_P1", "pb", "IREF", "VSS", W="16u", L="2u", nf=2)
    s.pmos("MP_LOC", "pb", "pb", "VDD", W="32u", L="2u", nf=4)
    # Ladder (100k total): VDD -> R1(39k) -> t_lo(0.61VDD) -> R2(30k) -> t_hi(0.31VDD) -> R3(27k) -> ha -> RHA(2k) -> hb -> RHB(2k) -> VSS
    # HI=1 (VBP too low): opens MHA (increases bottom R -> raises t_hi by ~45 mV hysteresis!) -> wait:
    # Check hysteresis direction!
    #   When HI=0 -> HI=1 (IN fell below t_hi): we want t_hi to RISE so IN must rise ~45 mV higher to clear HI=0!
    #   Shorting RHA when HI=0 (gate=hib) and OPENING RHA when HI=1 raises t_hi! Exact!
    #   When LO=0 -> LO=1 (IN rose above t_lo): we want t_lo to FALL so IN must fall ~45 mV lower to clear LO=0!
    #   Opening RHB when LO=0 and SHORTING RHB when LO=1 (gate=LO) lowers t_lo! Exact!
    s.rpoly("R1", "VDD", "t_lo", W="1u", L="39u")
    s.rpoly("R2", "t_lo", "t_hi", W="1u", L="30u")
    s.rpoly("R3", "t_hi", "ha", W="1u", L="27u")
    s.rpoly("RHA", "ha", "hb", W="1u", L="2u")
    s.rpoly("RHB", "hb", "VSS", W="1u", L="2u")
    s.nmos("MHA", "ha", "hib", "hb", W="8u", L="0.5u", nf=2)
    s.nmos("MHB", "hb", "LO", "VSS", W="8u", L="0.5u", nf=2)
    s.cmim("CTH", "t_hi", "VSS", W="15e-6", L="15e-6")
    s.cmim("CTL", "t_lo", "VSS", W="15e-6", L="15e-6")
    s.newrow("HI comparator (PMOS input for ~0.96V low VBP): IN < t_hi -> HI = 1")
    # Check polarity: IN falls below t_hi -> M1B(G=IN) conducts MORE -> y1 RISES -> MN1C pulls z1 LOW -> hib HIGH -> HI LOW? Wait:
    # We want IN < t_hi -> HI = 1!
    # Put M1A(G=IN, D=x1 diode), M1B(G=t_hi, D=y1): IN falls -> M1A conducts MORE -> x1 RISES -> MN1B pulls y1 LOW ->
    # Wait: if y1 is LOW -> MN1C(G=y1) turns OFF -> z1 RISES -> XH1(z1->hib=0) -> XH2(hib->HI=1)!! EXACT!
    s.pmos("MT1", "t1", "pb", "VDD", W="32u", L="2u", nf=4)              # 50 uA
    s.pmos("M1A", "x1", "IN", "t1", W="24u", L="1u", nf=4)
    s.pmos("M1B", "y1", "t_hi", "t1", W="24u", L="1u", nf=4)
    s.nmos("MN1A", "x1", "x1", "VSS", W="8u", L="2u", nf=2)
    s.nmos("MN1B", "y1", "x1", "VSS", W="8u", L="2u", nf=2)
    s.nmos("MN1C", "z1", "y1", "VSS", W="12u", L="0.5u", nf=2)
    s.pmos("MP1C", "z1", "pb", "VDD", W="16u", L="2u", nf=2)             # 25 uA active load
    s.sub("inv_dig", "XH1", dict(A="z1", Y="hib", **P))
    s.sub("inv_dig", "XH2", dict(A="hib", Y="HI", **P))
    s.newrow("LO comparator (NMOS input for ~1.98V high VBP): IN > t_lo -> LO = 1")
    # Check polarity: IN rises above t_lo -> M2B(G=IN) pulls y2 LOW -> MP2C(G=y2) pulls z2 HIGH -> XL1(lob=0) -> XL2(LO=1)! EXACT!
    s.nmos("MT2", "t2", "IREF", "VSS", W="16u", L="2u", nf=2)            # 50 uA
    s.nmos("M2A", "x2", "t_lo", "t2", W="16u", L="1u", nf=2)
    s.nmos("M2B", "y2", "IN", "t2", W="16u", L="1u", nf=2)
    s.pmos("MP2A", "x2", "x2", "VDD", W="16u", L="2u", nf=2)
    s.pmos("MP2B", "y2", "x2", "VDD", W="16u", L="2u", nf=2)
    s.pmos("MP2C", "z2", "y2", "VDD", W="16u", L="0.5u", nf=2)
    s.nmos("MN2C", "z2", "IREF", "VSS", W="8u", L="2u", nf=2)            # 25 uA load
    s.sub("inv_dig", "XL1", dict(A="z2", Y="lob", **P))
    s.sub("inv_dig", "XL2", dict(A="lob", Y="LO", **P))
    s.save(); s.save_sym()


def decap(n=4, name="decap"):
    s = Sch(name, SUP, title="%s decoupling: %d x 16 NMOS fingers (~%.0f pF)" % (name, n, n * 9.6))
    for k in range(n):
        s.nmos("MD%d" % k, "VSS", "VDD", "VSS", W="480u", L="5u", nf=16)
    s.save(); s.save_sym()



# ---------------------------------------------------------------- test ports (2026-11-30)
def tap_sf():
    """One tap of the IF test bus: transmission gate -> 2 pF -> source follower.
    Off (EN = 0): the tapped node sees the junctions of the gate only (a few fF), the follower gate is pulled to VSS
    through RB (VB is cut by MBP).  On: RB biases the gate at VB; the source goes to the shared line (tail in test_r5)."""
    s = Sch("tap_sf", [("IN", "in"), ("VB", "in"), ("EN", "in"), ("ENB", "in"), ("OUT", "out")] + SUP,
            title="IF test tap: TG + 2 pF + NMOS source follower (off: < 5 fF on the node)")
    s.nmos("MSN", "x", "EN", "IN", W="2u", L="0.28u")
    s.pmos("MSP", "x", "ENB", "IN", W="4u", L="0.28u")
    s.cmim("CAC", "x", "g", W="32e-6", L="32e-6")                        # 2 pF, bottom plate on the follower side
    s.rpoly("RB", "g", "vbm", W="1u", L="200u")                         # 200 kohm: 0.4 MHz corner
    s.pmos("MBP", "vbm", "ENB", "VB", W="2u", L="0.28u")
    s.nmos("MBN", "vbm", "ENB", "VSS", W="1u", L="0.28u")
    s.nmos("MSF", "VDD", "g", "OUT", W="20u", L="0.5u", nf=4)
    s.save(); s.save_sym()


def test_r5():
    """Test block: IF test bus (TIA / VGA taps; TA1 is a spare select: no CBPF tap, see if_complex_r5),
    line tails and outputs for the probe pads, second followers for the two bond pads, and the DC mux with its buffer."""
    lines = ("IP", "IN", "QP", "QN")
    pins = [("T" + l, "in") for l in lines] + [("V" + l, "in") for l in lines] + [("L" + l, "inout") for l in lines] + \
           [("A%d" % k, "in") for k in range(4)] + [("TA0", "in"), ("TA1", "in"), ("TA2", "in")] + \
           [("AM%d" % k, "in") for k in range(4)] + [("IREF", "in"), ("IREF_AM", "in")] + \
           [("P" + l, "out") for l in lines] + [("BI", "out"), ("BQ", "out"), ("AMO", "out"), ("VBT", "out")] + SUP
    s = Sch("test_r5", pins, cols=4, dx=320, title="Test ports: IF test bus (probe pads + 2 bond pads) and DC mux")
    s.newrow("enables")
    s.sub("inv_dig", "XI0", dict(A="TA0", Y="ta0b", **P))
    s.sub("inv_dig", "XI2", dict(A="TA2", Y="ta2b", **P))
    s.sub("nor2", "XNO", dict(A="TA0", B="TA1", Y="n01", **P))
    s.sub("nand2", "XNA", dict(A="n01", B="ta2b", Y="anyt", **P))
    s.sub("inv_dig", "XIA", dict(A="anyt", Y="anyb", **P))
    s.newrow("follower gate bias VBT = 0.7 VDD (line at about 1.0 V: head room for the tails at SS); TIA and VGA taps")
    s.rpoly("RBH", "VDD", "VBT", W="1u", L="60u")
    s.rpoly("RBL", "VBT", "VSS", W="1u", L="140u")
    s.cmim("CBT", "VBT", "VSS", W="32e-6", L="32e-6")
    for l in lines:
        s.sub("tap_sf", "XT" + l, dict(IN="T" + l, VB="VBT", EN="TA0", ENB="ta0b", OUT="L" + l, **P))
        s.sub("tap_sf", "XV" + l, dict(IN="V" + l, VB="VBT", EN="TA2", ENB="ta2b", OUT="L" + l, **P))
    s.newrow("line tails (0.47 mA each, on with any tap) and outputs to the probe pads")
    s.nmos("MN_LOC", "IREF", "IREF", "VSS", W="16u", L="2u", nf=2)
    s.nmos("MGN", "nbt", "anyt", "IREF", W="2u", L="0.28u")
    s.pmos("MGP", "nbt", "anyb", "IREF", W="4u", L="0.28u")
    s.nmos("MGD", "nbt", "anyb", "VSS", W="1u", L="0.28u")
    for l in lines:
        s.nmos("MT" + l, "L" + l, "nbt", "VSS", W="160u", L="2u", nf=20)
        s.rpoly("RP" + l, "L" + l, "P" + l, W="10u", L="1u")             # 100 ohm
    s.newrow("second followers (PMOS, own well) for the bond pads: I+ and Q+")
    s.nmos("MNB", "pbt", "nbt", "VSS", W="16u", L="2u", nf=2)
    s.pmos("MPB", "pbt", "pbt", "VDD", W="32u", L="2u", nf=4)
    for l, o in (("IP", "BI"), ("QP", "BQ")):
        s.pmos("MC" + l, "s" + l, "pbt", "VDD", W="320u", L="2u", nf=40)
        s.pmos("MF" + l, "VSS", "L" + l, "s" + l, b="s" + l, W="40u", L="0.5u", nf=8)
        s.rpoly("RO" + l, "s" + l, o, W="10u", L="1u")
    s.newrow("DC mux: 100 kohm at each input, transmission gates, rail-to-rail buffer, 10 kohm")
    for k in range(4):
        s.sub("inv_dig", "XIM%d" % k, dict(A="AM%d" % k, Y="am%db" % k, **P))
        s.rpoly("RA%d" % k, "A%d" % k, "ar%d" % k, W="1u", L="100u")
        s.nmos("MAN%d" % k, "am", "AM%d" % k, "ar%d" % k, W="2u", L="0.28u")
        s.pmos("MAP%d" % k, "am", "am%db" % k, "ar%d" % k, W="4u", L="0.28u")
    s.sub("r2r_buf", "XAB", dict(IN="am", IREF="IREF_AM", OUT="amb", **P))
    s.rpoly("RAM", "amb", "AMO", W="1u", L="10u")
    s.save(); s.save_sym()


# ---------------------------------------------------------------- Top-Level Analog Macro rev.5
SPI_CTL = ["IG1A", "IG1B", "IG2A", "IG2B", "IG3A", "IG3B", "B0", "B1"] + \
          ["AFC%d" % i for i in range(8)] + ["ICP2", "BWK", "BWN"] + \
          ["TA0", "TA1", "TA2", "AM0", "AM1", "AM2", "AM3"]      # test selects (2026-11-30): IF bus tap (one-hot), DC mux (one-hot)


def gnss_afe_analog_r5():
    """Complete rev.5 hybrid analog hard macro (slot 0p5x0p5) with CDM clamps on all cross-domain
    signals and VBP window comparators (VC_HI, VC_LO) for chip_core automatic VCO band selection."""
    pins = [("RFIN", "in"), ("REFIN", "in")] + [(n, "in") for n in SPI_CTL] + [
        ("I_SIGN", "out"), ("I_MAG", "out"), ("Q_SIGN", "out"), ("Q_MAG", "out"),
        ("CLKOUT", "out"), ("AFCOUT", "out"), ("VCTRL", "out"),
        ("VC_HI", "out"), ("VC_LO", "out"),
        # test ports (2026-11-30).  Bond pads: ATI / ATQ (IF bus, I+ / Q+), AMUX (DC mux), VBGT (band gap), IBIAS (unit
        # current), FBT / REFT (divider output / reference clock, digital).  Probe pads: PIP PIN PQP PQN (IF bus), VDDS
        # AMUX and VBGT: nets pp_ip pp_in pp_qp pp_qn (no macro pins, the pads are inside) and the AMUX / VBGT nets
        ("ATI", "out"), ("ATQ", "out"), ("AMUX", "out"), ("VBGT", "out"), ("IBIAS", "out"),
        ("FBT", "out"), ("REFT", "out"),
        ("VDDV", "inout"), ("VDD", "inout"), ("VSS", "inout"),
    ]
    s = Sch("gnss_afe_analog_r5", pins, cols=3, dx=420, dy=260,
            title="GNSS AFE rev.5 Analog Macro (Passive Mixer+TIA, Complex BPF, Maneatis VCO, BGR, DNWELL)")
    s.newrow("CDM protection on all 17 VDDA-domain digital control inputs (B0/B1 clamped inside VCO)")
    clamped = {}
    for n in SPI_CTL:
        if n in ("B0", "B1"):
            clamped[n] = n
        else:
            clamped[n] = n.lower() + "_c"
            s.sub("cdm_clamp", "XC_" + n, dict(IN=n, OUT=clamped[n], **P))
            # 2026-11-30: antenna diode on the clamped net.  The clamp's OUT pin is on metal4, so its own diodes are
            # not connected to the long metal3 run while metal3 is etched (KLayout ANT.16_i_ANT.4, ratio up to 5600)
            s.diode_n("DA_" + n, "VSS", clamped[n], W="4u", L="2u")
    s.newrow("BGR + 8-channel 50 uA current distribution")
    s.sub("bgr_bias", "XBGR", dict(
        I_LNA="i_lna", I_GM="i_gm", I_TIA="i_tia", I_CBPF="i_cbpf",
        I_VGA="i_vga", I_VCO="i_vco", I_CP="i_cp", I_AUX="i_aux",
        VCM_BG="vcm_bg", VBG_MON="vbg_mon", **P,
    ))
    # Split i_aux (50 uA) locally for refbuf, vmon_buf, adc_i, adc_q
    s.nmos("MAUX_N", "i_aux", "i_aux", "VSS", W="16u", L="2u", nf=2)
    s.nmos("MAUX_P", "pb_aux", "i_aux", "VSS", W="16u", L="2u", nf=2)
    s.pmos("MPAUX0", "pb_aux", "pb_aux", "VDD", W="32u", L="2u", nf=4)
    s.pmos("MPAUX_RB", "i_rb", "pb_aux", "VDD", W="32u", L="2u", nf=4)
    s.pmos("MPAUX_VM", "i_vm", "pb_aux", "VDD", W="32u", L="2u", nf=4)
    s.pmos("MPAUX_WN", "i_win", "pb_aux", "VDD", W="32u", L="2u", nf=4)
    s.pmos("MPAUX_AI", "i_ai", "pb_aux", "VDD", W="32u", L="2u", nf=4)
    s.pmos("MPAUX_AQ", "i_aq", "pb_aux", "VDD", W="32u", L="2u", nf=4)
    s.pmos("MPAUX_TS", "i_ts", "pb_aux", "VDD", W="32u", L="2u", nf=4)       # test block: line tails
    s.pmos("MPAUX_AM", "i_am", "pb_aux", "VDD", W="32u", L="2u", nf=4)       # test block: DC mux buffer
    s.pmos("MPAUX_IB", "IBIAS", "pb_aux", "VDD", W="32u", L="2u", nf=4)      # unit current to the IBIAS pad (ammeter to VSS)
    # Split i_tia (50 uA) for I and Q TIAs
    s.nmos("MTIA_N", "i_tia", "i_tia", "VSS", W="16u", L="2u", nf=2)
    s.nmos("MTIA_P", "pb_tia", "i_tia", "VSS", W="16u", L="2u", nf=2)
    s.pmos("MPTIA0", "pb_tia", "pb_tia", "VDD", W="32u", L="2u", nf=4)
    s.pmos("MPTIA_I", "i_tiai", "pb_tia", "VDD", W="32u", L="2u", nf=4)
    s.pmos("MPTIA_Q", "i_tiaq", "pb_tia", "VDD", W="32u", L="2u", nf=4)
    s.newrow("VCO (Maneatis 4-stage) + Diff refbuf + R2R vmon_buf + VBP vc_win (VDDV domain) + PLL Core")
    lo_map = {p: p.lower() for p in LOPH}
    s.sub("vco_maneatis4", "XVCO", dict(VBP="vbp", IREF="i_vco", B0="B0", B1="B1",
                                        CK_DIV="ck_div", VDD="VDDV", VSS="VSS", **lo_map))
    s.sub("refbuf_r5", "XRB", dict(IN="REFIN", IREF="i_rb", OUT="refck", VDD="VDDV", VSS="VSS"))
    s.sub("r2r_buf", "XVMON", dict(IN="vbp", IREF="i_vm", OUT="vmon", VDD="VDDV", VSS="VSS"))
    s.rpoly("RMON", "VCTRL", "vmon", W="1u", L="10u")
    s.sub("vc_win_r5", "XWIN", dict(IN="vmon", IREF="i_win", HI="vchi_v", LO="vclo_v", VDD="VDDV", VSS="VSS"))
    # CDM clamps + VDD buffers for VDDV -> VDD crossing of VC_HI / VC_LO
    s.sub("cdm_clamp", "XC_VCHI", dict(IN="vchi_v", OUT="vchi_c", **P))
    s.sub("cdm_clamp", "XC_VCLO", dict(IN="vclo_v", OUT="vclo_c", **P))
    s.sub("inv_dig", "XVH1", dict(A="vchi_c", Y="vchi_b", **P))
    s.sub("inv_dig", "XVH2", dict(A="vchi_b", Y="VC_HI", **P))
    s.sub("inv_dig", "XVL1", dict(A="vclo_c", Y="vclo_b", **P))
    s.sub("inv_dig", "XVL2", dict(A="vclo_b", Y="VC_LO", **P))
    s.sub("decap_vco", "XDECV", dict(VDD="VDDV", VSS="VSS"))
    s.sub("pll_core_r5", "XPLL", dict(REFCK="refck", LO_CK="ck_div", IREF="i_cp", ICP2=clamped["ICP2"],
                                      VDDV="VDDV", VBP="vbp", FS="fs", FB="fb", REFCK_O="refck_a", **P))
    s.newrow("RF Front-End: NC-LNA -> Complementary RF Gm -> 25% Passive Sub-Harmonic Mixer -> I/Q TIA")
    s.sub("lna_nc_r5", "XLNA", dict(RFIN="RFIN", IREF="i_lna", OUTP="lna_p", OUTN="lna_n", **P))
    s.sub("rf_gm", "XRFGM", dict(INP="lna_p", INN="lna_n", IREF="i_gm", OUTP="gm_p", OUTN="gm_n", **P))
    s.sub("pmix_iq", "XPMIX", dict(RFP="gm_p", RFN="gm_n", IFIP="mix_ip", IFIN="mix_in",
                                   IFQP="mix_qp", IFQN="mix_qn", **P, **lo_map))
    s.sub("tia_if", "XTIA_I", dict(INP="mix_ip", INN="mix_in", IREF="i_tiai", VCM="vcm_bg",
                                   OUTP="tia_ip", OUTN="tia_in", **P))
    s.sub("tia_if", "XTIA_Q", dict(INP="mix_qp", INN="mix_qn", IREF="i_tiaq", VCM="vcm_bg",
                                   OUTP="tia_qp", OUTN="tia_qn", **P))
    s.newrow("Complex IF: SC Master Auto-Tuner + 4th-Order Complex Polyphase BPF + I/Q VGA+DCOC")
    # Local VCM_GM = VDD/2 shared with gm_master_r5
    s.rpoly("RGM_H", "VDD", "vcm_gm", W="1u", L="38u")      # 50/88 = 0.568 VDD, matched to vcm_if (rev.5b)
    s.rpoly("RGM_L", "vcm_gm", "VSS", W="1u", L="50u")
    s.cmim("CGM_V", "vcm_gm", "VSS", W="35e-6", L="35e-6")
    s.sub("gm_master_r5", "XGM", dict(REFCK="refck_a", IREF="i_cbpf", VCM="vcm_gm",
                                      BWK=clamped["BWK"], BWN=clamped["BWN"], VTN="vtn", **P))
    s.sub("if_complex_r5", "XIF", dict(
        INIP="tia_ip", ININ="tia_in", INQP="tia_qp", INQN="tia_qn",
        G1A=clamped["IG1A"], G1B=clamped["IG1B"], G2A=clamped["IG2A"], G2B=clamped["IG2B"],
        G3A=clamped["IG3A"], G3B=clamped["IG3B"],
        IREF_VGA="i_vga", VTN="vtn",
        OUTIP="aip", OUTIN="ain", OUTQP="aqp", OUTQN="aqn", **P,
    ))
    s.newrow("2-bit Preamp-StrongARM ADCs + CLKOUT + Unit R-2R AFC DAC + VDDA Decap")
    s.sub("adc2b_r5", "XADI", dict(INP="aip", INN="ain", CLK="fs", IREF="i_ai", SIGN="I_SIGN", MAG="I_MAG", **P))
    s.sub("adc2b_r5", "XADQ", dict(INP="aqp", INN="aqn", CLK="fs", IREF="i_aq", SIGN="Q_SIGN", MAG="Q_MAG", **P))
    s.sub("inv_lo2", "XCKO1", dict(A="fs", Y="fsb", **P))
    s.sub("inv_lo2", "XCKO2", dict(A="fsb", Y="CLKOUT", **P))
    afc_d = {"D%d" % i: clamped["AFC%d" % i] for i in range(8)}
    afc_d.update(OUT="AFCOUT", **P)
    s.sub("afc_dac_r5", "XAFC", afc_d)
    s.sub("decap", "XDEC", dict(**P))
    s.newrow("test ports (2026-11-30)")
    s.sub("test_r5", "XTEST", dict(
        TIP="tia_ip", TIN="tia_in", TQP="tia_qp", TQN="tia_qn", VIP="aip", VIN="ain", VQP="aqp", VQN="aqn",
        LIP="tl_ip", LIN="tl_in", LQP="tl_qp", LQN="tl_qn",
        A0="vcm_bg", A1="vtn", A2="vcm_gm", A3="vmon",
        TA0=clamped["TA0"], TA1=clamped["TA1"], TA2=clamped["TA2"],
        AM0=clamped["AM0"], AM1=clamped["AM1"], AM2=clamped["AM2"], AM3=clamped["AM3"],
        IREF="i_ts", IREF_AM="i_am", PIP="pp_ip", PIN="pp_in", PQP="pp_qp", PQN="pp_qn", BI="ATI", BQ="ATQ", AMO="AMUX", VBT="vbt", **P))
    s.rpoly("RVBG", "vbg_mon", "VBGT", W="1u", L="100u")              # band gap to its pad through 100 kohm
    s.sub("inv_lo2", "XFB1", dict(A="fb", Y="FBT", **P))             # one inverter each (inverted clocks: test only)
    s.sub("inv_lo2", "XRF1", dict(A="refck_a", Y="REFT", **P))
    # antenna diodes at the two inverter inputs: fb / refck_a come down from the PLL on 700 um of wire (ANT.16)
    s.diode_n("DAFB", "VSS", "fb", W="4u", L="2u")
    s.diode_n("DARF", "VSS", "refck_a", W="4u", L="2u")
    s.save(); s.save_sym()


if __name__ == "__main__":
    inv("inv_dig", "1u", "2u")
    inv("inv_ck", "4u", "8u", L="0.28u", nfn=1, nfp=1)
    inv("inv_lo1", "2u", "4u", nfn=1, nfp=1)
    inv("inv_lo2", "6u", "12u", nfn=2, nfp=4)
    # 2026-11-29: last two stages of lo_diff2se, skewed to lengthen the LO high time.  The mixer conducts while two
    # phases overlap (159 ps at 50 % duty, 12.7 ps less per 1 % of duty); the LO was at 45..49 % (PEX), the conversion
    # gain changes by about 1 dB per 1 % of duty.  N-heavy stage then P-heavy stage: +6..9 % (doc/rev5_0p5x1_frame.md 7.7).
    inv("inv_lo2n", "8u", "9u", nfn=2, nfp=3)
    inv("inv_lo3p", "4.5u", "16u", nfn=2, nfp=4)
    inv("inv_dac", "8u", "24u", nfn=2, nfp=4)
    inv("inv_dac2", "16u", "48u", nfn=4, nfp=8)
    inv("inv_dac4", "32u", "96u", nfn=8, nfp=16)
    nand2(); nor2(); nand3(); cdm_clamp(); cdm_clamp_hf()
    dff_st_r5(); div2_r5(); div3_r5(); div48_r5()
    bgr_bias(); r2r_buf()
    maneatis_cell(); vco_replica(); lo_diff2se(); vco_maneatis4()
    lna_nc_r5(); rf_gm(); pmix_iq(); tia_if()
    gm_unit_r5(); gm_sub_r5(); gm_unit_nc_r5(); gm_sub_nc_r5()
    # 4th-order Complex Polyphase Butterworth BPF (+4.092 MHz, fc=2.45 MHz, Q=sqrt(C2/C1)):
    # Biquad 1 (Q1=sqrt(18/58)=0.557): C1=58u (29+29), C2=18u (9+9), shift = 12 (3.0x) and 4 (1.0x) quarter-units
    # Biquad 2 (Q2=sqrt(38/24)=1.258): C1=24u (12+12), C2=38u (19+19), shift = 5 (1.25x) and 8 (2.0x) quarter-units
    cbpf_biquad("cbpf_biquad1", 29, 9, 12, 4)
    cbpf_biquad("cbpf_biquad2", 12, 19, 5, 8)
    tap_sf()
    gm_master_r5(); vga_r5(); vga_fix_r5(); vga_chain_r5(); if_pre_r5(); if_complex_r5()
    dff_r(); pfd_r5(); cp_r5(); loop_filter_r5(); refbuf_r5(); pll_core_r5()
    sa_comp_r5(); adc2b_r5(); afc_dac_r5(); vc_win_r5()
    test_r5()
    decap(n=4, name="decap"); decap(n=4, name="decap_vco")   # VDDV: 4 units (38 pF) since 2026-11-29 (5 do not fit the row height), see doc/rev5_review2_claude.md 2.3
    gnss_afe_analog_r5()
    print("rev.5 hybrid cells generated successfully in rev5_hybrid/xschem/")
