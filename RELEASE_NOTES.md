# PATHFINDER — WinDivert GeoIP Relay `v2.1.0-beta`

> **Major Feature Release / 大型機能アップデート**
> Interactive Live FACEIT Radar, Strict Whitelist, AC Wave Tracker, CQS Stress Benchmark, Share Card PNG, Northeast Asia Subsea Cables, Full Network Diagnostics, OBS Overlay, and Global Hotkeys — all with **zero extra dependencies**.

---

## Downloads / ダウンロード

| Package | Description | Recommended For |
|---|---|---|
| **`PathfinderRelay-v2.1.0-beta-exe.zip`** | Standalone Windows `.exe` (double-click `PathfinderRelay.exe`) | Quick plug-and-play (Admin UAC) |
| **`PathfinderRelay-v2.1.0-beta-source.zip`** | Open-source Python package (double-click `start.bat`) | Zero AV false positives; 100% readable source |

---

## What's New in `v2.1.0-beta` (English)

### Radar & Cartography
- **Live FACEIT Radar Mode (`Route Trace` ↔ `Live FACEIT`)**: Real-time map of all `faceitservice.exe` `UDP 27015` server probes with accurate burst-safe RTT pings, heatmap glow, layer filters (`BAN` / `ALLOW` / `PASS`), and **`▶ Replay`** wave animation.
- **Northeast Asia Subsea & Terrestrial Cables (`Cables ▾`)**: Individual checkboxes + info cards for 10 real cables (`RJCN`, `HSCS`, `RJK`, `KJCN`, `APCN-2/EAC`, `CN-RU Fiber`, `APG/TSE-1`, `Taiwan Strait`, `Trans-Mongolian`, `Mongolia-China`) + Cable Landing Stations & **`Focus Asia`** camera button.
- **Map Tools**: 4 tile styles (`Dark` / `Satellite` / `Topo` / `Offline Grid`), real-time **`🌗 Day/Night`** solar terminator, **`Rings`** (`25/50/100ms` fiber radius), **`Shift+Click` Ruler**, **Before/After Baseline Compare**, **Custom IP Trace**, **`@Tag` Watermark**, **HD PNG Export** (both Route & Live modes), **`🎥 5s` WebM Clip Recorder**, and **Streamer `🔒 Privacy` Mode**.

### Core Filter & Safety
- **Strict Whitelist (`VDK / NSK only`)**: Future-proof mode that auto-blocks any external UDP server outside your allowed cities (always protecting DNS `UDP 53` and `bypass_ips`).
- **FACEIT AC Wave Tracker + ~10m Sync Countdown + Web Audio Chimes & Windows Toast**: Know immediately when AC waves hit and when FACEIT pings finish refreshing.
- **1-Click Quick Profiles (`VDK Only` / `VDK + NSK` / `Monitor 0ms`)**, **Custom VDK/NSK Profiles**, and **Party Sync Code (`PF2-...`)**.
- **Advanced Delay Controls**: Auto-Resume timer after PANIC (`30/45/60m`), Auto-Safe cooldown on `cs2.exe` exit, **Ping Floor**, **NSK Soft Delay**, **Jitter/Loss simulator**, **Dry-Run (Shadow Mode)**, Config Backup/Import, and **Optional Configurable Global Hotkeys** (OFF & empty by default, WinAPI `RegisterHotKey`).

### Diagnostics, Party & Pro Tools
- **15-Packet CQS Stress Benchmark (`Bench`)** + **Ping Distribution Histogram** + **`800×420` Share Card PNG (`Card`)** for X / Discord.
- **Multi-Friend Party Ping Advisor (26 regions + editable ISP ping)** — simulate up to 5-stack parties.
- **1-Click `Network Doctor`** (Admin, WinDivert, GeoIP, DNS, IPv6 Leak Guard, Wi-Fi vs Ethernet, AC, VVO route) + **`DNS Race`**, **`MTU 1472`**, **`Bufferbloat`**, **`6-Region Ping Race`**, **`Flush DNS`**, **`Default Routes`**, **`AC Sockets`**, **`Full Audit`**, **JP ISP Reference**, **JP ISP Ticket Templates (`NURO/NTT/au/SoftBank`)**, **ExitLag Khabarovsk Smart Reminder**, and **Opt-in HTML Health Report**.
- **Pro & Streamer UX**: 4 UI Themes (`Dark` / `FACEIT` / `Cyan` / `Sakura`), **Compact Mini-HUD**, **Live Console Viewer + Search**, **`Ctrl+K` Command Palette**, **Live PPS Graph & UDP Port Metadata**, **Transparent OBS Overlay (`/obs`)**, **Local REST API Docs (`/api-docs`)**, **CSV/JSON Export**, **Autostart toggle**, **Hide/Show Console**, **`--safe` flag**, and **Live RAM usage**.

---

## 新機能ハイライト `v2.1.0-beta`（日本語）

- **ライブ FACEIT 監視レーダー ＆ 北東アジア海底ケーブル表示**: `faceitservice.exe`（UDP 27015）の全測定サーバーを世界地図上にリアルタイム描画。日本・韓国・中国・台湾・モンゴル〜ウラジオストク間の主要10ケーブル（`RJCN` / `HSCS` / `RJK` / `KJCN` / `APG` 等）を個別 ON/OFF・詳細表示できます。
- **改善前 vs 改善後ルート比較 ＆ 高画質 PNG / 5秒 WebM 録画**: ベースライン保存で ExitLag 適用前後の違いを1枚の地図に重ねて比較可能。配信者向けの **プライバシーモード（`🔒 Privacy`）** も搭載。
- **厳格ホワイトリスト（VDK / NSK のみ）＆ AC 検出カウントダウン**: 許可都市以外の全 UDP を自動遮断。AC 測定波の検出と反映目安（約10分）のカウントダウン＋音声／Windows 通知に対応。
- **15パケット CQS ストレステスト ＆ Share Card PNG**: VVO Main / Alt / NSK の安定性スコア（S〜D）を計測し、X / Discord 共有用の `800×420` カード画像を1クリック生成。
- **充実の回線診断ツール**: `Network Doctor`（IPv6 漏れ・Wi-Fi 検出含む）、`DNS Race`、`MTU 1472`、`Bufferbloat`、`6リージョン比較`、日本の主要 ISP（NURO光 / NTT / auひかり / SoftBank光）向け問い合わせテンプレート、ExitLag ハバロフスク経路リマインダーを搭載。
- **快適機能 ＆ 配信者ツール**: 1クリックプロファイル切替、`PF2` パーティ設定同期コード、最大5人パーティPing診断、4種のUIテーマ、`Mini-HUD`、`Ctrl+K` コマンドパレット、透明 **OBS オーバーレイ (`/obs`)**、オプションのグローバルホットキー（デフォルトOFF）。

> **Reminder / ご注意**: Close PATHFINDER (`Ctrl+C`) or press **PANIC RESET (0ms)** once you find a match. Pings take 5–10 minutes to refresh on FACEIT after restarting Anti-Cheat.
