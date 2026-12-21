#!/bin/bash
# 回路図・PCB・BOM を生成し、ERC/DRC (回路図との整合込み) を実行する。
set -euo pipefail
cd "$(dirname "$0")"
python3 scripts/gen_sch.py
python3 scripts/gen_pcb.py 2>&1 | grep -v 'memory leak' || true
mkdir -p reports bom
kicad-cli sch erc -o reports/erc.rpt breakout_0p5x1.kicad_sch | grep Found
kicad-cli pcb drc --schematic-parity -o reports/drc.rpt breakout_0p5x1.kicad_pcb | grep -i found
kicad-cli sch export bom \
  --fields '${QUANTITY},MPN,Manufacturer,DigiKey,Reference,Value,Alt' \
  --labels 'Quantity,Manufacturer Part Number,Manufacturer,Digi-Key Part Number,Customer Reference,Description,Alternate' \
  --group-by MPN --sort-field Reference --exclude-dnp \
  -o bom/breakout_0p5x1_digikey.csv breakout_0p5x1.kicad_sch
kicad-cli sch export pdf -o reports/schematic.pdf breakout_0p5x1.kicad_sch >/dev/null
kicad-cli pcb render --side top -w 2000 -h 1000 -o reports/top.png breakout_0p5x1.kicad_pcb >/dev/null 2>&1 || true

# JLCPCB 向けガーバー / ドリル (Protel 拡張子, 2 層)
rm -rf fab/gerber && mkdir -p fab/gerber
kicad-cli pcb export gerbers --layers F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts \
  --use-drill-file-origin --subtract-soldermask --no-x2 --no-netlist \
  -o fab/gerber breakout_0p5x1.kicad_pcb >/dev/null
kicad-cli pcb export drill --format excellon --drill-origin absolute --excellon-units mm \
  --excellon-zeros-format decimal --excellon-oval-format alternate --excellon-separate-th \
  --generate-map --map-format gerberx2 -o fab/gerber/ breakout_0p5x1.kicad_pcb >/dev/null
(cd fab/gerber && rm -f ../breakout_0p5x1_jlcpcb.zip && zip -q ../breakout_0p5x1_jlcpcb.zip *)
echo "gerber: fab/breakout_0p5x1_jlcpcb.zip"

# JLCPCB 実装用 BOM / CPL
mkdir -p fab/jlcpcb
kicad-cli sch export bom \
  --fields '${VALUE},${REFERENCE},${FOOTPRINT_NAME},LCSC' \
  --labels 'Comment,Designator,Footprint,LCSC Part #' \
  --group-by LCSC --sort-field Reference --exclude-dnp \
  -o fab/jlcpcb/bom_all.csv breakout_0p5x1.kicad_sch
# LCSC 品番の無い行 (手はんだのヘッダ) を除く
python3 -c 'import csv,sys; r=list(csv.reader(open(sys.argv[1]))); csv.writer(open(sys.argv[2],"w",newline=""),quoting=csv.QUOTE_ALL).writerows([r[0]]+[x for x in r[1:] if x[3]])' \
  fab/jlcpcb/bom_all.csv fab/jlcpcb/breakout_0p5x1_bom_jlcpcb.csv
rm -f fab/jlcpcb/bom_all.csv
python3 scripts/jlc_cpl.py breakout_0p5x1.kicad_pcb fab/jlcpcb/breakout_0p5x1_cpl_jlcpcb.csv 2>&1 \
  | grep -v -e 'memory leak' -e Debug -e Font || true
