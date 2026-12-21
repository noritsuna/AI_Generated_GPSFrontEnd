"""Dump what power_mesh needs of the routed top macro (rails, obstacles, spines, block outlines) to layout/mesh_inputs.pkl,
so that mesh variants can be tried on the GDS (mesh_try.py) without routing the macro again.
usage: CORE_H=1585000 SIDE=7000 python3 mesh_inputs.py"""
import os, sys, pickle, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("REUSE", "bias_gen,vco_ring4,pll_core,divbuf,lna_nc,mixer_iq,if_iq,adc2b,inv_lo2,afc_dac,rc_cal,vc_win,decap")
import auto, build, power_mesh, module
TOP = "gnss_afe_analog"; t = time.time()
auto.FLOOR_CHAN[TOP] = [module.CHAN] * len(auto.FLOOR[TOP]); auto.FLOOR_GAP[TOP] = [4000] * len(auto.FLOOR[TOP]); auto.FLOOR_SIDE[TOP] = int(os.environ.get("SIDE", "12600"))
auto.ROUTE_OPTS[TOP] = dict(log=print, patience=5, max_exp=3000000, hweight=2.5)
m = auto.build(TOP); assert m.route_ok
d = dict(rails=power_mesh.rails(m), m5=[r for l, r in m.flat(["metal5"])], mim=[r for l, r in m.flat(["mimcap"])], spines=list(m.spines),
         bbox=m.bbox(), outline=m.outline, uses=[(c.name, i, x, y, o, c.bbox()) for c, i, x, y, o in m.uses])
pickle.dump(d, open(os.path.join(build.OUT, "..", "mesh_inputs.pkl"), "wb"))
print("done %.0f s: %d rails, %d M5, %d MIM, outline %s" % (time.time() - t, len(d["rails"]), len(d["m5"]), len(d["mim"]), m.outline))
