"""PCB から JLCPCB の CPL (部品配置) ファイルを生成する。

  python3 scripts/jlc_cpl.py <board.kicad_pcb> <out_cpl.csv>
座標は全パッドの中心 (部品の中心) で、ガーバーと同じ絶対座標 (Y は上向き = KiCad の -y)。
LCSC 品番のある部品 (JLCPCB で実装するもの) だけを出力する。
"""
import csv
import os
import sys

import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pinmap import PARTS  # noqa: E402

board = pcbnew.LoadBoard(sys.argv[1])
rows = []
for fp in board.GetFootprints():
    ref = fp.GetReference()
    if not PARTS.get(ref, {}).get("LCSC"):
        continue
    pads = list(fp.Pads())
    xs = [pcbnew.ToMM(p.GetPosition().x) for p in pads]
    ys = [pcbnew.ToMM(p.GetPosition().y) for p in pads]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    rows.append([ref, f"{cx:.4f}mm", f"{-cy:.4f}mm",
                 "Bottom" if fp.IsFlipped() else "Top",
                 f"{fp.GetOrientationDegrees() % 360:g}"])
rows.sort()
with open(sys.argv[2], "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
    w.writerows(rows)
print("CPL:", sys.argv[2], len(rows), "parts")
