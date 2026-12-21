"""RF front end alone (LNA + RF gm + mixer + 2 x TIA, PEX) with an ideal 8-phase LO, no RF input, ideal supply and bias (2026-12-06).
Does the in-band line seen at the TIA output of the whole-macro open-loop run (3.715 MHz, 53-69 uV) appear without the VCO, PLL,
bias generator, IF block and ADC?   usage: s18.py corner [f_lo_phase_MHz] [t_end_us]"""
import sys
from pc import *
c = sys.argv[1]; i, vdd = inc(c); F = float(sys.argv[2])*1e6 if len(sys.argv) > 2 else 785.639e6; TE = float(sys.argv[3])*1e-6 if len(sys.argv) > 3 else 9.5e-6
T = 1/F; VCM = {"tt": 0.786, "ss": 0.793, "ff": 0.781}[c[:2]]; tag = f"s18_{c}" + os.environ.get("TAG", ""); out = os.path.join(HERE, tag + ".txt")
lo = "\n".join(f"VP{k} p{k} 0 pulse(0 {vdd} {k*T/8:.6e} 40p 40p {T/2-40e-12:.6e} {T:.6e})" for k in range(8))
deck = f"""* front end alone, ideal LO {tag}
{i}
{plib(['lna_nc_r5', 'rf_gm', 'pmix_iq', 'tia_if'], noisy=False)}
VDD vdd 0 pwl(0 0 1u {vdd})
VCM vcm 0 pwl(0 0 1u {VCM})
IB1 vdd ilna pwl(0 0 1u 50u)
IB2 vdd igm pwl(0 0 1u 50u)
IB3 vdd itiai pwl(0 0 1u 50u)
IB4 vdd itiaq pwl(0 0 1u 50u)
{lo}
VRF rf_src 0 0
RS rf_src rf_ac 50
CAC rf_ac rfin 100p
XLNA rfin ilna lnap lnan vdd 0 lna_nc_r5
XGM lnap lnan igm gmp gmn vdd 0 rf_gm
XPMIX gmp gmn p0 p1 p2 p3 p4 p5 p6 p7 mip min mqp mqn vdd 0 pmix_iq
XTIAI mip min itiai vcm oip oin vdd 0 tia_if
XTIAQ mqp mqn itiaq vcm oqp oqn vdd 0 tia_if
.options reltol={os.environ.get("RELTOL", "3e-3")} rshunt=1e12
.control
set num_threads=2
tran 25p {TE}
linearize v(oip) v(oin) v(oqp) v(oqn) v(mip) v(min) v(gmp) v(gmn) v(lnap) v(lnan)
wrdata {out} v(oip)-v(oin) v(oqp)-v(oqn) v(oip)+v(oin) v(mip)-v(min) v(gmp)-v(gmn) v(lnap)-v(lnan)
.endc
.end
"""
ng(deck, tag, 400000); d = np.loadtxt(out); t = d[:, 0]; m = t >= 6.5e-6; tt = t[m]; w = np.hanning(m.sum())
print(f"{tag}: LO phases {F/1e6:.4f} MHz, window 6.5-{t[-1]*1e6:.1f} us", flush=True)
zI = d[m, 1]; zQ = d[m, 3]; z = (zI - zI.mean()) + 1j*(zQ - zQ.mean()); fr = np.arange(-30e6, 30.01e6, 0.05e6)
S = np.array([abs(np.sum(z*w*np.exp(-2j*np.pi*f*tt)))/w.sum() for f in fr]); k = np.argsort(S)[::-1]; got = []
for j in k:
    if all(abs(fr[j] - g) > 0.6e6 for g in got): got.append(fr[j])
    if len(got) == 10: break
print("  TIA output (I + jQ), largest lines: " + ", ".join(f"{g/1e6:+.2f} MHz {S[np.argmin(abs(fr-g))]*1e6:.1f} uV" for g in got), flush=True)
for nm, col in (("TIA I", 1), ("TIA Q", 3), ("TIA common mode x2", 5), ("mixer output I", 7), ("RF gm output", 9), ("LNA output", 11)):
    x = d[m, col] - d[m, col].mean(); X = np.array([2*abs(np.sum(x*w*np.exp(-2j*np.pi*f*tt)))/w.sum() for f in np.arange(0.3e6, 15.01e6, 0.05e6)]); f2 = np.arange(0.3e6, 15.01e6, 0.05e6)
    print(f"  {nm}: offset {d[m, col].mean()*1e3:+.3f} mV; largest line 0.3-15 MHz: {f2[X.argmax()]/1e6:.2f} MHz {X.max()*1e6:.2f} uV peak; at 3.70 MHz {X[np.argmin(abs(f2-3.7e6))]*1e6:.2f} uV", flush=True)
