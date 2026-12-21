"""IF block PEX with device mismatch (PDK sw_stat_mismatch): image rejection, I/Q gain and phase error, gain and centre
of the pass band, per seed (2026-11-30).  AC analysis, positive and negative I/Q sequence.  usage: s12.py corner vtn nseed [min|max]"""
import sys
from pc import *
c = sys.argv[1]; vtn = float(sys.argv[2]); n = int(sys.argv[3]); gn = sys.argv[4] if len(sys.argv) > 4 else "min"
i, vdd = inc(c); L = plib(['if_complex_r5'], noisy=False); gv = vdd if gn == "max" else 0; rows = []
for seed in range(0, n + 1):
    r = {}
    for seq, ph in (("pos", -90), ("neg", 90)):
        out = f"{HERE}/s12_{c}_{gn}_{seq}.txt"
        deck = f"""* if pex mismatch {c} {gn} seed {seed} {seq}
{i}
{('.param sw_stat_mismatch=1' if seed else '')}
.option seed={seed if seed else 1}
{L}
VDD vdd 0 {vdd}
VCMT vcmt 0 1.15
IB vdd iref 50u
VVTN vtn 0 {vtn}
VIP ip vcmt dc 0 ac 0.5 0
VIN in vcmt dc 0 ac 0.5 180
VQP qp vcmt dc 0 ac 0.5 {ph}
VQN qn vcmt dc 0 ac 0.5 {ph+180}
VG g 0 {gv}
XIF ip in qp qn g g g g g g iref vtn oip oin oqp oqn vdd 0 if_complex_r5
.control
set num_threads=2
op
print v(oip)-v(oin) v(oqp)-v(oqn)
ac lin 240 50k 12meg
wrdata {out} vr(oip,oin) vi(oip,oin) vr(oqp,oqn) vi(oqp,oqn)
.endc
.end
"""
        o = ng(deck, f"s12_{c}_{gn}_{seq}", 3000); d = np.loadtxt(out); f = d[:, 0]; r[seq] = (f, d[:, 1] + 1j*d[:, 3], d[:, 5] + 1j*d[:, 7])
        if seq == "pos": ofs = [float(x) for x in re.findall(r"^v\(o[iq]p\)-v\(o[iq]n\) = ([-+0-9.eE]+)", o, re.M)]
    f, vi, vq = r["pos"]; zp = (vi + 1j*vq)/2; zimg = (r["neg"][1] + 1j*r["neg"][2])/2      # wanted (positive) sequence output for + and - input
    k = np.argmin(abs(f - 4.092e6)); gp = 20*np.log10(abs(zp)); kk = np.argmax(gp); band = f[gp >= gp[kk] - 3]
    irr = 20*np.log10(abs(zp[k])/abs(zimg[k])); irr_band = min(20*np.log10(abs(zp[j])/abs(zimg[j])) for j in range(len(f)) if 2.1e6 <= f[j] <= 6.1e6)
    ge = 20*np.log10(abs(vq[k])/abs(vi[k])); pe = np.degrees(np.angle(vq[k]/vi[k])) + 90
    rows.append((irr, irr_band, ge, pe, gp[k], (band[0] + band[-1])/2e6, ofs[0]*1e3, ofs[1]*1e3))
    print(f"{c} gain {gn} seed {seed}: image rejection {irr:.1f} dB at 4.092 MHz (worst in 2.1..6.1 MHz {irr_band:.1f} dB), Q/I {ge:+.2f} dB, phase error {pe:+.2f} deg, "
          f"gain {gp[k]:+.2f} dB, centre {(band[0]+band[-1])/2e6:.2f} MHz, output offset I {ofs[0]*1e3:+.1f} / Q {ofs[1]*1e3:+.1f} mV", flush=True)
a = np.array(rows[1:])
print(f"SUMMARY {c} gain {gn}, {n} seeds (nominal {rows[0][0]:.1f} dB): image rejection at 4.092 MHz mean {a[:,0].mean():.1f}, min {a[:,0].min():.1f} dB; worst in band min {a[:,1].min():.1f} dB; "
      f"Q/I sigma {a[:,2].std(ddof=1):.3f} dB, phase error sigma {a[:,3].std(ddof=1):.2f} deg; gain sigma {a[:,4].std(ddof=1):.2f} dB; centre sigma {a[:,5].std(ddof=1)*1e3:.0f} kHz; "
      f"output offset sigma I {a[:,6].std(ddof=1):.1f} / Q {a[:,7].std(ddof=1):.1f} mV", flush=True)
