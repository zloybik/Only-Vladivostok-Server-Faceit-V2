<div align="center">
  <img src="pathfinder-upper.png" alt="PATHFINDER" width="96" />
  <h1>PATHFINDER — WinDivert GeoIP Relay v2.1.1-beta</h1>
  <p>
    <strong>Transparent Windows GeoIP server filter, Live FACEIT Radar &amp; Northeast Asia Route Diagnostics (JA / EN Web UI)</strong><br />
    <sub>Prioritize Vladivostok / Novosibirsk at 0 ms, drop or delay unwanted regions, visualize real ISP routes &amp; subsea cables in HD.</sub>
  </p>
  <p>
    <img src="https://img.shields.io/badge/status-BETA%20TEST-f59e0b?style=for-the-badge" alt="Beta Status" />
    <img src="https://img.shields.io/badge/version-v2.1.1--beta-22c55e?style=for-the-badge" alt="Version" />
    <img src="https://img.shields.io/badge/platform-Windows%2010%2F11-3b82f6?style=for-the-badge" alt="Windows" />
    <img src="https://img.shields.io/badge/UI-JA%20%2F%20EN-111111?style=for-the-badge" alt="JA / EN UI" />
  </p>
  <p>
    <a href="#english-guide"><strong>English Guide</strong></a> &nbsp;·&nbsp;
    <a href="#日本語ガイド"><strong>日本語ガイド</strong></a> &nbsp;·&nbsp;
    <a href="https://github.com/zloybik/Only-Vladivostok-Server-Faceit-V2/releases"><strong>Download Releases</strong></a>
  </p>
</div>

---

## Visual Preview — Interactive HD Route Radar & Live FACEIT Map

<p align="center">
  <img src="assets/demo-tokyo-live-faceit.png" alt="PATHFINDER Live FACEIT Radar (Tokyo Demo)" width="880" />
  <br />
  <sub><b>Live FACEIT Radar:</b> Real-time map of FACEIT Anti-Cheat <code>UDP 27015</code> server probes — <b>DROP 100%</b> (red) on unwanted regions while keeping <b>Vladivostok at 0ms</b> (green), with <b>Strict Whitelist</b>, <b>Northeast Asia Cables</b>, and <b>Privacy Mode</b>.</sub>
</p>

<p align="center">
  <img src="assets/demo-tokyo-route-compare.png" alt="PATHFINDER Route Radar Before vs After (Tokyo Demo)" width="880" />
  <br />
  <sub><b>Route Radar (Before vs After):</b> Save your baseline route to visually compare ISP detour routing vs direct subsea / ExitLag routing (with rDNS POP correction, "Why This Server?" Hop Inspector, HD PNG export &amp; 5s WebM clip recording).</sub>
</p>

---

> [!WARNING]
> **BETA TEST NOTICE / ベータテスト中**
> This tool is currently in **public beta (`v2.1.1-beta`)**. If you find any bugs or routing quirks, click **Debug** (or **Issue Bundle** in the Process tab) and open an Issue!
> 本ツールは現在 **ベータテスト中（v2.1.1-beta）** です。不具合や気づいた点があれば **Debug** または **Issue Bundle** からレポートを取得して Issue にてお知らせください。

---

## Choose Your Download / ダウンロード版の選び方

Every GitHub Release includes **two packages** — pick whichever you prefer:

| Package | Best For | Requirements | Antivirus Notes |
|---|---|---|---|
| **`PathfinderRelay-v2.1.1-beta-exe.zip`** | Quick plug-and-play (double-click `PathfinderRelay.exe`) | Windows 10/11 (Admin UAC) | Unsigned `.exe` may trigger SmartScreen / false positives |
| **`PathfinderRelay-v2.1.1-beta-source.zip`** | Transparent open-source run (double-click `start.bat`) | Windows 10/11 + Python 3.9+ | **Zero** `.exe` AV false positives; 100% readable source |

---

## Key Features (`v2.1.1-beta`)

### 🗺️ Interactive HD Radar & Northeast Asia Cartography
- **Dual-Mode HD World Map (`Route Trace` ↔ `Live FACEIT`)**: Switch between interactive GeoIP traceroute visualization (`VVO Main .35`, `VVO Alt .160`, `NSK .199`, or any **`Custom IP`**) and live `UDP 27015` FACEIT AC probe monitoring with heatmap glow, layer filters (`BAN` / `ALLOW` / `PASS`), and **`▶ Replay`** wave animation.
- **Northeast Asia Cables (`Cables ▾`)**: Individual checkboxes + info cards (`i`) for 10 real official cables linking **Japan, South Korea, China, Taiwan & Mongolia ↔ Vladivostok** (`RJCN`, `HSCS`, `RJK`, `KJCN`, `EAC/APCN-2`, `CN-RU Fiber`, `APG/TSE-1`, `Taiwan Strait`, `Trans-Mongolian`, `Mongolia-China`) + Cable Landing Stations & **`Focus Asia`** camera button.
- **Pro Map Tools**: 4 map styles (`Dark` / `Satellite` / `Topo` / `Offline Grid`), real-time **`🌗 Day/Night`** solar terminator, **`Rings`** (`25/50/100ms` fiber radius), **`Shift+Click` Fiber Ruler**, **Before/After Baseline Comparison**, **Async rDNS IATA POP Corrector**, **`@Tag` Watermark**, **HD PNG Export**, **`🎥 5s` WebM Clip Recorder**, and **Streamer `🔒 Privacy` Mode**.

### 🛡️ Network Filter, Profiles & Safety
- **DROP 100% / DELAY +1000ms + Strict Whitelist (`VDK / NSK only`)**: Push unwanted regions straight to `OUT_OF_BOUNDS` (`cqs: 0 / 100% loss`) or delay them live without restarting. **Strict Whitelist** auto-blocks any external UDP server outside your allowed cities (always protecting DNS `UDP 53` and `bypass_ips`).
- **FACEIT AC Wave Tracker + ~10m Sync Countdown + Alerts**: Detects live `faceitservice.exe` (`UDP 27015`) waves locally, shows a ~10-minute CQS refresh countdown, and plays optional Web Audio chimes (`🔔`) + native Windows Toast notifications on **`SYNC: READY`**.
- **1-Click Quick Profiles (`VDK Only` / `VDK + NSK` / `Monitor 0ms`)**, **Custom VDK/NSK Profiles**, and **Party Sync Code (`PF2-...`)** to sync settings with friends in 1 click.
- **Make Vladivostok Ping 1ms (Multi-IP / CIDR + Probe Responder — ON by default)**: Built-in user-space UDP DNAT engine (`Delay` tab) supporting multiple target IPs and CIDR subnets (e.g. `5.101.218.31, 5.101.218.35` or `5.101.218.0/24`), per-destination NAT tracking, and selectable **`Probe (0x01->0x02)`** / **`Raw Echo`** local loopback responder with live `Out | In | Probes | RTT` counters.
- **Advanced Engine Controls**: **Auto-Resume after PANIC** (`30/45/60m`), **Auto-Safe (`cs2.exe`)** with exit cooldown, **Ping Floor**, **NSK Soft Delay**, **Jitter/Loss Simulator**, **Dry-Run (Shadow Mode)**, **Optional Configurable Global Hotkeys** (OFF & empty by default, WinAPI `RegisterHotKey`), **WireGuard `/24` & `/22 (agg)` exporter**, **Config Backup/Import**, and **Clear GeoIP Cache**.

### 🩺 Diagnostics, Benchmarks & ISP Tools
- **15-Packet CQS Stress Benchmark (`Bench`) + `800×420` Share Card PNG (`Card`)**: Computes FACEIT-like **CQS Score (0–100 / Grade S–D)**, Min/Avg/P95/Max/Jitter/Loss, Ping Distribution Histogram, and generates a shareable PNG card for X / Discord.
- **Multi-Friend Party Ping Advisor**: 26 regions across Japan, Asia, Russia, CIS & Europe with editable ISP ping overrides and up to 4 friends (5-stack simulation).
- **1-Click `Network Doctor` & Full Diagnostics Suite**: Checks Admin/WinDivert, GeoIP MMDB, DNS, **IPv6 Leak Guard**, **Wi-Fi vs Ethernet**, AC waves, and VVO route — plus **`DNS Race`**, **`MTU 1472`**, **`Bufferbloat`**, **`6-Region Ping Race`**, **`Flush DNS`**, **`Default Routes`**, **`AC Sockets`**, **`Full Audit`**, **Auto ISP/ASN**, **JP ISP Reference**, **JP ISP Ticket Templates (`NURO / NTT / au / SoftBank`)**, **ExitLag Khabarovsk Smart Reminder**, and **Opt-in HTML Health Report**.

### ⚡ Streamer & Pro UX
- **4 UI Themes (`Dark / FACEIT / Cyan / Sakura`)**, **`Mini-HUD` Mode**, **`Ctrl+K` Command Palette**, **Live Console Viewer + Search**, **Live PPS Graph & UDP Port Metadata**, **Transparent OBS Browser Source Overlay (`/obs?theme=dark|orange|cyan|sakura&compact=1`)**, **Local REST API Docs (`/api-docs`)**, **CSV/JSON Export**, **Autostart toggle**, **Hide/Show Console**, **`Auto-DL` Self-Updater**, **`--safe` flag**, and **Live RAM Monitor**.

---

## English Guide

### What It Does (and Does NOT Do)
- **What it does**: Uses Windows `WinDivert` (UDP-only filter, keeping FACEIT AC `TCP 443` auth untouched) + an offline MaxMind `GeoLite2-City.mmdb` database (with rate-limited HTTP city fallback + local cache) to **DROP (`100% loss / cqs: 0`, default)** or **DELAY (`+1000 ms`)** UDP ping probes to unwanted server regions for `faceitservice.exe` / `faceitclient.exe`. Always protects DNS (`UDP 53`) and `bypass_ips`.
- **What it does NOT do (Safety & Transparency)**:
  - Does **NOT** read, write, or scan `cs2.exe` or FACEIT Anti-Cheat memory.
  - Does **NOT** inject DLLs, hook functions, or attach to any game or Anti-Cheat process.
  - Does **NOT** stop, kill, restart, or tamper with `FACEITService` or any Anti-Cheat files/drivers.
  - Does **NOT** inspect, decrypt, or modify packet payloads (routing decisions use only destination IPv4 + UDP port headers).
  - Does **NOT** interfere with FACEIT Anti-Cheat authentication (`TCP 443`) or DNS (`UDP 53`).
  - Does **NOT** install low-level keyboard hooks or keyloggers (optional Global Hotkeys are OFF & empty by default and use standard Windows `RegisterHotKey`).
  - Does **NOT** ask for or access your FACEIT account, cookies, JWT tokens, or Steam credentials.
  - Does **NOT** send analytics, telemetry, or personal data to any developer server (100% local on `127.0.0.1:9090`).
  - Does **NOT** lag browsers, Discord, OBS, or other apps (`unmatched_action: "bypass"` -> `0 ms`).
  - Does **NOT** leave permanent firewall rules or Windows changes behind (pressing `Ctrl+C` flushes all packets and cleanly unloads `WinDivert`).

> [!IMPORTANT]
> **Do not forget to close this program (`Ctrl+C` in the console) or click `PANIC RESET (0ms)` as soon as you find a match!**
> You can also enable **Auto-Safe (`cs2.exe`)**, set an **Auto-Resume timer**, or configure an optional **Global Hotkey** in the Process tab.

> [!NOTE]
> **Pings do NOT update instantly on FACEIT!**
> After changing region rules, restart FACEIT AC once and **wait 5–10 minutes** (watch the built-in **AC Wave Tracker & Sync Countdown**) before refreshing the server list.

> [!TIP]
> **Vladivostok ping ~200 ms?**
> Click **`Trace`** in the VVO status bar to open the **HD Route Radar** and see which country/hop is detouring your traffic. Either route **FACEIT** through **ExitLag** (`RU Khabarovsk` / `RU Vladivostok`) or copy a ready-made **ISP Ticket** in the Live tab.

### Quick Start
1. **EXE version (`PathfinderRelay-v2.1.1-beta-exe.zip`)**:
   - Extract the zip and run **`PathfinderRelay.exe`** (accept Administrator UAC).
   - The **PATHFINDER Web UI** opens automatically at `http://127.0.0.1:9090/`.
2. **Source / `start.bat` version (`PathfinderRelay-v2.1.1-beta-source.zip`)**:
   - Extract the zip and double-click **`start.bat`**.
   - It automatically requests Admin UAC, installs `pydivert`, `geoip2`, `requests`, downloads `GeoLite2-City.mmdb` if missing, and opens the Web UI.

### CLI, OBS & Local API
- **OBS Overlay**: Add a Browser Source pointing to `http://127.0.0.1:9090/obs?theme=dark` (`420×90`).
- **Local API Docs**: Open `http://127.0.0.1:9090/api-docs`.
- **CLI Control (`pc_ctl.py`)**:
```powershell
python pc_ctl.py status
python pc_ctl.py on --delay 1000
python pc_ctl.py off
python pc_ctl.py rules delayed_cities "Novosibirsk" --mode remove --save
python pc_ctl.py panic
```

### Building Locally
- Run **`build_exe.bat`** to build a clean `--onedir --noupx --uac-admin` package (`dist\PathfinderRelay\PathfinderRelay.exe`).
- Run **`release.bat`** to package both `-exe.zip` and `-source.zip` into `release_out/`.

---

## 日本語ガイド

<p align="center">
  <img src="assets/demo-tokyo-live-faceit-ja.png" alt="PATHFINDER ライブ FACEIT 監視レーダー（東京デモ）" width="880" />
  <br />
  <sub><b>ライブ FACEIT 監視レーダー:</b> FACEIT アンチチート（<code>UDP 27015</code>）の測定波を世界地図へリアルタイム描画。不要リージョンを <b>DROP 100%</b>（赤）で遮断しつつ、<b>ウラジオストクを 0ms 許可</b>（緑）で最優先化します。</sub>
</p>

<p align="center">
  <img src="assets/demo-tokyo-route-compare-ja.png" alt="PATHFINDER ルート比較レーダー（東京デモ）" width="880" />
  <br />
  <sub><b>ルート比較レーダー（改善前 vs 改善後）:</b> ベースライン保存機能で、ISP の迂回ルート（破線）と直通海底ケーブル / ExitLag 適用後のルートを同じ地図上で比較できます（rDNS自動補正・ホップ解説パネル・高画質PNG保存・5秒WebM録画対応）。</sub>
</p>

### PATHFINDER とは？
ブラウザ拡張機能では制御できなくなった FACEIT アンチチートのサーバー測定通信（`faceitservice.exe` / `faceitclient.exe`）を対象に、Windows の `WinDivert` とオフライン GeoIP データベース（`GeoLite2-City.mmdb`）を使って、**不要な地域のサーバーだけを DROP（100%ロス）または +1000ms 遅延させる**ローカルツールです。

- **行うこと**: 対象プロセスの UDP 通信先 IP の地域を判別し、BAN 設定した地域だけをブロック/遅延します。ウラジオストク（優先 0ms）・ノボシビルスク（切替可）やブラウザ・Discord などの無関係なアプリは常に **0ms** のままです。
- **行わないこと（安全性・透明性）**:
  - `cs2.exe` や FACEIT アンチチートのメモリ読取・書換・スキャンは**一切行いません**。
  - DLL インジェクト、API フック、ゲーム／アンチチートプロセスへのアタッチは**一切行いません**。
  - `FACEITService` やアンチチート本体・ドライバーの停止・再起動・改ざんは**一切行いません**。
  - パケット内容（ペイロード）の閲覧・復号・書き換えは**一切行いません**（宛先 IPv4 と UDP ポートのヘッダのみ参照）。
  - FACEIT アンチチートの認証通信（`TCP 443`）や DNS（`UDP 53`）には**一切干渉しません**。
  - 低レベルキーボードフックやキーロガーは**一切組み込んでいません**（オプションのグローバルホットキーはデフォルト OFF・未設定で、Windows 標準の `RegisterHotKey` のみ使用）。
  - FACEIT アカウント・Cookie・トークン・Steam 認証情報の入力や取得は**一切行いません**。
  - 開発者サーバーへのテレメトリ送信・個人情報収集は**一切行いません**（`127.0.0.1:9090` 上で100%ローカル動作）。
  - ブラウザ・Discord・OBS など無関係なアプリには**一切遅延をかけません**（常に `0ms` バイパス）。
  - Windows ファイアウォール等の恒久的なシステム変更は**残しません**（`Ctrl+C` で終了すると即座にパケットを解放し `WinDivert` を安全にアンロードします）。

### 主な機能（`v2.1.1-beta`）
- **Make Vladivostok Ping 1ms（複数IP / CIDR・プローブ応答モード対応・デフォルトON）**: Delayタブから複数IPやCIDR（例：`5.101.218.31, 5.101.218.35` / `5.101.218.0/24`）を指定でき、宛先ごとのNAT管理と **`Probe (0x01->0x02)`** / **`Raw Echo`** 切替、`Out | In | Probes | RTT` 統計に対応。
- **厳格ホワイトリスト（VDK / NSK のみ）＆ 1クリックプロファイル / `PF2` 同期コード**: 許可都市以外の全 UDP を自動遮断。`VDK Only` / `VDK + NSK` / `Monitor 0ms` をワンクリック切替でき、フレンドと同期コードで設定を揃えることも可能です。
- **FACEIT AC 検出＆反映カウントダウン + 音声／Windows 通知**: `faceitservice.exe` の測定波（UDP 27015）を自動検知し、反映目安（約10分）と `SYNC: READY` 通知を表示します。
- **フルスクリーン HD レーダー ＆ 北東アジア海底ケーブル表示**: `Route Trace` と `Live FACEIT` を切替可能。日本・韓国・中国・台湾・モンゴル〜ウラジオストクの主要10ケーブル（`RJCN` / `HSCS` / `RJK` / `KJCN` / `APG` 等）の個別表示、`Focus Asia`、昼夜ライン、配信者向け **`🔒 Privacy`** モードを搭載。
- **15パケット CQS ストレステスト（`Bench`）＆ `Share Card PNG`（`Card`）**: VVO / NSK の CQS スコア（S〜D）を計測し、X / Discord 共有用の `800×420` カード画像を1クリック生成。
- **充実の回線診断 ＆ 日本ISPサポート**: `Network Doctor`（IPv6・Wi-Fi 検出含む）、`DNS Race`、`MTU 1472`、`Bufferbloat`、`6リージョン比較`、最大5人対応の **パーティPing診断**、主要日本ISP（NURO光 / NTT / auひかり / SoftBank光）向け問い合わせテンプレート、ExitLag ハバロフスク経路リマインダーを搭載。
- **配信者・上級者向け機能**: 4種のUIテーマ、`Mini-HUD`、`Ctrl+K` コマンドパレット、透明 **OBS オーバーレイ (`/obs`)**、オプションのグローバルホットキー（デフォルトOFF）。

> [!IMPORTANT]
> **マッチが見つかったら、忘れずにこのプログラムを終了（コンソールで `Ctrl+C`）または `緊急リセット (PANIC 0ms)` を押してください！**
> プロセスタブの **Auto-Safe (`cs2.exe`)** やオプションのグローバルホットキーも利用できます。

> [!NOTE]
> **FACEIT 上の Ping 表示はすぐには更新されません！**
> ルールを変更した後はアンチチートを1回再起動し、上部の **FACEIT AC 検出済み** 表示と **反映カウントダウン（5〜10分）** を待ってからページを更新してください。

### クイックスタート
1. **EXE 版（`PathfinderRelay-v2.1.1-beta-exe.zip`）**:
   - 解凍して **`PathfinderRelay.exe`** を実行します（管理者権限の確認で「はい」）。
   - 自動的にブラウザで **PATHFINDER Web UI**（`http://127.0.0.1:9090/`）が開きます。
2. **`start.bat`（ソース）版（`PathfinderRelay-v2.1.1-beta-source.zip`）**:
   - Python 3.9+ が入っていれば **`start.bat`** をダブルクリックするだけです（管理者権限取得・パッケージ導入・`GeoLite2-City.mmdb` 取得・UI 起動まで自動）。

---

## 📜 ライセンス (License)

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

*Disclaimer: This project is an independent community enhancement tool for CS2 players in Japan and the Far East, and is not officially affiliated with or endorsed by FACEIT. Use at your own risk.*
