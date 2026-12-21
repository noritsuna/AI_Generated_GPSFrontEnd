"""Diagnosis of the PLL start in the whole-macro transient (s9.py: VCO stays off, VBP at VDDV in all corners, 2026-12-01).
Subset of the top level: bias generator + auxiliary mirrors + VCO + reference buffer + monitor + window + PLL core (PEX as in s9).
usage: s9d.py corner band variant     variant: bgr (bias from the bias generator, as on the chip) | icp (ideal 50 uA into i_cp)
       | ivco (ideal 50 uA into i_vco) | mix (bgr + PEX mixer on the phases) | ramp (bgr, supplies ramped in 20 us ... see RAMP)"""
import sys, re
from pc import *
c = sys.argv[1]; band = int(sys.argv[2]); var = sys.argv[3]; i, vdd = inc(c); i = i.replace(".option klu", "")
T = float(os.environ.get("TEND", "3e-6")); RAMP = os.environ.get("RAMP"); SUP = f"pwl(0 0 {RAMP} {vdd})" if RAMP else str(vdd)
PEX = ['pmix_iq', 'vco_maneatis4', 'refbuf_r5', 'bgr_bias'] + ([] if var in ('fix', 'sch') else ['pll_core_r5'])   # fix / sch: schematic PLL core (fix: with the start-up device $FIX in cp_r5)
src = open(R5 + "/sim/netlist/gnss_afe_analog_r5.spice").read().replace("\n+", " ").splitlines()
top = []; ins = False
keep = ("XBGR", "XMAUX", "XMPAUX", "XVCO", "XRB", "XVMON", "XRMON", "XWIN", "XC_VCHI", "XC_VCLO", "XVH", "XVL", "XDECV", "XPLL", "XDEC ", "XC_ICP2", "DA_ICP2") + (("XPMIX",) if var == "mix" else ())
for l in src:
    ll = l.lower()
    if ll.startswith(".subckt"): ins = True
    elif ll.startswith(".ends"): ins = False
    elif not ins and l.startswith(keep):
        if l.startswith("XPLL"): l = l.replace(" i_cp ", " i_cp_x ")
        if l.startswith("XVCO"): l = l.replace(" i_vco ", " i_vco_x ")
        if l.startswith("XPMIX"): l = l.replace("gm_p gm_n", "gmdc gmdc")
        top.append(l)
ext = "VAMC i_cp i_cp_x 0\nVAMV i_vco i_vco_x 0\n"
if var == "icp": ext = "VAMC i_cpi i_cp_x 0\nICP VDD i_cpi pwl(0 0 60n 0 120n 50u)\nVAMV i_vco i_vco_x 0\nRDUM i_cp 0 20k\n"
if var == "ivco": ext = "VAMC i_cp i_cp_x 0\nVAMV i_vcoi i_vco_x 0\nIVC VDDV i_vcoi pwl(0 0 60n 0 120n 50u)\nRDUM i_vco 0 20k\n"
if var == "mix": ext += "VGM gmdc 0 1.2\n" + "\n".join(f"RM{k} {n} gmdc 1k" for k, n in enumerate("mix_ip mix_in mix_qp mix_qn".split())) + "\n"
dig = {"ICP2": 0, "B0": vdd if band & 1 else 0, "B1": vdd if band & 2 else 0}
sav = "vbp i_cp i_vco vmon fs fb refck refck_a p0 p2 ck_div vbg_mon VC_HI VC_LO VCTRL i(VAMC) i(VAMV) i(VVDD) i(VVDDV)".split()
LIBT = plib(PEX, noisy=False)
if var == "fix":
    m = re.search(r"^\.subckt cp_r5 .*?$", LIBT, re.M); LIBT = LIBT.replace(m.group(0), m.group(0) + "\n" + os.environ["FIX"])
tag = f"s9d_{c}_{var}"; out = os.path.join(HERE, tag + ".txt")
IC = "" if RAMP else f".ic v(vbp)={vdd} v(REFIN)={vdd/2:.3f}"
deck = f"""* PLL start diagnosis {c} band {band} {var}
{i}
{LIBT}
VVDD VDD 0 {SUP}
VVDDV VDDV 0 {SUP}
VVSS VSS 0 0
""" + "\n".join(f"VD_{k} {k} 0 {v}" for k, v in dig.items()) + f"""
VREF ref_src 0 sin(0 0.4 16.368e6)
CREF ref_src REFIN 1n
RIBIAS IBIAS 0 10k
CL1 VCTRL 0 10p
CLFS fs 0 30f
CLFB fb 0 30f
CLRA refck_a 0 30f
{ext}""" + "\n".join(top) + f"""
{IC}
.options reltol=3e-3 rshunt=1e12
.save {' '.join(s if s.startswith('i(') else 'v(%s)' % s for s in sav)}
.control
set num_threads=4
tran 50p {T} uic
linearize
wrdata {out} {' '.join(s if s.startswith('i(') else 'v(%s)' % s for s in sav)}
.endc
.end
"""
o = ng(deck, tag, 100000)
d = np.loadtxt(out); t = d[:, 0]; V = {s: d[:, 2*k+1] for k, s in enumerate(sav)}
print(f"{c} band {band} {var}:", [l for l in o.splitlines() if "rror" in l][:5])
N = 12
for k in range(N):
    m = (t >= k*T/N) & (t < (k+1)*T/N)
    print(f"  {k*T/N*1e6:5.2f}-{(k+1)*T/N*1e6:5.2f}u: " + " ".join(f"{s} {V[s][m].min():.3g}..{V[s][m].max():.3g}" if s in ("p0", "fb", "fs", "refck") else f"{s} {V[s][m].mean():.4g}" for s in sav if s not in ("p2", "ck_div", "refck_a", "VCTRL")), flush=True)
