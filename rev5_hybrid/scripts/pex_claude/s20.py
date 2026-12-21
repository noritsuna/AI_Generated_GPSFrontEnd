"""RF gm (rf_gm) alone: common-mode loop of the output stage (2026-12-06).  The front-end runs s18/s19 show a constant line
near 19-25 MHz that is largest in the common mode of the rf_gm output.
usage: s20.py corner tran pex|sch [t_end_us]   transient, inputs held at DC, outputs to 0.785 V through 200 ohm; env RELTOL, TAG, KICK (uA, 10 ns pulse into vbias at 2 us)
       s20.py corner ac                        loop gain of the common-mode loop (schematic), opened at the gate of the error amplifier; env CCW = side of the compensation capacitor XCC_CM in um (25 on the chip)"""
import sys
from pc import *
c = sys.argv[1]; mode = sys.argv[2]; i, vdd = inc(c)
if mode == "tran":
    src = sys.argv[3]; TE = float(sys.argv[4])*1e-6 if len(sys.argv) > 4 else 4e-6; tag = f"s20_{c}_{src}" + os.environ.get("TAG", ""); out = os.path.join(HERE, tag + ".txt")
    deck = f"""* rf_gm alone {tag}
{i}
{plib(['rf_gm'] if src == 'pex' else [], noisy=False)}
VDD vdd 0 pwl(0 0 1u {vdd})
IB2 vdd igm pwl(0 0 1u 50u)
VLP lnap 0 pwl(0 0 1u 1.9724)
VLN lnan 0 pwl(0 0 1u 1.8030)
XGM lnap lnan igm gmp gmn vdd 0 rf_gm
VGMT gm_t 0 pwl(0 0 1u 0.785)
RGMTP gmp gm_t 200
RGMTN gmn gm_t 200
.options reltol={os.environ.get("RELTOL", "3e-3")} rshunt=1e12
.control
set num_threads=1
tran 25p {TE}
linearize v(gmp) v(gmn)
wrdata {out} v(gmp) v(gmn)
.endc
.end
"""
    ng(deck, tag, 400000); d = np.loadtxt(out); t = d[:, 0]; x = (d[:, 1] + d[:, 3])/2; y = d[:, 1] - d[:, 3]
    m = t >= 2.5e-6; tt = t[m][::8]; w = np.hanning(len(tt)); fr = np.arange(2e6, 80e6, 0.01e6); E = np.exp(-2j*np.pi*np.outer(fr, tt))
    S = 2*abs(E @ ((x[m][::8] - x[m].mean())*w))/w.sum(); f0 = fr[S.argmax()]
    print(f"{tag}: reltol {os.environ.get('RELTOL', '3e-3')}; common-mode line {f0/1e6:.2f} MHz {S.max()*1e3:.3f} mV (window 2.5-{t[-1]*1e6:.1f} us)", flush=True)
    for nm, z in (("common mode", x), ("differential", y)):
        r = []
        for a0 in np.arange(1.0e-6, t[-1] - 0.49e-6, 0.5e-6):
            k = (t >= a0) & (t < a0 + 0.5e-6); A = np.c_[np.cos(2*np.pi*f0*t[k]), np.sin(2*np.pi*f0*t[k]), np.ones(k.sum())]; q = np.linalg.lstsq(A, z[k], rcond=None)[0]; r.append(np.hypot(q[0], q[1])*1e3)
        print(f"  {nm} at {f0/1e6:.2f} MHz per 0.5 us from 1.0 us (mV): " + " ".join(f"{v:.3f}" for v in r), flush=True)
else:
    t = lib().replace("\n+", " "); m = re.search(r"^\.subckt rf_gm (.*?)$.*?^\.ends.*?$", t, flags=re.M | re.S | re.I); sub = m.group(0); new = []
    for l in sub.split("\n"):
        if l.split()[0].upper() == "XMCM1":
            assert l.split()[2].lower() == "vcm_o", l; f = l.split(); f[2] = "g_x"; l = " ".join(f)
        if l.split()[0].upper() == "XCC_CM" and os.environ.get("CCW"): l = re.sub(r"c_width=\S+ c_length=\S+", "c_width={0}e-6 c_length={0}e-6".format(os.environ["CCW"]), l)
        new.append(l)
    # the gate of the error amplifier is the only purely capacitive point of the loop: open it there (1 MH / 1 MF)
    new.insert(-1, "Lbrk vcm_o g_x 1e6\nCinj g_x inj 1e6\nVinj inj 0 dc 0 ac 1"); tag = f"s20_{c}_ac"; out = os.path.join(HERE, tag + ".txt")
    deck = f"""* rf_gm common-mode loop gain {tag}
{i}
{t.replace(sub, chr(10).join(new))}
VDD vdd 0 {vdd}
IB2 vdd igm 50u
VLP lnap 0 1.9724
VLN lnan 0 1.8030
XGM lnap lnan igm gmp gmn vdd 0 rf_gm
VGMT gm_t 0 0.785
RGMTP gmp gm_t 200
RGMTN gmn gm_t 200
.control
op
print v(xgm.vbp_gm) v(xgm.vcm_o) v(xgm.vcm_ref) v(xgm.op_i) v(xgm.cmoa)
ac dec 50 1e3 1e9
wrdata {out} real(v(xgm.vcm_o)) imag(v(xgm.vcm_o)) real(v(xgm.g_x)) imag(v(xgm.g_x))
.endc
.end
"""
    o = ng(deck, tag, 3000); d = np.loadtxt(out); f = d[:, 0]; T = -(d[:, 1] + 1j*d[:, 3])/(d[:, 5] + 1j*d[:, 7])
    print("\n".join(l for l in o.split("\n") if l.startswith("v(xgm") or "rror" in l))
    ph = np.degrees(np.unwrap(np.angle(T))); mag = abs(T); print(f"{tag}: loop gain at 1 kHz {20*np.log10(mag[0]):.1f} dB, phase {ph[0]:.1f} deg")
    for q in (1e5, 1e6, 3e6, 1e7, 2e7, 3e7, 5e7, 1e8): k = np.argmin(abs(f - q)); print(f"  {q/1e6:6.1f} MHz  {20*np.log10(mag[k]):6.1f} dB  {ph[k]-ph[0]:7.1f} deg")
    for k in range(len(f) - 1):
        if (mag[k] - 1)*(mag[k+1] - 1) < 0: print(f"  |T| = 1 at {f[k]/1e6:.2f} MHz, phase lag {ph[0]-ph[k]:.1f} deg, margin {180+ph[k]-ph[0]:.1f} deg")
        if (ph[k] - ph[0] + 180)*(ph[k+1] - ph[0] + 180) < 0: print(f"  phase lag 180 deg at {f[k]/1e6:.2f} MHz, |T| {20*np.log10(mag[k]):.1f} dB")
