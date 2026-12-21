"""Where does the constant 24.8 MHz line of the front-end-only run (s18) come from?  Same deck as s18 with parts removed (2026-12-06).
usage: s19.py corner part [t_end_us]     part = all | tia (TIA alone, inputs open) | lnagm (LNA + RF gm, gm outputs to 0.785 V through 200 ohm)
      | lna (LNA alone, outputs open) | gm (RF gm alone, inputs held at the LNA output DC levels)
env RELTOL (default 3e-3), TAG.  Prints the largest lines 5-60 MHz of the differential and common-mode voltage at each node pair."""
import sys
from pc import *
c = sys.argv[1]; part = sys.argv[2]; i, vdd = inc(c); F = 785.639e6; TE = float(sys.argv[3])*1e-6 if len(sys.argv) > 3 else 4e-6
T = 1/F; VCM = {"tt": 0.786, "ss": 0.793, "ff": 0.781}[c[:2]]; tag = f"s19_{c}_{part}" + os.environ.get("TAG", ""); out = os.path.join(HERE, tag + ".txt")
lo = "\n".join(f"VP{k} p{k} 0 pulse(0 {vdd} {k*T/8:.6e} 40p 40p {T/2-40e-12:.6e} {T:.6e})" for k in range(8))
rf = """VRF rf_src 0 0
RS rf_src rf_ac 50
CAC rf_ac rfin 100p
IB1 vdd ilna pwl(0 0 1u 50u)
IB2 vdd igm pwl(0 0 1u 50u)
XLNA rfin ilna lnap lnan vdd 0 lna_nc_r5
XGM lnap lnan igm gmp gmn vdd 0 rf_gm
"""
mix = lo + "\nXPMIX gmp gmn p0 p1 p2 p3 p4 p5 p6 p7 mip min mqp mqn vdd 0 pmix_iq\n"
tia = """IB3 vdd itiai pwl(0 0 1u 50u)
IB4 vdd itiaq pwl(0 0 1u 50u)
XTIAI mip min itiai vcm oip oin vdd 0 tia_if
XTIAQ mqp mqn itiaq vcm oqp oqn vdd 0 tia_if
"""
term = "VGMT gm_t 0 pwl(0 0 1u 0.785)\nRGMTP gmp gm_t 200\nRGMTN gmn gm_t 200\n"
body, pairs = {"all": (rf + mix + tia, ["oip oin", "oqp oqn", "mip min", "gmp gmn", "lnap lnan"]),
               "tia": (tia, ["oip oin", "oqp oqn", "mip min"]),
               "lnagm": (rf + term, ["gmp gmn", "lnap lnan"]),
               "lna": ("\n".join(l for l in rf.splitlines() if l.split()[0] not in ("XGM", "IB2")) + "\n", ["lnap lnan", "ilna rfin"]),
               "gm": ("IB2 vdd igm pwl(0 0 1u 50u)\nVLP lnap 0 pwl(0 0 1u 1.9724)\nVLN lnan 0 pwl(0 0 1u 1.8030)\nXGM lnap lnan igm gmp gmn vdd 0 rf_gm\n" + term, ["gmp gmn", "igm lnap"])}[part]
nodes = " ".join(pairs).split()
deck = f"""* front end parts {tag}
{i}
{plib(['lna_nc_r5', 'rf_gm', 'pmix_iq', 'tia_if'], noisy=False)}
VDD vdd 0 pwl(0 0 1u {vdd})
VCM vcm 0 pwl(0 0 1u {VCM})
{body}
.options reltol={os.environ.get("RELTOL", "3e-3")} rshunt=1e12
.control
set num_threads=1
tran 25p {TE}
linearize {" ".join(f"v({n})" for n in nodes)}
wrdata {out} {" ".join(f"v({n})" for n in nodes)}
.endc
.end
"""
ng(deck, tag, 400000); d = np.loadtxt(out); t = d[:, 0]; m = t >= 2.5e-6; tt = t[m][::8]; w = np.hanning(len(tt))
fr = np.arange(5e6, 60e6, 0.01e6); E = np.exp(-2j*np.pi*np.outer(fr, tt))
print(f"{tag}: window 2.5-{t[-1]*1e6:.1f} us, reltol {os.environ.get('RELTOL', '3e-3')}", flush=True)
for k, p in enumerate(pairs):
    a = d[m, 4*k + 1][::8]; b = d[m, 4*k + 3][::8]
    for nm, x in (("diff", a - b), ("cm", (a + b)/2)):
        S = 2*abs(E @ ((x - x.mean())*w))/w.sum(); got = []
        for j in np.argsort(S)[::-1]:
            if all(abs(fr[j] - g) > 0.3e6 for g in got): got.append(fr[j])
            if len(got) == 4: break
        print(f"  {p} {nm}: mean {x.mean()*1e3:.2f} mV; " + ", ".join(f"{g/1e6:.2f} MHz {S[np.argmin(abs(fr-g))]*1e6:.1f} uV" for g in got), flush=True)
