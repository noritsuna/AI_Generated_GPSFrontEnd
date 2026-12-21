# ユーザー作成のパッドリング用セル (元の GDS)

以前の作業ディレクトリ `GPS_v3/gds/` にあったものを取り込んだもの (2026-11-29) に、2026-12-06 にユーザーが作り直した電源供給用セルを加えたものです。形状は変えていません。

| ファイル | 内容 | SHA-256 (先頭) |
|---|---|---|
| `fill10_noVDD.gds` | VDD 切離し用 fill (10 × 350 µm)。リングの DVDD / VDD レールを切る。DVSS / VSS は連続 | `07aa5fb1ac04…` |
| `fill10_supplyVDD.gds` | VDD レールの電源供給用 fill (10 × 350 µm)。コア側の端に M5 の取り出し口を持ち、VDD レールだけにつながる (2026-12-06 に作り直した版。以前の版 `c78af7be4eb4…` は VDD と DVDD をつないでいた) | `f0953e0ad5c4…` |
| `fill10_supplyDVDD.gds` | DVDD レールの電源供給用 fill (10 × 350 µm)。コア側の端に M5 の取り出し口を持ち、DVDD レールだけにつながる (2026-12-06 に追加) | `d7ee38000b18…` |
| `pad_noEMC.gds` | ユーザー作成のアナログ用パッドセル (75 × 350 µm、ピン `ASIG5V`)。VSS と DVSS のレールは互いに切れていて、DVDD / VDD のレールはない。rev.5 のチップでは使っていません | — |
| `pad_conn.gds` | パッド接続用セル (約 72 × 50 µm)。rev.5 のチップでは使っていません | — |

- チップで実際に使っている複製は `rev5_hybrid/chip/ip/gf180mcu_gnss_io/gds/` (LEF は同 `lef/`) にあります。
- フレーム上の配置は [doc/rev5_0p5x1_frame.md](../doc/rev5_0p5x1_frame.md) の 3 節「切離し用 fill と電源供給用 fill の位置」にあります。
- 使い方の参考にした以前のチップ (megabytebeat 同載版) のソースは [doc/ref_fill_megabytebeat/](../doc/ref_fill_megabytebeat/) にあります。
