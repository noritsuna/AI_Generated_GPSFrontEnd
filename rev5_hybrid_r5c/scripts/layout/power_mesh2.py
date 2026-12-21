"""v2 supply mesh of the top macro (replaces power_mesh.mesh for gnss_afe_analog).

Why: the supply enters only through the M2 pad straps on the top edge (VDDA: one pad), and power_mesh.mesh gave
10 um stripes on a fixed 20 um raster that are cut wherever a MIM capacitor is in the way, with nothing but the 3 um M4
rails for every lateral transfer (layout/review/em_v2: 300 mV VDDA drop at the IF block, 11.8 mA/um in the top M4 rail).

What plan() does with the same slots (one stripe every 20 um, VDD / VSS alternating, VDDV as power_mesh chose them):
  1. every slot may use its whole 19 um (1 um to the next slot); where an obstacle (M5, MIM top plate) covers a part of
     it the stripe narrows to the largest free part instead of ending, so that the gaps between MIM blocks carry both nets;
  2. over the RF blocks (PROTECT) only the old 10 um stripe is allowed, exactly where it was;
  3. two slots are swapped (SWAP) so that the gap between LNA and mixer holds a VSS stripe next to the VSS pad and a VDD
     stripe next to the VDDA pad; one more VSS slot on each edge;
  4. bridges: where a slot has no metal of its own (no rail of its net there) and both neighbours belong to the other
     net, that net fills the slot -> lateral M5 connections (bars of at most BR_H um: no metal wider than 30 um, MSLOT.1);
  5. top: an M4 VDD bus in the empty channel under the top rails (lateral path under the VSS / VDDV stripes that pass
     through), and the VSS bar widened up to the outline.
All sizes in nm, coordinates of the routed module (before the outline is moved to the origin)."""
import os
from mag import snap, xform
from module import RAIL_H
import power_mesh as pm

W = 10000                 # old stripe width
P2 = 20000                # slot pitch
GAP = 1000                # between two slots
G = (P2 - W - GAP) // 2   # a slot reaches this far beyond the old stripe on each side
SPW = 700                 # M5 to other M5 (MT.2b: 0.6 um to wide metal)
MIMK = pm.MIM_KEEP
WMIN = 4000               # narrowest stripe
HMIN = 2000               # shortest piece of a stripe with its own width
V4_IN = pm.V4_IN
BR_H = 26000              # tallest bridge bar
BR_GAP = 1500
BR_MIN = 3000
RUNG_H = 20000
DANGLE = 0                # a stripe may run on this far beyond its last rail (tried 17 um: the open ends of the other net cut the
                          # bridges and the VDDV pin bar pieces, no gain -> off)
RUNG_GAP = 8000
SHARE_W = 10000           # a slot with less free width than this shares with its neighbour ...
SHARE_MIN = 6000          # ... when each gets at least this
# P2-6: inset lna_nc_r5/rf_gm PROTECT x-margins (26/18 um) so outer XLNA VDDA feed stripes (x=180..340 um) widen to 19 um & EM < 1.5 mA/um
PROTECT = {"lna_nc_r5": (26000, 10000), "rf_gm": (18000, 10000), "pmix_iq": (10000, 10000), "vco_maneatis4": (10000, 5000)}
# slot 0p5x1: no VSS pad at 161..233 um any more (the RF pad is there): both slots between the LNA and the VDDA pad
# (264..339 um) are VDD, so that no VSS stripe cuts the VDD rails on the way to the LNA (0p5x0p5: {10: "VSS", 11: "VDD"})
SWAP = {10: "VDD", 11: "VDD"}
# 2026-11-29 (doc/rev5_review2_claude.md 7.7): with Metal3 in the IR model, the east end of the VCO showed 2.9 mA/um in its
# 3 um Metal3 spine: the VDDV stripe of slot 30 comes down just outside the VCO, so its current entered through that spine.
# VDDV_MORE: further slots that may become VDDV all the way from the pin bar (over the mixer, as slot 20);
# VDDV_LOCAL: slots that are VDDV only where VDDV rails are (over the east part of the VCO, parallel to the spine).
VDDV_MORE = {22}
VDDV_LOCAL = {26, 28}
BUS_H = 16000             # M4 VDD bus: this far below the top VDD rail (the top channel)
EDGE = 600                # VSS bar: up to this far from the outline
EXT = 3400                # M4 rails are widened by up to this much on each side where no other M4 is in the way
                          # (3 + 2 x 3.4 um stays below the 10 um of the wide-metal spacing rule) ...
EXT_CL = 700              # ... keeping this distance to it
EXT_MIN = 1000


def _sub(iv, cuts):
    """intervals minus cuts"""
    for a, b in cuts:
        nxt = []
        for s, e in iv:
            if b <= s or a >= e:
                nxt.append((s, e)); continue
            if a > s:
                nxt.append((s, a))
            if b < e:
                nxt.append((b, e))
        iv = nxt
    return iv


def _chunks(runs, H, gap, hmin):
    """[(ya, yb, x1, x2)] in y order -> bars of at most H with gap between them; runs that follow each other without a
    gap count as one piece of metal (MSLOT.1: no metal 30 um wide in both directions)"""
    out = []; start = None; prev = None
    for ya, yb, x1, x2 in sorted(runs):
        y = ya
        if prev is None or ya - prev >= gap:
            start = ya
        while yb - y >= hmin:
            e = min(yb, start + H)
            if e - y < hmin:                      # the piece that began below is already H high: leave a gap first
                y = max(y, prev if prev is not None else y) + gap; start = y
                continue
            out.append((y, e, x1, x2)); prev = e
            if e >= yb:
                break
            y = e + gap; start = y
    return out


def _legacy_nets(rl, obs, x_lo, x_hi, y_lo, bar_vdd, bar_vddv):
    """net of every old stripe, as power_mesh.mesh decides it (VDDV instead of VDD over the VCO).
    In rev.5, also allow extra VDDV stripes directly under/beside the VDDV pad pins (x=420..560 um)
    using the slot span so current enters VDDV via multiple M5/V4 paths instead of crowding one M4 bar."""
    vr = [r for n, r in rl if n == "VDDV" and (bar_vddv is None or r[1] < bar_vddv[1]) and r[2] - r[0] < x_hi - x_lo - 20000]
    vx = (min(r[0] for r in vr), max(r[2] for r in vr)) if vr else None
    nets = {}; x = x_lo + P2; k = 0
    while x + W <= x_hi - 10000:
        net = "VDD" if k % 2 == 0 else "VSS"
        sx1, sx2 = snap(x), snap(x + W)
        in_vddv_pad = (615000 <= sx1 - x_lo <= 780000)   # slot 0p5x1 (COB supply rails not used): VDDV pad at 678..753 um (0p5x0p5: 473..545, window 410..570)
        # Keep x < 360 um (over XLNA + XRFGM, 29.2 mA VDDA load) strictly VDD/VSS so VDDV never steals XLNA's feed stripe (k=8)
        if net == "VDD" and vx and bar_vddv and k in VDDV_LOCAL and vx[0] <= sx1 and sx2 <= vx[1]:
            net = "VDDV"       # only its pieces between VDDV rails are drawn (the VCO row): a second way down from the row rail
        if net == "VDD" and vx and bar_vddv and (sx1 - x_lo) >= 360000 and vx[0] <= sx1 and sx2 <= vx[1] and ((k // 2) % 2 == 0 or in_vddv_pad or k in VDDV_MORE):
            cuts = [(r[1] - s, r[3] + s) for r, s in obs if r[2] + s > sx1 and r[0] - s < sx2]
            for s, e in pm._subtract(y_lo, bar_vddv[3], cuts):
                vv = [r for n, r in rl if n == "VDDV" and r[0] <= sx1 and r[2] >= sx2 and r[1] >= s and r[3] <= e]
                if any(r == bar_vddv for r in vv) and any(r[1] < bar_vdd[1] for r in vv):
                    net = "VDDV"
            # Under the VDDV pad entry, even if the 10um legacy center is clipped by a MIM cap edge,
            # power_mesh2's 19um slot narrowing can still route a >= WMIN stripe between MIM gaps.
            if net == "VDD" and in_vddv_pad:
                a0, b0 = max(x_lo, sx1 - G), min(x_hi, sx2 + G)
                # Check if at least WMIN width is clear across the entire span from top VDDV row rail to bar_vddv
                vddv_low = [r for n, r in rl if n == "VDDV" and r[1] < bar_vdd[1] and r[0] <= a0 + WMIN and r[2] >= b0 - WMIN]
                if vddv_low:
                    y_target = max(r[1] for r in vddv_low)
                    near = [(r, s) for r, s in obs if r[2] + s > a0 and r[0] - s < b0 and r[3] + s > y_target and r[1] - s < bar_vddv[3]]
                    free = _sub([(a0, b0)], [(r[0] - s, r[2] + s) for r, s in near])
                    if any(b - a >= WMIN + 200 for a, b in free):
                        net = "VDDV"
        nets[k] = net; x += P2; k += 1
    return nets


def plan(d, verbose=True):
    """d: rails [(net, rect)], m5 / mim / m4 [rect] of the routed macro, spines [(net, rect)], outline, uses [(cell, inst, x, y, o, bbox)]
    -> dict(m5=[(net, rect)], v4=[rect], m4=[rect], pins=[(net, rect)], stripes=[(net, rect)])"""
    rl = d["rails"]
    obs = [(r, SPW) for r in d["m5"]] + [(r, MIMK) for r in d["mim"]]
    lobs = [(r, pm.M5_SP) for r in d["m5"]] + [(r, MIMK) for r in d["mim"]]
    sp = [r for n, r in d["spines"]]
    x_lo = min(r[0] for r in sp); x_hi = max(r[2] for r in sp)
    y_lo = min(r[1] for n, r in rl); y_hi = max(r[3] for n, r in rl)
    tops = sorted([(r[1], n, r) for n, r in rl if r[1] >= y_hi - 4 * RAIL_H - 6000], reverse=True)
    bar_vss = bar_vdd = bar_vddv = None
    for y, n, r in tops:
        if n == "VSS" and bar_vss is None:
            bar_vss = r
        elif n == "VDDV" and bar_vddv is None and bar_vss is not None:
            bar_vddv = r
        elif n == "VDD" and bar_vdd is None and bar_vss is not None:
            bar_vdd = r
    hi_of = {"VDD": bar_vdd[3], "VSS": bar_vss[3], "VDDV": bar_vddv[3] if bar_vddv else y_hi}
    prot = []
    for c, inst, x, y, o, bb in d["uses"]:
        if c in PROTECT:
            r = pm._tx(o, x, y, bb); ix, it = PROTECT[c]
            prot.append((r[0] + ix, r[1], r[2] - ix, r[3] - it))
    nets = _legacy_nets(rl, lobs, x_lo, x_hi, y_lo, bar_vdd, bar_vddv)
    kmax = max(nets)
    nets[-1] = "VSS"
    if x_lo + P2 + (kmax + 1) * P2 + W <= x_hi:
        nets[kmax + 1] = "VSS" if nets[kmax] != "VSS" else "VDD"
    for k, n in SWAP.items():
        assert nets[k] in ("VDD", "VSS"), (k, nets[k]); nets[k] = n
    slots = {}
    for k in sorted(nets):
        x = snap(x_lo + P2 + k * P2)
        slots[k] = dict(net=nets[k], leg=(x, x + W), span=(max(x_lo, x - G), min(x_hi, x + W + G)))

    def profile(k):
        """[(ya, yb, (x1, x2))] of the slot: the widest free part of it per y interval"""
        s = slots[k]; a0, b0 = s["span"]; l0, l1 = s["leg"]; hi = hi_of[s["net"]]
        near = [(r, m) for r, m in obs if r[2] + m > a0 and r[0] - m < b0 and r[3] + m > y_lo and r[1] - m < hi]
        pr = [r for r in prot if r[2] > a0 and r[0] < b0]
        if s["net"] != "VDD":      # through the VDD / VDDV pin bars: the old 10 um, so that the bars keep their pieces between the stripes
            pr.append((a0, bar_vdd[1] - 1000, b0, hi + 1))
        ys = {y_lo, hi}
        for r, m in near:
            ys.update((r[1] - m, r[3] + m))
        for r in pr:
            ys.update((r[1], r[3]))
        ys = sorted(y for y in ys if y_lo <= y <= hi)
        out = []
        for ya, yb in zip(ys, ys[1:]):
            blk = [(r[0] - m, r[2] + m) for r, m in near if r[1] - m < yb and r[3] + m > ya]
            fx = [(r[0], r[2]) for r in pr if r[1] < yb and r[3] > ya]
            free = _sub(_sub([(a0, b0)], fx), blk)
            if fx and not any(a < l1 and b > l0 for a, b in blk):      # over an RF block: the old stripe, if all of it is free
                free = sorted(free + [(l0, l1)]); mer = []
                for a, b in free:
                    if mer and a <= mer[-1][1]:
                        mer[-1] = (mer[-1][0], max(mer[-1][1], b))
                    else:
                        mer.append((a, b))
                free = mer
            free = [(snap(a + 4), snap(b - 4)) for a, b in free]      # onto the 5 nm grid, inwards
            best = max(free, key=lambda t: t[1] - t[0]) if free else None
            out.append([ya, yb, best if best and best[1] > best[0] else None])
        return out

    def finalize(out):
        out = [[a, b, x if x and x[1] - x[0] >= WMIN else None] for a, b, x in out]
        for _ in range(4):                                            # no short piece wider than its neighbours
            mer = []
            for o in out:
                if mer and mer[-1][2] == o[2]:
                    mer[-1][1] = o[1]
                else:
                    mer.append(list(o))
            out = mer; chg = False
            for i, o in enumerate(out):
                if o[2] is None or o[1] - o[0] >= HMIN:
                    continue
                nb = [out[j][2] for j in (i - 1, i + 1) if 0 <= j < len(out)]
                if any(n is None for n in nb):
                    x = None
                else:
                    a = max([o[2][0]] + [n[0] for n in nb]); b = min([o[2][1]] + [n[1] for n in nb])
                    x = (a, b) if b - a >= WMIN else None
                if x != o[2]:
                    o[2] = x; chg = True
            if not chg:
                break
        return [(a, b, x) for a, b, x in out]

    # sharing: where an obstacle leaves a slot less than SHARE_W next to its neighbour's free metal (a gap between two MIM
    # blocks falls mostly into one slot), the two slots split the free width evenly; the neighbour is narrowed SPW beyond
    # the shared interval as well, so that the shifted stripe keeps its distance to the neighbour's full-width part
    raw = {k: profile(k) for k in sorted(slots)}

    def clip(k, y1, y2, lo, hi):
        new = []
        for a, b, x in raw[k]:
            if b <= y1 or a >= y2 or x is None:
                new.append([a, b, x]); continue
            for c, e, inside in ((a, max(a, y1), False), (max(a, y1), min(b, y2), True), (min(b, y2), b, False)):
                if e > c:
                    xx = x
                    if inside:
                        xx = (max(x[0], lo), min(x[1], hi)); xx = xx if xx[1] > xx[0] else None
                    new.append([c, e, xx])
        raw[k] = new

    nshare = 0; done = {k: [] for k in slots}
    for k in sorted(slots):
        n = k + 1
        if n not in slots or slots[k]["net"] == slots[n]["net"]:
            continue
        hk, ln = slots[k]["span"][1], slots[n]["span"][0]
        ys = sorted({y for kk in (k, n) for a, b, x in raw[kk] for y in (a, b)})
        todo = []
        for ya, yb in zip(ys, ys[1:]):
            xk = next((x for a, b, x in raw[k] if a <= ya and b >= yb), None)
            xn = next((x for a, b, x in raw[n] if a <= ya and b >= yb), None)
            if xk is None or xn is None or xk[1] < hk - 10 or xn[0] > ln + 10:
                continue
            wk, wn = xk[1] - xk[0], xn[1] - xn[0]
            if min(wk, wn) >= SHARE_W or xn[1] - xk[0] < 2 * SHARE_MIN + GAP:
                continue
            if any(a < yb + SPW and b > ya - SPW for kk in (k, n) for a, b in done[kk]):
                continue
            mid = snap((xk[0] + xn[1]) // 2)
            if todo and todo[-1][1] == ya and todo[-1][2] == mid:
                todo[-1][1] = yb
            else:
                todo.append([ya, yb, mid])
        for ya, yb, mid in todo:
            # the taker's range reaches into the giver's slot: set it for the interval, narrow the giver SPW beyond it
            clip(k, ya, yb, -10 ** 9, 10 ** 9); clip(n, ya, yb, -10 ** 9, 10 ** 9)      # interval borders at ya / yb
            xs = [[x for a, b, x in raw[kk] if a >= ya and b <= yb] for kk in (k, n)]
            if not xs[0] or not xs[1] or any(x is None for x in xs[0] + xs[1]):
                continue
            xk = (max(x[0] for x in xs[0]), min(x[1] for x in xs[0])); xn = (max(x[0] for x in xs[1]), min(x[1] for x in xs[1]))
            if xk[1] <= xk[0] or xn[1] <= xn[0]:
                continue
            new_k = (xk[0], mid - GAP // 2); new_n = (mid + GAP // 2, xn[1])
            clip(k, ya - SPW, yb + SPW, -10 ** 9, mid - GAP // 2); clip(n, ya - SPW, yb + SPW, mid + GAP // 2, 10 ** 9)
            for kk, nx in ((k, new_k), (n, new_n)):
                raw[kk] = [[a, b, nx if (a >= ya and b <= yb) else x] for a, b, x in raw[kk]]
                done[kk].append((ya, yb))
            nshare += 1

    m5, v4, stripes = [], [], []
    rects_of = {}                   # slot -> [(x1, y1, x2, y2)] drawn
    nrail = 0
    for k in sorted(slots):
        net = slots[k]["net"]; prof = finalize(raw[k]); pieces = []; cur = []
        for a, b, x in prof:
            if x is None or (cur and min(cur[-1][2][1], x[1]) - max(cur[-1][2][0], x[0]) < WMIN):
                if cur:
                    pieces.append(cur)
                cur = []
            if x is not None:
                cur.append((a, b, x))
        if cur:
            pieces.append(cur)
        rects_of[k] = []
        for pc in pieces:
            ya, yb = pc[0][0], pc[-1][1]; con = []
            for n, r in rl:
                if n != net or r[1] < ya or r[3] > yb:
                    continue
                xs = [x for a, b, x in pc if a < r[3] and b > r[1]]
                x1 = max([r[0]] + [x[0] for x in xs]); x2 = min([r[2]] + [x[1] for x in xs])
                if x2 - x1 >= WMIN:
                    con.append((r, x1, x2))
            if not con:
                continue
            s2 = min(r[1] for r, _, _ in con); e2 = max(r[3] for r, _, _ in con)
            # the stripe may run on up to DANGLE beyond its last rail where the slot is free (not over an RF block): the open
            # end costs nothing and gives the bridges more height (the VDD bars over the mixer's top edge: 39 instead of 23 um)
            a0, b0 = slots[k]["span"]
            lo_ = max(ya, s2 - DANGLE); hi_ = min(yb, e2 + DANGLE)
            for q in prot:
                if q[2] > a0 and q[0] < b0:
                    if q[1] < s2 and q[3] > lo_:
                        lo_ = min(s2, q[3])
                    if q[3] > e2 and q[1] < hi_:
                        hi_ = max(e2, q[1])
            s2, e2 = lo_, hi_
            for a, b, x in pc:
                a, b = max(a, s2), min(b, e2)
                if b > a:
                    rr = (x[0], a, x[1], b); m5.append((net, rr)); rects_of[k].append(rr); stripes.append((net, rr))
            for r, x1, x2 in con:
                v4.append((x1 + V4_IN, r[1] + V4_IN, x2 - V4_IN, r[3] - V4_IN)); nrail += 1
    nstr = len(m5)

    # bridges
    def at(k, ya, yb):
        """x range of slot k's metal that covers all of ya..yb, or None"""
        xs = [r for r in rects_of[k] if r[1] < yb and r[3] > ya]
        if not xs or min(r[1] for r in xs) > ya or max(r[3] for r in xs) < yb:
            return None
        return max(r[0] for r in xs), min(r[2] for r in xs)

    nbr = 0
    for j in sorted(slots):
        if j - 1 not in slots or j + 1 not in slots:
            continue
        net = slots[j - 1]["net"]
        if slots[j + 1]["net"] != net or slots[j]["net"] == net or net == "VDDV":
            continue
        xa, xb = slots[j - 1]["span"][0], slots[j + 1]["span"][1]
        own = [(r, SPW) for r in rects_of[j]]
        near = own + [(r, m) for r, m in obs if r[2] + m > xa and r[0] - m < xb] + [(r, 0) for r in prot if r[2] > xa and r[0] < xb]
        ys = set()
        for kk in (j - 1, j + 1):
            for r in rects_of[kk]:
                ys.update((r[1], r[3]))
        if not ys:
            continue
        lo, hi = min(ys), min(max(ys), hi_of[net])
        for r, m in near:
            ys.update((r[1] - m, r[3] + m))
        ys = sorted(y for y in ys if lo <= y <= hi)
        runs = []
        for ya, yb in zip(ys, ys[1:]):
            L = at(j - 1, ya, yb); R = at(j + 1, ya, yb); ok = L is not None and R is not None
            if ok:
                x1, x2 = L[1], R[0]
                ok = not any(r[0] - m < x2 and r[2] + m > x1 and r[1] - m < yb and r[3] + m > ya for r, m in near)
            if ok and runs and runs[-1][1] == ya and runs[-1][2:] == [x1, x2]:
                runs[-1][1] = yb
            elif ok:
                runs.append([ya, yb, x1, x2])
        for y, e, x1, x2 in _chunks(runs, BR_H, BR_GAP, BR_MIN):
            rr = (x1, snap(y), x2, snap(e)); m5.append((net, rr)); stripes.append((net, rr)); nbr += 1
    # rungs: two neighbouring slots of one net (SWAP) are joined across the 1 um between them, in bars of RUNG_H with
    # RUNG_GAP between (a solid join would be 39 um of metal: MSLOT.1); without them the current from one stripe to the
    # other crowded into the 3 um pin bar (4.5 mA/um at maximum bias, 0.5 um grid)
    nrung = 0
    for j in sorted(slots):
        if j + 1 not in slots or slots[j]["net"] != slots[j + 1]["net"] or slots[j]["net"] == "VDDV":
            continue
        net = slots[j]["net"]
        ys = sorted({y for kk in (j, j + 1) for r in rects_of[kk] for y in (r[1], r[3])})
        runs = []
        for ya, yb in zip(ys, ys[1:]):
            L = at(j, ya, yb); R = at(j + 1, ya, yb)
            if L is None or R is None or R[0] - L[1] > 2 * GAP or R[0] <= L[1]:
                continue
            if runs and runs[-1][1] == ya and runs[-1][2:] == [L[1], R[0]]:
                runs[-1][1] = yb
            else:
                runs.append([ya, yb, L[1], R[0]])
        for y, e, x1, x2 in _chunks(runs, RUNG_H, RUNG_GAP, BR_MIN):
            if net == "VDD" and bar_vdd and bar_vdd[1] - 1000 < e < bar_vdd[1]:
                e = bar_vdd[1]
            elif net == "VSS" and bar_vss and bar_vss[1] - 1000 < e < bar_vss[1]:
                e = bar_vss[1]
            m5.append((net, (x1, snap(y), x2, snap(e)))); nrung += 1
    # top: M4 VDD bus in the channel under the top VDD rail, cut around M4 of other nets
    m4 = []
    bus = (bar_vdd[0], bar_vdd[1] - BUS_H, bar_vdd[2], bar_vdd[3])
    vdd_rails = [r for n, r in rl if n == "VDD"]
    # v2e: 1.3 um instead of 0.6 um (a MIM bottom plate needs 1.2 um, MIMTM.1; the taller mixer puts its bias cap in this channel)
    cuts = [(r[0] - 1300, r[2] + 1300) for r in d.get("m4", []) if r not in vdd_rails and r[2] > bus[0] and r[0] < bus[2] and r[3] + 1300 > bus[1] and r[1] - 1300 < bar_vdd[1]]
    bus_parts = []
    for a, b in _sub([(bus[0], bus[2])], cuts):
        if b - a >= 5000:
            m4.append((snap(a), bus[1], snap(b), bar_vdd[1] + 200)); bus_parts.append((snap(a), snap(b)))
    nv_bus = 0
    for net, r in list(m5):
        if net != "VDD":
            continue
        for b in m4:
            x1, y1, x2, y2 = max(r[0], b[0]), max(r[1], b[1]), min(r[2], b[2]), min(r[3], bar_vdd[1] - 300)
            if x2 - x1 >= 2000 and y2 - y1 >= 2000:
                v4.append((x1 + V4_IN, y1 + V4_IN, x2 - V4_IN, y2 - V4_IN)); nv_bus += 1
    # wider M4 rails: a rail is the only lateral path under the stripes of the other net that cross it (3 um: 2.2 mA/um
    # at the IF block's row rails at maximum bias); each rail outside the RF blocks grows into the free M4 next to it
    next_ = 0
    pbox = []
    for c, inst, x, y, o, bb in d["uses"]:
        if c in PROTECT:
            pbox.append(pm._tx(o, x, y, bb))
    railset = {r for n, r in rl}; added = []
    # all that is M4 or must keep its distance: metal4, the via types on it (via3 / via4 carry their own M4 in magic) and
    # the MIM bottom plates (MIMTM.1: 1.2 um to unrelated metal)
    MIM_X = 1300 - EXT_CL
    import numpy as np
    base = [tuple(q) for q in d.get("m4", [])]
    plates = []
    if base and d["mim"]:
        A = np.array(base); flag = np.zeros(len(base), dtype=bool)
        for q in d["mim"]:
            # v2e: M4 that only touches or comes within 3 um of a MIM top plate is part of the bottom plate too (its pin bar)
            flag |= (A[:, 0] <= q[2] + 3000) & (A[:, 2] >= q[0] - 3000) & (A[:, 1] <= q[3] + 3000) & (A[:, 3] >= q[1] - 3000)
        plates = [(q[0] - MIM_X, q[1] - MIM_X, q[2] + MIM_X, q[3] + MIM_X) for q, f in zip(base, flag) if f]      # bottom plates
    allm4 = sorted(base + [tuple(q) for q in d.get("m4x", [])] + plates
                   + [(q[0] - MIM_X, q[1] - MIM_X, q[2] + MIM_X, q[3] + MIM_X) for q in d["mim"]], key=lambda q: q[1])
    y1s = [q[1] for q in allm4]
    import bisect
    hmax = max([q[3] - q[1] for q in allm4] + [0])
    for net, r in rl:
        if (net != "VDDV" and r[1] >= bar_vdd[1] - BUS_H - 2000) or any(r[0] >= b[0] and r[2] <= b[2] and r[1] >= b[1] and r[3] <= b[3] for b in pbox):
            continue
        lo = bisect.bisect_left(y1s, r[1] - EXT - EXT_CL - hmax); hi = bisect.bisect_right(y1s, r[3] + EXT + EXT_CL)
        cand = [q for q in allm4[lo:hi] if q[2] + EXT_CL > r[0] and q[0] - EXT_CL < r[2] and q[3] + EXT_CL > r[1] - EXT and q[1] - EXT_CL < r[3] + EXT
                and not (q[1] >= r[1] and q[3] <= r[3])]
        # ... and the extensions made so far (two rails that face each other must not both take the space between them)
        cand += [q for q in added if q[2] + EXT_CL > r[0] and q[0] - EXT_CL < r[2] and q[3] + EXT_CL > r[1] - EXT and q[1] - EXT_CL < r[3] + EXT]
        for side in (-1, 1):
            # distance from the rail edge to the M4 on this side, per x interval
            ob = []
            for q in cand:
                dist = (r[1] - q[3]) if side < 0 else (q[1] - r[3])
                if (side < 0 and q[1] < r[1]) or (side > 0 and q[3] > r[3]):
                    # facing another rail: each takes half of the space between them
                    free = (dist - EXT_CL) // 2 if q in railset else dist - EXT_CL
                    ob.append((q[0] - EXT_CL, q[2] + EXT_CL, max(0, free) if dist >= 0 else 0))
            xs = sorted({r[0], r[2]} | {min(max(v, r[0]), r[2]) for a, b, h in ob for v in (a, b)})
            runs = []
            for xa, xb in zip(xs, xs[1:]):
                h = min([EXT] + [hh for a, b, hh in ob if a < xb and b > xa])
                runs.append([xa, xb, (h // 5) * 5])
            for _ in range(20):                     # a narrow slice is no higher than its neighbours (no notch, no sliver)
                chg = False
                for i, q in enumerate(runs):
                    if q[1] - q[0] < EXT_MIN:
                        h = min([q[2]] + [runs[j][2] for j in (i - 1, i + 1) if 0 <= j < len(runs)])
                        if h != q[2]:
                            q[2] = h; chg = True
                mer = []
                for q in runs:
                    if mer and mer[-1][2] == q[2]:
                        mer[-1][1] = q[1]
                    else:
                        mer.append(list(q))
                runs = mer
                if not chg:
                    break
            for xa, xb, h in runs:
                if h >= EXT_MIN and xb - xa >= 2 * EXT_MIN:
                    e = (xa, r[1] - h, xb, r[1]) if side < 0 else (xa, r[3], xb, r[3] + h)
                    added.append(e); next_ += 1
                    m4.append((e[0], e[1], e[2], e[3] + 200) if side < 0 else (e[0], e[1] - 200, e[2], e[3]))
    # pin bars (as power_mesh.mesh); the VSS bar reaches up to the outline in M5 and M4
    pins = []
    top_y = d["outline"][3] - EDGE
    r = bar_vss
    m5.append(("VSS", (r[0], r[1], r[2], top_y))); pins.append(("VSS", r))
    for xx in range(r[0] + 2000, r[2] - 2000, 20000):
        v4.append((xx, r[1] + V4_IN, min(xx + 15000, r[2] - 2000), r[3] - V4_IN))
    # M4 under the widened bar: only where the margin above the rail holds no routed M4 (pin wiring runs there)
    cuts = [(q[0] - 600, q[2] + 600) for q in d.get("m4", []) if q[3] + 600 > r[3] and q[1] > r[1] and q[2] > r[0] and q[0] < r[2]]
    ext4 = [(snap(a + 4), snap(b - 4)) for a, b in _sub([(r[0], r[2])], cuts) if b - a >= 5000]
    for a, b in ext4:
        m4.append((a, r[3] - 200, b, top_y))
        for xx in range(a + 1000, b - 3000, 20000):
            v4.append((xx, r[3] + 600, min(xx + 15000, b - 1000), top_y - V4_IN))
    for bnet, r, through in (("VDD", bar_vdd, ("VSS", "VDDV")), ("VDDV", bar_vddv, ("VSS",))):
        if r is None:
            continue
        cuts = [(s[0] - SPW - 40, s[2] + SPW + 40) for n, s in stripes if n in through and s[3] > r[1] and s[1] < r[3]]
        for a, e in _sub([(r[0], r[2])], sorted(cuts)):
            if e - a < 2000:
                continue
            m5.append((bnet, (a, r[1], e, r[3]))); pins.append((bnet, (a, r[1], e, r[3])))
            v4.append((a + V4_IN, r[1] + V4_IN, e - V4_IN, r[3] - V4_IN))
    # VDDV pad bus (2026-11-29 review): the VDDV pad pins land on the 3 um VDDV bar only, and the nearest VDDV stripe
    # (the way down to the VCO row) is up to 60 um west of them -> the whole VCO current (21..27 mA) ran sideways in the
    # 3 um bar (M4 5.6 / M5 7.5 mA/um, limits 2.09 / 4.5).  An M5 bus BUSV high, right below the bar, now joins the pins
    # to that stripe; the VDD M5 (and its via4) below it is cut back.  The M4 under it stays VDD (bus is M5 only).
    BUSV = 12000; BUSG = 1500; BUSW = 0; vbus = None      # BUSW 45 um reached the next stripe but cut one more VSS stripe under the VSS pins (VSS M5 4.4 mA/um)
    vp = [(d["outline"][0] + a, d["outline"][0] + b) for net, a, b in d.get("edge_pins", []) if net == "VDDV"]
    if vp and bar_vddv:
        px1, px2 = min(a for a, b in vp), max(b for a, b in vp)
        yb0 = bar_vddv[1] - BUSV
        vst = [r for n, r in stripes if n == "VDDV" and r[3] > yb0 + 2000 and r[1] < yb0 - 5000]      # VDDV stripes that reach the bus height
        west = [r for r in vst if r[2] <= px1]
        if verbose:
            print("mesh2: VDDV pins x %.1f..%.1f um, bar y %.1f..%.1f um, VDDV stripes at the bus height: %s" % (
                px1 / 1e3, px2 / 1e3, bar_vddv[1] / 1e3, bar_vddv[3] / 1e3, sorted((round(r[0] / 1e3, 1), round(r[2] / 1e3, 1)) for r in vst)))
        if west:
            nk = max(west, key=lambda r: r[2])
            # from the nearest stripe west of the pins to the east end of the pins (or of a stripe under them)
            # ... and on to the stripes within BUSW west of it (the stripe that comes down over the east part of the VCO)
            bx1 = min(r[0] for r in west if r[2] >= nk[0] - BUSW); bx2 = max([px2] + [r[2] for r in vst if r[0] < px2 and r[2] > px1])
            RX1, RY1, RX2, RY2 = bx1 - SPW, yb0 - BUSG, bx2 + SPW, bar_vddv[1] + 200 + SPW      # keep-out of the other nets' M5

            def sub(r, m=0, wmin=1000):
                """r minus the keep-out grown by m: the parts left, right, below and above"""
                x1, y1, x2, y2 = RX1 - m, RY1 - m, RX2 + m, RY2 + m
                if r[2] <= x1 or r[0] >= x2 or r[3] <= y1 or r[1] >= y2:
                    return [r]
                out = []
                if x1 - r[0] >= wmin:
                    out.append((r[0], r[1], x1, r[3]))
                if r[2] - x2 >= wmin:
                    out.append((x2, r[1], r[2], r[3]))
                if y1 - r[1] >= wmin:
                    out.append((max(r[0], x1), r[1], min(r[2], x2), y1))
                if r[3] - y2 >= wmin:
                    out.append((max(r[0], x1), y2, min(r[2], x2), r[3]))
                return out

            def clip(lst):
                out = []
                for n, r in lst:
                    out += [(n, r)] if n == "VDDV" else [(n, t) for t in sub(r)]
                return out
            m5[:] = clip(m5); stripes[:] = clip(stripes)
            pins[:] = clip(pins)             # the port labels of the cut bar pieces as well (a VDD label left on the bus names it VDD)
            nv = []
            for r in v4:
                nv += [r] if r[1] >= bar_vddv[1] else sub(r, V4_IN)      # the vias of the VDDV bar itself stay
            v4[:] = nv
            vbus = (bx1, yb0, bx2, bar_vddv[1] + 200)
            m5.append(("VDDV", vbus)); stripes.append(("VDDV", vbus))
            if verbose:
                print("mesh2: VDDV pad bus M5 x %.1f..%.1f um, y %.1f..%.1f um (pins x %.1f..%.1f um, stripe x %.1f..%.1f um)" % (
                    bx1 / 1e3, bx2 / 1e3, yb0 / 1e3, bar_vddv[1] / 1e3, px1 / 1e3, px2 / 1e3, nk[0] / 1e3, nk[2] / 1e3))
    # pad straps: the M2 landing pins reach the top rails only (3 um of via stack); VDD: M2 + M3 + vias down over the M4 bus,
    # VSS: M3 + vias up to the end of the widened bar -> the current enters over the whole height of the bus
    m2, m3, v2, v3 = [], [], [], []
    for net, a, b in d.get("edge_pins", []):
        a, b = d["outline"][0] + a, d["outline"][0] + b
        if net == "VDD":
            S = (a, bus[1] + 300, b, bar_vdd[1]); own_y = bar_vdd[1]
        elif net == "VSS":
            S = (a, bar_vss[3], b, top_y); own_y = bar_vss[1]
        else:
            continue
        a, b = max(a, bar_vss[0]), min(b, bar_vss[2])
        # VDD: only over the parts of the M4 bus that exist (a routed M4 wire in the channel cuts the bus: via3 without M4)
        inside = [(max(a, p0 + 300), min(b, p1 - 300)) for p0, p1 in bus_parts if min(b, p1 - 300) - max(a, p0 + 300) >= 2000] if net == "VDD" else [(max(a, p0 + 300), min(b, p1 - 300)) for p0, p1 in ext4 if min(b, p1 - 300) - max(a, p0 + 300) >= 2000]
        cuts = [(r[0] - 600, r[2] + 600) for l in ("m2", "m3") for r in d.get(l, [])
                if r[2] + 600 > a and r[0] - 600 < b and r[3] + 600 > S[1] and r[1] - 600 < S[3] and not (r[0] >= a - 5 and r[2] <= b + 5 and r[3] >= own_y)]
        for x1, x2 in _sub(inside, cuts):
            x1, x2 = snap(x1 + 4), snap(x2 - 4)
            if x2 - x1 < 2000:
                continue
            r = (x1, S[1], x2, S[3]); m3.append(r); m2.append(r)
            for lst in (v2, v3):                # 0.4 um to the via stack on the rail (its own via array)
                lst.append((x1 + 100, S[1] + 400, x2 - 100, S[3] - 400))
    if vbus:
        # one M3 bar under the VDDV bar over the whole pin group (the six pin pieces become one): M3 + M4 carry the
        # current of the pins east of the bus sideways (the bar alone: 3 um of M4)
        # ... and on west to the stripes that take the current to the VCO row (the bar between them: 2.6 mA/um in M4 alone)
        wx = min([px1] + [r[0] for r in vst if px1 - 300000 < r[0] < px1])
        cuts = sorted((q[0] - 600, q[2] + 600) for q in d.get("m3", []) if q[3] + 600 > bar_vddv[1] and q[1] - 600 < bar_vddv[3]
                      and q[2] > wx and q[0] < px2 and not (q[1] >= bar_vddv[1] - 5 and q[3] <= bar_vddv[3] + 5 and q[0] >= px1 - 5 and q[2] <= px2 + 5))
        for a, b in _sub([(wx, px2)], cuts):
            if b - a >= 3000:
                m3.append((a, bar_vddv[1], b, bar_vddv[3]))
                v3.append((a + 100, bar_vddv[1] + 400, b - 100, bar_vddv[3] - 400))
        # ... and a Metal2 bar under that, west of the pins (the pins themselves are Metal2): between the bus and the stripes
        # further west the bar is crossed by VSS stripes in Metal5, so Metal2 + Metal3 + Metal4 carry the current there
        cuts2 = sorted((q[0] - 600, q[2] + 600) for q in d.get("m2", []) if q[3] + 600 > bar_vddv[1] and q[1] - 600 < bar_vddv[3]
                       and q[2] > wx and q[0] < px1)
        for a, b in _sub([(wx, px1 - 1000)], cuts2):
            for a3, b3 in _sub([(wx, px2)], cuts):
                x1, x2 = max(a, a3), min(b, b3)
                if x2 - x1 >= 3000:
                    m2.append((x1, bar_vddv[1], x2, bar_vddv[3]))
                    v2.append((x1 + 100, bar_vddv[1] + 400, x2 - 100, bar_vddv[3] - 400))
    if verbose:
        print("mesh2: %d slots (%s), %d stripe rects, %d rail contacts, %d bridges, M4 bus %d parts with %d via arrays" % (
            len(slots), "%d shared gaps, %d rail extensions, %d rungs, " % (nshare, next_, nrung) + " ".join("%d:%s" % (k, s["net"]) for k, s in sorted(slots.items()) if s["net"] == "VDDV" or k in SWAP), nstr, nrail, nbr, len(m4) - 1, nv_bus))
    return dict(m5=m5, v4=v4, m4=m4, pins=pins, stripes=stripes, m2=m2, m3=m3, v2=v2, v3=v3)


def inputs(top):
    rl = pm.rails(top); yb = max(r[3] for n, r in rl) - 60000          # M2 - M4 of the routed macro: only the top band is looked at
    return dict(rails=rl, m5=[r for l, r in top.flat(["metal5"])], mim=[r for l, r in top.flat(["mimcap"])],
                m4=[r for l, r in top.flat(["metal4"])], m4x=[r for l, r in top.flat(["via3", "via4"])], m3=[r for l, r in top.flat(["metal3"]) if r[3] > yb],
                m2=[r for l, r in top.flat(["metal2"]) if r[3] > yb], edge_pins=list(getattr(top, "edge_pins", [])),
                spines=list(top.spines), outline=top.outline,
                uses=[(c.name, i, x, y, o, c.bbox()) for c, i, x, y, o in top.uses])


def mesh(top, verbose=True):
    d = inputs(top)
    if os.environ.get("MESH_DUMP"):
        import pickle
        pickle.dump(d, open(os.environ["MESH_DUMP"], "wb"))
    p = plan(d, verbose)
    for net, r in p["m5"]:
        top.rect("m5", *r)
    for r in p["v4"]:
        top.rect("v4", *r)
    for r in p["m4"]:
        top.rect("m4", *r)
    for l in ("m2", "m3", "v2", "v3"):
        for r in p[l]:
            top.rect(l, *r)
    for net, r in p["pins"]:
        top.label("m5", *r, net, port=True)
    return p["stripes"]
