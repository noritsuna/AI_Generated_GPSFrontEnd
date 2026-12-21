"""RF front end PEX (LNA + RF gm + mixer + 2 x TIA), ideal 8-phase LO: large-signal behaviour (2026-11-30).
In-band tone of the given amplitude (compression of the conversion gain), optionally with an out-of-band blocker
(desensitisation of a small wanted tone).  usage: s10.py corner amp_mV [blocker_mV blocker_offset_MHz]"""
import sys
from pc import *
c = sys.argv[1]; amp = float(sys.argv[2])*1e-3; blk = float(sys.argv[3])*1e-3 if len(sys.argv) > 3 else 0; boff = float(sys.argv[4])*1e6 if len(sys.argv) > 4 else 30e6
i, vdd = inc(c); T = 1/785.664e6; VCM = {"tt": 0.786, "ss": 0.793, "ff": 0.781}[c]; frf = 2*785.664e6 + 4.092e6
lo = "\n".join(f"VP{k} p{k} 0 pulse(0 {vdd} {k*T/8:.6e} 40p 40p {T/2-40e-12:.6e} {T:.6e})" for k in range(8))
tag = f"s10_{c}_{amp*1e3:g}" + (f"_b{blk*1e3:g}_{boff/1e6:g}" if blk else ""); out = os.path.join(HERE, tag + ".txt")
deck = f"""* fe pex large signal {tag}
{i}
{plib(['lna_nc_r5', 'rf_gm', 'pmix_iq', 'tia_if'], noisy=False)}
VDD vdd 0 {vdd}
VCM vcm 0 {VCM}
IB1 vdd ilna 50u
IB2 vdd igm 50u
IB3 vdd itiai 50u
IB4 vdd itiaq 50u
{lo}
VRF rf_src 0 sin(0 {2*amp} {frf})
VBL rf_b rf_src sin(0 {2*blk} {frf+boff})
RS rf_b rf_ac 50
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
wrdata {out} v(oip)-v(oin) v(oqp)-v(oqn) v(oip)+v(oin)
meas tran idd avg i(VDD) from=0.4u to=1.4u
.endc
.end
"""
o = ng(deck, tag, 60000)
d = np.loadtxt(out); t = d[:, 0]; m = t >= t[-1] - 3/4.092e6; tm = t[m]; z = (d[m, 1] - d[m, 1].mean()) + 1j*(d[m, 3] - d[m, 3].mean())
tone = lambda f: abs(np.mean(z*np.exp(-2j*np.pi*f*tm)))
cp = tone(4.092e6)
print(f"{c} in-band {amp*1e3:g} mV ({20*np.log10(amp/0.3162):+.1f} dBm)" + (f" + blocker {blk*1e3:g} mV ({20*np.log10(blk/0.3162):+.1f} dBm) at +{boff/1e6:g} MHz" if blk else "") +
      f": gain to the TIA output {20*np.log10(cp/amp):+.2f} dB, TIA output {cp*1e3:.1f} mV peak diff, 3rd harmonic of the IF {20*np.log10(max(tone(-3*4.092e6), tone(3*4.092e6))/cp):.1f} dBc, "
      f"image {20*np.log10(cp/max(tone(-4.092e6),1e-15)):.1f} dB, TIA output CM {np.mean(d[m,5])/2:.3f} V, I(VDD) {abs(g(o,'idd'))*1e3:.1f} mA", flush=True)
