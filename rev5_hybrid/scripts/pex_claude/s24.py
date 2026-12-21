"""IF part alone with the top-level wiring capacitances (2026-12-10): does the 4 MHz oscillation of the whole-macro runs with
wiring (s9.py PAR=1, maximum gain) need the RF part / PLL / ADC?  Kept: bias generator, bias mirrors, both TIAs, IF block,
tuning master, test block (all PEX where s9.py uses PEX).  Removed: LNA, RF gm, mixer, VCO, PLL, reference buffer, ADCs, clock buffers.
The tuning master gets an ideal 16.368 MHz clock at refck_a; vbp (input of the monitor buffer) is held at 1.415 V.
The TIA inputs see MIXR ohm to each other (default: open).  Fast (no GHz signal), so couplings can be removed one group at a time.
usage: s24.py corner [gain: min|max|six bits]     env: R5, TEND, TAG, PAR=0 (no wiring), NOCC=regex (drop couplings where
either net matches), ONLYCC=regex (keep only couplings where both nets match), NOCG=regex (drop wire-to-ground capacitance), NOBOND=1"""
import sys, re, json
from pc import *
import numpy as np
c = sys.argv[1]; gn = sys.argv[2] if len(sys.argv) > 2 else "max"; E = os.environ
i, vdd = inc(c); i = i.replace(".option klu", ""); T = float(E.get("TEND", "20e-6")); PAR = E.get("PAR", "1") == "1"
VTN0 = {"tt": 1.048, "ss": 1.184, "ff": 0.874}[c[:2]]
tag = f"s24_{c}_{gn}" + E.get("TAG", ""); out = os.path.join(HERE, tag + ".txt")
src = open(R5 + "/sim/netlist/gnss_afe_analog_r5.spice").read().replace("\n+", " ").splitlines()
top = []; ins = False
for l in src:
    ll = l.lower()
    if ll.startswith(".subckt"): ins = True
    elif ll.startswith(".ends"): ins = False
    elif not ins and l.strip() and l[0] not in "*.": top.append(l)
RM = {"XVCO", "XRB", "XPLL", "XLNA", "XRFGM", "XPMIX", "XADI", "XADQ", "XWIN", "XVH1", "XVH2", "XVL1", "XVL2", "XCKO1", "XCKO2", "XFB1", "XRF1", "XAFC", "XDECV", "DAFB", "DARF"}
n0 = len(top); top = [l for l in top if l.split()[0] not in RM]; assert n0 - len(top) == len(RM), (n0, len(top))
gbits = {"max": "111111", "min": "000000"}.get(gn, gn)
dig = {**{k: (vdd if b == "1" else 0) for k, b in zip(("IG1A", "IG1B", "IG2A", "IG2B", "IG3A", "IG3B"), gbits)}, **{f"AFC{k}": (vdd if k == 7 else 0) for k in range(8)},
       "ICP2": 0, "BWK": vdd, "BWN": 0, "TA0": 0, "TA1": 0, "TA2": 0, "AM0": 0, "AM1": 0, "AM2": 0, "AM3": 0, "B0": 0, "B1": 0}
names = {l.split()[k].lower() for l in top for k in range(1, len(l.split())) if "=" not in l.split()[k]} | {k.lower() for k in dig}
SUP = f"pwl(0 0 1u {vdd})"; ext = []; ncc = 0
if PAR:
    W = json.load(open(R5 + "/layout/mag/top_wires.json")); n = 0
    nocc, only, nocg = (re.compile(E[k], re.I) if E.get(k) else None for k in ("NOCC", "ONLYCC", "NOCG"))
    for a, q in W.items():
        if a.lower() not in names: continue
        if not (nocg and nocg.fullmatch(a)): n += 1; ext.append(f"CWG{n} {a} VSS {q['c']*1e15:.3f}f")
        for b, v in q["cc"].items():
            if a < b and b.lower() in names and v > 0.2e-15:
                if nocc and (nocc.fullmatch(a) or nocc.fullmatch(b)): continue
                if only and not (only.fullmatch(a) and only.fullmatch(b)): continue
                n += 1; ncc += 1; ext.append(f"CWC{n} {a} {b} {v*1e15:.3f}f")
    if E.get("NOBOND"): SUPPLY = f"VVDD VDD 0 {SUP}\nVVDDV VDDV 0 {SUP}\nVVSS VSS 0 0\n"
    else: SUPPLY = f"VVDD vdda_ext 0 {SUP}\nLBA vdda_ext vdda_b 1.5n\nRBA vdda_b VDD 0.1\nVVDDV vddv_ext 0 {SUP}\nLBV vddv_ext vddv_b 1.5n\nRBV vddv_b VDDV 0.1\nLBS VSS vss_b 0.5n\nRBS vss_b 0 0.0333\nCPA VDD VSS 10p\nCPV VDDV VSS 10p\n"
    SUPPLY += "\n".join(ext)
else: SUPPLY = f"VVDD VDD 0 {SUP}\nVVDDV VDDV 0 {SUP}\nVVSS VSS 0 0"
MIXR = E.get("MIXR"); MX = f"RMXI mix_ip mix_in {MIXR}\nRMXQ mix_qp mix_qn {MIXR}\n" if MIXR else ""
AIN = E.get("AIN")   # differential test current at the TIA inputs (A peak), 4.092 MHz, Q lagging I by 90 degrees, from 3 us
if AIN: MX += f"IINI mix_ip mix_in sin(0 {AIN} 4.092e6 3u)\nIINQ mix_qp mix_qn sin(0 {AIN} 4.092e6 {3e-6 + 0.25/4.092e6})\n"
sav = "vtn vcm_bg vbg_mon tia_ip tia_in tia_qp tia_qn aip ain aqp aqn mix_ip mix_in mix_qp mix_qn IBIAS i(VVDD) VSS VDD".split() + E.get("SAVX", "").split()
deck = f"""* IF part alone {tag}
{i}
{plib(['tia_if', 'if_complex_r5', 'bgr_bias', 'test_r5'], noisy=False)}
{SUPPLY}
""" + "\n".join(f"VD_{k} {k} 0 {v}" for k, v in dig.items()) + f"""
RIBIAS IBIAS 0 10k
VRCK refck_a 0 pulse(0 {vdd} 1.2u 1n 1n {0.5/16.368e6-1e-9} {1/16.368e6})
VVBPH vbp 0 pwl(0 {vdd} 1u {vdd} 2u 1.415)
{MX}CL3 ATI 0 2p
CL4 ATQ 0 2p
CL5 AMUX 0 2p
CL6 VBGT 0 2p
""" + "\n".join(top) + f"""
.ic v(vtn)={VTN0}
.options reltol={E.get("RELTOL", "3e-3")} rshunt=1e12
.save {' '.join(s if s.startswith('i(') else 'v(%s)' % s for s in sav)}
.control
set num_threads=1
tran 1n {T} uic
linearize
wrdata {out} {' '.join(s if s.startswith('i(') else 'v(%s)' % s for s in sav)}
.endc
.end
"""
ng(deck, tag, 100000)
d = np.loadtxt(out); t = d[:, 0]; V = {s: d[:, 2*k+1] for k, s in enumerate(sav)}
za = (V["aip"] - V["ain"]) + 1j*(V["aqp"] - V["aqn"]); zt = (V["tia_ip"] - V["tia_in"]) + 1j*(V["tia_qp"] - V["tia_qn"]); r = []
for a in np.arange(2e-6, T - 1.99e-6, 2e-6):
    m = (t >= a) & (t < a + 2e-6); w = np.hanning(m.sum()); N = 1 << 18; f = np.fft.fftfreq(N, t[1] - t[0])
    def pk(z):
        X = np.abs(np.fft.fft((z[m] - z[m].mean())*w, N))/w.sum(); s = (abs(f) > 1e6) & (abs(f) < 12e6); k = np.flatnonzero(s)[np.argmax(X[s])]; return f[k]/1e6, X[k]
    (fa, xa), (ft, xt) = pk(za), pk(zt); r.append(f"{a*1e6:.0f}-{a*1e6+2:.0f}u ADC {xa*1e3:.2f} mV @{fa:+.2f} TIA {xt*1e6:.1f} uV pp {np.ptp((V['aip']-V['ain'])[m])*1e3:.1f} mV")
m = t > T - 2e-6
print(f"{tag}: {ncc} couplings; I(VDD) {abs(V['i(VVDD)'][m].mean())*1e3:.1f} mA, VTN {V['vtn'][m].mean():.4f}, VCM_BG {V['vcm_bg'][m].mean():.4f}, ADC-in CM {V['aip'][m].mean():.3f}/{V['ain'][m].mean():.3f}, TIA CM {V['tia_ip'][m].mean():.3f}\n   " + "\n   ".join(r), flush=True)
if not E.get("KEEP"): os.remove(out)
