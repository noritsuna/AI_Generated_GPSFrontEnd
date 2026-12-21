"""VCO phase noise estimate from a transient with thermal-noise sources (2026-11-30).  ngspice has no periodic noise
analysis, so: (1) noiseless transient of the VCO (schematic) -> time-averaged gm of every MOSFET; (2) a white noise
current source (trnoise) of 4 k T gamma gm across drain-source of every MOSFET of the VCO cells (delay cells, replica
bias, LO buffers) and 4 k T / R for the poly resistors is not added (they are in series with gates / clamps);
(3) period jitter of an LO phase -> L(df) = f0^3 sigma_T^2 / df^2 (white noise, 1/f^2 region).
Not included: flicker noise, supply and bias-current noise.  gamma = 1 (short channel; long channel 2/3 would be 1.8 dB lower).
usage: pn1.py corner band vbp [Tsim_us]"""
import sys
from pc import *
c = sys.argv[1]; band = int(sys.argv[2]); vbp = float(sys.argv[3]); TS = float(sys.argv[4])*1e-6 if len(sys.argv) > 4 else 1.5e-6
i, vdd = inc(c); t = lib().replace("\n+", " "); kT = 1.380649e-23*(273.15 + {"tt": 27, "ss": 85, "ff": -20}[c]); GAM = 1.0; DTN = 10e-12
subs = {n.lower(): b for n, b in re.findall(r"^\.subckt (\S+) .*?$(.*?)^\.ends", t, flags=re.M | re.S | re.I)}
paths = []                                   # (path list, subckt, inst)
def walk(body, path, sub):
    for l in body.splitlines():
        tk = l.split()
        if not tk or tk[0][0] not in "Xx": continue
        k = next((j for j, x in enumerate(tk) if "=" in x), len(tk)); mod = tk[k-1].lower()
        if re.fullmatch(r"[np]fet_\S+", mod): paths.append((path + [tk[0].lower()], sub, tk[0]))
        elif mod in subs: walk(subs[mod], path + [tk[0].lower()], mod)
walk(subs["vco_maneatis4"], ["xvco"], "vco_maneatis4")
def deck(L, ctl, T):
    return f"""* vco noise {c}
{i}
{L}
VDD vdd 0 {vdd}
VVBP vbp 0 {vbp}
IB vdd iref 50u
VB0 b0 0 {vdd if band & 1 else 0}
VB1 b1 0 {vdd if band & 2 else 0}
""" + "\n".join(f"CL{k} p{k} 0 15f" for k in range(8)) + f"""
CLD ck 0 15f
XVCO vbp iref b0 b1 p0 p1 p2 p3 p4 p5 p6 p7 ck vdd 0 vco_maneatis4
.control
set num_threads=3
{ctl}
.endc
.end
"""
# (1) average gm
sv = " ".join("@m.%s.m0[gm]" % ".".join(p[0]) for p in paths); out = f"{HERE}/pn1_{c}_gm.txt"
ng(deck(t, f"save v(p0) {sv}\ntran 5p 40n uic\nlinearize\nwrdata {out} {sv}", 40e-9), f"pn1_{c}", 6000)
d = np.loadtxt(out); tt = d[:, 0]; m = tt > 25e-9; gm = {}
for k, p in enumerate(paths):
    gm.setdefault((p[1], p[2]), []).append(abs(d[m, 2*k+1]).mean())
gm = {k: float(np.mean(v)) for k, v in gm.items()}
tot = {}
for (s, n), v in gm.items(): tot[s] = tot.get(s, 0) + v
print(c, "time-averaged gm summed per cell (one instance): " + ", ".join(f"{s} {v*1e3:.2f} mS" for s, v in tot.items()), flush=True)
# (2) netlist with noise sources inside the cells
def noisy(on):
    L = t
    for s in {p[1] for p in paths}:
        body = subs[s]; new = []
        for l in body.splitlines():
            new.append(l); tk = l.split()
            if tk and tk[0][0] in "Xx" and (s, tk[0]) in gm and on:
                sig = np.sqrt(4*kT*GAM*gm[(s, tk[0])]/(2*DTN))
                new.append(f"INZ_{tk[0]} {tk[1]} {tk[3]} dc 0 trnoise({sig:.4e} {DTN} 0 0)")
        L = L.replace(body, "\n".join(new) + "\n")
    return L
res = {}
for tag, on in (("noise", True), ("quiet", False)):
    out = f"{HERE}/pn1_{c}_{tag}.txt"
    ng(deck(noisy(on), f"save v(p0) v(p2)\ntran 2p {TS} uic\nwrdata {out} v(p0)", TS), f"pn1_{c}", 200000)
    d = np.loadtxt(out); tt, v = d[:, 0], d[:, 1] - vdd/2; k = np.flatnonzero((v[:-1] < 0) & (v[1:] >= 0) & (tt[:-1] > 0.1e-6))
    tc = tt[k] - v[k]*(tt[k+1] - tt[k])/(v[k+1] - v[k]); P = np.diff(tc); res[tag] = (1/P.mean(), P.std(), len(P))
    # jitter accumulated over N periods (white FM: grows as sqrt(N))
    acc = {N: np.std(tc[N:] - tc[:-N]) for N in (1, 4, 16, 64)}; res[tag + "_acc"] = acc
    os.remove(out)
f0, sn, n = res["noise"]; sq = res["quiet"][1]; s2 = max(sn**2 - sq**2, 0)
a = res["noise_acc"]; aq = res["quiet_acc"]
L1 = lambda sig2, df: 10*np.log10(f0**3*sig2/df**2)
s2_64 = max(a[64]**2 - aq[64]**2, 0)/64                    # per-period variance from the 64-period accumulation (less sensitive to the time-step floor)
print(f"{c} band {band} VBP {vbp} V: f0 {f0/1e6:.1f} MHz, {n} periods; period jitter {sn*1e15:.1f} fs rms (noiseless run {sq*1e15:.1f} fs); "
      f"accumulated over 1/4/16/64 periods " + "/".join("%.0f" % (a[N]*1e15) for N in (1, 4, 16, 64)) + " fs (noiseless " + "/".join("%.0f" % (aq[N]*1e15) for N in (1, 4, 16, 64)) + ")", flush=True)
print(f"   VCO phase noise (thermal, 1/f^2): {L1(s2,1e6):.1f} dBc/Hz at 1 MHz from the period jitter, {L1(s2_64,1e6):.1f} dBc/Hz from the 64-period jitter; "
      f"at the LO (2 x f_VCO) +6 dB: {L1(s2_64,1e6)+6:.1f} dBc/Hz at 1 MHz, {L1(s2_64,1e5)+6:.1f} dBc/Hz at 100 kHz", flush=True)
