"""0p5x1 COB mezzanine 用ブレークアウト基板 (KiCad 10) を生成する。

  python3 scripts/gen_pcb.py   (プロジェクトディレクトリで実行)

J1: HC-PBB40C-70DS-0.4V-3.0-02 (mezzanine 側 70DP プラグの相手)
J2: 2x35 2.54mm ヘッダ (コネクタ 1..35)   各信号を同じ列の 2 ピン (2c-1 内側, 2c 外側) に出す
J3: 2x35 2.54mm ヘッダ (コネクタ 36..70)
VDD/GND は共通化しない。配線は F.Cu の単層、交差なしの扇形。
"""
import os
import sys

import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pinmap import MEZZ_OF_RECEPT, PARTS, SIGNALS, header_of  # noqa: E402
from gen_sch import J1_DESC, sym_uuid  # noqa: E402

PRJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(PRJ, "breakout_0p5x1.kicad_pcb")
SYSFP = "/usr/share/kicad/footprints"

MM = pcbnew.FromMM
CX, CY = 100.0, 100.0
PITCH = 2.54
ROW_IN = 10.16            # 内側ヘッダ列の中心からの距離
ROW_OUT = ROW_IN + PITCH  # 外側ヘッダ列
W_FAN = 0.15              # 0.4mm ピッチ部の配線幅
W_HDR = 0.30              # ヘッダ内側-外側列の接続幅
LVL_PITCH = 0.30          # 扇形の水平段の間隔
LVL_START = 0.50          # パッド端から最初の水平段まで
CH_CONN = 0.40            # コネクタ側の 45 度面取り量
CH_HDR = 1.00             # ヘッダ側の 45 度面取り量
PAD_EDGE = 1.54 + 0.35    # コネクタパッド外端の y (中心から)
BX, BY = 52.0, 25.0       # 基板外形の半幅/半高
HOLE_X, HOLE_Y = 48.5, 21.0

board = pcbnew.CreateEmptyBoard() if hasattr(pcbnew, "CreateEmptyBoard") else pcbnew.BOARD()


def P(x, y):
    return pcbnew.VECTOR2I(MM(x), MM(y))


nets = {}


def net(name):
    if name not in nets:
        n = pcbnew.NETINFO_ITEM(board, "/" + name)
        board.Add(n)
        nets[name] = n
    return nets[name]


def load(lib, name):
    fp = pcbnew.FootprintLoad(lib, name)
    if fp is None:
        raise SystemExit(f"footprint not found: {lib}:{name}")
    return fp


def place(fp, ref, value, libnick, x, y, rot=0.0, back=False):
    fp.SetReference(ref)
    fp.SetPath(pcbnew.KIID_PATH(f"/{sym_uuid(ref)}"))
    fp.SetValue(value)
    fp.SetFPID(pcbnew.LIB_ID(libnick, fp.GetFPIDAsString().split(":")[-1]))
    board.Add(fp)
    fp.SetPosition(P(x, y))
    if back:
        fp.Flip(P(x, y), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    fp.SetOrientationDegrees(rot)
    return fp


def pad(fp, num):
    return [p for p in fp.Pads() if p.GetNumber() == str(num)][0]


def pos_mm(p):
    v = p.GetPosition()
    return round(pcbnew.ToMM(v.x), 4), round(pcbnew.ToMM(v.y), 4)


def place_header(ref, x1, y1, dx_col, dy_pair):
    """pad1 を (x1,y1) に、pad2 を pad1+dy_pair に、pad3 を pad1+dx_col に置く向きを探す。"""
    want = {1: (x1, y1), 2: (x1, y1 + dy_pair), 3: (x1 + dx_col, y1)}
    fp = load(SYSFP + "/Connector_PinHeader_2.54mm.pretty",
              "PinHeader_2x35_P2.54mm_Vertical")
    place(fp, ref, "Conn_02x35", "Connector_PinHeader_2.54mm", 0, 0)
    for side in range(2):
        if side:
            fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        for rot in (0, 90, 180, 270):
            fp.SetOrientationDegrees(rot)
            p1 = pos_mm(pad(fp, 1))
            fp.Move(P(x1 - p1[0], y1 - p1[1]))
            if all(abs(pos_mm(pad(fp, n))[0] - w[0]) < 1e-3 and
                   abs(pos_mm(pad(fp, n))[1] - w[1]) < 1e-3 for n, w in want.items()):
                return fp
    raise SystemExit(f"{ref}: no orientation matches")


def track(pts, w, n, layer=pcbnew.F_Cu):
    for a, b in zip(pts, pts[1:]):
        if a == b:
            continue
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(P(*a))
        t.SetEnd(P(*b))
        t.SetWidth(MM(w))
        t.SetLayer(layer)
        t.SetNet(n)
        board.Add(t)


def text(s, x, y, size=0.8, rot=0.0, layer=pcbnew.F_SilkS, justify=None):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(s)
    t.SetPosition(P(x, y))
    t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size)))
    t.SetTextThickness(MM(size * 0.15))
    t.SetTextAngleDegrees(rot)
    if justify == "left":
        t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
    elif justify == "right":
        t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_RIGHT)
    if layer == pcbnew.B_SilkS:
        t.SetMirrored(True)
    board.Add(t)


def rect(x0, y0, x1, y1, layer, w=0.12):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_RECT)
    s.SetStart(P(x0, y0))
    s.SetEnd(P(x1, y1))
    s.SetLayer(layer)
    s.SetWidth(MM(w))
    board.Add(s)


def seg(x0, y0, x1, y1, layer, w=0.12):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(P(x0, y0))
    s.SetEnd(P(x1, y1))
    s.SetLayer(layer)
    s.SetWidth(MM(w))
    board.Add(s)


def circle(x, y, r, layer, filled=False, w=0.12):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_CIRCLE)
    s.SetCenter(P(x, y))
    s.SetEnd(P(x + r, y))
    s.SetLayer(layer)
    s.SetWidth(MM(w))
    if filled:
        s.SetFilled(True)
    board.Add(s)


# ---- 設計ルール (JLCPCB 等の標準 2 層で通る値) ----
ds = board.GetDesignSettings()
ds.m_MinClearance = MM(0.125)
ds.m_TrackMinWidth = MM(0.127)
ds.m_ViasMinSize = MM(0.45)
ds.m_MinThroughDrill = MM(0.3)
ds.m_CopperEdgeClearance = MM(0.3)
nc = ds.m_NetSettings.GetDefaultNetclass()
nc.SetClearance(MM(0.125))
nc.SetTrackWidth(MM(W_FAN))

# ---- 部品配置 ----
j1 = place(load(os.path.join(PRJ, "Breakout.pretty"),
                "CONN-SMD_70P-P0.40_HC-PBB40C-70DS-0.4V-3.0-02"),
           "J1", "B2B_70P_0.4mm_receptacle_3.0mm", "Breakout", CX, CY)
j1.SetField("Description", J1_DESC)
# J2: 下側。列 c は左から右、奇数ピンが内側列
j2 = place_header("J2", CX - 17 * PITCH, CY + ROW_IN, +PITCH, +PITCH)
# J3: 上側。列 c は右から左 (コネクタ 36 が右端)、奇数ピンが内側列
j3 = place_header("J3", CX + 17 * PITCH, CY - ROW_IN, -PITCH, -PITCH)
hdr = {"J2": j2, "J3": j3}
for ref, fp in (("J1", j1), ("J2", j2), ("J3", j3)):
    for k, v in PARTS[ref].items():
        fp.SetField(k, v)
        fp.GetField(k).SetVisible(False)

for i, (hx, hy) in enumerate([(-1, -1), (1, -1), (-1, 1), (1, 1)]):
    h = load(SYSFP + "/MountingHole.pretty", "MountingHole_3.2mm_M3")
    place(h, f"H{i + 1}", "MountingHole", "MountingHole",
          CX + hx * HOLE_X, CY + hy * HOLE_Y)
    h.Reference().SetVisible(False)

# ---- ネット割り当てと配線 ----
for pin in range(1, 71):
    n = net(SIGNALS[pin])
    href, col = header_of(pin)
    cp = pad(j1, pin)
    cp.SetNet(n)
    hi, ho = pad(hdr[href], 2 * col - 1), pad(hdr[href], 2 * col)
    hi.SetNet(n)
    ho.SetNet(n)

    xp, yp = pos_mm(cp)
    xi, yi = pos_mm(hi)
    xo, yo = pos_mm(ho)
    sgn = 1 if yi > CY else -1          # 下側 +1 / 上側 -1
    # 中央からの距離で段を決める: 外側のピンほどコネクタ寄りで曲がる
    k = (pin - 1) if pin <= 35 else (pin - 36)
    k = min(k, 34 - k)                   # 0 (端) .. 17 (中央)
    lvl = CY + sgn * (PAD_EDGE + LVL_START + k * LVL_PITCH)
    if abs(xp - xi) < 1e-6:
        track([(xp, yp), (xi, yi)], W_FAN, n)
    else:
        # 45 度の面取り: コネクタ側 CH_CONN、ヘッダ側 CH_HDR
        dx = 1 if xi > xp else -1
        track([(xp, yp),
               (xp, lvl - sgn * CH_CONN),
               (xp + dx * CH_CONN, lvl),
               (xi - dx * CH_HDR, lvl),
               (xi, lvl + sgn * CH_HDR),
               (xi, yi)], W_FAN, n)
    track([(xi, yi), (xo, yo)], W_HDR, n)

    # シルク: 外側列の外にメザニン側ピン番号:信号名 (メザニン表向き上から見た時計回り配列)
    mpin = MEZZ_OF_RECEPT[pin]
    lab = f"{mpin}:{SIGNALS[pin]}"
    ly = yo + sgn * 1.4
    text(lab, xo, ly, 0.8, 90, pcbnew.F_SilkS, "right" if sgn > 0 else "left")
    text(lab, xo, ly, 0.8, 90, pcbnew.B_SilkS, "left" if sgn > 0 else "right")

# ---- 外形・シルク ----
rect(CX - BX, CY - BY, CX + BX, CY + BY, pcbnew.Edge_Cuts, 0.1)
# mezzanine (16 x 14 mm) の載る位置 (90° CW 回転して装着: メザニン 1 番ピンが左上 = J1 パッド 70 側)
for sx in (-1, 1):
    for sy in (-1, 1):
        x0, y0 = CX + sx * 8, CY + sy * 7
        seg(x0, y0, x0 - sx * 2, y0, pcbnew.F_SilkS, 0.15)
        seg(x0, y0, x0, y0 - sy * 2, pcbnew.F_SilkS, 0.15)
text("mezzanine 16x14", CX, CY - 7.8, 0.8)
rect(CX - 8, CY - 7, CX + 8, CY + 7, pcbnew.F_Fab, 0.1)
# メザニン 1 番ピン位置 (左上 = J1 パッド 70 側; 装着後も枠外から視認できるよう枠左上にも表示)
circle(CX - 8.9, CY - 1.54, 0.3, pcbnew.F_SilkS, filled=True)
text("1", CX - 8.9, CY - 2.8, 0.8)
circle(CX - 8.7, CY - 6.7, 0.35, pcbnew.F_SilkS, filled=True)
text("MEZZ 1", CX - 9.4, CY - 6.7, 0.8, justify="right")
text("wafer.space 0p5x1 COB", CX - 25, CY - 0.8, 1.2)
text("breakout rev B", CX - 25, CY + 1.0, 1.0)
text("each pin x2, no common GND/VDD", CX + 25, CY, 0.9)
text("J2", CX - 17 * PITCH - 2.4, CY + ROW_IN + 1.27, 1.0)
text("J3", CX + 17 * PITCH + 2.4, CY - ROW_IN - 1.27, 1.0)

pcbnew.SaveBoard(OUT, board)
print("saved", OUT, "nets:", len(nets))
