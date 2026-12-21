"""Fix study for the common-mode loop of rf_gm (schematic level, 2026-12-06).  The chip has XRBP_P/N = 20 kohm (1u x 20u) and XCC_CM = 25 um square.
env RBPL = length of XRBP_P/N in um (width 1 um, 1 kohm per um), CCW = side of XCC_CM in um, RBNL = length of XRBN_P/N in um.
usage: s21.py corner ac            loop gain, opened at the gate of the error amplifier (inputs at DC, outputs to 0.785 V through 200 ohm)
       s21.py corner tran [t_us]   rf_gm alone, transient with a 20 uA / 10 ns kick into vbp_gm at 2.5 us
       s21.py corner fe [t_us]     front end (LNA, mixer, TIA: PEX; rf_gm: schematic with the changes), ideal LO, no input
       s21.py corner rf            differential transconductance and output noise of rf_gm at 1575.42 MHz, common-mode gain"""
import sys
from pc import *
c = sys.argv[1]; mode = sys.argv[2]; i, vdd = inc(c); E = os.environ; RBPL, CCW, RBNL = E.get("RBPL"), E.get("CCW"), E.get("RBNL")
lab = f"RBP {RBPL or 20}k CC {CCW or 25}um" + (f" RBN {RBNL}k" if RBNL else "") + "".join(f" {k}={E[k]}" for k in ("MIL", "NOCC", "TAILM") if E.get(k)); sfx = f"_r{RBPL or 20}_c{CCW or 25}" + (f"_n{RBNL}" if RBNL else "") + "".join(f"_{k.lower()}{E[k].replace(",", "x")}" for k in ("MIL", "NOCC", "TAILM") if E.get(k))
def gm_mod(t, brk=False, extra=""):
    m = re.search(r"^\.subckt rf_gm (.*?)$.*?^\.ends.*?$", t, flags=re.M | re.S | re.I); sub = m.group(0); new = []
    for l in sub.split("\n"):
        n = l.split()[0].upper()
        if n in ("XRBP_P", "XRBP_N") and RBPL: assert "r_length=20u" in l, l; l = l.replace("r_length=20u", f"r_length={RBPL}u")
        if n in ("XRBN_P", "XRBN_N") and RBNL: assert "r_length=20u" in l, l; l = l.replace("r_length=20u", f"r_length={RBNL}u")
        if n == "XCC_CM" and CCW: l = re.sub(r"c_width=\S+ c_length=\S+", f"c_width={CCW}e-6 c_length={CCW}e-6", l)
        if n == "XMCM1" and brk: f = l.split(); assert f[2].lower() == "vcm_o", l; f[2] = "g_x"; l = " ".join(f)
        new.append(l)
    if E.get("MIL"):   # series R (1 um wide, k-ohm = um) + MIM (side um) from each output to vbp_gm
        rk, cw = E["MIL"].split(",")
        for x, o_ in (("P", "on_i"), ("N", "op_i")): new.insert(-1, f"XRM_{x} {o_} mil_{x} VSS ppolyf_u_1k r_width=1u r_length={rk}u\nXCM_{x} mil_{x} vbp_gm cap_mim_2f0_m4m5_noshield c_width={cw}e-6 c_length={cw}e-6 m=1")
    if E.get("NOCC"): new = [l for l in new if l.split()[0].upper() != "XCC_CM"]
    if E.get("TAILM"): new = [re.sub(r"m=1$", f"m={E['TAILM']}", l) if l.split()[0].upper() == "XMN_LOC" else l for l in new]   # error-amp tail current = 50 uA / TAILM
    if brk: new.insert(-1, "Lbrk vcm_o g_x 1e6\nCinj g_x inj 1e6\nVinj inj 0 dc 0 ac 1")
    if extra: new.insert(-1, extra)
    return t.replace(sub, "\n".join(new))
DCB = f"VDD vdd 0 {vdd}\nIB2 vdd igm 50u\nXGM lnap lnan igm gmp gmn vdd 0 rf_gm\nVGMT gm_t 0 0.785\n"
if mode == "ac":
    tag = f"s21_{c}_ac{sfx}"; out = os.path.join(HERE, tag + ".txt")
    SEED = E.get("SEED"); tag += f"_mm{SEED}" if SEED else ""; out = os.path.join(HERE, tag + ".txt")
    deck = f"""* {tag}
{i}
{(".param sw_stat_mismatch=1" + chr(10) + ".option seed=" + SEED) if SEED else ""}
{gm_mod(lib().replace(chr(10) + "+", " "), brk=True)}
{DCB}VLP lnap 0 1.9724
VLN lnan 0 1.8030
RGMTP gmp gm_t 200
RGMTN gmn gm_t 200
.control
op
print v(xgm.vbp_gm) v(xgm.vcm_o)
ac dec 50 1e3 3e9
wrdata {out} real(v(xgm.vcm_o)) imag(v(xgm.vcm_o)) real(v(xgm.g_x)) imag(v(xgm.g_x))
.endc
.end
"""
    o = ng(deck, tag, 3000); d = np.loadtxt(out); f = d[:, 0]; T = -(d[:, 1] + 1j*d[:, 3])/(d[:, 5] + 1j*d[:, 7]); ph = np.degrees(np.unwrap(np.angle(T))); mag = abs(T)
    fu = pm = gmg = fp = float("nan")
    for k in range(len(f) - 1):
        if (mag[k] - 1)*(mag[k+1] - 1) < 0 and fu != fu: fu = f[k]; pm = 180 + ph[k] - ph[0]
        if (ph[k] - ph[0] + 180)*(ph[k+1] - ph[0] + 180) < 0 and fp != fp: fp = f[k]; gmg = -20*np.log10(mag[k])
    print((f"seed {SEED:>3s} " if SEED else "") + f"{c:6s} {lab}: DC gain {20*np.log10(mag[0]):.1f} dB, |T|=1 at {fu/1e6:.2f} MHz, phase margin {pm:.1f} deg, 180 deg at {fp/1e6:.1f} MHz, gain margin {gmg:.1f} dB, vcm_o {g(o, 'v.xgm.vcm_o.'):.4f} V")
    for x in (tag + ".txt", tag + ".spice", tag + ".log"): os.remove(os.path.join(HERE, x))
elif mode == "rf":
    tag = f"s21_{c}_rf{sfx}"; r = {}
    for kk, (ap, an) in enumerate(((0.5, -0.5), (1, 1))):
        deck = f"""* {tag}
{i}
{gm_mod(lib().replace(chr(10) + "+", " "))}
{DCB}VLP lnap 0 1.9724 ac {ap}
VLN lnan 0 1.8030 ac {an}
VSP gmp tp 0
VSN gmn tn 0
RGMTP tp gm_t 200
RGMTN tn gm_t 200
.control
ac lin 1 1575.42e6 1575.42e6
print abs(i(vsp)-i(vsn))/2 abs(i(vsp)+i(vsn))/2
ac dec 20 1e5 1e8
meas ac cmpk max vm(tp)
{"noise v(tp,tn) VLP lin 1 1575.42e6 1575.42e6" if kk == 0 else ""}
{"print onoise_spectrum" if kk == 0 else ""}
.endc
.end
"""
        o = ng(deck, tag, 3000); v = re.findall(r"abs\(i\(vsp\)[-+]i\(vsn\)\)/2 = ([-+0-9.eE]+)", o); r[kk] = (float(v[0]), float(v[1]), g(o, "cmpk"), re.findall(r"onoise_spectrum = ([-+0-9.eE]+)", o))
    print(f"{c:6s} {lab}: Gm(diff) at 1575 MHz {r[0][0]*1e3:.3f} mS, output noise {float(r[0][3][0])*1e9:.3f} nV/rtHz (diff, across 2 x 200 ohm), common-mode in -> common-mode out current {r[1][1]*1e3:.3f} mS at 1575 MHz, peak CM gain 0.1-100 MHz {r[1][2]:.3f} V/V")
    for x in (tag + ".spice", tag + ".log"): os.remove(os.path.join(HERE, x))
elif mode in ("tran", "fe"):
    TE = float(sys.argv[3])*1e-6 if len(sys.argv) > 3 else 4.5e-6; tag = f"s21_{c}_{mode}{sfx}"; out = os.path.join(HERE, tag + ".txt"); F = 785.639e6; T = 1/F; VCM = {"tt": 0.786, "ss": 0.793, "ff": 0.781}[c[:2]]
    kick = "IK vdd vbp_gm pulse(0 20u 2.5u 1n 1n 10n 1)"
    AMP = float(E.get("RFUV", "0"))*1e-6; FIF = 4.142e6; RFS = f"sin(0 {2*AMP} {2*F + FIF})" if AMP else "0"; GSRC = E.get("GSRC", "sch")   # RFUV: RF tone (uV at the 50 ohm input) at 2 x LO + 4.142 MHz; GSRC=pex: rf_gm from its PEX netlist (unchanged chip)
    if mode == "tran":
        body = "VLP lnap 0 pwl(0 0 1u 1.9724)\nVLN lnan 0 pwl(0 0 1u 1.8030)\nRGMTP gmp gm_t 200\nRGMTN gmn gm_t 200\nVGMT gm_t 0 pwl(0 0 1u 0.785)\n"; L = gm_mod(lib().replace("\n+", " "), extra=kick); sav = ["gmp", "gmn", "xgm.vbp_gm", "xgm.vcm_o"]
    else:
        lo = "\n".join(f"VP{k} p{k} 0 pulse(0 {vdd} {k*T/8:.6e} 40p 40p {T/2-40e-12:.6e} {T:.6e})" for k in range(8))
        body = f"""VCM vcm 0 pwl(0 0 1u {VCM})
VRF rf_src 0 {RFS}
RS rf_src rf_ac 50
CAC rf_ac rfin 100p
IB1 vdd ilna pwl(0 0 1u 50u)
IB3 vdd itiai pwl(0 0 1u 50u)
IB4 vdd itiaq pwl(0 0 1u 50u)
XLNA rfin ilna lnap lnan vdd 0 lna_nc_r5
{lo}
XPMIX gmp gmn p0 p1 p2 p3 p4 p5 p6 p7 mip min mqp mqn vdd 0 pmix_iq
XTIAI mip min itiai vcm oip oin vdd 0 tia_if
XTIAQ mqp mqn itiaq vcm oqp oqn vdd 0 tia_if
"""; L = gm_mod(plib(['lna_nc_r5', 'pmix_iq', 'tia_if'], noisy=False), extra="" if AMP else kick) if GSRC == "sch" else (lambda p: gm_pexfix(p, cw=E["MIL"].split(",")[1], rk=E["MIL"].split(",")[0], extra="" if AMP else "IK VDD a_18541_1419.t4 pulse(0 20u 2.5u 1n 1n 10n 1)") if E.get("MIL") else p)(plib(['lna_nc_r5', 'rf_gm', 'pmix_iq', 'tia_if'], noisy=False))
        sav = (["gmp", "gmn", "xgm.vbp_gm", "xgm.vcm_o"] if GSRC == "sch" else ["gmp", "gmn", "gmp", "gmn"]) + ["oip", "oin", "oqp", "oqn"]; tag += (f"_rf{E['RFUV']}" if AMP else "") + ("_pex" if GSRC == "pex" else "") + E.get("TAGX", ""); out = os.path.join(HERE, tag + ".txt")
        if GSRC == "pex" and E.get("KICKN") and not AMP:   # KICKN: node of vbp_gm inside the PEX netlist (the same kick as for the schematic Gm)
            L = re.sub(r"(^\.subckt rf_gm_pex .*?)(^\.ends)", lambda m: m.group(1) + "IK VDD %s pulse(0 20u 2.5u 1n 1n 10n 1)\n" % E["KICKN"] + m.group(2), L, count=1, flags=re.M | re.S); assert "IK VDD " + E["KICKN"] in L
    deck = f"""* {tag}
{i}
{L}
VDD vdd 0 pwl(0 0 1u {vdd})
IB2 vdd igm pwl(0 0 1u 50u)
XGM lnap lnan igm gmp gmn vdd 0 rf_gm
{body}
.options reltol=1e-3 rshunt=1e12
.control
set num_threads=1
tran 25p {TE}
linearize {" ".join(f"v({n})" for n in sav)}
wrdata {out} {" ".join(f"v({n})" for n in sav)}
.endc
.end
"""
    ng(deck, tag, 400000); d = np.loadtxt(out); t = d[:, 0]; col = {n: d[:, 2*k + 1] for k, n in enumerate(sav)}
    print(f"{tag} ({lab}):", flush=True)
    def pp(x, a, b): k = (t >= a) & (t < b); return np.ptp(x[k])*1e3, x[k].mean()*1e3
    sig = [("Gm output common mode", (col["gmp"] + col["gmn"])/2)] + ([("vbp_gm", col["xgm.vbp_gm"]), ("vcm_o", col["xgm.vcm_o"])] if "xgm.vcm_o" in col else []) + ([("TIA I common mode", (col["oip"] + col["oin"])/2), ("TIA I differential", col["oip"] - col["oin"])] if mode == "fe" else [])
    for nm, x in sig:
        if mode == "fe" and nm.startswith(("Gm", "TIA")):   # LO ripple: 40-sample (1 ns) moving average before the peak-to-peak
            x = np.convolve(x, np.ones(51)/51, mode="same")
        print(f"  {nm}: p-p 1.5-2.5 us {pp(x, 1.5e-6, 2.5e-6)[0]:.3f} mV, 2.5-2.7 us (kick) {pp(x, 2.5e-6, 2.7e-6)[0]:.3f} mV, last 1 us {pp(x, t[-1]-1e-6, t[-1])[0]:.3f} mV, mean {pp(x, t[-1]-1e-6, t[-1])[1]:.2f} mV", flush=True)
    if mode == "fe" and AMP:
        k = t >= 2.5e-6; tt = t[k]; zi = col["oip"][k] - col["oin"][k]; zq = col["oqp"][k] - col["oqn"][k]
        def fit(x, f): A = np.c_[np.cos(2*np.pi*f*tt), np.sin(2*np.pi*f*tt), np.ones(len(tt))]; q = np.linalg.lstsq(A, x, rcond=None)[0]; return q[0] - 1j*q[1]
        a, b = fit(zi, FIF), fit(zq, FIF); print(f"  RF {AMP*1e6:g} uV: TIA output at {FIF/1e6:.3f} MHz I {abs(a)*1e3:.4f} mV, Q {abs(b)*1e3:.4f} mV, gain {20*np.log10(abs(a)/AMP):.2f} / {20*np.log10(abs(b)/AMP):.2f} dB, Q/I {20*np.log10(abs(b)/abs(a)):+.3f} dB, phase {np.degrees(np.angle(b/a)):+.2f} deg", flush=True)
        for hlf in ((2.5e-6, (2.5e-6 + t[-1])/2), ((2.5e-6 + t[-1])/2, t[-1])):
            kk = (t >= hlf[0]) & (t < hlf[1]); tt = t[kk]; print(f"    {hlf[0]*1e6:.2f}-{hlf[1]*1e6:.2f} us: I {abs(fit(col['oip'][kk] - col['oin'][kk], FIF))*1e3:.4f} mV", flush=True)
elif mode == "psrr":   # supply ripple to the Gm outputs (common mode; differential with mismatch seed SEED), outputs to 0.785 V through 200 ohm
    SEED = E.get("SEED", "1"); tag = f"s21_{c}_psrr{sfx}_mm{SEED}"
    deck = f"""* {tag}
{i}
.param sw_stat_mismatch=1
.option seed={SEED}
{gm_mod(lib().replace(chr(10) + "+", " "))}
VDD vdd 0 {vdd} ac 1
IB2 vdd igm 50u
XGM lnap lnan igm gmp gmn vdd 0 rf_gm
VGMT gm_t 0 0.785
VLP lnap 0 1.9724
VLN lnan 0 1.8030
RGMTP gmp gm_t 200
RGMTN gmn gm_t 200
EDX vdx 0 gmp gmn 1
.control
ac dec 10 1e4 1e9
foreach f 1e5 1e6 4e6 1e7 3e7 1e8
  meas ac cm$f find vm(gmp) at=$f
  meas ac df$f find vm(vdx) at=$f
  meas ac ci$f find vm(xgm.vcm_o) at=$f
end
.endc
.end
"""
    o = ng(deck, tag, 3000); fs = ("1e5", "1e6", "4e6", "1e7", "3e7", "1e8")
    def gg(k): m = re.findall(r"^%s\s*=\s*([-+0-9.eE]+)" % re.escape(k), o, re.M); return float(m[-1]) if m else float("nan")
    print(f"{c:6s} {lab} (mismatch seed {SEED}): VDD ripple -> Gm output, dB (common mode / differential / internal common mode vcm_o)")
    print("   " + "  ".join(f"{float(f)/1e6:g} MHz {20*np.log10(gg('cm'+f)):.1f} / {20*np.log10(gg('df'+f)):.1f} / {20*np.log10(gg('ci'+f)):.1f}" for f in fs))
    for x in (tag + ".spice", tag + ".log"): os.remove(os.path.join(HERE, x))
elif mode == "ramp":   # slow supply ramp (RAMPU us, default 50) with the bias current following the supply; rf_gm alone
    RU = float(E.get("RAMPU", "50")); tag = f"s21_{c}_ramp{RU:g}{sfx}"; out = os.path.join(HERE, tag + ".txt")
    deck = f"""* {tag}
{i}
{gm_mod(lib().replace(chr(10) + "+", " "))}
VDD vdd 0 pwl(0 0 {RU}u {vdd})
IB2 vdd igm pwl(0 0 {RU*0.3}u 0 {RU}u 50u)
VLP lnap 0 pwl(0 0 {RU}u 1.9724)
VLN lnan 0 pwl(0 0 {RU}u 1.8030)
XGM lnap lnan igm gmp gmn vdd 0 rf_gm
VGMT gm_t 0 pwl(0 0 {RU}u 0.785)
RGMTP gmp gm_t 200
RGMTN gmn gm_t 200
.options reltol=1e-3 rshunt=1e12
.control
set num_threads=1
tran 1n {RU*1.4}u
linearize v(xgm.vcm_o) v(xgm.vbp_gm) v(gmp)
wrdata {out} v(xgm.vcm_o) v(xgm.vbp_gm) v(gmp)
.endc
.end
"""
    ng(deck, tag, 100000); d = np.loadtxt(out); t = d[:, 0]; print(f"{tag} ({lab}): supply ramp {RU:g} us")
    for nm, k in (("vcm_o", 1), ("vbp_gm", 3), ("Gm output", 5)):
        x = d[:, k]; m1 = (t > RU*0.5e-6) & (t <= RU*1e-6); m2 = t > RU*1.2e-6
        dx = x[m1] - np.convolve(x, np.ones(201)/201, mode="same")[m1]
        print(f"  {nm}: during the ramp (second half) fast component p-p {np.ptp(dx[100:-100])*1e3:.3f} mV; after the ramp mean {x[m2].mean()*1e3:.2f} mV, p-p {np.ptp(x[m2])*1e3:.3f} mV")
    os.remove(out)
