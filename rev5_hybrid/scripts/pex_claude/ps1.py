"""Supply rejection (2026-11-30).  AC source on the supply, signal inputs quiet; gain from VDD to
  bgr : the reference voltages and one bias current of bgr_bias (PEX)
  tia : TIA output, differential and common mode (PEX, mixer side 1 kohm)
  if  : ADC input (IF block PEX), differential and common mode, minimum and maximum gain
With mismatch (seed > 0) for the differential terms.  usage: ps1.py corner bgr|tia|if seed ..."""
import sys
from pc import *
c = sys.argv[1]; what = sys.argv[2]; i, vdd = inc(c)
if what != "if": i = i.replace(".option klu", "")      # the IF block PEX needs the KLU solver (DC solution does not finish otherwise)
F = [1e3, 1e5, 1e6, 4.092e6, 16.368e6]
def run(deck, tag, vecs):
    out = f"{HERE}/{tag}.txt"
    o = ng(deck + f"\n.control\nset num_threads=2\nac dec 10 1k 30meg\nwrdata {out} " + " ".join(vecs) + "\n.endc\n.end\n", tag, 3000)
    d = np.loadtxt(out); return d[:, 0], [d[:, 2*k+1] for k in range(len(vecs))]
at = lambda f, x: " / ".join("%.1f" % np.interp(np.log10(q), np.log10(f), x) for q in F)
hdr = "1 kHz / 100 kHz / 1 MHz / 4.092 MHz / 16.368 MHz"
for seed in [int(x) for x in sys.argv[3:]]:
    mm = (".param sw_stat_mismatch=1\n" if seed else "") + f".option seed={seed if seed else 1}"
    if what == "bgr":
        deck = f"""* psrr bgr {c}
{i}
{mm}
{plib(['bgr_bias'], noisy=False).replace("pnp_10p00x00p42", "pnp_05p00x05p00")}
VDD vdd 0 dc {vdd} ac 1
""" + "\n".join(f"XL{k} n{k} n{k} 0 0 nfet_03v3 L=2u W=16u nf=2" for k in range(8)) + """
XB n0 n1 n2 n3 n4 n5 n6 n7 vcm vbg vdd 0 bgr_bias"""
        f, (a, b, cc) = run(deck, f"ps1_bgr_{c}", ["db(v(vcm))", "db(v(vbg))", "db(v(n0))"])
        print(f"{c} bgr seed {seed}: VDD -> VCM_BG {at(f,a)} dB; -> VBG_MON {at(f,b)} dB; -> gate of a 50 uA load mirror {at(f,cc)} dB   ({hdr})", flush=True)
    elif what == "tia":
        deck = f"""* psrr tia {c}
{i}
{mm}
{plib(['tia_if'], noisy=False)}
VDD vdd 0 dc {vdd} ac 1
VCM vcm 0 0.80
IB vdd iref 47.2u
RM1 inp m 1k
RM2 inn m 1k
CM m 0 10p
XT inp inn iref vcm outp outn vdd 0 tia_if"""
        f, (a, b) = run(deck, f"ps1_tia_{c}", ["db(v(outp)-v(outn))", "db((v(outp)+v(outn))/2)"])
        print(f"{c} tia seed {seed}: VDD -> TIA output differential {at(f,a)} dB; common mode {at(f,b)} dB   ({hdr})", flush=True)
    else:
        for gn, gv in (("min", 0), ("max", vdd)):
            deck = f"""* psrr if {c} {gn}
{i}
{mm}
{plib(['if_complex_r5'], noisy=False)}
VDD vdd 0 dc {vdd} ac 1
VCMT vcmt 0 1.15
IB vdd iref 50u
VVTN vtn 0 {dict(tt=1.048, ss=1.184, ff=0.874)[c]}
RIP vcmt ip 100
RIN vcmt in 100
RQP vcmt qp 100
RQN vcmt qn 100
VG g 0 {gv}
XIF ip in qp qn g g g g g g iref vtn oip oin oqp oqn vdd 0 if_complex_r5"""
            f, (a, b, q) = run(deck, f"ps1_if_{c}", ["db(v(oip)-v(oin))", "db((v(oip)+v(oin))/2)", "db(v(oqp)-v(oqn))"])
            print(f"{c} if gain {gn} seed {seed}: VDD -> ADC input I differential {at(f,a)} dB; Q differential {at(f,q)} dB; common mode {at(f,b)} dB   ({hdr})", flush=True)
