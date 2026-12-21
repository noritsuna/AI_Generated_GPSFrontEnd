# wafer.space run-2 0p5x1 COB ブレークアウト基板

対象: [wafer-space/chip-on-board-wire-bonded-pcbs run-2/0p5x1-cob](https://github.com/wafer-space/chip-on-board-wire-bonded-pcbs/tree/main/run-2/0p5x1-cob)
の mezzanine (16 x 14 mm、裏面に 70 ピン 0.4mm プラグ HC-PBB40C-70DP)。

## 構成

| Ref | 部品 | 内容 |
|---|---|---|
| J1 | 70P 0.4mm B2B レセプタクル (嵌合高 3.0mm) | mezzanine を上から挿す。フットプリントは公式 run-1/motherboards のもの |
| J2 | 2.54mm 2x35 ピンヘッダ (裏面実装、下側) | J1 パッド 1..35 (= mezzanine 70..36 番、右から左へ 36→70) |
| J3 | 2.54mm 2x35 ピンヘッダ (裏面実装、上側) | J1 パッド 36..70 (= mezzanine 35..1 番、左から右へ 1→35) |
| H1-H4 | M3 取付穴 | |

- **全 70 ピンを個別に引き出し**。VDD_IO / VDD_CORE / PWR_AUX / GND は基板上で一切つないでいない
  (GND は `GND_10`, `GND_18`, … とメザニンピン番号付きの別ネット)。
- **各信号は 2 ピンずつ**: ヘッダの列 c の内側ピン (2c-1) と外側ピン (2c) が同じ信号。
- **rev B (2026-12-11) 鏡像嵌合修正済み**: mezzanine 側のオスコネクタ (70DP) は裏面実装のため、ダイ面を上にして表面実装のメスコネクタ J1 (70DS) へ挿すとピン配列が鏡像反転する。wafer.space 公式マザーボードと同じ `J1 パッド r ⇔ mezzanine プラグ (71 - r) 番` に修正し、公式 `mezzanine-0p5x1.kicad_pcb` との 3D 嵌合 70/70 ピン完全一致を検証済み。
- シルクの `番号:信号名` の番号は **mezzanine コネクタ (doc/bonding_0p5x1.csv と同じ) のピン番号**。表から見て時計回り（上側 J3 が左→右に 1..35、下側 J2 が右→左に 36..70）に並ぶ。
- 2 層基板、配線は表層のみ。0.4mm ピッチ部は 0.15mm 幅 / 間隔 0.125mm 以上 (JLCPCB 等の標準仕様で可)。
  0.15mm 配線の許容電流はおよそ 0.5A (外層 1oz、温度上昇 10°C) 程度。
- 外形 104 x 50 mm。ヘッダ列間は 20.32mm (8 ピッチ) でブレッドボードの中央溝をまたげる。

## 生成と検証

```
./build.sh
```

`scripts/` の Python が回路図・PCB を生成し、ERC / DRC (回路図との整合込み) と DigiKey 用 BOM
(`bom/breakout_0p5x1_digikey.csv`) を出力する。ピン割り当ては `scripts/pinmap.py`。

## 注意

- J1 の HCTL 品 (HC-PBB40C-70DS-0.4V-3.0-02) は DigiKey で扱いがないため、BOM には
  Hirose DF40HC(3.0)-70DS-0.4V(51) を記載している。HCTL の HC-PBB40C は DF40 互換品とみられるが、
  **HCTL プラグとの嵌合と、このフットプリント (HCTL 用) へのはんだ付けは未確認**。
  確実なのは LCSC で HCTL 品を買うこと。
- mezzanine の表面 `'1'` マーク（1 番ピン側）を、本基板シルクの **`MEZZ 1` / 左上 `1` マーク（J1 の 70 番ピン側）** に合わせて表向きのまま真上から挿す（mezzanine を時計回り 90° 回転させた向き）。※J1 フットプリント左下の小さい三角は SMD リフロー実装時の J1 レセプタクル 1 番ピン位置。
