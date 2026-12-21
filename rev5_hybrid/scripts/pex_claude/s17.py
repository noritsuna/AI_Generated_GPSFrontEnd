"""IF block PEX, small-signal (AC) response per corner and gain code (2026-12-04), with the bias current, input common mode
and VTN the block sees in the whole macro (bias current and common mode measured in s15.py).  Positive and negative I/Q sequence.
Reports: gain at 4.092 MHz, peak gain and its frequency, -3 dB band, sharpness (peak / band width), image rejection.
usage: s17.py corner [code ...]   (code = six gain bits G1A G1B G2A G2B G3A G3B; default 000000 and 111111)"""
import sys
from pc import *
c = sys.argv[1]; codes = sys.argv[2:] or ["000000", "111111"]
VTN = {"tt": 0.9826, "ttc": 0.9538, "ff": 0.8110, "ss": 1.1545, "ssc": 1.0985}[c]; IB = {"tt": 45.50, "ttc": 41.84, "ff": 53.05, "ss": 40.43, "ssc": 35.28}[c]
VCM = {"tt": 0.7901, "ttc": 0.7911, "ff": 0.7820, "ss": 0.8003, "ssc": 0.8011}[c]; i, vdd = inc(c); L = plib(['if_complex_r5'], noisy=False); gb = "G1A G1B G2A G2B G3A G3B".split()
E = os.environ; VTN = float(E.get("VTN", VTN)); VCM = float(E.get("VCMT", VCM)); IB = float(E.get("IB", IB)); TG = E.get("TAG", "")   # 2026-12-11: overrides for other versions (rev.5b)
for code in codes:
    r = {}
    for seq, ph in (("pos", -90), ("neg", 90)):
        out = f"{HERE}/s17_{c}_{code}_{seq}{TG}.txt"
        deck = f"""* if pex ac {c} {code} {seq}
{i}
{L}
VDD vdd 0 {vdd}
VCMT vcmt 0 {VCM}
IB vdd iref {IB}u
VVTN vtn 0 {VTN}
VIP ip vcmt dc 0 ac 0.5 0
VIN in vcmt dc 0 ac 0.5 180
VQP qp vcmt dc 0 ac 0.5 {ph}
VQN qn vcmt dc 0 ac 0.5 {ph+180}
""" + "\n".join(f"VG_{k} {k} 0 {vdd if b == '1' else 0}" for k, b in zip(gb, code)) + f"""
XIF ip in qp qn {' '.join(gb)} iref vtn oip oin oqp oqn vdd 0 if_complex_r5
.control
set num_threads=1
op
print v(oip)-v(oin) v(oqp)-v(oqn) v(oip)
ac dec 200 20k 100meg
wrdata {out} vr(oip,oin) vi(oip,oin) vr(oqp,oqn) vi(oqp,oqn)
.endc
.end
"""
        o = ng(deck, f"s17_{c}_{code}_{seq}{TG}", 3000); d = np.loadtxt(out); f = d[:, 0]; r[seq] = (d[:, 1] + 1j*d[:, 3] + 1j*(d[:, 5] + 1j*d[:, 7]))/2
        if seq == "pos": ofs = [float(x) for x in re.findall(r"^v\(o[iq]p\)(?:-v\(o[iq]n\))? = ([-+0-9.eE]+)", o, re.M)]
    gp = 20*np.log10(abs(r["pos"])); k = np.argmin(abs(f - 4.092e6)); kk = np.argmax(gp); band = f[gp >= gp[kk] - 3]
    gi = 20*np.log10(abs(r["neg"]))    # wanted-sequence output for an image-sequence input
    print(f"{c} code {code}: gain at 4.092 MHz {gp[k]:+.2f} dB, peak {gp[kk]:+.2f} dB at {f[kk]/1e6:.2f} MHz, -3 dB band {band[0]/1e6:.2f}..{band[-1]/1e6:.2f} MHz (width {(band[-1]-band[0])/1e6:.2f} MHz, "
          f"centre / width {np.sqrt(band[0]*band[-1])/(band[-1]-band[0]):.2f}), image rejection at 4.092 MHz {gp[k]-gi[k]:.1f} dB, largest gain above 12 MHz {gp[f > 12e6].max():+.1f} dB at {f[f > 12e6][np.argmax(gp[f > 12e6])]/1e6:.1f} MHz, "
          f"output offset I {ofs[0]*1e3:+.1f} / Q {ofs[1]*1e3:+.1f} mV, output level {ofs[2]:.3f} V", flush=True)
