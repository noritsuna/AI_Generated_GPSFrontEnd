# GNSS AFE rev.5 (GF180MCU、wafer.space slot 0p5x1) 提出版 2026-12-11

RF 用 Gm の同相ループの発振を直した版です。作業場所 `~/GPS/rev5_hybrid_gmfix` の成果物と文書の写しです。

## 提出するファイル

| ファイル | 内容 | sha256 |
|---|---|---|
| `layout/chip_top.oas` | 提出物 (プリチェック通過後の OASIS、1.8 MB) | `4df0c3206a1ca5b5dba463d76b5a6c4b5b6d7ec2595e15eaddf018fa6818053b` |
| `layout/chip_top.gds` | 同じ内容の元の GDS (プリチェック前、134 MB) | `abb3b62b661696e0489ae983bd941b375e7930c00c1037d14eca3ecbf8c698ad` |

- トップセル `chip_top`、スロット `0p5x1`、COB (72 パッド)、PDK `gf180mcuD`。
- 元の場所: `rev5_hybrid_gmfix/chip/precheck_r5_0p5x1/chip_top.oas`、`rev5_hybrid_gmfix/chip/final_r5_0p5x1/gds/chip_top.gds`。

## 検査の結果

| 検査 | 結果 |
|---|---|
| 公式プリチェック 1.8.2 + PDK `90e033ba` (2026-12-08) | 合格 (`precheck/precheck_1.8.2_pdk90e033ba.log`) |
| 公式プリチェック 1.8.3 + PDK `18519922` (2026-12-11) | 合格。出力の OAS は 1.8.2 のときと同一 (`precheck/precheck_1.8.3_pdk18519922.log`) |
| LibreLane (DRC、LVS、アンテナ、密度、XOR、タイミング) | DRC 0、LVS 一致、セットアップ・ホールドとも余裕あり (`README.md` 6 節) |

プリチェック 1.8.3 の Magic DRC は 32,071 件を報告しますが、合否には使われません。内訳は、今回の PDK で追加されたスロット規則が 31,836 件 (大半が PDK のパッドセル)、フィルとフィル禁止層の間の間隔が 237 件で、実メタルどうしの違反は 0 件です。

## 残っている問題

トップ配線の寄生を入れた全系解析では、RF 入力がなくても TIA 出力に 4 MHz 付近の乱れが 100〜200 µV 出ます (TT −40 °C と FF −20 °C。RF 入力換算で 1〜2 µV)。

- IF 利得によらない大きさで、IF 利得を通る発振ではありません。
- LNA・Gm とミキサを通って入ります。基準クロックの 96 次高調波 (1571.328 MHz) の漏れと見ていますが、確定していません。
- 解析は起動後 9.5 µs までなので、PLL が落ち着いた定常状態で残るかは分かっていません。残った場合は受信感度が数 dB 悪くなる可能性があります。
- 実チップでの確かめ方は `TESTPORT.md` 7 節にあります。

## 文書

| ファイル | 内容 |
|---|---|
| `README.md` / `README_EN.md` | 全体のまとめ (仕様、検証結果、既知の問題、経緯) |
| `TESTPORT.md` / `TESTPORT_EN.md` | テスト端子と立上げの手順 |
| `RESULT.md` | 特性の一覧 |
| `doc/rev5_verify_20261130.md` | 検証の詳細 |
| `doc/rev5_0p5x1_frame.md` | パッドフレームとチップの組立て、物理検証 |
| `doc/rev5_pinout_regmap.md` | ピン配置とレジスタ |
| `doc/rev5_schematics.md` | 回路図の説明 |
| `doc/bonding_0p5x1.csv` / `.png` | ボンディング表と図 |

文書の中の `rev5_hybrid_gmfix/…` などのパスは、作業場所 `~/GPS` からの相対パスです。
