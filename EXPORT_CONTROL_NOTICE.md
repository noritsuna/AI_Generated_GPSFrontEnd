# Open-Source Publication and Export Control Notice
# オープンソース公開範囲および輸出管理に関する通知

---

## English

### 1. Purpose and Open-Source Public Domain Status
This repository contains design files, schematics, simulation scripts, layouts, and technical documentation for a **general-purpose civilian, educational, and fundamental-research GPS L1 C/A + Galileo E1 RF/IF Analog Front-End (AFE) integrated circuit** implemented on the open-source GlobalFoundries GF180MCU PDK.

All technical data and software in this repository are published freely and openly to the general public worldwide at no cost under an open-source license ([LICENSE](LICENSE)). They are intended to qualify as **Public Domain** (ITAR, 22 CFR §120.34) and **Published / Publicly Available Information** (EAR, 15 CFR §734.7) resulting from fundamental, open, non-proprietary educational and scientific research.

### 2. Technical Scope (RF/IF Analog Front-End Only)
This integrated circuit is functionally equivalent to a commercial civil GNSS RF front-end IC (such as the Analog Devices MAX2769 series). Specifically, this design:
- Performs only RF amplification, down-conversion to a complex low-IF (+4.092 MHz), analog filtering, gain control, PLL frequency synthesis, and 2-bit I/Q ADC digitization (16.368 MS/s).
- Contains **no** baseband correlator, signal acquisition/tracking loops, position/velocity/time (PVT) navigation solver, inertial navigation (INS), cryptographic decryption, anti-jamming / anti-spoofing, or radiation-hardening (TID/SEE) circuitry.
- Is designed for standard commercial/industrial operating temperatures (−20 °C to +85 °C) on a standard 180 nm CMOS process.

### 3. Strictly No Defense Services
In accordance with international export control principles (including the U.S. ITAR, U.S. EAR, and Japan's Foreign Exchange and Foreign Trade Act / FEFTA), the author(s) and maintainers **do not provide defense services** or customized technical assistance for military, missile, launch-vehicle, or otherwise export-controlled applications. Requests via GitHub Issues, pull requests, email, or other channels asking for private consultation, customization, or integration assistance for restricted high-speed, high-altitude, missile, launch-vehicle, or military navigation systems will be declined.

### 4. Physical Hardware and Downstream System Compliance
Public-domain and published-information exclusions apply **only to publicly released technical data and software**, and **do not exempt physical hardware** (such as fabricated silicon dice, packaged ICs, or assembled receiver boards). Any party who fabricates, imports, exports, re-exports, transfers, or integrates physical chips or complete GNSS receiver systems derived from this design is solely responsible for ensuring full compliance with all applicable export control laws and regulations (including U.S. EAR/ITAR, Japan's FEFTA / 外為法, and local regulations).

> **Disclaimer:** This notice is provided for informational and compliance-hygiene purposes only and does not constitute legal advice.

---

## 日本語

### 1. 目的およびオープンソース公開（Public Domain）の位置づけ
本リポジトリは、オープンソース PDK（GlobalFoundries GF180MCU）上で設計した、**民生・教育・基礎研究向けの汎用 GPS L1 C/A + Galileo E1 RF/IF アナログフロントエンド（AFE）集積回路**の設計データ、回路図、シミュレーションスクリプト、レイアウトおよび技術文書を公開するものです。

本リポジトリに含まれるすべての技術情報およびソフトウェアは、オープンソースライセンス（[LICENSE](LICENSE)）のもとで、無償かつ無制限に全世界の一般公衆へ公開されており、非営利・非秘匿の基礎的学術・教育研究の成果としての公知技術（米国 ITAR 22 CFR §120.34 の Public Domain および米国 EAR 15 CFR §734.7 の Published Information、ならびに日本・外為法における公知技術）に該当することを意図しています。

### 2. 本設計の技術的範囲（RF/IF アナログフロントエンド単体）
本チップは市販の民生用 GNSS RF フロントエンド IC（Analog Devices MAX2769 シリーズ相当）と同等の機能範囲に限定されています。具体的には以下のとおりです。
- RF 増幅、複素低 IF（+4.092 MHz）へのダウンコンバート、アナログフィルタ、利得制御、PLL 周波数シンセサイザ、および I/Q 各 2 ビット ADC 出力（16.368 MS/s）のみを行います。
- ベースバンド相関器、捕捉・追尾ループ、測位（PVT：位置・速度・時刻）演算器、慣性航法（INS）、暗号復号、抗ジャミング／抗スプーフィング、耐放射線硬化（TID/SEE 対策）回路は**一切含みません**。
- 標準的な 180 nm CMOS プロセス上の民生・産業温度範囲（−20 °C〜+85 °C）向けに設計されています。

### 3. 防衛役務（Defense Services）の提供禁止
米国 ITAR・EAR および日本の外国為替及び外国貿易法（外為法）を含む安全保障輸出管理の原則に従い、本プロジェクトの著者およびメンテナは、軍事・ミサイル・軌道投入ロケットその他輸出規制対象となる用途に向けた**個別技術支援、カスタマイズ、コンサルティング、非公開での質疑応答（Defense Services に該当し得る行為）を一切行いません**。GitHub Issue、Pull Request、メール等でこれらに関する個別支援を依頼された場合はお断りします。

### 4. 実物ハードウェアおよび下流システムの法令遵守
公知技術（Public Domain / Published Information）に関する適用除外は**公開された技術情報・ソフトウェアにのみ適用され、物理的なハードウェア（製造されたシリコンチップ、パッケージ品、実装基板等）には適用されません**。本設計に基づいて実物チップを製造・輸出入・移転する場合、またはベースバンド処理等と組み合わせて GNSS 受信機システムを構築する場合は、各実施者の責任において適用されるすべての輸出管理法令（米国 EAR/ITAR、日本・外為法、各国法令）を遵守してください。

> **免責事項：** 本通知は情報提供および適切なコンプライアンス運用のために掲載するものであり、法的助言を構成するものではありません。
