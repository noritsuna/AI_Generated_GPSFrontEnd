"""odbpy: straps afe_rf_pad & afe_aux_pad (VDDA / VDDV / VSS / RF / VCTRL / REFIN / AFCOUT) -> i_chip_core.i_afe on Metal2."""
import odb
from reader import click_odb, click

MACRO = "i_chip_core.i_afe"
# Power & RF straight-strap pairs: (pad_inst, pad_pin, macro_pin)
PWR_PAIRS = [
    ("afe_rf_pad", "VDDA", "VDDA"),
    ("afe_rf_pad", "VDDV", "VDDV"),
    ("afe_rf_pad", "VSS", "VSS"),
    ("afe_rf_pad", "RF", "RFIN"),
    ("afe_aux_pad", "VDDA", "VDDA"),
    ("afe_aux_pad", "VDDV", "VDDV"),
]
# Analog signal pins strapped straight on Metal2 (REFIN is routed cleanly by OpenROAD on M2/M3/M4 over the M2 straps)
SIGS = [
    ("afe_rf_pad", "VCTRL", "VCTRL"),
    ("afe_aux_pad", "AFCOUT", "AFCOUT"),
]
# Top-level BTerm ports whose M5 bondpad openings must be pinned (custom blocks aren't in PAD_PLACE_IO_TERMINALS)
OPENING_PORTS = [
    ("afe_rf_pad", "RF"),
    ("afe_rf_pad", "VCTRL"),
    ("afe_aux_pad", "REFIN"),
    ("afe_aux_pad", "AFCOUT"),
]


def boxes(inst, pin, layer):
    t = inst.getTransform()
    out = []
    for mp in inst.getMaster().findMTerm(pin).getMPins():
        for b in mp.getGeometry():
            if b.getTechLayer().getName() != layer:
                continue
            # transform both corners as Points (this OpenROAD's dbTransform.apply rejects a Python-built Rect)
            p1, p2 = odb.Point(b.xMin(), b.yMin()), odb.Point(b.xMax(), b.yMax())
            t.apply(p1); t.apply(p2)
            out.append(odb.Rect(min(p1.x(), p2.x()), min(p1.y(), p2.y()), max(p1.x(), p2.x()), max(p1.y(), p2.y())))
    return out


@click.command()
@click_odb
def main(reader):
    block = reader.block
    u = block.getDbUnitsPerMicron()
    m2 = reader.tech.findLayer("Metal2")
    m3 = reader.tech.findLayer("Metal3")
    via2 = reader.tech.findVia("Via2_2X2_0_60_10_60_V_H") or reader.tech.findVia("Via2_VH")
    mac = block.findInst(MACRO)
    if mac is None:
        raise SystemExit("[ERROR] %s not found" % MACRO)
    rows = list(block.getRows())
    y0 = min(r.getOrigin()[1] for r in rows)
    rh = rows[0].getSite().getHeight()

    def row_above(y):
        k = -(-(y - y0) // rh)
        return y0 + k * rh

    insts = {i.getName().replace("\\", ""): i for i in block.getInsts()}
    # slot 0p5x1: one north pad block (afe_n_pad: REFIN VDDV | AFCOUT VSS VDDA VSS RF VSS), every pin straight on
    # Metal2; VCTRL has a standard pad on the west side and is routed as a signal net
    global PWR_PAIRS, SIGS, OPENING_PORTS
    one_block = "afe_n_pad" in insts
    if one_block:
        PWR_PAIRS = [("afe_n_pad", "VDDA", "VDDA"), ("afe_n_pad", "VDDV", "VDDV"),
                     ("afe_n_pad", "VSS", "VSS"), ("afe_n_pad", "RF", "RFIN")]
        SIGS = [("afe_n_pad", "REFIN", "REFIN"), ("afe_n_pad", "AFCOUT", "AFCOUT")]
        OPENING_PORTS = [("afe_n_pad", "RF"), ("afe_n_pad", "REFIN"), ("afe_n_pad", "AFCOUT")]
    swires = {}

    def get_swire(net):
        if not net.isSpecial():
            net.setSpecial()
        if net.getName() not in swires:
            swires[net.getName()] = odb.dbSWire_create(net, "ROUTED")
        return swires[net.getName()]

    # 1. Straight Metal2 power & RF straps (afe_rf_pad + afe_aux_pad -> i_afe)
    for pname, ppin, mpin in PWR_PAIRS:
        pad = insts.get(pname)
        if pad is None:
            raise SystemExit("[ERROR] pad %s not found" % pname)
        net = pad.findITerm(ppin).getNet()
        if net is None or mac.findITerm(mpin).getNet() is None or \
                net.getName() != mac.findITerm(mpin).getNet().getName():
            raise SystemExit("[ERROR] %s/%s and %s/%s are not on one net" % (pname, ppin, MACRO, mpin))
        pb = boxes(pad, ppin, "Metal2")
        ymin = min(r.yMin() for r in pb)
        pb = [r for r in pb if r.yMin() == ymin]          # core-facing edge of the pad
        mb = boxes(mac, mpin, "Metal2")
        sw = get_swire(net)
        n = 0
        for p in pb:
            for q in mb:
                x1, x2 = max(p.xMin(), q.xMin()), min(p.xMax(), q.xMax())
                if x2 - x1 < int(round(1.0 * u)) or q.yMax() > p.yMin():
                    continue
                yb = row_above(q.yMax())
                if yb > q.yMax() and yb - q.yMax() < x2 - x1:
                    odb.dbSBox_create(sw, m2, x1, yb, x2, p.yMax(), "STRIPE")
                    odb.dbSBox_create(sw, m2, x1, q.yMax(), x2, yb, "STRIPE")
                else:
                    odb.dbSBox_create(sw, m2, x1, q.yMax(), x2, p.yMax(), "STRIPE")
                n += 1
        print("strap %s (%s/%s): %d Metal2 boxes (pad %d pins, macro %d pins)" % (
            net.getName(), pname, ppin, n, len(pb), len(mb)))
        if n == 0:
            raise SystemExit("[ERROR] no strap for %s (%s/%s)" % (net.getName(), pname, ppin))

    # 2. Analog signal pads (VCTRL, AFCOUT, REFIN) -> macro pins (straight or dogleg on Metal2)
    for pname, ppin, mpin in SIGS:
        ap = insts.get(pname)
        if ap is None:
            raise SystemExit("[ERROR] pad %s not found" % pname)
        net = ap.findITerm(ppin).getNet()
        if net is None or mac.findITerm(mpin).getNet() is None or \
                net.getName() != mac.findITerm(mpin).getNet().getName():
            raise SystemExit("[ERROR] %s/%s and %s/%s are not on one net" % (pname, ppin, MACRO, mpin))
        pb = boxes(ap, ppin, "Metal2")
        ymin = min(r.yMin() for r in pb)
        pb = [r for r in pb if r.yMin() == ymin]
        q = boxes(mac, mpin, "Metal2")[0]
        sw = get_swire(net)
        yb = row_above(q.yMax())
        over = [p for p in pb if min(p.xMax(), q.xMax()) - max(p.xMin(), q.xMin()) > 0]
        if over:
            x1, x2 = max(over[0].xMin(), q.xMin()), min(over[0].xMax(), q.xMax())
            odb.dbSBox_create(sw, m2, x1, yb, x2, over[0].yMax(), "STRIPE")
            odb.dbSBox_create(sw, m2, x1, q.yMax(), x2, yb, "STRIPE")
            print("strap %s (%s/%s): straight" % (net.getName(), pname, ppin))
            continue
        p = min(pb, key=lambda r: abs((r.xMin() + r.xMax()) // 2 - (q.xMin() + q.xMax()) // 2))
        w = q.xMax() - q.xMin()
        yh = yb + 2 * rh
        odb.dbSBox_create(sw, m2, q.xMin(), q.yMax(), q.xMax(), yh, "STRIPE")
        odb.dbSBox_create(sw, m2, min(q.xMin(), p.xMin()), yh, max(q.xMax(), p.xMax()), yh + w, "STRIPE")
        odb.dbSBox_create(sw, m2, p.xMin(), yh + w, p.xMax(), p.yMax(), "STRIPE")
        print("strap %s (%s/%s): dogleg (pad pin x %d..%d, macro pin x %d..%d)" % (
            net.getName(), pname, ppin, p.xMin(), p.xMax(), q.xMin(), q.xMax()))

    # 2b. REFIN (afe_aux_pad/REFIN Metal2 -> Via2 -> Metal3 corridor -> i_afe/REFIN Metal3)
    if not one_block:
        ap = insts.get("afe_aux_pad")
        rnet = ap.findITerm("REFIN").getNet()
        if rnet is None or mac.findITerm("REFIN").getNet() is None or \
                rnet.getName() != mac.findITerm("REFIN").getNet().getName():
            raise SystemExit("[ERROR] afe_aux_pad/REFIN and %s/REFIN are not on one net" % MACRO)
        rpb = boxes(ap, "REFIN", "Metal2")
        rymin = min(r.yMin() for r in rpb)
        rpb = [r for r in rpb if r.yMin() == rymin]
        p = max(rpb, key=lambda r: r.xMax())                 # rightmost M2 finger (467.6..470.2 um, 8.8 um clear of VDDV)
        q = boxes(mac, "REFIN", "Metal3")[0]                 # macro north-flush Metal3 pin (974.9..975.9, y=2059.9..2061.6)
        sw = get_swire(rnet)
        y_j = q.yMax() + int(round(3.0 * u))                 # 2064.6 um: 3 um above macro, 26.8 um below M3 PDN ring
        h = p.xMax() - p.xMin()                              # 2.54 um width
        odb.dbSBox_create(sw, m2, p.xMin(), y_j, p.xMax(), p.yMax(), "STRIPE")
        odb.dbSBox_create(sw, via2, (p.xMin() + p.xMax()) // 2, y_j + h // 2, "STRIPE")
        odb.dbSBox_create(sw, m3, p.xMin(), y_j, q.xMax(), y_j + h, "STRIPE")
        odb.dbSBox_create(sw, m3, q.xMin(), q.yMin(), q.xMax(), y_j + h, "STRIPE")
        print("strap %s (afe_aux_pad/REFIN): M2->%s->M3 bridge (x %d..%d, y_j=%d)" % (
            rnet.getName(), via2.getName(), p.xMin(), q.xMax(), y_j))

    # 2c. slot 0p5x1: VCTRL, from its standard pad on the west side (vctrl_pad, north end) to the macro pin on the top
    #     edge.  Pad nets are special nets (the router does not route them), so the wire is made here:
    #     pad pin (Metal2) -> Metal2 up beside the pad row -> Metal3 east in the gap between the last row and the core
    #     ring -> Metal2 down to the pin.  No rows, no PDN shapes and no other strap on that path.
    vp = insts.get("vctrl_pad")
    if one_block and vp is not None:
        vnet = vp.findITerm("ASIG5V").getNet()
        if vnet is None or mac.findITerm("VCTRL").getNet() is None or \
                vnet.getName() != mac.findITerm("VCTRL").getNet().getName():
            raise SystemExit("[ERROR] vctrl_pad/ASIG5V and %s/VCTRL are not on one net" % MACRO)
        vpb = boxes(vp, "ASIG5V", "Metal2")
        xin = max(r.xMax() for r in vpb)                      # core-facing edge of the west pad
        p = max([r for r in vpb if r.xMax() == xin], key=lambda r: r.yMax())   # northernmost finger
        q = boxes(mac, "VCTRL", "Metal2")[0]
        sw = get_swire(vnet)
        w = p.yMax() - p.yMin()                               # 2.54 um
        xa = xin + int(round(0.5 * u)); xb = xa + w           # vertical Metal2, 0.5 um outside the pad row
        y_j = max(r.getOrigin()[1] for r in rows) + rh + int(round(1.5 * u))   # 1.5 um above the last row
        qc = (q.xMin() + q.xMax()) // 2
        odb.dbSBox_create(sw, m2, xin - int(round(1.0 * u)), p.yMin(), xb, p.yMax(), "STRIPE")
        odb.dbSBox_create(sw, m2, xa, p.yMin(), xb, y_j + w, "STRIPE")
        odb.dbSBox_create(sw, via2, (xa + xb) // 2, y_j + w // 2, "STRIPE")
        odb.dbSBox_create(sw, m3, xa, y_j, qc + w // 2, y_j + w, "STRIPE")
        odb.dbSBox_create(sw, via2, qc, y_j + w // 2, "STRIPE")
        odb.dbSBox_create(sw, m2, qc - w // 2, q.yMax(), qc + w // 2, y_j + w, "STRIPE")
        print("strap %s (vctrl_pad/ASIG5V): M2 x %d..%d -> %s -> M3 y %d..%d -> M2 x %d..%d (macro pin x %d..%d)" % (
            vnet.getName(), xa, xb, via2.getName(), y_j, y_j + w, qc - w // 2, qc + w // 2, q.xMin(), q.xMax()))

    # 2d. slot 0p5x1: supply fills (fill10_supplyVDD, sup_vdd_*).  The cell ties the VDD and DVDD rails of its ring piece
    #     and has a Metal3..5 tap on the core edge; a 9 um Metal5 jumper goes from the tap over the Metal4 VSS core ring
    #     to the Metal4 VDD core ring (Via4 4x4), so each ring piece cut by a COB supply pad is fed from the core supply.
    m4 = reader.tech.findLayer("Metal4")
    m5 = reader.tech.findLayer("Metal5")
    sups = sorted(n for n in insts if n.startswith("sup_vdd_") or n.startswith("sup_dvdd_"))
    if sups:
        dnet = block.findNet("VDD")
        via4 = None
        for v in block.getVias():
            if v.getName().startswith("via4_5_10000_10000_4_4"):
                via4 = v
        if via4 is None:
            raise SystemExit("[ERROR] no PDN Via4 4x4 master (via4_5_10000_10000_4_4_*) to reuse")
        rings, m5other = [], []
        for net_name in ("VDD", "VSS"):
            onet = block.findNet(net_name)
            for sw0 in onet.getSWires():
                for b in sw0.getWires():
                    if b.isVia():
                        continue
                    ln = b.getTechLayer().getName()
                    if net_name == "VDD" and ln == "Metal4" and b.getDY() > int(round(1000 * u)) and \
                            b.getDX() >= int(round(9.9 * u)):
                        rings.append(b)
                    if ln == "Metal5":
                        m5other.append((net_name, b.xMin(), b.yMin(), b.xMax(), b.yMax()))
        sw = odb.dbSWire_create(dnet, "ROUTED")
        margin = int(round(3.0 * u))
        for sname in sups:
            si = insts[sname]
            # 2026-12-06: fill10_supplyVDD has its tap on the VDD rail (pin VDD), fill10_supplyDVDD on the DVDD rail (pin DVDD)
            tpin = "DVDD" if sname.startswith("sup_dvdd_") else "VDD"
            for pn in ("VDD", "DVDD"):
                if si.findITerm(pn).getNet() is None or si.findITerm(pn).getNet().getName() != "VDD":
                    raise SystemExit("[ERROR] %s/%s is not on VDD" % (sname, pn))
            sb = boxes(si, tpin, "Metal5")
            bb = si.getBBox()
            west = bb.xMin() < block.getDieArea().xMax() // 2
            tap = max(sb, key=lambda r: r.xMax()) if west else min(sb, key=lambda r: r.xMin())
            ring = min(rings, key=lambda r: abs((r.xMin() + r.xMax()) // 2 - (tap.xMin() + tap.xMax()) // 2))
            if not (ring.yMin() < tap.yMin() and tap.yMax() < ring.yMax()):
                raise SystemExit("[ERROR] %s is outside the VDD core ring span" % sname)
            x1, x2 = (tap.xMax() - int(round(2.0 * u)), ring.xMax()) if west else (ring.xMin(), tap.xMin() + int(round(2.0 * u)))
            for nn, ox1, oy1, ox2, oy2 in m5other:
                if x1 - margin < ox2 and ox1 < x2 + margin and tap.yMin() - margin < oy2 and oy1 < tap.yMax() + margin:
                    raise SystemExit("[ERROR] supply jumper %s is closer than 3 um to a %s Metal5 shape" % (sname, nn))
            odb.dbSBox_create(sw, m5, x1, tap.yMin(), x2, tap.yMax(), "STRIPE")
            odb.dbSBox_create(sw, via4, (ring.xMin() + ring.xMax()) // 2, (tap.yMin() + tap.yMax()) // 2, "STRIPE")
            print("supply fill %s: Metal5 jumper x %.2f..%.2f y %.2f..%.2f -> %s on the VDD core ring (x %.2f..%.2f)" % (
                sname, x1 / u, x2 / u, tap.yMin() / u, tap.yMax() / u, via4.getName(), ring.xMin() / u, ring.xMax() / u))

    # 2e. slot 0p5x1 test pads (2026-11-30): macro side pins (Metal4, on the west / east edge of the macro) to the standard
    #     analog pads tpad[i] on the west / east side.  Pad nets are special nets, so the wires are made here:
    #     macro pin -> Metal4 stub into the halo -> via3 + via2 -> Metal2 vertical in the halo (no cells, no PDN there)
    #     -> via2 -> Metal3 across the standard-cell column at the height of the pad -> via2 -> pad pin (Metal2).
    TEST = [("tpad[0].pad", "ATI"), ("tpad[1].pad", "ATQ"), ("tpad[2].pad", "AMUX"), ("tpad[3].pad", "VBGT"), ("tpad[4].pad", "IBIAS")]
    if one_block and TEST[0][0] in insts:
        m4t = reader.tech.findLayer("Metal4")
        via3 = None
        for v in reader.tech.getVias():
            if v.getName().startswith("Via3_2X2"):
                via3 = v; break
        if via3 is None or via2 is None:
            raise SystemExit("[ERROR] no Via2 / Via3 2x2 tech via for the test pad straps")
        mb = mac.getBBox(); w = int(round(1.2 * u)); h = w // 2
        nside = {"W": 0, "E": 0}
        for pname, mpin in TEST:
            pad = insts[pname]; net = pad.findITerm("ASIG5V").getNet()
            if net is None or mac.findITerm(mpin).getNet() is None or net.getName() != mac.findITerm(mpin).getNet().getName():
                raise SystemExit("[ERROR] %s/ASIG5V and %s/%s are not on one net" % (pname, MACRO, mpin))
            q = boxes(mac, mpin, "Metal4")
            if not q:
                raise SystemExit("[ERROR] %s/%s has no Metal4 pin" % (MACRO, mpin))
            q = q[0]; pb = boxes(pad, "ASIG5V", "Metal2")
            west = pad.getBBox().xMin() < mb.xMin()
            side = "W" if west else "E"; k = nside[side]; nside[side] += 1
            # core-facing end of the pad fingers; the finger nearest to the middle of the pad
            xin = max(r.xMax() for r in pb) if west else min(r.xMin() for r in pb)
            fing = [r for r in pb if (r.xMax() if west else r.xMin()) == xin]
            yc = (pad.getBBox().yMin() + pad.getBBox().yMax()) // 2
            f = min(fing, key=lambda r: abs((r.yMin() + r.yMax()) // 2 - yc)); fy = (f.yMin() + f.yMax()) // 2
            qy = (q.yMin() + q.yMax()) // 2
            # vertical Metal2 in the halo, 3 um + 2.5 um per net from the macro edge
            xh = (mb.xMin() - int(round((3.0 + 2.5 * k) * u))) if west else (mb.xMax() + int(round((3.0 + 2.5 * k) * u)))
            sw = get_swire(net)
            # macro pin -> halo on Metal4
            x1, x2 = (xh - h, q.xMax()) if west else (q.xMin(), xh + h)
            odb.dbSBox_create(sw, m4t, x1, qy - h, x2, qy + h, "STRIPE")
            odb.dbSBox_create(sw, via3, xh, qy, "STRIPE")
            odb.dbSBox_create(sw, m3, xh - h, qy - h, xh + h, qy + h, "STRIPE")
            odb.dbSBox_create(sw, via2, xh, qy, "STRIPE")
            # The Metal3 crossing runs in the middle of a standard-cell row (2026-11-30): at the row boundaries the PDN
            # has Metal1..Metal4 via stacks from the cell rails to the Metal4 stripes, and a crossing at the height of a
            # rail shorted VBGT to that rail (LVS of x1_run17).
            ym = y0 + ((fy - y0) // rh) * rh + rh // 2
            odb.dbSBox_create(sw, m2, xh - h, min(qy, ym) - h, xh + h, max(qy, ym) + h, "STRIPE")
            odb.dbSBox_create(sw, via2, xh, ym, "STRIPE")
            # the via to the pad sits 1 um outside the pad cell (inside it, Metal3 is the DVSS rail of the ring: a strap
            # that ended on the finger was 0.01 um from it and shorted VBGT to VSS); a Metal2 patch joins the finger end
            # to the via, and a short Metal2 vertical takes up the difference between the row middle and the finger
            xp = (xin + int(round(1.0 * u))) if west else (xin - int(round(1.0 * u)))
            odb.dbSBox_create(sw, m2, min(xin, xp) - h, f.yMin(), max(xin, xp) + h, f.yMax(), "STRIPE")
            odb.dbSBox_create(sw, m2, xp - h, min(ym - h, f.yMin()), xp + h, max(ym + h, f.yMax()), "STRIPE")
            odb.dbSBox_create(sw, m3, min(xp, xh) - h, ym - h, max(xp, xh) + h, ym + h, "STRIPE")
            odb.dbSBox_create(sw, via2, xp, ym, "STRIPE")
            print("test strap %s (%s -> %s/%s): macro pin y %.2f, crossing y %.2f, vertical Metal2 at x %.2f (%s)" % (
                net.getName(), pname, MACRO, mpin, qy / u, ym / u, xh / u, side))

    # 3. Top-level BTerm ports on custom pad blocks (RF, VCTRL, REFIN, AFCOUT)
    for pname, ppin in OPENING_PORTS:
        pad = insts.get(pname)
        net = pad.findITerm(ppin).getNet()
        for bt in net.getBTerms():
            if bt.getBPins():
                continue
            opening = max(boxes(pad, ppin, "Metal5"), key=lambda r: r.dx() * r.dy())
            bp = odb.dbBPin_create(bt)
            odb.dbBox_create(bp, m5, opening.xMin(), opening.yMin(), opening.xMax(), opening.yMax())
            bp.setPlacementStatus("FIRM")
            print("port %s placed on %s/%s pad opening %s" % (bt.getName(), pname, ppin, opening))


if __name__ == "__main__":
    main()
