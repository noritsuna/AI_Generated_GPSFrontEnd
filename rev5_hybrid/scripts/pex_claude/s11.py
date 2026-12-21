"""IF block PEX (if_complex_r5): large-signal behaviour (2026-11-30).  Two I/Q tones (3.5 and 4.5 MHz, positive sequence) of
equal amplitude at the TIA-output side; per amplitude: gain of the tones (compression) and the third-order products at
2.5 / 5.5 MHz.  usage: s11.py corner vtn min|max amp_uV ...   (amp = differential peak per tone)"""
import sys
from pc import *
c = sys.argv[1]; vtn = float(sys.argv[2]); gn = sys.argv[3]; i, vdd = inc(c); gv = vdd if gn == "max" else 0
L = plib(['if_complex_r5'], noisy=False); f1, f2 = 3.5e6, 4.5e6
for a in [float(x)*1e-6 for x in sys.argv[4:]]:
    tag = f"s11_{c}_{gn}_{a*1e6:g}"; out = f"{HERE}/{tag}.txt"
    src = lambda n, ph: f"V{n}1 {n} {n}x sin(0 {a/2} {f1} 0 0 {ph})\nV{n}2 {n}x vcmt sin(0 {a/2} {f2} 0 0 {ph})"
    deck = f"""* if pex two tone {tag}
{i}
{L}
VDD vdd 0 {vdd}
VCMT vcmt 0 1.15
IB vdd iref 50u
VVTN vtn 0 {vtn}
{src('ip', 0)}
{src('in', 180)}
{src('qp', -90)}
{src('qn', 90)}
VG g 0 {gv}
XIF ip in qp qn g g g g g g iref vtn oip oin oqp oqn vdd 0 if_complex_r5
.control
set num_threads=2
tran 2n 12u
linearize v(oip) v(oin) v(oqp) v(oqn)
wrdata {out} v(oip)-v(oin) v(oqp)-v(oqn)
.endc
.end
"""
    ng(deck, tag, 60000); d = np.loadtxt(out); t = d[:, 0]; m = (t >= 8e-6) & (t < 12e-6 - 1e-9); tm = t[m]
    z = (d[m, 1] - d[m, 1].mean()) + 1j*(d[m, 3] - d[m, 3].mean()); tone = lambda f: abs(np.mean(z*np.exp(-2j*np.pi*f*tm)))
    g1, g2 = tone(f1), tone(f2); im = max(tone(2*f1-f2), tone(2*f2-f1)); pk = np.max(np.abs(d[m, 1]))
    print(f"{c} gain {gn}, {a*1e6:g} uV per tone: gain {20*np.log10(g1/a):+.2f} / {20*np.log10(g2/a):+.2f} dB, output {g1*1e3:.1f} / {g2*1e3:.1f} mV per tone "
          f"(I channel peak {pk*1e3:.0f} mV diff), IM3 {20*np.log10(im/max(g1,g2)):.1f} dBc, image of tone 1 {20*np.log10(g1/max(tone(-f1),1e-15)):.1f} dB", flush=True)
