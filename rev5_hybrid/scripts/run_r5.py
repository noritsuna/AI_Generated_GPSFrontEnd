"""Netlist rev.5 xschem cells/testbenches and run ngspice across 5 PVT corners (TT/SS/FF/SF/FS)."""
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XS = os.path.join(ROOT, "xschem")
NET = os.path.join(ROOT, "sim", "netlist")
SIM = os.path.join(ROOT, "sim")
PDK_ROOT = os.environ.setdefault("PDK_ROOT", os.path.expanduser("~/pdk"))
PDK = os.environ.setdefault("PDK", "gf180mcuD")
MODELS_DIR = os.path.join(PDK_ROOT, PDK, "libs.tech", "ngspice")

# 5-corner PVT table: (mos_lib, passive_lib, temp_C, vdd_V)
CORNERS = {
    "tt": ("typical", "typical", 27, 3.300),
    "ss": ("ss", "ss", 85, 3.135),
    "ff": ("ff", "ff", -20, 3.465),
    "sf": ("sf", "typical", 27, 3.300),
    "fs": ("fs", "typical", 27, 3.300),
}


def netlist(cell):
    os.makedirs(NET, exist_ok=True)
    env = os.environ.copy()
    env["PDK_ROOT"] = PDK_ROOT
    env["PDK"] = PDK
    subprocess.run(
        ["xschem", "-n", "-s", "-q", "-x", "--rcfile", os.path.join(XS, "xschemrc"),
         "-o", NET, os.path.join(XS, cell + ".sch")],
        cwd=XS, env=env, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    return os.path.join(NET, cell + ".spice")


def model_inc(corner="tt", mismatch=False, seed=0):
    mos, pas, temp, vdd = CORNERS[corner]
    lines = [
        f".include {MODELS_DIR}/design.ngspice",
        f".lib {MODELS_DIR}/sm141064.ngspice {mos}",
        f".lib {MODELS_DIR}/sm141064.ngspice bjt_{pas}",
        f".lib {MODELS_DIR}/sm141064.ngspice diode_{pas}",
        f".lib {MODELS_DIR}/sm141064.ngspice res_{pas}",
        f".lib {MODELS_DIR}/sm141064.ngspice mimcap_{pas}",
        f".temp {temp}",
    ]
    if mismatch:
        lines.append(".param sw_stat_mismatch=1")
        if seed:
            lines.append(f".option seed={seed}")
    return "\n".join(lines), vdd


def subckt_lib(top_cell="gnss_afe_analog_r5"):
    """Extract all .subckt definitions by netlisting top_cell and stripping top-level fluff."""
    p = netlist(top_cell)
    txt = open(p).read()
    # Keep from first .subckt onwards (or wrap top_cell as subckt too)
    # xschem -s emits top_cell's body at top level followed by .subckt blocks; wrap top_cell!
    lines = txt.splitlines()
    sub_idx = next((i for i, l in enumerate(lines) if l.lower().startswith(".subckt ")), len(lines))
    top_body = [l for l in lines[:sub_idx] if l.strip() and not l.startswith("**") and not l.lower().startswith(".end")]
    subs = [l for l in lines[sub_idx:] if not l.lower().startswith(".end") or l.lower().startswith(".ends")]
    # Get pin order of top_cell from its .sym
    sym = open(os.path.join(XS, top_cell + ".sym")).read()
    pins = re.findall(r"^B 5 .*?name=(\S+)", sym, re.M)
    out = [f".subckt {top_cell} " + " ".join(pins)] + top_body + [".ends", ""] + subs
    return "\n".join(out)


def ngspice(deck_text, tag, timeout=1200):
    os.makedirs(NET, exist_ok=True)
    p = os.path.join(NET, f"{tag}.spice")
    open(p, "w").write(deck_text)
    r = subprocess.run(["ngspice", "-b", p], cwd=SIM, capture_output=True, text=True, timeout=timeout)
    out = (r.stdout + r.stderr).replace("\r", "\n")
    return "\n".join(l for l in out.splitlines() if "Reference value" not in l)
