"""Export the analog hard macro for the wafer.space chip: GDS (cell names prefixed),
LEF abstract and SPICE.  The VDD port is renamed VDDA (see chip/src/gnss_afe_analog.v)."""
import os, sys, re, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lvs
TOP = "gnss_afe_analog_r5"
MAG = os.path.join(lvs.PROJ, "layout", "mag")
OUT = os.path.join(lvs.PROJ, "layout")
PFX = "gnss_"

def export():
    for d in ("gds", "lef", "spice"):
        os.makedirs(os.path.join(OUT, d), exist_ok=True)
    # 1. top-level port rename VDD -> VDDA (labels only; nets below are unchanged)
    p = os.path.join(MAG, TOP + ".mag")
    t = open(p).read()
    t = re.sub(r"(flabel \S+ s [-\d ]+ 0 FreeSans 80 0 0 0 )VDD\n", r"\1VDDA\n", t)
    # supply ports: USE POWER / GROUND in the LEF
    t = re.sub(r"(0 0 0 VDDA\nport \d+ nsew )signal", r"\1power", t)
    t = re.sub(r"(0 0 0 VSS\nport \d+ nsew )signal", r"\1ground", t)
    t = re.sub(r"(0 0 0 VDDV\nport \d+ nsew )signal", r"\1power", t)
    open(os.path.join(MAG, TOP + "_x.mag"), "w").write(t.replace("\n", "\n", 1))
    os.replace(os.path.join(MAG, TOP + "_x.mag"), p)
    # 2. GDS + LEF + extracted SPICE with magic
    script = """
load %(top)s
select top cell
gds write %(out)s/gds/%(top)s_raw.gds
lef write %(out)s/lef/%(top)s.lef -hide
extract all
ext2spice lvs
ext2spice -o %(out)s/spice/%(top)s.spice
quit -noprompt
""" % dict(top=TOP, out=OUT)
    print(lvs.magic(script, MAG)[-800:])
    # 3. prefix every sub-cell name in the GDS (avoids clashes when merged into the chip)
    import klayout.db as db
    ly = db.Layout(); ly.read(os.path.join(OUT, "gds/%s_raw.gds" % TOP))
    for c in ly.each_cell():
        if c.name != TOP and not c.name.startswith(PFX):
            c.name = PFX + c.name
    # hires resistor cells: the RESISTOR marker (62/0) of side-by-side segments leaves 0.3 um gaps
    # (HRES.1: 0.4, "merge if the spacing is less than 0.4 um") and the SAB (49/0) of short
    # segments is under 2 um^2 (SB.13); close both per cell. The gaps lie over field oxide only,
    # the SAB length along each body (the resistance) is unchanged.
    lres, lsab = ly.layer(62, 0), ly.layer(49, 0)
    for c in ly.each_cell():
        if c.shapes(lres).is_empty():
            continue
        for li, d in ((lres, 0.2), (lsab, 0.3)):
            r = db.Region(c.shapes(li)); r.merge()
            g = int(round(d / ly.dbu))
            r2 = r.sized(g).sized(-g)
            c.shapes(li).clear(); c.shapes(li).insert(r2)
    # Foundry PNP 3x3 array (PP.5dii): Magic's psubdiff near nbase only extends Pplus (31/0) by 0.02 um
    # around the collector COMP (22/0) ring, whereas GF180MCU PP.5dii requires 0.16 um when Pplus-to-Nwell < 0.43 um.
    # Restore exact official pnp_05p00x05p00 collector Pplus enclosure (0.16 um beyond COMP, clipped outside Nwell 21/0).
    lpp, lcp, lnw = ly.layer(31, 0), ly.layer(22, 0), ly.layer(21, 0)
    for c in ly.each_cell():
        if "bgr_bias_PNP" not in c.name:
            continue
        pp = db.Region(c.shapes(lpp)).merged()
        cp = db.Region(c.shapes(lcp)).merged()
        nw = db.Region(c.shapes(lnw)).merged()
        coll_cp = (cp - nw) & pp.sized(200)
        # Close < 0.40 um Pplus-to-Pplus field-oxide gaps (PP.2) between collector Pplus and outer VSS guard ring,
        # while keeping Nwell/base regions strictly excluded so emitter Pplus (spaced 0.74 um) stays untouched.
        pp_fix = (pp | (coll_cp.sized(160) - nw)).merged()
        pp_out = (pp_fix - nw).sized(200).sized(-200) - nw
        pp_final = (pp_fix | pp_out).merged()
        c.shapes(lpp).clear()
        c.shapes(lpp).insert(pp_final)
    # Deep N-Well triple-well islands (DN.3 + DF.18 + DPF.1): each DNWELL (12/0) must be directly
    # surrounded by a continuous PCOMP (COMP 22/0 + Pplus 31/0) p-substrate guard ring spaced >= 2.5 um
    # from DNWELL (DF.18). We place a 0.50 um PCOMP ring at +2.80..+3.30 um outside DNWELL (0.16 um Pplus
    # enclosure -> +2.64..+3.46 um). This also blocks Poly2_Dummy via DPF.4 (3.2 um) across the 2..4 um
    # DNWELL keepout mismatch band between fill_comp.rb (4 um) and fill_poly2.rb (2 um), eliminating DPF.1.
    ldn = ly.layer(12, 0)
    for c in ly.each_cell():
        if c.shapes(ldn).is_empty():
            continue
        dn = db.Region(c.shapes(ldn)).merged()
        ring_c = dn.sized(3300) - dn.sized(2800)
        ring_p = dn.sized(3460) - dn.sized(2640)
        c.shapes(lcp).insert(ring_c)
        c.shapes(lpp).insert(ring_p)
    # RF / VCO dummy metal fill blockage (GF180MCU PDK 2fdf40d5+ fill_all.rb / fill_metal.rb):
    # Prevent floating dummy metal tiles from adding parasitic capacitance or coupling noise over
    # 1.575 GHz RF front-end (lna_nc_r5, rf_gm, pmix_iq) and 785.7 MHz 8-phase VCO (vco_maneatis4).
    # Magic maps Metal*_BLK (34/5..81/5) onto the same tile plane (obsm1..obsm5) as drawn metal,
    # so placing solid BLK over drawn metal causes Magic false DRC errors. Because fill_metal.rb
    # already excludes 2.0 um around all drawn metal (and 6.0 um around FuseTop/MIM), subtracting
    # drawn metal + 1.60 um (and FuseTop + 2.00 um on M4/M5) at top level keeps Magic DRC = 0
    # while still blocking 100% of dummy metal tiles inside all 4 RF/VCO blocks.
    rf_vco_cells = ("gnss_lna_nc_r5", "gnss_rf_gm", "gnss_pmix_iq", "gnss_vco_maneatis4")
    top_cell = ly.top_cell()
    rf_vco_reg = db.Region()
    for inst in top_cell.each_inst():
        if inst.cell.name in rf_vco_cells:
            rf_vco_reg.insert(inst.bbox())
    rf_vco_reg.merge()
    lfuse = ly.find_layer(75, 0)
    fuse_keepout = db.Region(top_cell.begin_shapes_rec(lfuse)).merged().sized(2000) if lfuse is not None else db.Region()
    for l in (34, 36, 42, 46, 81):
        li_m = ly.find_layer(l, 0)
        m_keepout = db.Region(top_cell.begin_shapes_rec(li_m)).merged().sized(1600) if li_m is not None else db.Region()
        blk = rf_vco_reg - m_keepout
        if l in (46, 81):
            blk = blk - fuse_keepout
        # Remove slivers < 0.80 um and fill concave notches < 0.60 um (keeps Magic DRC = 0 on M1..M5_BLK!)
        blk = blk.sized(-400).sized(400).sized(300).sized(-300).merged()
        if not blk.is_empty():
            top_cell.shapes(ly.layer(l, 5)).insert(blk)
    # Probe pads (2026-11-30): passivation opening (PAD, 37/0) 70 x 70 um in each 80 x 80 um Metal5 pad.  magic's
    # gf180mcuD tech file has no layer for it; the pads are the cells <top>_pp_<net> (devices.probe_pad).
    npad = 0
    lpad = ly.layer(37, 0); lm5 = ly.find_layer(81, 0)
    for inst in top_cell.each_inst():
        if "_pp_" in inst.cell.name:
            sq = [p for p in db.Region(inst.cell.begin_shapes_rec(lm5)).merged().each() if p.bbox().width() >= 80000 and p.bbox().height() >= 80000]
            if not sq:
                raise SystemExit("probe pad cell %s: no 80 um Metal5 square" % inst.cell.name)
            b = sq[0].bbox(); x = (b.left + b.right) // 2
            box = db.Box(x - 35000, b.bottom + 5000, x + 35000, b.bottom + 75000).transformed(inst.trans)
            top_cell.shapes(lpad).insert(box); npad += 1
    print("export: %d probe pad openings (37/0)" % npad, flush=True)
    ly.write(os.path.join(OUT, "gds/%s.gds" % TOP))
    os.remove(os.path.join(OUT, "gds/%s_raw.gds" % TOP))
    sp = open(os.path.join(OUT, "spice/%s.spice" % TOP)).read()
    print("macro ports:", re.search(r"^\.subckt %s (.*)$" % TOP, sp, re.M).group(1))

if __name__ == "__main__":
    export()
