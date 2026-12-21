# 参考: 電源供給用 fill の使い方 (megabytebeat 同載版のソース)

以前の作業ディレクトリ `GPS_v3/` (GNSS AFE rev.4b と megabytebeat を同じ 0p5x1 フレームに載せた版) から、
fill の使い方が分かるファイルだけを取り込んだものです (2026-11-29)。**参考資料で、現行チップのビルドには使いません。**

| ファイル | 元の場所 (`GPS_v3/` 以下) | 見るところ |
|---|---|---|
| `chip_top.sv` | `chip/src/` | `brk_vdd_e` / `brk_vdd_w` (`fill10_noVDD`) と `sup_vdd_e0..2` / `sup_vdd_w0..2` (`fill10_supplyVDD`) のインスタンス |
| `pad_cfg.tcl` | `chip/librelane/` | 上記セルをパッドリングのどこに置くか (`place_pad`) |
| `analog_straps.py` | `chip/librelane/plugins/librelane_plugin_gnss/` | `fill10_supplyVDD` の取り出し口からコアへ M5 でつなぐ処理 |
| `fill10_supplyVDD.lef`、`fill10_noVDD.lef` | `chip/ip/gf180mcu_gnss_io/lef/` | セルの端子 (前者 `DVDD / DVSS / VSS`、後者 `DVSS / VSS`) |

その版では、`fill10_noVDD` 2 個で GNSS のデジタル電源と megabytebeat の電源を切り離し、`fill10_supplyVDD` 6 個からコアへ電源を取り出していました。
現行の rev.5 (0p5x1) では向きが逆で、コアの VDD リングから `fill10_supplyVDD` 経由でリングの各区間に給電しています
([../rev5_0p5x1_frame.md](../rev5_0p5x1_frame.md) 3 節)。
