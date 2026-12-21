"""0p5x1 COB ブレークアウトの回路図 (KiCad 10) と J1 用シンボルライブラリを生成する。

  python3 scripts/gen_sch.py   (プロジェクトディレクトリで実行)

接続はすべてピン端のネットラベルで表す。ネット名は pinmap.SIGNALS (GND はピン番号付き)。
"""
import os
import re
import sys
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pinmap import PARTS, SIGNALS, header_of  # noqa: E402

PRJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = "breakout_0p5x1"
SYSSYM = "/usr/share/kicad/symbols"
FP_J1 = "Breakout:CONN-SMD_70P-P0.40_HC-PBB40C-70DS-0.4V-3.0-02"
FP_HDR = "Connector_PinHeader_2.54mm:PinHeader_2x35_P2.54mm_Vertical"
FP_HOLE = "MountingHole:MountingHole_3.2mm_M3"
J1_DESC = ("HCTL 70-pin 0.4mm board-to-board receptacle, "
           "mates wafer.space 0p5x1 mezzanine (HC-PBB40C-70DP)")
ROOT = str(uuid.uuid5(uuid.NAMESPACE_URL, "breakout_0p5x1/root"))
_n = 0


def uid():
    global _n
    _n += 1
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"breakout_0p5x1/{_n}"))


def block(text, start):
    d = 0
    for j in range(start, len(text)):
        if text[j] == "(":
            d += 1
        elif text[j] == ")":
            d -= 1
            if d == 0:
                return text[start:j + 1]
    raise ValueError


def sys_symbol(lib, name):
    s = open(f"{SYSSYM}/{lib}.kicad_sym").read()
    i = s.index(f'\t(symbol "{name}"\n')
    b = block(s, i + 1)
    return b.replace(f'(symbol "{name}"', f'(symbol "{lib}:{name}"', 1)


def pins_of(sym):
    """シンボル内のピン: number -> (x, y, angle) (ライブラリ座標, y 上向き)。"""
    out = {}
    for m in re.finditer(r'\(pin \w+ \w+\s*\(at ([-\d.]+) ([-\d.]+) ([-\d.]+)\)'
                         r'.*?\(number "([^"]+)"', sym, re.S):
        out[m.group(4)] = (float(m.group(1)), float(m.group(2)), float(m.group(3)))
    return out


def font(size=1.27, extra=""):
    return f"(effects (font (size {size} {size})){extra})"


def j1_symbol(libname):
    """J1 (70 ピン) のシンボル。左 1..35 (上から), 右 70..36 (上から)。ピン名 = 信号名。"""
    pins = []
    for n in range(1, 71):
        if n <= 35:
            x, ang, y = -20.32, 0, 43.18 - 2.54 * (n - 1)
        else:
            x, ang, y = 20.32, 180, -43.18 + 2.54 * (n - 36)
        pins.append(
            f'\t\t\t(pin passive line (at {x:g} {y:g} {ang}) (length 5.08)\n'
            f'\t\t\t\t(name "{SIGNALS[n]}" {font()})\n'
            f'\t\t\t\t(number "{n}" {font()})\n\t\t\t)')
    short = libname.split(":")[-1]
    return f'''	(symbol "{libname}"
		(pin_names (offset 1.016))
		(exclude_from_sim no) (in_bom yes) (on_board yes)
		(property "Reference" "J" (at 0 46.99 0) {font()})
		(property "Value" "HC-PBB40C-70DS-0.4V-3.0-02" (at 0 -46.99 0) {font()})
		(property "Footprint" "{FP_J1}" (at 0 0 0) {font(extra=" (hide yes)")})
		(property "Datasheet" "" (at 0 0 0) {font(extra=" (hide yes)")})
		(property "Description" "{J1_DESC}" (at 0 0 0) {font(extra=" (hide yes)")})
		(symbol "{short}_0_1"
			(rectangle (start -15.24 45.72) (end 15.24 -45.72)
				(stroke (width 0.254) (type default)) (fill (type background)))
		)
		(symbol "{short}_1_1"
{chr(10).join(pins)}
		)
	)'''


def sym_uuid(ref):
    """シンボルの UUID (gen_pcb.py が同じ値で footprint のリンクを張る)。"""
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"breakout_0p5x1/sym/{ref}"))


def place_symbol(lib_id, ref, value, fp, x, y, pins, in_bom=True, desc=""):
    extra = "\n".join(
        f'\t\t(property "{k}" "{v}" (at {x:g} {y:g} 0) {font(extra=" (hide yes)")})'
        for k, v in PARTS.get(ref, {}).items())
    pin_s = "\n".join(f'\t\t(pin "{p}" (uuid "{uid()}"))' for p in pins)
    return f'''	(symbol (lib_id "{lib_id}") (at {x:g} {y:g} 0) (unit 1)
		(exclude_from_sim no) (in_bom {"yes" if in_bom else "no"}) (on_board yes) (dnp no)
		(uuid "{sym_uuid(ref)}")
		(property "Reference" "{ref}" (at {x:g} {y - 48.26:g} 0) {font()})
		(property "Value" "{value}" (at {x:g} {y + 48.26:g} 0) {font()})
		(property "Footprint" "{fp}" (at {x:g} {y:g} 0) {font(extra=" (hide yes)")})
		(property "Datasheet" "" (at {x:g} {y:g} 0) {font(extra=" (hide yes)")})
		(property "Description" "{desc}" (at {x:g} {y:g} 0) {font(extra=" (hide yes)")})
{extra}
{pin_s}
		(instances (project "{NAME}" (path "/{ROOT}" (reference "{ref}") (unit 1))))
	)'''


def label(name, x, y, pin_angle):
    # ピンが右向き (angle 0: 本体が右) のときラベルは左へ伸ばす
    if pin_angle == 0:
        ang, just = 180, "right bottom"
    else:
        ang, just = 0, "left bottom"
    return (f'\t(label "{name}" (at {x:g} {y:g} {ang}) '
            f'(effects (font (size 1.27 1.27)) (justify {just})) (uuid "{uid()}"))')


def text(s, x, y, size=2.0):
    return f'\t(text "{s}" (exclude_from_sim no) (at {x:g} {y:g} 0) {font(size)} (uuid "{uid()}"))'


def main():
    j1_lib = j1_symbol("HC-PBB40C-70DS")
    open(os.path.join(PRJ, "Breakout.kicad_sym"), "w").write(
        '(kicad_symbol_lib\n\t(version 20251024)\n\t(generator "gen_sch.py")\n'
        + j1_lib + "\n)\n")
    with open(os.path.join(PRJ, "sym-lib-table"), "w") as f:
        f.write('(sym_lib_table\n\t(version 7)\n\t(lib (name "Breakout")(type "KiCad")'
                '(uri "${KIPRJMOD}/Breakout.kicad_sym")(options "")(descr ""))\n)\n')

    j1 = j1_symbol("Breakout:HC-PBB40C-70DS")
    hdr = sys_symbol("Connector_Generic", "Conn_02x35_Odd_Even")
    hole = sys_symbol("Mechanical", "MountingHole")

    items, labels = [], []
    j1x, j1y = 210.82, 148.59
    items.append(place_symbol("Breakout:HC-PBB40C-70DS", "J1", "B2B_70P_0.4mm_receptacle_3.0mm",
                              FP_J1, j1x, j1y, [str(n) for n in range(1, 71)], desc=J1_DESC))
    for n, (px, py, pa) in pins_of(j1).items():
        labels.append(label(SIGNALS[int(n)], j1x + px, j1y - py, pa))

    hpins = pins_of(hdr)
    for ref, hx in (("J2", 86.36), ("J3", 335.28)):
        items.append(place_symbol("Connector_Generic:Conn_02x35_Odd_Even", ref, "Conn_02x35",
                                  FP_HDR, hx, j1y, list(hpins)))
    for pin in range(1, 71):
        ref, col = header_of(pin)
        hx = 86.36 if ref == "J2" else 335.28
        for hp in (2 * col - 1, 2 * col):
            px, py, pa = hpins[str(hp)]
            labels.append(label(SIGNALS[pin], hx + px, j1y - py, pa))

    for i in range(4):
        items.append(place_symbol("Mechanical:MountingHole", f"H{i + 1}", "MountingHole",
                                  FP_HOLE, 180 + 20 * i, 240, [], in_bom=False))

    notes = [
        text("wafer.space run-2 0p5x1 COB mezzanine breakout (rev B)", 25.4, 20.32, 3.0),
        text("J1 receptacle (F.Cu, 70DS) mates mezzanine plug (B.Cu, 70DP) face-up: "
             "J1 pin r <-> mezzanine pin (71 - r). GND/VDD are NOT tied together.", 25.4, 27.94),
        text("J2 (bottom) = J1 pins 1..35 (mezzanine 70..36), J3 (top) = J1 pins 36..70 "
             "(mezzanine 35..1). Each signal appears on both pins of one column (2c-1, 2c).", 25.4, 33.02),
    ]

    sch = f'''(kicad_sch
	(version 20260306)
	(generator "gen_sch.py")
	(generator_version "10.0")
	(uuid "{ROOT}")
	(paper "A3")
	(title_block
		(title "wafer.space 0p5x1 COB breakout")
		(rev "B")
	)
	(lib_symbols
{j1}
{hdr}
{hole}
	)
{chr(10).join(notes)}
{chr(10).join(labels)}
{chr(10).join(items)}
	(sheet_instances (path "/" (page "1")))
	(embedded_fonts no)
)
'''
    open(os.path.join(PRJ, NAME + ".kicad_sch"), "w").write(sch)
    print("labels:", len(labels), "symbols:", len(items))


if __name__ == "__main__":
    main()
