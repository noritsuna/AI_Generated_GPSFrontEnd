"""RF front end (LNA + RF gm + mixer + 2 x TIA) with device mismatch, ideal 8-phase LO: I/Q gain and phase error at the
TIA outputs and the image rejection that follows from them (2026-11-30).  Schematic netlists by default (the PEX of the
blocks with "pex").  usage: s13.py corner seed_from seed_to [pex]"""
import sys
from pc import *
c = sys.argv[1]; s0, s1 = int(sys.argv[2]), int(sys.argv[3]); pex = "pex" in sys.argv
i, vdd = inc(c); T = 1/785.664e6; VCM = {"tt": 0.786, "ss": 0.793, "ff": 0.781}[c]; frf = 2*785.664e6 + 4.092e6; amp = 1e-3
L = plib(['lna_nc_r5', 'rf_gm', 'pmix_iq', 'tia_if'] if pex else [], noisy=False)
lo = "\n".join(f"VP{k} p{k} 0 pulse(0 {vdd} {k*T/8:.6e} 40p 40p {T/2-40e-12:.6e} {T:.6e})" for k in range(8))
for seed in range(s0, s1 + 1):
    tag = f"s13_{c}_{seed}"; out = os.path.join(HERE, tag + ".txt")
    deck = f"""* fe mismatch {tag}
{i}
{('.param sw_stat_mismatch=1' if seed else '')}
.option seed={seed if seed else 1}
{L}
VDD vdd 0 {vdd}
VCM vcm 0 {VCM}
IB1 vdd ilna 50u
IB2 vdd igm 50u
IB3 vdd itiai 50u
IB4 vdd itiaq 50u
{lo}
VRF rf_src 0 sin(0 {2*amp} {frf})
RS rf_src rf_ac 50
CAC rf_ac rfin 100p
XLNA rfin ilna lnap lnan vdd 0 lna_nc_r5
XGM lnap lnan igm gmp gmn vdd 0 rf_gm
XPMIX gmp gmn p0 p1 p2 p3 p4 p5 p6 p7 mip min mqp mqn vdd 0 pmix_iq
XTIAI mip min itiai vcm oip oin vdd 0 tia_if
XTIAQ mqp mqn itiaq vcm oqp oqn vdd 0 tia_if
.control
set num_threads=2
tran 50p 1.4u
linearize v(oip) v(oin) v(oqp) v(oqn)
wrdata {out} v(oip)-v(oin) v(oqp)-v(oqn)
.endc
.end
"""
    ng(deck, tag, 60000); d = np.loadtxt(out); t = d[:, 0]; m = t >= t[-1] - 3/4.092e6; tm = t[m]; e = np.exp(-2j*np.pi*4.092e6*tm)
    vi = d[m, 1] - d[m, 1].mean(); vq = d[m, 3] - d[m, 3].mean(); ci = np.mean(vi*e); cq = np.mean(vq*e); z = vi + 1j*vq
    cp = abs(np.mean(z*e)); cn = abs(np.mean(z*np.conj(e)))
    print(f"{c} seed {seed}{' pex' if pex else ''}: gain {20*np.log10(cp/amp):+.2f} dB, Q/I {20*np.log10(abs(cq)/abs(ci)):+.3f} dB, phase(Q) - phase(I) + 90 = {np.degrees(np.angle(cq/ci))+90:+.2f} deg, "
          f"image rejection {20*np.log10(cp/cn):.1f} dB, TIA offset I {d[m,1].mean()*1e3:+.1f} / Q {d[m,3].mean()*1e3:+.1f} mV", flush=True)
    os.remove(out)
