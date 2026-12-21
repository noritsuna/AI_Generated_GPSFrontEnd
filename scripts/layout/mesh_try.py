"""Try power_mesh2.plan() on the existing macro GDS without routing it again: the top-level M5 / via4 (the old mesh) are
replaced by the planned shapes (inputs: layout/mesh_inputs.pkl from mesh_inputs.py).  For ir_drop.py only (no DRC / LVS).
usage: mesh_try.py [out.gds]"""
import os, sys, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import klayout.db as db
import power_mesh2
PROJ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
d = pickle.load(open(os.path.join(PROJ, "layout", "mesh_inputs.pkl"), "rb"))
p = power_mesh2.plan(d)
ly = db.Layout(); ly.read(os.path.join(PROJ, "layout", "gds", "gnss_afe_analog.gds")); top = ly.top_cell()
dx, dy = -d["outline"][0], -d["outline"][1]
L = {k: ly.find_layer(*v) for k, v in (("m4", (46, 0)), ("v4", (41, 0)), ("m5", (81, 0)), ("lab", (81, 10)))}
for k in ("v4", "m5", "lab"):
    top.shapes(L[k]).clear()
box = lambda r: db.DBox((r[0] + dx) / 1e3, (r[1] + dy) / 1e3, (r[2] + dx) / 1e3, (r[3] + dy) / 1e3)
for net, r in p["m5"]:
    top.shapes(L["m5"]).insert(box(r))
for r in p["m4"]:
    top.shapes(L["m4"]).insert(box(r))
for r in p["v4"]:                      # via4 arrays as magic draws them: 0.26 um cuts, 0.26 um apart
    b = box(r); nx = max(1, int((b.width() + 0.26) / 0.52)); ny = max(1, int((b.height() + 0.26) / 0.52))
    x0 = b.left + (b.width() - (nx * 0.52 - 0.26)) / 2; y0 = b.bottom + (b.height() - (ny * 0.52 - 0.26)) / 2
    for i in range(nx):
        for j in range(ny):
            top.shapes(L["v4"]).insert(db.DBox(x0 + i * 0.52, y0 + j * 0.52, x0 + i * 0.52 + 0.26, y0 + j * 0.52 + 0.26))
for k, L2 in (("m2", (36, 0)), ("m3", (42, 0)), ("v2", (38, 0)), ("v3", (40, 0))):      # entry stacks (vias as one box: enough for ir_drop.py)
    for r in p[k]:
        top.shapes(ly.find_layer(*L2)).insert(box(r))
for net, r in p["pins"]:
    b = box(r); top.shapes(L["lab"]).insert(db.DText({"VDD": "VDDA"}.get(net, net), db.DTrans(db.DVector(b.center().x, b.center().y))))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PROJ, "layout", "mesh_try.gds")
ly.write(out)
a = {}
for net, r in p["m5"]:
    a[net] = a.get(net, 0) + (r[2] - r[0]) * (r[3] - r[1]) / 1e6
print("M5 area um2:", {k: round(v) for k, v in a.items()}, "->", out)
