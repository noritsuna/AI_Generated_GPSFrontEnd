# GF180MCU スパイラルインダクタ自動生成 ＋ OpenEMS 3D EM シミュレーションツール

GF180MCU（5 層メタル、`Metal5` 30kÅ = 3.0 µm 厚膜トップメタル / `gf180mcuD` 11kÅ 互換）プロセス向けに、**LC-VCO**（対称差動・センタータップ付き）および **インダクタ負荷 / ソースデジェネレーション LNA**（単相）用スパイラルインダクタの GDS 自動生成・公式 KLayout DRC / `MSLOT.1` 検証・OpenEMS 3D FDTD 電磁界（EM）シミュレーションを一貫して行うスクリプト群です。

---

## 1. ディレクトリ構成

| ファイル | 役割 |
|---|---|
| `gen_inductor.py` | パラメトリック・スパイラルインダクタ GDS + メタデータ JSON 自動生成スクリプト |
| `drc_check.py` | GF180MCU 公式 KLayout DRC（`5LM/30K` & `5LM/11K` + `MSLOT.1`）検証ランナー |
| `sim_openems.py` | OpenEMS + CSXCAD 3D FDTD 電磁界シミュレータ（`diff` モード / 2-port `.s2p` + SPICE $\pi$ モデル抽出） |
| `out/` | 検証済み生成サンプル（GDS / JSON / DRC レポート / OpenEMS プロット / `.s2p` / `_pi.spice`） |
| `gen_teg_7pad.py` | 横 7 パッド仕様（`80×80 µm`・隙間 `20 µm`・`[VSS, A_P1, A_P2, A_CT, B_P1, B_P2, B_CT]`・`M4` 配線）の独立 GDS TEG 一括生成（ガード無し・M1〜M5 開ループ・M1〜M5 閉ループの 3 版同時出力） |
| `plot_teg_7pad.py` | 横 7 パッド独立 GDS 全 13 ファイルの 3 版比較一覧プロット描画スクリプト |
| `teg_7pad/` | 横 7 パッド独立 GDS 一式（`teg7p_cal_open_short.gds`、`no_guard/`、`with_guard_open/`、`with_guard_closed/` 各 4 件、全 13 GDS 接続性・DRC 0 violations） |
| `gen_teg.py` | 次期 LC-VCO 向け対称差動インダクタ 10 セル統合 TEG（West–East GSG 版）一括生成・接続性検証 |
| `run_teg_em.py` | TEG 全 7 DUT の OpenEMS 3D FDTD 一括抽出スクリプト（`--mesh-cell 2.0 µm`） |
| `deembed_teg.py` | VNA 実測 `.s2p` 用 Koolen Open-Short ディエンベディング＆RF 特性抽出スクリプト |
| `plot_teg.py` | TEG フロアプラン・拡大図・OpenEMS 比較グラフ描画スクリプト |
| `teg/` | 生成済み LC-VCO インダクタ TEG 一式（`ind_teg_top.gds`、個別セル、OpenEMS `.s2p` / `_pi.spice`） |
| `TEG_README.md` | 次期 LC-VCO 用対称インダクタ TEG の仕様・DRC/EM 検証結果・実測手順書 |
| `README.md` | 本ドキュメント（仕様・設計ルール・使い方・検証結果） |

---

## 2. 設計仕様と GF180MCU ルール準拠内容

### 2.1 対応トポロジ・形状
- **コイル形状**:
  - `--shape oct`（八角形）：5 nm グリッド完全整列・全斜辺が厳密な 45.000°（`|dx| == |dy|`）。正方形より同インダクタンスあたりの配線長が短く高 $Q$。
  - `--shape sq`（正方形）：小面積・高密度レイアウト向け。
- **トポロジ**:
  - `--topology sym`（対称差動・Danesh/Long 型交互クロスオーバ）：LC-VCO タンク向け。各ターン遷移を北・南で交互に `Metal5` オーバーパス / `Metal4` アンダーパスで入れ替え、両ポート間の電気的対称性を確保（2026-12-13 修正: `Metal4` アンダーパスを `P1` 側・`P2` 側の半分へ交互に振り分ける。3 ターンで `CT` から見た左右の DC 抵抗差 0.0 %。交差が奇数個になる偶数ターンでは 1 本分の差が残る）。`--center-tap` で最内周中央から `Metal3` ブリッジ経由で北側へセンタータップ（`CT`）を引き出し可能（偶数ターン・奇数ターン両対応）。
  - `--topology single`（単相アルキメデス型スパイラル）：LNA 負荷・ソースインダクタ向け。南東辺で各ターンが厳密に間隔 $S$ を保って内周へ遷移（並列 45° ジョグ干渉ゼロ）し、最内周から `Via4` アレイ → `Metal4` アンダーパスで南側 `P2` へ直線引き出し。

### 2.2 GF180MCU レイヤーマップと 3D スタックアップ
`$HOME/pdk/gf180mcuD/libs.tech/klayout/tech/gf180mcu.lyp` および `magic/gf180mcuD-extract.tech` に基づく正確な GDS 番号・断面高さを使用しています。

| レイヤー名 | GDS (L/DT) | $z$ 範囲 [µm] | 膜厚 [µm] | シート抵抗 / 導電率 | 用途 |
|---|---|---|---|---|---|
| Si Substrate (p-sub) | — | `-100 .. 0.0` | `100` | $\varepsilon_r = 11.9$, $\sigma = 10\text{ S/m}$ (`10 Ω·cm`) | 基板損失・渦電流モデル |
| SiO2 ILD | — | `0.0 .. 11.5` | `11.5` | $\varepsilon_r = 4.1$ | 層間絶縁膜 |
| `COMP` / `Pplus` | `22/0`, `31/0` | `0.0` | — | — | P-sub ガードリング基板タップ |
| `Contact` | `33/0` | `0.0 .. 1.23` | `1.23` | `0.22 × 0.22 µm` アレイ | ガードリング基板コンタクト |
| `Metal1` | `34/0` (`34/10` label) | `1.23 .. 1.78` | `0.55` | `90 mΩ/sq` ($\sigma = 2.02\times 10^7\text{ S/m}$) | ガードリング配線（`GND`） |
| `Metal3` / `Via3` | `42/0`, `40/0` | `3.53 .. 4.08` | `0.55` | `90 mΩ/sq` | 差動 `--center-tap` 引き出し（`M4` 交差回避） |
| `Metal4` | `46/0` (`46/10` label) | `4.68 .. 5.23` | `0.55` | `90 mΩ/sq` ($\sigma = 2.02\times 10^7\text{ S/m}$) | アンダーパス / クロスオーバ下部 |
| `Via4` | `41/0` | `5.23 .. 5.83` | `0.60` | `0.26 × 0.26 µm` アレイ | `Metal5`–`Metal4` 接続 |
| **`Metal5` (`30K` 厚膜)** | `81/0` (`81/10` label) | **`5.83 .. 8.83`** | **`3.00`** | **`~11 mΩ/sq`** ($\sigma = 3.03\times 10^7\text{ S/m}$) | **メインスパイラル（主仕様）** |
| `Metal5` (`11K/9K` 比較) | `81/0` | `5.83 .. 6.83` | `1.00` | `40 mΩ/sq` ($\sigma = 2.50\times 10^7\text{ S/m}$) | `gf180mcuD` 標準膜厚比較用 |
| `Metal1_BLK`〜`Metal5_BLK` | `34/5, 36/5, 42/5, 46/5, 81/5` | — | — | — | CMP ダミーメタル自動発生禁止領域 |
| `IND_MK` | `151/5` | — | — | — | インダクタ認識マーカー（`--no-ind-mk` で省略可） |

### 2.3 DRC / `MSLOT.1` / ガードリング設計ポリシー
- **30kÅ 厚膜ルール (`MT30.*`)**:
  - 最小配線幅 `W >= 2.2 µm`（`MT30.1a/b` 準拠）、最小配線間隔 `S >= 2.0 µm`（`MT30.2/3/4` 1.8 µm にマージン付加）。
  - `Via4` は厳密に `0.26 × 0.26 µm`（`V4.1`）、ピッチ `0.64 µm`（間隔 `0.38 µm >= 0.36 µm`、`V4.2b` 4×4 以上アレイ準拠）、エンクロージャ `0.40 µm`（`MT30.5/6` 準拠）。
- **`MSLOT.1`（メタル幅上限 30 µm / スロット不要ルール）準拠**:
  - ジェネレータ側で `W <= 28.0 µm` を強制し、生成直後に KLayout 幾何演算で X/Y 両方向に 30 µm 超の連続メタル領域が存在しないことを自動セルフチェックします。
- **P-sub〜`Metal5` フルスタック開放ガードリング（デフォルト `--guard-ring open --guard-stack m5 --guard-gap 40`）**:
  - `COMP` + `Pplus`（片側 `0.20 µm >= 0.16 µm` `PP.5dii`）+ `Contact` + `Metal1` + `Via1` + `Metal2` + `Via2` + `Metal3` + `Via3` + `Metal4` + `Via4` + `Metal5` の全 5 層メタル垂直シールド壁（幅 `5 µm`、離隔 `40 µm`）を構成し、側面・基板ノイズを遮蔽します（`--guard-stack m1` で従来の M1 のみも選択可能）。
  - **開放ループ（C 字型）をデフォルト採用**：閉ループにするとコイルの磁束でガードリング自体に 1 ターン二次短絡電流（渦電流）が誘導され、RF の $Q$ 値が大きく低下するため、北側に開放スリットを設けています（`--guard-ring closed` / `none` も選択可能）。`--feed-layer m4`（デフォルト）により南側 `M4` 引き出し線が `M5` ガード壁の下をクリーンに通過します。
- **ダミーメタル禁止層 (`Metal1_BLK`〜`Metal5_BLK`) ＆ `IND_MK (151/5)`**:
  - コイル＋ガードリング＋給電線全体から `--blk-margin`（デフォルト `10 µm`）外側まで `Metal1_BLK`〜`Metal5_BLK` と **`IND_MK (151/5)`** を自動付与し、チップ統合時のダミーメタルおよびダミー `COMP` / `Poly2` 充填による渦電流・寄生容量増加を防止します。

---

## 3. 環境と使い方

### 3.1 実行環境（OpenEMS Python venv）
本ツールのすべてのスクリプトは OpenEMS + KLayout + Matplotlib が入った venv で実行します。

```bash
export PATH="$HOME/tools/openEMS/bin:$PATH"
export LD_LIBRARY_PATH="$HOME/tools/openEMS/lib:$LD_LIBRARY_PATH"
PY="$HOME/tools/openEMS/venv/bin/python3"
```

### 3.2 スパイラルインダクタ生成 (`gen_inductor.py`)

```bash
# 例 1: LC-VCO 向け 八角形・対称差動・センタータップ付き (3 ターン, W=10um, S=3um, Din=120um)
$PY /home/noritsuna/GPS/inductor/gen_inductor.py \
  --shape oct --topology sym --turns 3 --width 10 --space 3 --inner-diam 120 \
  --center-tap --guard-ring open --name vco_oct_sym_3t

# 例 2: LNA 向け 八角形・単相 (3 ターン, W=10um, S=3um, Din=120um)
$PY /home/noritsuna/GPS/inductor/gen_inductor.py \
  --shape oct --topology single --turns 3 --width 10 --space 3 --inner-diam 120 \
  --guard-ring open --name lna_oct_single_3t

# 例 3: 正方形・対称差動 (3 ターン, W=10um, S=3um, Din=100um)
$PY /home/noritsuna/GPS/inductor/gen_inductor.py \
  --shape sq --topology sym --turns 3 --width 10 --space 3 --inner-diam 100 \
  --center-tap --name test_sq_sym_3t
```

主なオプション（`gen_inductor.py` デフォルト値）:
- `--shape {oct,sq}`, `--topology {sym,single}`, `--turns N`（デフォルト `3`）
- `--width W`（`2.2..28.0 µm`, デフォルト `10.0`）, `--space S`（`>= 2.0 µm`, デフォルト `3.0`）, `--inner-diam Din`（デフォルト `100.0`）
- `--center-tap`（`sym` 専用）, `--port-gap G`（デフォルト `6.0 µm`）, `--feed-len L`（デフォルト `55.0 µm`）, `--feed-layer {m4,m5}`（デフォルト `m4`）
- `--guard-ring {open,closed,none}`（デフォルト `open`）, `--guard-stack {m5,m1}`（デフォルト `m5`）, `--guard-gap`（デフォルト `40.0 µm`）, `--guard-width`（デフォルト `5.0 µm`）, `--blk-margin`（デフォルト `10.0 µm`）, `--no-ind-mk`

### 3.3 公式 GF180MCU KLayout DRC / `MSLOT.1` チェック (`drc_check.py`)

```bash
$PY /home/noritsuna/GPS/inductor/drc_check.py \
  /home/noritsuna/GPS/inductor/out/vco_oct_sym_3t.gds --metal-top 30K,11K
```

### 3.4 OpenEMS 3D EM シミュレーション (`sim_openems.py`)

```bash
# 高速・差動 1 ポート抽出（約 35 秒、L_diff / R_diff / Q_diff / f_SRF）
$PY /home/noritsuna/GPS/inductor/sim_openems.py \
  /home/noritsuna/GPS/inductor/out/vco_oct_sym_3t.json \
  --mode diff --metal-option 30k --f-stop 12.0 --f-target 3.15

# フル 2 ポート S パラメータ抽出（.s2p + SPICE pi モデル _pi.spice + 差動/単相 L, Q, f_SRF）
$PY /home/noritsuna/GPS/inductor/sim_openems.py \
  /home/noritsuna/GPS/inductor/out/vco_oct_sym_3t.json \
  --mode 2port --metal-option 30k --f-stop 20.0 --f-target 3.15
# (--fast-sym は S22=S11, S21=S12 を仮定して 2 倍速くするが、左右の対称性の確認には使えない)

# フル 3 ポート S パラメータ抽出（P1, P2, CT -> .s3p + AC-GND センタータップ半コイル対称性評価）
$PY /home/noritsuna/GPS/inductor/sim_openems.py \
  /home/noritsuna/GPS/inductor/out/vco_oct_sym_3t.json \
  --mode 3port --metal-option 11k --f-stop 25.0 --f-target 3.143 --mesh-cell 2.0

# LNA 単相フル 2 ポート抽出（ポート 1 & 2 両励振）
$PY /home/noritsuna/GPS/inductor/sim_openems.py \
  /home/noritsuna/GPS/inductor/out/lna_oct_single_3t.json \
  --mode 2port --metal-option 30k --f-stop 20.0 --f-target 1.575

# 3D 構造を GUI (AppCSXCAD) で確認したい場合
AppCSXCAD /home/noritsuna/GPS/inductor/out/vco_oct_sym_3t_30k_diff_csx.xml
```

> **性能・精度に関する実装メモ**:
> - `Metal1`/`Metal3`/`Metal4`（`0.55 µm` 薄層）は OpenEMS `ConductingSheet`（表皮効果解析モデル）、`Metal5`（`3.0 µm` 厚膜）は 3D 有限導電率モデルとして立体のターン間側面容量と膜厚差（`30K` vs `11K`）を直接再現します。
> - `Via4`/`Via3`/`Contact` の数千個の微細矩形はパッド単位で実効導電率ブロックへ統合し、FDTD セル数の爆発を防ぎます。
> - 境界条件は準静的オンチップインダクタ向けに高速な `--bc MUR`（基板裏面 `PEC`）をデフォルトとし、約 `800–950 MCells/s`（1 励振あたり 35〜45 秒）で収束します（厳密開放放射が必要な場合は `--bc PML_8` を指定可能）。

---

## 4. 検証結果

### 4.1 レイアウト接続性 & 公式 KLayout DRC / `MSLOT.1` 検証（全 6 構成 × 2 膜厚 = 12/12 PASS）

全 6 構成について `klayout.db.LayoutToNetlist` によるネット抽出（`P1`–`P2`[–`CT`] 導通・`GND` 絶縁・ターン間短絡 0）および公式 `gf180mcu.drc` を実行し、全件 **0 violations** を確認済みです。対称差動の 4 件は 2026-12-13 にクロスオーバ修正後の GDS で作り直し、ネット抽出と DRC を再確認しました (下図も修正後)。

| セル名 | 形状 / 構成 | $N$ | $W / S / D_{\text{in}}$ [µm] | $D_{\text{out}}$ [µm] | 抽出ネット | DRC (`5LM/30K`) | DRC (`5LM/11K`) |
|---|---|---|---|---|---|---|---|
| `vco_oct_sym_3t` | 八角・対称差動 + CT | 3 | 10 / 3 / 120 | 192 | `CT,P1,P2` & `GND` | **PASS (0)** | **PASS (0)** |
| `test_oct_sym_2t` | 八角・対称差動 + CT | 2 | 10 / 3 / 120 | 166 | `CT,P1,P2` & `GND` | **PASS (0)** | **PASS (0)** |
| `test_oct_sym_4t` | 八角・対称差動 + CT | 4 | 10 / 3 / 120 | 218 | `CT,P1,P2` & `GND` | **PASS (0)** | **PASS (0)** |
| `test_sq_sym_3t` | 正方・対称差動 + CT | 3 | 10 / 3 / 100 | 172 | `CT,P1,P2` & `GND` | **PASS (0)** | **PASS (0)** |
| `lna_oct_single_3t` | 八角・単相 | 3 | 10 / 3 / 120 | 192 | `P1,P2` & `GND` | **PASS (0)** | **PASS (0)** |
| `test_sq_single_3t` | 正方・単相 | 3 | 10 / 3 / 100 | 172 | `P1,P2` & `GND` | **PASS (0)** | **PASS (0)** |

![全 6 構成レイアウト確認](out/_verify_layouts.png)

### 4.2 OpenEMS 3D EM シミュレーション検証結果（実測）

`vco_oct_sym_3t`（30kÅ `3.0 µm` vs 11kÅ `1.0 µm` 比較、および 2 ポート `0.5–20 GHz` 抽出）と `lna_oct_single_3t`（30kÅ `3.0 µm` フル 2 ポート `0.5–20 GHz` 抽出）の OpenEMS 3D FDTD 実測結果を以下に示します（基板導電率 $\sigma_{\text{sub}} = 10\text{ S/m}$、開放ガードリング）。

| セル名 / 条件 | モード | 実行時間 | ポート収束 | $L$ @ 1.6 GHz [nH] | $R$ @ 1.6 GHz [Ω] | $Q$ @ 1.6 GHz | $Q$ @ 3.13 GHz | $Q_{\text{peak}}$ | $f_{\text{SRF}}$ [GHz] |
|---|---|---|---|---|---|---|---|---|---|
| `vco_oct_sym_3t` (**30kÅ 3.0 µm**) | `diff` | 81.0 s | `-49.5 dB` | `1.989` @1.55 GHz (Mohan `2.176`) | `2.95` | **`6.57`** | **`11.31`** | **`14.29`** @ 6.10 GHz | `> 12` |
| `vco_oct_sym_3t` (`11kÅ 1.0 µm` 比較) | `diff` | 111.1 s | `-93.4 dB` | `2.080` @1.55 GHz | `7.15` | `2.83` | `5.19` | `7.89` @ 7.55 GHz | `> 12` |
| `vco_oct_sym_3t` (**30kÅ 3.0 µm**, 差動抽出) | `2port` | 294.9 s | `-103.5 dB` | `2.012` | `2.86` | **`7.09`** | **`11.03`** | **`14.28`** @ 6.43 GHz | **`16.17`** |
| `vco_oct_sym_3t` (**30kÅ 3.0 µm**, 単相抽出) | `2port` | 294.9 s | `-103.5 dB` | `2.028` | — | `6.94` | `9.69` | `9.93` @ 3.72 GHz | `13.64` |
| `lna_oct_single_3t` (**30kÅ 3.0 µm**, 単相抽出) | `2port` | 86.9 s | `-101.3 dB` | `1.996` | — | **`7.40`** | **`10.36`** | **`10.68`** @ 3.8 GHz | **`15.25`** |
| `lna_oct_single_3t` (**30kÅ 3.0 µm**, 差動抽出) | `2port` | 86.9 s | `-101.3 dB` | `1.980` | `2.64` | `7.56` | `11.70` | `15.08` @ 6.44 GHz | `> 20` |

**物理妥当性・RF モデル品質チェック**:
- **30kÅ (`3.0 µm`) の効果**: 同一形状で `11kÅ (1.0 µm)` と比較し、1.55〜3.15 GHz の $Q$ が **`2.2〜2.3 倍`**（`2.83 → 6.57` @ 1.55 GHz、`5.19 → 11.31` @ 3.15 GHz）へ大幅向上することを確認しました。
- **Touchstone `.s2p` 受動性・相反性 (`scikit-rf` 検証)**:
  - `vco_oct_sym_3t_30k_2port.s2p`: $\max \sigma(S) = 0.9982 < 1.0$（全帯域 `0.5–20 GHz` で完全受動）。両ポートを個別に励振し、相反誤差 $\max|S_{12} - S_{21}| = 7.2\times 10^{-5}$。
  - `lna_oct_single_3t_30k_2port.s2p`: $\max \sigma(S) = 0.9983 < 1.0$、独立 2 ポート励振間の相反誤差 $\max|S_{12} - S_{21}| = 8.13\times 10^{-5}$ (`-81.8 dB`)。
- **抽出 SPICE $\pi$ モデル (`ngspice` AC 検証)**:
  - `out/vco_oct_sym_3t_30k_2port_pi.spice`（`Ls = 1.985 nH`, `Rs = 3.07 Ω`, `Cp = 7.32 fF`, `Cox = 82.2 / 83.9 fF`, `Rsub = 525 / 518 Ω`, `Csub = 24.7 / 25.2 fF`）を `ngspice` で直接 AC 解析したところ、3.15 GHz で **`L = 2.062 nH`（OpenEMS 比 1.6% 差）、`Q = 9.33`（同 3.7% 差）** を確認し、そのまま LC-VCO / LNA の回路シミュレーションへ投入可能です。

#### LC-VCO 対称差動インダクタ (`vco_oct_sym_3t`, 30kÅ 3.0 µm, 2-Port 0.5–20 GHz)
![VCO 対称差動 30kA 3µm 2-Port OpenEMS 結果](out/vco_oct_sym_3t_30k_2port_em.png)

#### LNA 単相インダクタ (`lna_oct_single_3t`, 30kÅ 3.0 µm, 2-Port 0.5–20 GHz)
![LNA 単相 30kA 3µm 2-Port OpenEMS 結果](out/lna_oct_single_3t_30k_2port_em.png)

#### 30kÅ (`3.0 µm`) vs 11kÅ (`1.0 µm`) 膜厚比較（`diff` モード）
![VCO 対称差動 30kA 3µm diff 結果](out/vco_oct_sym_3t_30k_diff_em.png)
![VCO 対称差動 11kA 1µm diff 結果](out/vco_oct_sym_3t_11k_diff_em.png)

---

## 5. 検証レビュー (2026-12-12)

独立の検証結果は [VERIFY_20261212.md](VERIFY_20261212.md) にあります (スクリプト・修正版 GDS・EM 結果は [verify_20261212/](verify_20261212/))。要点は次のとおりです。

- 寸法・層・DRC (`5LM/11K`・`5LM/30K`、15 GDS)・接続性・TEG のパッドとガードリングは仕様どおりでした。
- 対称差動インダクタは、M4 アンダーパスが 2 本とも P2 側の半分に入っています ([gen_inductor.py:308-309](gen_inductor.py:308))。CT から見た左右の DC 抵抗差は 11kÅ で +10.4 %、30kÅ で +46.9 % です。`left_over = True` の 1 行の修正で 0 % になります。
- 4.2 節の VCO 2 ポート結果は `--fast-sym` (S11 = S22 を仮定) なので、対称性の確認にはなっていませんでした。
- **2026-12-13 に修正済み**: `gen_inductor.py` を直し、`out/` の対称インダクタ 4 件と `teg_7pad/` の 13 件を作り直しました。DRC (17 GDS × `11K`/`30K`) は全件 0 件、接続性も合格、`vco_oct_sym_3t` の左右差は 0.0 % です。4.1 節と 4.2 節の `vco_oct_sym_3t` の値は修正後の GDS で計算し直したものです (2 ポートは `--fast-sym` なし)。修正前のファイルは [verify_20261212/before_fix/](verify_20261212/before_fix/) にあります。
- 実プロセスの 11kÅ では、`lna_oct_single_3t` の Q は 2.94 (@1.6 GHz) で、4.2 節の 30kÅ の値 7.40 の約 4 割です。また 2.0 nH は 1.575 GHz の LNA の Lg・Ls・負荷のどれにも合いません。
- `out/` の GDS は 2.3 節の既定 (M1〜M5 全層ガード、離隔 40 µm、M4 引き出し) ではなく、M1 のみ・離隔 15 µm・M5 引き出しで作られています。

