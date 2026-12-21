#!/usr/bin/env python3
"""Part 2 of fast parameter tuning: RF_GM RM<10u, BGR MP_CB=2.0..2.5u, VGA L=0.5u, LNA unit-R2, TIA L=1u, CBPF vcm=50/88."""
import os, re, math, subprocess, pathlib

MODELS_DIR = os.path.expanduser("~/pdk/gf180mcuD/libs.tech/ngspice")
NETLIST = "/home/noritsuna/GPS/rev5_hybrid_r5b/layout/mag/gnss_afe_analog_r5.ref.spice"
OUT = pathlib.Path("/home/noritsuna/GPS/rev5_hybrid_r5b/sim/tune2")
OUT.mkdir(parents=True, exist_ok=True)
REF = pathlib.Path(NETLIST).read_text()

def get_sub(name):
    return re.search(rf"(^\.subckt {name}\b.*?^\.ends)", REF, re.M | re.S).group(1)

def hdr(mos="typical", pas="typical", temp=27):
    return f""".include {MODELS_DIR}/design.ngspice
.lib {MODELS_DIR}/sm141064.ngspice {mos}
.lib {MODELS_DIR}/sm141064.ngspice bjt_{pas}
.lib {MODELS_DIR}/sm141064.ngspice diode_{pas}
.lib {MODELS_DIR}/sm141064.ngspice res_{pas}
.lib {MODELS_DIR}/sm141064.ngspice mimcap_{pas}
.temp {temp}
.option gmin=1e-12 reltol=1e-4
"""

def run(name, deck):
    sp = OUT / f"{name}.spice"
    sp.write_text(deck)
    r = subprocess.run(["ngspice", "-b", str(sp)], capture_output=True, text=True, timeout=30)
    return r.stdout + r.stderr

def parse_ac(txt):
    pts, on = [], False
    for ln in txt.splitlines():
        if "===AC===" in ln: on = True; continue
        if not on: continue
        t = ln.split()
        if len(t)>=4 and t[0].isdigit():
            try: pts.append((float(t[1]), complex(float(t[2].rstrip(",")), float(t[3].rstrip(",")))))
            except: pass
    if len(pts) < 5: return 0, 0, None, None
    s = -1.0 if pts[0][1].real < 0 else 1.0
    mags = [20*math.log10(max(abs(s*z),1e-30)) for _, z in pts]
    phs = [math.degrees(math.atan2((s*pts[0][1]).imag, (s*pts[0][1]).real))]
    for _, z in pts[1:]:
        a = math.degrees(math.atan2((s*z).imag, (s*z).real))
        while a - phs[-1] > 180: a -= 360
        while a - phs[-1] < -180: a += 360
        phs.append(a)
    pm = gm = ugbw = None
    for i in range(len(pts)-1):
        if mags[i] >= 0 and mags[i+1] < 0:
            t = -mags[i]/(mags[i+1]-mags[i])
            ugbw = pts[i][0]*((pts[i+1][0]/pts[i][0])**t)
            pm = 180 + phs[i] + t*(phs[i+1]-phs[i]); break
    for i in range(len(pts)-1):
        if phs[i] >= -180 and phs[i+1] < -180:
            t = (-180-phs[i])/(phs[i+1]-phs[i])
            gm = -(mags[i] + t*(mags[i+1]-mags[i])); break
    return mags[0], ugbw/1e6 if ugbw else 0, pm, gm

# 1. RF_GM RM < 10u sweep
print("=== 1. RF_GM RM_P/N SWEEP (< 10u) ===")
rfgm_base = get_sub("rf_gm")
for lbl, rw, rl in [("10k(1u/10u)","1u","10u"), ("5k(1u/5u)","1u","5u"), ("3k(1u/3u)","1u","3u"), ("2k(1u/2u)","1u","2u"), ("1k(2u/2u)","2u","2u")]:
    sub = rfgm_base.replace("r_width=1u r_length=10u", f"r_width={rw} r_length={rl}")
    sub = sub.replace("XMCM1 cmoa vcm_o cmt VSS", "XMCM1 cmoa vcm_inj cmt VSS")
    sub = sub.replace(".ends", "L_BRK vcm_o vcm_inj 1g\nC_BRK vcm_inj vac_in 1g\nVAC vac_in 0 dc 0 ac 1\n.ends")
    row = f"  RM={lbl:12s}:"
    for tag, mos, pas, T, vdd in [("tt27","typical","typical",27,3.3),("ttm40","typical","typical",-40,3.3),("ss85","ss","ss",85,3.135),("ffm40","ff","ff",-40,3.465)]:
        o = run(f"rfgm_{rw}_{rl}_{tag}", f"""* rfgm
{hdr(mos, pas, T)}
{sub}
VDD vdd 0 {vdd}\nVSS vss 0 0\nIB vdd iref 47u\nVIP inp 0 2.0\nVIN inn 0 2.0\nRLP op 0 200\nRLN on 0 200
XDUT inp inn iref op on vdd vss rf_gm
.control
set num_threads=1\nset width=250\nac dec 25 1k 1g\necho "===AC==="\nprint v(xdut.vcm_o)\nquit\n.endc\n.end
""")
        a0, ug, pm, gm = parse_ac(o)
        row += f"  {tag}:PM={pm if pm else 0:4.1f}°/GM={gm if gm else 0:4.1f}dB"
    print(row)

# 2. BGR_BIAS with W=64u nf=8, MP_CB=2.5u or 2.0u, R1=6.1u, RVBG=52.2u, RVCM=34.2u
print("\n=== 2. BGR_BIAS W=64u + MP_CB=2.5u/2.0u + R1=6.1u ===")
bgr_base = get_sub("bgr_bias")
for wcb in ("2.5u", "2.0u"):
    sub = bgr_base
    sub = sub.replace("pfet_03v3 L=2u W=32u nf=4", "pfet_03v3 L=2u W=64u nf=8")
    sub = sub.replace("XMP_MON nb_mon pb_bg VDD VDD pfet_03v3 L=2u W=16u nf=2", "XMP_MON nb_mon pb_bg VDD VDD pfet_03v3 L=2u W=32u nf=4")
    sub = sub.replace("XMP_CB pbc_bg pbc_bg VDD VDD pfet_03v3 L=2u W=2.5u nf=1", f"XMP_CB pbc_bg pbc_bg VDD VDD pfet_03v3 L=2u W={wcb} nf=1")
    sub = sub.replace("r_length=5.8u", "r_length=6.1u").replace("r_length=51u", "r_length=52.6u").replace("r_length=33.4u", "r_length=34.5u")
    for tag, mos, pas, T, vdd in [("tt27","typical","typical",27,3.3),("ttm40","typical","typical",-40,3.3),("ss85","ss","ss",85,3.135),("ffm40","ff","ff",-40,3.465)]:
        o = run(f"bgr_{wcb}_{tag}", f"""* bgr
{hdr(mos, pas, T)}
{sub}
VDD vdd 0 {vdd}\nVSS vss 0 0
V1 i1 0 1\nV2 i2 0 1\nV3 i3 0 1\nV4 i4 0 1\nV5 i5 0 1\nV6 i6 0 1\nV7 i7 0 1\nV8 i8 0 1
XBGR i1 i2 i3 i4 i5 i6 i7 i8 vcm vbg vdd vss bgr_bias
.control
set num_threads=1\nop
print v(vbg) v(vcm) @m.xbgr.xmpd_0.m0[id] @m.xbgr.xmpd_0.m0[vds] @m.xbgr.xmpd_0.m0[vdsat] @m.xbgr.xmpdc_0.m0[vds] @m.xbgr.xmpdc_0.m0[vdsat]
quit\n.endc\n.end
""")
        vb = float(re.search(r"v\(vbg\)\s*=\s*([-+0-9.eE]+)", o).group(1))
        vc = float(re.search(r"v\(vcm\)\s*=\s*([-+0-9.eE]+)", o).group(1))
        id0 = abs(float(re.search(r"xmpd_0\.m0\[id\]\s*=\s*([-+0-9.eE]+)", o).group(1)))*1e6
        vds0 = abs(float(re.search(r"xmpd_0\.m0\[vds\]\s*=\s*([-+0-9.eE]+)", o).group(1)))
        vdsat0 = abs(float(re.search(r"xmpd_0\.m0\[vdsat\]\s*=\s*([-+0-9.eE]+)", o).group(1)))
        vdsc = abs(float(re.search(r"xmpdc_0\.m0\[vds\]\s*=\s*([-+0-9.eE]+)", o).group(1)))
        vdsatc = abs(float(re.search(r"xmpdc_0\.m0\[vdsat\]\s*=\s*([-+0-9.eE]+)", o).group(1)))
        print(f"  MP_CB={wcb} {tag:5s}: Vbg={vb:.4f}V Vcm={vc:.4f}V Id={id0:.1f}uA  MPD_mgn={(vds0-vdsat0)*1e3:+6.1f}mV  MPDC_mgn={(vdsc-vdsatc)*1e3:+6.1f}mV")

# 3. VGA_R5 L=0.5u gain & BW
print("\n=== 3. VGA_R5 L=0.5u GAIN STEPS & BW ===")
vga_base = get_sub("vga_r5")
for lbl, wl in [("OLD 40u/0.28u", "L=0.28u W=40u nf=8"), ("NEW 64u/0.5u", "L=0.5u W=64u nf=8"), ("NEW 72u/0.5u", "L=0.5u W=72u nf=12"), ("NEW 80u/0.5u", "L=0.5u W=80u nf=16")]:
    sub = vga_base.replace("L=0.28u W=40u nf=8", wl)
    gs = []
    for ga, gb in ((0,0),(3.3,0),(0,3.3),(3.3,3.3)):
        o = run(f"vga2_{lbl[:3]}_{wl[8:10]}_{int(ga)}_{int(gb)}", f"""* vga
{hdr("typical","typical",27)}
{sub}
VDD vdd 0 3.3\nVSS vss 0 0\nIB vdd nb 47u
XMN nb nb vss vss nfet_03v3 L=2u W=16u nf=2
XMT pbv nb vss vss nfet_03v3 L=2u W=16u nf=2
XMP pbv pbv vdd vdd pfet_03v3 L=0.56u W=12u nf=2
VIP ip pbv dc 0 ac 0.5\nVIN in pbv dc 0 ac -0.5
VGA ga 0 {ga}\nVGB gb 0 {gb}\nCL1 op 0 200f\nCL2 on 0 200f
XV ip in ga gb nb pbv op on vdd vss vga_r5
.control
set num_threads=1
ac dec 20 100k 500meg
let gdb = db(v(op)-v(on))
meas ac g4m find gdb at=4.092meg
meas ac bw when gdb=g4m-3 fall=1
quit\n.endc\n.end
""")
        g4 = float(re.search(r"g4m\s*=\s*([-+0-9.eE]+)", o).group(1))
        mb = re.search(r"bw\s*=\s*([-+0-9.eE]+)", o)
        bw = float(mb.group(1))/1e6 if mb else 500
        gs.append(f"{g4:4.1f}dB({bw:3.0f}M)")
    print(f"  {lbl:15s}: " + " | ".join(gs))

# 4. LNA_NC_R5 unit-resistor R2 (32x 2u/4.63u) + M2R 10u/nf=2 + M1R 10u/nf=2 + MP1 m=5 + RSR 1u/3.6u
print("\n=== 4. LNA_NC_R5 UNIT-RESISTOR & FINGER-MATCHED REPLICA ===")
lna_new = get_sub("lna_nc_r5")
lna_new = lna_new.replace("XR2 on_i VDD VSS ppolyf_u_1k r_width=30u r_length=2.17u", "XR2 on_i VDD VSS ppolyf_u_1k r_width=2u r_length=4.63u m=32")
lna_new = lna_new.replace("XRR d2r VDD VSS ppolyf_u_1k r_width=1.5u r_length=4.34u", "XRR d2r VDD VSS ppolyf_u_1k r_width=2u r_length=4.63u")
lna_new = lna_new.replace("XRF rr VDD VSS ppolyf_u_1k r_width=1.5u r_length=4.34u", "XRF rr VDD VSS ppolyf_u_1k r_width=2u r_length=4.63u")
lna_new = lna_new.replace("XM2R d2r vb2 VSS VSS nfet_03v3 L=0.28u W=8u nf=2   m=1", "XM2R d2r vb2 VSS VSS nfet_03v3 L=0.28u W=10u nf=2   m=1")
lna_new = lna_new.replace("XMNR rr IREF VSS VSS nfet_03v3 L=2u W=104u nf=13   m=1", "XMNR rr IREF VSS VSS nfet_03v3 L=2u W=128u nf=16   m=1")
lna_new = lna_new.replace("XMP1 vb1 pb VDD VDD pfet_03v3 L=2u W=32u nf=4   m=6", "XMP1 vb1 pb VDD VDD pfet_03v3 L=2u W=32u nf=4   m=5")
lna_new = lna_new.replace("XM1R vb1 vb1 s1r VSS nfet_03v3 L=0.28u W=12u nf=2   m=1", "XM1R vb1 vb1 s1r VSS nfet_03v3 L=0.28u W=10u nf=2   m=1")
lna_new = lna_new.replace("XRSR VSS s1r VSS ppolyf_u_1k r_width=1u r_length=3u", "XRSR VSS s1r VSS ppolyf_u_1k r_width=1u r_length=3.6u")
for tag, mos, pas, T, vdd in [("tt27","typical","typical",27,3.3),("ttm40","typical","typical",-40,3.3),("ss85","ss","ss",85,3.135),("ffm40","ff","ff",-40,3.465)]:
    o = run(f"lna_new_{tag}", f"""* lna new {tag}
{hdr(mos, pas, T)}
{lna_new}
VDD vdd 0 {vdd}\nVSS vss 0 0\nIB vdd iref 47u
VSIG src 0 dc 0 ac 1\nRSIG src n1 50\nCBLK n1 rfin 100p
RLP op 0 100k\nRLN on 0 100k\nCL1 op 0 200f\nCL2 on 0 200f
XLNA rfin iref op on vdd vss lna_nc_r5
.control
set num_threads=1\nop
print v(xlna.on_i) v(xlna.d2r) v(rfin) i(vdd)
ac lin 3 1.57542g 1.57542g
let s21 = db(v(op)-v(on)) - db(0.5)
let zin = v(rfin)/(-i(vsig))
let s11 = db((zin-50)/(zin+50))
print s21[0] s11[0]
noise v(op,on) vsig lin 3 1.57542g 1.57542g
setplot noise1
let nf = 20*log10(inoise_spectrum[0]/sqrt(4*1.380649e-23*(273.15+{T})*50))
print nf
quit\n.endc\n.end
""")
    oni = float(re.search(r"v\(xlna\.on_i\)\s*=\s*([-+0-9.eE]+)", o).group(1))
    d2r = float(re.search(r"v\(xlna\.d2r\)\s*=\s*([-+0-9.eE]+)", o).group(1))
    idd = -float(re.search(r"i\(vdd\)\s*=\s*([-+0-9.eE]+)", o).group(1))*1e3
    s21 = float(re.search(r"s21\[0\]\s*=\s*([-+0-9.eE]+)", o).group(1))
    s11 = float(re.search(r"s11\[0\]\s*=\s*([-+0-9.eE]+)", o).group(1))
    nf = float(re.search(r"nf\s*=\s*([-+0-9.eE]+)", o).group(1))
    print(f"  {tag:5s}: on_i-d2r={(oni-d2r)*1e3:+5.2f}mV  Idd={idd:5.2f}mA  Gain={s21:+5.1f}dB  S11={s11:+5.1f}dB  NF={nf:4.2f}dB")

# 5. CBPF vcm_gm = 50/88 VDD (RVH=38u, RVL=50u) saturation margin at SS 85C 3.0V & FF -40C
print("\n=== 5. CBPF VCM_GM=50/88 VDD (RVH=38u, RVL=50u) ===")
gmu = get_sub("gm_unit_r5")
for tag, mos, pas, T, vdd, vtn in [("ss_3v135","ss","ss",85,3.135,1.153),("ss_3v0","ss","ss",85,3.000,1.131),("ff_m40","ff","ff",-40,3.465,0.800)]:
    vcm = 50.0/88.0 * vdd
    o = run(f"gmu_{tag}", f"""* gmu {tag}
{hdr(mos, pas, T)}
{gmu}
VDD vdd 0 {vdd}\nVSS vss 0 0\nVVCM vcm 0 {vcm:.4f}\nVVTN vtn 0 {vtn}
XG vcm vcm vtn vcm op on vdd vss gm_unit_r5
.control
set num_threads=1\nop
print @m.xg.xmt1.m0[vds] @m.xg.xmt1.m0[vdsat] @m.xg.xmp1.m0[vds] @m.xg.xmp1.m0[vdsat]
quit\n.endc\n.end
""")
    nt_vds = abs(float(re.search(r"xmt1\.m0\[vds\]\s*=\s*([-+0-9.eE]+)", o).group(1)))
    nt_sat = abs(float(re.search(r"xmt1\.m0\[vdsat\]\s*=\s*([-+0-9.eE]+)", o).group(1)))
    pt_vds = abs(float(re.search(r"xmp1\.m0\[vds\]\s*=\s*([-+0-9.eE]+)", o).group(1)))
    pt_sat = abs(float(re.search(r"xmp1\.m0\[vdsat\]\s*=\s*([-+0-9.eE]+)", o).group(1)))
    print(f"  {tag:8s} (Vcm={vcm:.3f}V): MT1_mgn={(nt_vds-nt_sat)*1e3:+6.1f}mV  MP1_mgn={(pt_vds-pt_sat)*1e3:+6.1f}mV")
