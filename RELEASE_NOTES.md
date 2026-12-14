# 🚀 PATHFINDER — WinDivert GeoIP Relay `v2.2.0-beta`

> **The Mega Feature Drop — 51 New Capabilities Across Engine, 3D Globe, Diagnostics, UX & Windows 11 Support**
> **超大型アップデート — 3D地球儀・1msブースト強化・診断・UI・Win11対応まで51の新機能を搭載**

---

## 📦 Downloads / ダウンロード

| Package | Description | Best For |
|---|---|---|
| **`PathfinderRelay-v2.2.0-beta-exe.zip`** | Standalone Windows `.exe` (`PathfinderRelay.exe` + `WinDivert64.sys` + `GeoLite2-City.mmdb`) | Quick plug-and-play (Admin UAC) |
| **`PathfinderRelay-v2.2.0-beta-source.zip`** | Full open-source Python bundle (`start.bat` + `run_no_exe.ps1`) | **Zero Smart App Control / AV blocks** on fresh Windows 11 |

---

# 🇬🇧 Changelog — `v2.2.0-beta` (English)

## 1. 🚀 Make Vladivostok Ping 1ms & Engine Upgrades
- **Custom Target Ping Slider (`1ms`–`60ms`) + Humanize Curve**: Simulate realistic fiber ping (e.g. `18ms` with Gaussian jitter) or instant `1ms`.
- **Auto-GeoIP City Matching (`Vladivostok` / `Novosibirsk` / `Both`)**: Automatically match any new FACEIT pool node in those cities without manual IP updates.
- **Auto-Disable Timer (`15m / 30m / 60m`)**, **Shown vs Real Ping** live comparison, and 1-click **`⚡ Test`** 32-byte `0x01 -> 0x02` probe verifier.
- **Per-City Custom Delay**, **Lock Green IPs (`Whitelist Learn`)**, **`NEW` Session IP Flag**, **1-Click Reload WinDivert** (after VPN/NIC switch), and **Config Auto-Backup + `↩ Undo`** (last 3 versions).
- **Optional Discord / Telegram Webhooks** (OFF by default) for `SYNC: READY` alerts.

## 2. 🗺️ 3D Globe, 24 Cables, IXPs & Radar Pro
- **Interactive Pure-Canvas `🌐 3D Globe Mode`**: Drag to rotate 360° with all **24 official fiber cables**, **7 major IXPs (`JPIX`, `BBIX`, `KINX`, `HKIX`, `Equinix SG`, `MSK-IX`, `DE-CIX`, `Netnod`)**, and live FACEIT probes.
- **`📡 Cyberpunk Radar Sweep`**, **Speed-of-Light Cable Pulse (`⚡`)** with theoretical RTT calculation, **`JP/KR` / `SEA` / `Trans-RU`** cable region quick-filters, **3-Route Compare Slots** (`ISP Direct / ExitLag / GearUP`), **`Fit` Route Zoom**, **Google Earth `.KML` Export**, and **`⏩ Time-Lapse`** wave replay.

## 3. 🩺 Pro Diagnostics & Windows 11 Safety
- **Live Session Ping & Jitter Chart**, **Auto ExitLag Node Recommender**, and **JP ISP Benchmark Reference**.
- **Active VPN/GPN Detector** (`ExitLag`, `GearUP`, `Cloudflare WARP`, `WireGuard`) in header & Network Doctor.
- **50-Packet UDP 27015 Burst Loss Test** + **Binary-Search Auto Path MTU Discovery**.
- **Smart App Control & `WinDivert64.sys` Authenticode Signature Verification** in Network Doctor + **🛡️ Verify Safety (SHA-256 Proof)** modal.
- **`run_no_exe.ps1`**: 1-click Windows 11 launcher using official signed Python — zero Smart App Control blocks.

## 4. 🎨 Streamer, Themes, Languages & Sharing
- **7 UI Themes** (added **Light**, **Cyber Neon**, **Matrix Green**), **Custom Glassmorphism Wallpaper**, **`320px` Desktop Widget Mode**, **JP / EN / RU** language switcher, **4 Sound Packs** (*Soft Chime / CS2 C4 / 8-Bit / Sonar*), and optional **TTS Voice Announcer**.
- **Transparent OBS Mini-Radar (`/obs-radar`)**, **Interactive FACEIT CQS Calculator**, **`1200×675` X/Twitter Share Win Card**, **LAN Phone Control QR**, **3-Step Quick Setup Wizard**, and **Session Uptime + Blocked Probes** counter.

---

# 🇯🇵 変更履歴 — `v2.2.0-beta` (日本語)
- **Make Vladivostok Ping 1ms 大幅強化**: 目標Pingスライダー（`1〜60ms`）・ガウス揺らぎ（Humanize）・GeoIP都市自動マッチ（VDK/NSK）・自動オフタイマー・`⚡ Test` 疎通テスト・表示Ping vs 実Ping比較を追加。
- **3D地球儀 & 24本の光ケーブル**: ドラッグ回転対応の `🌐 3D` 地球儀、主要7カ所のIXP（`JPIX/BBIX/KINX/HKIX/MSK-IX/DE-CIX`）、`📡 Sweep`、光速パルス計算、3ルート比較スロット、Google Earth `.KML` 出力に対応。
- **診断 & Win11対応**: セッションPing推移グラフ、50連UDPバースト損失テスト、Path MTU自動探索、VPN/ExitLag自動検出、`🛡️ Verify Safety`（SHA-256・`WinDivert64.sys`署名検証）、Windows 11 Smart App Control を回避して公式Pythonで即起動できる `run_no_exe.ps1` を同梱。
- **UI・配信者機能**: 全7テーマ（Light/Cyber/Matrix追加）、壁紙グラスモーフィズム、`320px`ウィジェット、日/英/露（JA/EN/RU）切替、4種の効果音パック、TTS音声通知、透明OBSミニレーダー（`/obs-radar`）、FACEIT CQSシミュレーター、`1200×675` Share Win Card、Discord/Telegram通知に対応。
