"""LNA bias study (schematic): CS stage M2 mirrored from the replica M2R (both L = 0.28 um, no cascode).
now: replica diode-connected (VDS = VGS = 0.98 V, M2 has 2.36 V)
ls : replica diode-connected through a source follower (VDS = VGS + VGS(follower), close to the VDS of M2)
usage: lna_bias.py [nseed]"""
import os, re, sys, numpy as np
sys.path.insert(0, os.path.expanduser("~/GPS/rev5_hybrid/scripts/pex_claude"))
import pc
pc.HERE = os.path.dirname(os.path.abspath(__file__)); nseed = int(sys.argv[1]) if len(sys.argv) > 1 else 0
PAR = " ad='0.445u*W' as='0.445u*W' pd='2*(0.445u+W)' ps='2*(0.445u+W)' nrd='0.26u/W' nrs='0.26u/W' sa=0 sb=0 sd=0 m=1"
def lib(var):
    t = pc.lib().replace("\n+", " ")
    if var == "ls":
        m = re.search(r"^\.subckt lna_nc_r5 .*?^\.ends", t, re.M | re.S); b = m.group(0)
        b, k1 = re.subn(r"^XMP2 vb2 pb ", "XMP2 d2r pb ", b, flags=re.M)
        b, k2 = re.subn(r"^XM2R vb2 vb2 ", "XM2R d2r vb2 ", b, flags=re.M); assert k1 == 1 and k2 == 1
        add = ("XMF VDD d2r vb2 VSS nfet_03v3 L=0.5u W=2u nf=1" + PAR + "\n"
               "XMFS vb2 IREF VSS VSS nfet_03v3 L=2u W=4u nf=1" + PAR + "\n")
        t = t.replace(m.group(0), b.replace(".ends", add + ".ends"))
    if var == "rep":
        # replica with a scaled load resistor to VDD (VDS follows the VDS of M2), gate set by a loop (ideal amplifier here)
        m = re.search(r"^\.subckt lna_nc_r5 .*?^\.ends", t, re.M | re.S); b = m.group(0)
        b, k1 = re.subn(r"^XMP2 vb2 pb .*\n", "", b, flags=re.M)
        b, k2 = re.subn(r"^XM2R vb2 vb2 ", "XM2R d2r vb2 ", b, flags=re.M); assert k1 == 1 and k2 == 1
        add = ("XRR d2r VDD VSS ppolyf_u_1k r_width=1.5u r_length=4.34u\n"
               "XRF rr VDD VSS ppolyf_u_1k r_width=1.5u r_length=4.34u\n"
               "XMNR rr IREF VSS VSS nfet_03v3 L=2u W=104u nf=13" + PAR.replace("0.445u*W", "0.5u*W") + "\n"
               "EAMP vb2 VSS d2r rr 300\n")
        t = t.replace(m.group(0), b.replace(".ends", add + ".ends"))
    if var == "real":
        m = re.search(r"^\.subckt lna_nc_r5 .*?^\.ends", t, re.M | re.S); b = m.group(0)
        b, k1 = re.subn(r"^XMP2 vb2 pb .*\n", "", b, flags=re.M)
        b, k2 = re.subn(r"^XM2R vb2 vb2 ", "XM2R d2r vb2 ", b, flags=re.M); assert k1 == 1 and k2 == 1
        P2 = PAR.replace("0.445u*W", "0.5u*W")
        add = ("XRR d2r VDD VSS ppolyf_u_1k r_width=1.5u r_length=4.34u\n"
               "XRF rr VDD VSS ppolyf_u_1k r_width=1.5u r_length=4.34u\n"
               "XMNR rr IREF VSS VSS nfet_03v3 L=2u W=104u nf=13" + P2 + "\n"
               "XMOT ot IREF VSS VSS nfet_03v3 L=2u W=2u nf=1" + PAR + "\n"
               "XMOA o1 d2r ot VSS nfet_03v3 L=4u W=2u nf=1" + PAR + "\n"
               "XMOB o2x rr ot VSS nfet_03v3 L=4u W=2u nf=1" + PAR + "\n"
               "XMOP1 o1 o1 VDD VDD pfet_03v3 L=2u W=4u nf=1" + PAR + "\n"
               "XMOP2 o2x o1 VDD VDD pfet_03v3 L=2u W=4u nf=1" + PAR + "\n"
               "VLOOP o2 o2x dc 0 ac 1\n"
               "XCC o2x VSS cap_mim_2f0_m4m5_noshield c_width=45e-6 c_length=45e-6\n"
               "XMF VDD o2 vb2 VSS nfet_03v3 L=0.6u W=4u nf=1" + PAR + "\n"
               "XMFS vb2 IREF VSS VSS nfet_03v3 L=2u W=16u nf=2" + P2 + "\n")
        t = t.replace(m.group(0), b.replace(".ends", add + ".ends"))
    return t
def run(var, c, vdd=None, temp=None, extra="", seedline=""):
    i, v = pc.inc(c); v = vdd or v
    if temp is not None: i = re.sub(r"\.temp -?\d+", ".temp %d" % temp, i)
    deck = f"""* lna bias {var} {c}
{i.replace(".option klu", "")}
{seedline}
{lib(var)}
VDD vdd 0 {v}
IB vdd iref 47.2u
VRF rfin rfdc 0
CRF rfdc 0 1n
XLNA rfin iref op on vdd 0 lna_nc_r5
.control
set num_threads=2
op
print @m.xlna.xm2.m0[id] @m.xlna.xm1.m0[id] @m.xlna.xm2.m0[vds] @m.xlna.xm2r.m0[vds] @m.xlna.xm2r.m0[id] @m.xlna.xm2.m0[gm]
{extra}
.endc
.end
"""
    o = pc.ng(deck, "lnab_%s" % var, 600)
    g = lambda k: float(re.search(r"@m\.xlna\.%s\s*=\s*(\S+)" % re.escape(k), o).group(1))
    return g("xm2.m0[id]"), g("xm1.m0[id]"), g("xm2.m0[vds]"), g("xm2r.m0[vds]"), g("xm2r.m0[id]"), g("xm2.m0[gm]"), o
for var in ("real",):
    print("==", var)
    r = {v: run(var, "tt", v, 27) for v in (3.0, 3.3, 3.6)}
    a = r[3.3]
    print("  TT 27 C: I(M2) %.2f / %.2f / %.2f mA at 3.0 / 3.3 / 3.6 V -> %+.1f %%/V; VDS M2 %.2f V, replica %.2f V; ratio %.1f (size ratio 40); gm(M2) %.1f mS" % (
        r[3.0][0]*1e3, a[0]*1e3, r[3.6][0]*1e3, (r[3.6][0]-r[3.0][0])/a[0]/0.6*100, a[2], a[3], a[0]/a[4], a[5]*1e3))
    print("           I(M1) %.2f / %.2f / %.2f mA -> %+.1f %%/V" % (r[3.0][1]*1e3, a[1]*1e3, r[3.6][1]*1e3, (r[3.6][1]-r[3.0][1])/a[1]/0.6*100))
    for c, v, t in (("ss", 3.0, -40), ("ss", 3.0, 85), ("ss", 3.135, 85), ("ff", 3.465, -20), ("ff", 3.6, 85)):
        q = run(var, c, v, t); print("  %s %.3f V %4d C: I(M2) %.2f mA, VDS M2 %.2f / replica %.2f V, ratio %.1f" % (c, v, t, q[0]*1e3, q[2], q[3], q[0]/q[4]))
    for c, v, t in (("tt", 3.3, 27), ("ss", 3.0, -40), ("ss", 3.0, 125), ("ff", 3.6, -40), ("ff", 3.6, 125)):
        ex = "print v(xlna.o2) v(xlna.vb2) v(xlna.d2r) v(xlna.rr) v(xlna.ot)\nac dec 20 1k 1g\nlet lg=-v(xlna.o2x)/v(xlna.o2)\nmeas ac f0 when vdb(lg)=0\nmeas ac pm find vp(lg) when vdb(lg)=0\nmeas ac a0 find vdb(lg) at=1k\nmeas ac gmg find vdb(lg) when vp(lg)=-3.1\n"
        q = run(var, c, v, t, extra=ex); o = q[6]
        nv = dict(re.findall(r"^v\(xlna\.(\w+)\) = (\S+)", o, re.M))
        print("  %s %.1f V %4d C: o2 %.2f vb2 %.2f d2r %.2f rr %.2f tail %.2f V | loop gain %.1f dB, unity %.2f MHz, phase margin %.0f deg" % (
            c, v, t, *(float(nv[k]) for k in ("o2", "vb2", "d2r", "rr", "ot")), pc.g(o, "a0"), pc.g(o, "f0")/1e6, ((pc.g(o, "pm")*180/np.pi) % 360) - 180))
    if nseed:
        I = np.array([run(var, "tt", 3.3, 27, seedline=".param sw_stat_mismatch=1\n.option seed=%d" % s)[0] for s in range(1, nseed + 1)])*1e3
        print("  mismatch (%d runs): I(M2) mean %.2f mA, sigma %.2f mA (%.1f %%), min %.2f max %.2f" % (nseed, I.mean(), I.std(ddof=1), I.std(ddof=1)/I.mean()*100, I.min(), I.max()))
