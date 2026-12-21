#!/usr/bin/env python3
"""Fast ngspice parameter optimization for all rev5b schematic upgrades (latest PDK 18519922)."""
import os, re, math, subprocess, pathlib

MODELS_DIR = os.path.expanduser("~/pdk/gf180mcuD/libs.tech/ngspice")
NETLIST = "/home/noritsuna/GPS/rev5_hybrid_r5b/layout/mag/gnss_afe_analog_r5.ref.spice"
OUT = pathlib.Path("/home/noritsuna/GPS/rev5_hybrid_r5b/sim/tune")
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
    if len(pts) < 5: return None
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

# 1. RF_GM: sweep RM_P/N length (10u, 15u, 18u, 22u, 25u) at TT -40C, TT 27C, SS 85C, FF -40C
print("=== 1. RF_GM RM_P/N SWEEP ===")
rfgm_base = get_sub("rf_gm")
for rlen in ("10u", "15u", "18u", "22u", "25u"):
    sub = rfgm_base.replace("r_length=10u", f"r_length={rlen}")
    sub = sub.replace("XMCM1 cmoa vcm_o cmt VSS", "XMCM1 cmoa vcm_inj cmt VSS")
    sub = sub.replace(".ends", "L_BRK vcm_o vcm_inj 1g\nC_BRK vcm_inj vac_in 1g\nVAC vac_in 0 dc 0 ac 1\n.ends")
    row = f"  RM={rlen:3s}:"
    for tag, mos, pas, T, vdd in [("tt27","typical","typical",27,3.3),("ttm40","typical","typical",-40,3.3),("ss85","ss","ss",85,3.135),("ffm40","ff","ff",-40,3.465)]:
        o = run(f"rfgm_{rlen}_{tag}", f"""* rfgm {rlen} {tag}
{hdr(mos, pas, T)}
{sub}
VDD vdd 0 {vdd}\nVSS vss 0 0\nIB vdd iref 47u\nVIP inp 0 2.0\nVIN inn 0 2.0\nRLP op 0 200\nRLN on 0 200
XDUT inp inn iref op on vdd vss rf_gm
.control
set num_threads=1
set width=250
ac dec 25 1k 1g
echo "===AC==="
print v(xdut.vcm_o)
quit
.endc
.end
""")
        a0, ug, pm, gm = parse_ac(o)
        row += f"  {tag}:PM={pm:4.1f}°/GM={gm if gm else 0:4.1f}dB"
    print(row)

# 2. SA_COMP_R5 with 2x inv_dig non-inverting buffers before NAND2 SR latch: check hysteresis & 3.63V stress!
print("\n=== 2. SA_COMP_R5 BUFFERED HYSTERESIS & 3.63V STRESS ===")
inv_sub = get_sub("inv_dig")
nand_sub = get_sub("nand2")
sa_sub = get_sub("sa_comp_r5").replace(
    "XS1 on QB Q VDD VSS nand2",
    "XBN1 on on1 VDD VSS inv_dig\nXBN2 on1 on2 VDD VSS inv_dig\nXBP1 op op1 VDD VSS inv_dig\nXBP2 op1 op2 VDD VSS inv_dig\nXS1 on2 QB Q VDD VSS nand2"
).replace("XS2 op Q QB VDD VSS nand2", "XS2 op2 Q QB VDD VSS nand2")
adc_sub = get_sub("adc2b_r5")
for v1, v2 in [(-0.2, +0.002), (-0.2, +0.005), (+0.2, -0.002), (+0.2, -0.005)]:
    o = run(f"sa_hyst_{int(v1*1e3)}_{int(v2*1e3)}", f"""* SA hyst
{hdr("typical","typical",27)}
{inv_sub}\n{nand_sub}\n{sa_sub}\n{adc_sub}
VDD vdd 0 3.3\nVSS vss 0 0\nIB vdd iref 47u
VCLK clk 0 pulse(0 3.3 5n 0.2n 0.2n 30n 61.095n)
VCM vcm 0 2.15
VDIF vdif 0 pwl(0 0 1n {v1} 45n {v1} 46n {v2} 120n {v2})
EP inp vcm vdif 0 0.5\nEN inn vcm vdif 0 -0.5
CL1 sign 0 20f\nCL2 mag 0 20f
XADC inp inn clk iref sign mag vdd vss adc2b_r5
.control
set num_threads=1
tran 0.1n 100n
meas tran s1 find v(sign) at=30n
meas tran s2 find v(sign) at=90n
quit
.endc
.end
""")
    s1 = float(re.search(r"s1\s*=\s*([-+0-9.eE]+)", o).group(1))
    s2 = float(re.search(r"s2\s*=\s*([-+0-9.eE]+)", o).group(1))
    print(f"  {v1*1e3:+5.0f}mV (SIGN={1 if s1>1.65 else 0}) -> {v2*1e3:+5.1f}mV : SIGN={1 if s2>1.65 else 0} ({s2:.2f}V)")

# Stress check at FF -40C 3.63V
o = run("sa_stress", f"""* SA stress FF 3.63V
{hdr("ff","ff",-40)}
{inv_sub}\n{nand_sub}\n{sa_sub}\n{adc_sub}
VDD vdd 0 3.63\nVSS vss 0 0\nIB vdd iref 55u
VCLK clk 0 pulse(0 3.63 5n 0.1n 0.1n 30n 61.095n)
VCM vcm 0 2.2
VDIF vdif 0 pwl(0 -0.25 45n -0.25 46n 0.25 120n 0.25)
EP inp vcm vdif 0 0.5\nEN inn vcm vdif 0 -0.5
CL1 sign 0 20f\nCL2 mag 0 20f
XADC inp inn clk iref sign mag vdd vss adc2b_r5
.control
set num_threads=1
tran 0.05n 100n
meas tran vmax_op max v(xadc.xcs.op)
meas tran vmax_on max v(xadc.xcs.on)
meas tran vmax_op1 max v(xadc.xcs.op1)
meas tran vmax_on1 max v(xadc.xcs.on1)
meas tran vmax_op2 max v(xadc.xcs.op2)
meas tran vmax_on2 max v(xadc.xcs.on2)
meas tran vmax_q max v(sign)
quit
.endc
.end
""")
print("  FF -40C 3.63V peak nodes:", ", ".join(f"{m.group(1)}={float(m.group(2)):.3f}V" for m in re.finditer(r"(vmax_\w+)\s*=\s*([-+0-9.eE]+)", o)))

# 3. BGR_BIAS: widen PMOS 32u->64u (nf=8), tune R1 (6.1u/6.2u) and MP_CB (4u/5u)
print("\n=== 3. BGR_BIAS TEMPCO & SATURATION MARGIN TUNING ===")
bgr_base = get_sub("bgr_bias")
for r1_l in ("6.0u", "6.15u", "6.25u"):
    sub = bgr_base
    # Widen all W=32u L=2u nf=4 PMOS mirrors to W=64u L=2u nf=8, MP_MON 16u->32u nf=4, MP_CB 2.5u->4.5u
    sub = sub.replace("pfet_03v3 L=2u W=32u nf=4", "pfet_03v3 L=2u W=64u nf=8")
    sub = sub.replace("XMP_MON nb_mon pb_bg VDD VDD pfet_03v3 L=2u W=16u nf=2", "XMP_MON nb_mon pb_bg VDD VDD pfet_03v3 L=2u W=32u nf=4")
    sub = sub.replace("XMP_CB pbc_bg pbc_bg VDD VDD pfet_03v3 L=2u W=2.5u nf=1", "XMP_CB pbc_bg pbc_bg VDD VDD pfet_03v3 L=2u W=4.5u nf=1")
    sub = sub.replace("r_length=5.8u", f"r_length={r1_l}")
    vbgs = []
    for T in (-40, 0, 27, 85, 125):
        o = run(f"bgr_{r1_l}_{T}", f"""* bgr {r1_l} {T}
{hdr("typical","typical",T)}
{sub}
VDD vdd 0 3.3\nVSS vss 0 0
V1 i1 0 1\nV2 i2 0 1\nV3 i3 0 1\nV4 i4 0 1\nV5 i5 0 1\nV6 i6 0 1\nV7 i7 0 1\nV8 i8 0 1
XBGR i1 i2 i3 i4 i5 i6 i7 i8 vcm vbg vdd vss bgr_bias
.control
set num_threads=1
op
print v(vbg) v(vcm) @m.xbgr.xmpd_0.m0[id] @m.xbgr.xmpd_0.m0[vds] @m.xbgr.xmpd_0.m0[vdsat]
quit
.endc
.end
""")
        vb = float(re.search(r"v\(vbg\)\s*=\s*([-+0-9.eE]+)", o).group(1))
        vbgs.append(vb)
        if T == 27:
            i0 = abs(float(re.search(r"\[id\]\s*=\s*([-+0-9.eE]+)", o).group(1)))*1e6
            vds = abs(float(re.search(r"\[vds\]\s*=\s*([-+0-9.eE]+)", o).group(1)))
            vdsat = abs(float(re.search(r"\[vdsat\]\s*=\s*([-+0-9.eE]+)", o).group(1)))
    tc = (max(vbgs)-min(vbgs))/(vbgs[2]*165)*1e6
    print(f"  R1={r1_l:5s}: Vbg(-40/27/125)={vbgs[0]:.4f}/{vbgs[2]:.4f}/{vbgs[4]:.4f}V  TC={tc:4.1f}ppm/C  Id={i0:.1f}uA  MPD margin={(vds-vdsat)*1e3:+.1f}mV (Vds={vds:.3f},Vdsat={vdsat:.3f})")

# 4. VGA_R5 L=0.5u sizing check (compare L=0.28u W=40u vs L=0.5u W=60u/64u/72u)
print("\n=== 4. VGA_R5 L=0.5u GAIN STEPS CHECK ===")
vga_base = get_sub("vga_r5")
for lbl, wl in [("OLD 40u/0.28u", "L=0.28u W=40u nf=8"), ("NEW 64u/0.5u", "L=0.5u W=64u nf=8"), ("NEW 72u/0.5u", "L=0.5u W=72u nf=12")]:
    sub = vga_base.replace("L=0.28u W=40u nf=8", wl)
    gs = []
    for ga, gb in ((0,0),(3.3,0),(0,3.3),(3.3,3.3)):
        o = run(f"vga_{lbl[:3]}_{int(ga)}_{int(gb)}", f"""* vga
{hdr("typical","typical",27)}
{sub}
VDD vdd 0 3.3\nVSS vss 0 0
IB vdd nb 47u
XMN nb nb vss vss nfet_03v3 L=2u W=16u nf=2
XMT pbv nb vss vss nfet_03v3 L=2u W=16u nf=2
XMP pbv pbv vdd vdd pfet_03v3 L=0.56u W=12u nf=2
VIP ip pbv dc 0 ac 0.5\nVIN in pbv dc 0 ac -0.5
VGA ga 0 {ga}\nVGB gb 0 {gb}
CL1 op 0 200f\nCL2 on 0 200f
XV ip in ga gb nb pbv op on vdd vss vga_r5
.control
set num_threads=1
ac dec 10 100k 500meg
meas ac g4m find vdb(op,on) at=4.092meg
meas ac bw when vdb(op,on)=g4m-3 fall=1
quit
.endc
.end
""")
        g4 = float(re.search(r"g4m\s*=\s*([-+0-9.eE]+)", o).group(1))
        mb = re.search(r"bw\s*=\s*([-+0-9.eE]+)", o)
        bw = float(mb.group(1))/1e6 if mb else -1
        gs.append(f"{g4:4.1f}dB({bw:4.0f}M)")
    print(f"  {lbl:15s}: " + " | ".join(gs))
