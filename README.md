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
- **Northeast Asia & Trans-Eurasian Cables (`Cables ▾`)**: Individual checkboxes + info cards (`i`) for **24 real official cables** across 3 groups (**Japan, Korea & Far East**, **China, Taiwan & SEA**, **Russia & Trans-Eurasian** — `RJCN`, `HSCS`, `RJK`, `KJCN`, `C2C`, `FNAL`, `NCP`, `TPE`, `EAC/APCN-2`, `APG/TSE-1`, `SJC`, `SJC2`, `ASE`, `ADC`, `JUPITER`, `JGA-North`, `CN-RU`, `Trans-Mongolian`, `TEA`, `TTK Eurasia`, `DREAM`, `Far East FOCL`, etc.) + 15 Cable Landing Stations & **`Focus Asia`** camera button.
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

### 🛡️ Is This Safe for FACEIT AC & VAC? (Technical Breakdown)
PATHFINDER operates **purely at the Windows network layer (WFP / WinDivert)** — the exact same OS-level networking layer used by legitimate tools like **ExitLag, GearUP, Wireshark, and Windows Firewall**.

| Anti-Cheat Check | PATHFINDER Behavior |
|---|---|
| **Process Memory (`ReadProcessMemory` / `WriteProcessMemory`)** | **Never touched.** Does not open handles to `cs2.exe`, `faceitclient.exe`, or `FACEITService`. |
| **DLL Injection / API Hooking / Overlay Injection** | **None.** The UI runs in your normal web browser (`127.0.0.1:9090`), never injected into CS2. |
| **Kernel Driver Signing** | Uses only the official **Microsoft-signed `WinDivert64.sys`** (standard WFP callout driver, not an unsigned/custom rootkit driver). |
| **`cs2.exe` Process Isolation** | **100% bypassed (`0 ms`).** Only `faceitservice.exe` / `faceitclient.exe` are in `target_processes`; `cs2.exe` traffic is never touched. |
| **FACEIT AC Auth & Heartbeat (`TCP 443`)** | **100% untouched.** The WinDivert filter is UDP-only and never blocks, delays, or inspects AC authentication. |
| **FACEIT AC Service & Binaries** | **Never tampered with.** Never kills, suspends, patches, or modifies `FACEITService` or any AC drivers/files. |
| **CS2 / Steam / VAC Game Files** | **100% untouched.** Zero edits to game folders, VPKs, configs, or launch options. |
| **Input / Mouse / Keyboard Hooks** | **Zero automation.** No `SendInput`, no recoil scripts, no low-level keyboard/mouse hooks (optional hotkeys are OFF by default and use standard Windows `RegisterHotKey`). |
| **DirectX / Vulkan / Screen Reading** | **None.** Never hooks DX11/DX12/Vulkan or captures game frames/screenshots. |
| **In-Game Match Traffic** | **Zero interference.** Match gameplay packets from `cs2.exe` pass natively at `0 ms` with zero modification. |
| **During Live Matches** | **Optional to close.** Because `cs2.exe` is already bypassed at `0 ms`, closing is not strictly required — though you can still press `Ctrl+C` or enable **Auto-Safe** if you prefer zero background tools in-match. |
| **Secure Boot / HVCI / Test Signing** | **100% compatible.** Does **NOT** ask you to disable Secure Boot, Memory Integrity (HVCI), TPM 2.0, or enable Test Signing Mode — all FACEIT AC security requirements stay fully enabled. |
| **HWID / MAC / Windows Registry** | **Never touched.** Zero spoofing or modification of hardware IDs, MAC addresses, disk serials, or system registry keys. |
| **Standard Windows WFP Architecture** | Uses the exact same **Windows Filtering Platform (WFP)** networking API as Windows Firewall, ExitLag, GearUP, and NetLimiter. |
| **No Competitive / In-Game Advantage** | Only influences **which official FACEIT region** you connect to (just like router geo-filtering or VPN routing) — zero effect on aim, visuals, movement, or match gameplay. |
| **No Remote Code / Hidden Payloads** | Never downloads or executes remote DLLs or hidden binaries; every rule runs locally in plain Python. |
| **Code Transparency** | **100% Open Source (`--noupx`).** No obfuscation or encrypted blobs — audit every line in `relay_server.py` or run directly from Python source (`start.bat`). |

> [!NOTE]
> *As with any third-party network utility, no developer can give a 100% official guarantee on FACEIT's behalf. PATHFINDER is 100% open-source so you can audit every line of `relay_server.py` yourself.*

### What It Does (and Does NOT Do)
- **What it does**: Uses Windows `WinDivert` (UDP-only filter, keeping FACEIT AC `TCP 443` auth untouched) + an offline MaxMind `GeoLite2-City.mmdb` database (with rate-limited HTTP city fallback + local cache) to **DROP (`100% loss / cqs: 0`, default)** or **DELAY (`+1000 ms`)** UDP ping probes to unwanted server regions for `faceitservice.exe` / `faceitclient.exe`. Always protects DNS (`UDP 53`) and `bypass_ips`.
- **What it does NOT do (Safety & Transparency — 100% Verifiable Open Source)**:
  - Does **NOT** read, write, or scan `cs2.exe` or FACEIT Anti-Cheat memory.
  - Does **NOT** inject DLLs, hook APIs/functions, or attach a debugger to any game or Anti-Cheat process.
  - Does **NOT** stop, kill, restart, patch, or tamper with `FACEITService` or any Anti-Cheat files/drivers.
  - Does **NOT** touch, modify, or replace any Counter-Strike 2 / Steam / VAC game files, configs, or launch options.
  - Does **NOT** affect in-game CS2 match gameplay, aim, hitreg, movement, or server tickrate (designed to be closed or reset via `PANIC 0ms` / `Auto-Safe` once a match is found).
  - Does **NOT** interfere with FACEIT Anti-Cheat authentication (`TCP 443`), HTTPS traffic, or DNS (`UDP 53`).
  - Does **NOT** install low-level keyboard/mouse hooks or keyloggers (optional Global Hotkeys are OFF & empty by default and use standard Windows `RegisterHotKey`).
  - Does **NOT** ask for, read, or access your FACEIT account, browser cookies, JWT tokens, Discord tokens, or Steam credentials.
  - Does **NOT** capture screenshots, monitor your screen, or access your microphone, webcam, or personal files.
  - Does **NOT** send analytics, telemetry, crash dumps, or personal data to any developer server (100% local on `127.0.0.1:9090`).
  - Does **NOT** run hidden background services or persistent daemons after you close it.
  - Does **NOT** enable Windows autostart behind your back (autostart is OFF by default and only toggled manually by you).
  - Does **NOT** modify your Windows `hosts` file, system DNS settings, system proxy, or permanent Windows Firewall rules.
  - Does **NOT** lag browsers, Discord, OBS, YouTube, or other apps (`unmatched_action: "bypass"` -> `0 ms`).
  - Does **NOT** use code obfuscation, encrypted payloads, or UPX packing (`--noupx`; every single line is plain readable Python in `relay_server.py` and `ui.html` — or run `start.bat` directly from source).
  - Does **NOT** open any external/public network ports (the Web UI binds strictly to `127.0.0.1:9090`, unreachable from the internet).
  - Does **NOT** leave `WinDivert` loaded after exit (pressing `Ctrl+C` flushes all packets and cleanly unloads the signed `WinDivert64.sys` driver).

> [!TIP]
> **Closing during a match is optional.** Because `cs2.exe` is automatically bypassed at `0 ms`, you do not have to close PATHFINDER when a match starts — though if you prefer zero background tools while playing, you can press `Ctrl+C`, click `PANIC RESET (0ms)`, enable **Auto-Safe (`cs2.exe`)**, or use an optional **Global Hotkey** in the Process tab.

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

### 🛡️ FACEIT アンチチート・VAC に対する安全性について（技術的な仕組み）
PATHFINDER は **ExitLag・GearUP・Wireshark・Windows ファイアウォールと同じ Windows 標準のネットワーク層（WFP / WinDivert）** のみで動作します。ゲーム本体やアンチチート本体には一切触れません。

| アンチチートが監視する項目 | PATHFINDER の挙動 |
|---|---|
| **プロセスメモリ読取・書換** | **一切なし。** `cs2.exe` / `faceitclient.exe` / `FACEITService` のメモリやハンドルを開きません。 |
| **DLL インジェクト / フック / 画面オーバーレイ注入** | **一切なし。** UI は通常のブラウザ（`127.0.0.1:9090`）で動作し、CS2 には注入されません。 |
| **カーネルドライバーの署名** | **Microsoft 署名済みの公式 `WinDivert64.sys`** のみ使用（未署名・独自ドライバー不使用）。 |
| **`cs2.exe` プロセスの完全分離** | **完全バイパス（`0ms`）。** 対象は `faceitservice.exe` / `faceitclient.exe` のみで、`cs2.exe` の通信には一切干渉しません。 |
| **FACEIT AC 認証・ハートビート（`TCP 443`）** | **完全に無干渉。** UDP のみを対象とし、AC の認証・維持通信は一切止めません。 |
| **FACEIT AC サービス・ファイル** | **一切改ざんなし。** `FACEITService` や AC ドライバーの停止・パッチ・変更を行いません。 |
| **CS2 / Steam / VAC ゲームファイル** | **完全に無変更。** ゲームフォルダ・VPK・コンフィグ・起動オプションには一切触れません。 |
| **マウス／キーボード入力・マクロ** | **一切なし。** `SendInput`・リコイル制御・低レベルフック不使用（オプションのホットキーはデフォルトOFF・標準 `RegisterHotKey` のみ）。 |
| **DirectX / Vulkan / 画面読み取り** | **一切なし。** 描画フックやゲーム画面のキャプチャを行いません。 |
| **試合中のゲーム通信** | **一切無干渉。** `cs2.exe` の試合パケットは一切変更されず `0ms` のまま通過します。 |
| **試合中の終了について** | **終了は任意（必須ではありません）。** `cs2.exe` は自動で `0ms` バイパスされるため起動したままでも問題ありませんが、気になる場合は `Ctrl+C` や **Auto-Safe** で一時停止できます。 |
| **Secure Boot / HVCI / テスト署名** | **完全対応。** Secure Boot・コア分離（HVCI）・TPM 2.0 の無効化やテスト署名モードは**一切不要**。FACEIT AC のセキュリティ要件をすべて有効なまま動作します。 |
| **HWID / MAC / レジストリ** | **一切無変更。** ハードウェアID・MACアドレス・ディスクシリアル・レジストリの偽装や変更は一切行いません。 |
| **Windows 標準 WFP 方式** | Windows ファイアウォール・ExitLag・GearUP・NetLimiter と同じ **Windows Filtering Platform (WFP)** を使用しており、FACEIT AC ドライバーと競合しません。 |
| **試合の公平性への影響** | ルーターの地域フィルターや VPN 経路選択と同様、**公式 FACEIT サーバーの接続地域選定のみ**に作用し、エイム・視界・挙動などのゲームプレイには一切影響しません。 |
| **外部コード実行なし** | リモートからの DLL 取得や隠しバイナリ実行は一切なく、すべての処理がローカルの Python コード内で完結します。 |
| **コードの透明性** | **100% オープンソース（`--noupx`）。** 難読化・暗号化なし。`relay_server.py` の全行を確認でき、ソース版（`start.bat`）からの直接実行も可能です。 |

> [!NOTE]
> *すべてのサードパーティ製ネットワークツールと同様、FACEIT 公式による 100% の保証はありませんが、本ツールは完全オープンソースのため `relay_server.py` の全コードを誰でも確認できます。*

### PATHFINDER とは？
ブラウザ拡張機能では制御できなくなった FACEIT アンチチートのサーバー測定通信（`faceitservice.exe` / `faceitclient.exe`）を対象に、Windows の `WinDivert` とオフライン GeoIP データベース（`GeoLite2-City.mmdb`）を使って、**不要な地域のサーバーだけを DROP（100%ロス）または +1000ms 遅延させる**ローカルツールです。

- **行うこと**: 対象プロセスの UDP 通信先 IP の地域を判別し、BAN 設定した地域だけをブロック/遅延します。ウラジオストク（優先 0ms）・ノボシビルスク（切替可）やブラウザ・Discord などの無関係なアプリは常に **0ms** のままです。
- **行わないこと（安全性・透明性 — 100%確認可能なオープンソース）**:
  - `cs2.exe` や FACEIT アンチチートのメモリ読取・書換・スキャンは**一切行いません**。
  - DLL インジェクト、API フック、ゲーム／アンチチートプロセスへのアタッチ・デバッグ接続は**一切行いません**。
  - `FACEITService` やアンチチート本体・ドライバーの停止・再起動・パッチ・改ざんは**一切行いません**。
  - Counter-Strike 2 / Steam / VAC のゲームファイル・設定ファイル・起動オプションの書き換えは**一切行いません**。
  - 試合中のゲームプレイ（エイム・当たり判定・挙動など）には**一切関与しません**（マッチ発見後は終了または `PANIC 0ms` / `Auto-Safe` で即解除）。
  - FACEIT アンチチートの認証通信（`TCP 443`）、HTTPS 通信、DNS（`UDP 53`）には**一切干渉しません**。
  - 低レベルキーボード／マウスフックやキーロガーは**一切組み込んでいません**（オプションのグローバルホットキーはデフォルト OFF・未設定で、Windows 標準の `RegisterHotKey` のみ使用）。
  - FACEIT アカウント・ブラウザ Cookie・JWT トークン・Discord トークン・Steam 認証情報の入力や取得は**一切行いません**。
  - 画面の監視・スクリーンショット取得・マイク／カメラ・個人ファイルへのアクセスは**一切行いません**。
  - 開発者サーバーへのテレメトリ送信・クラッシュログ送信・個人情報収集は**一切行いません**（`127.0.0.1:9090` 上で100%ローカル動作）。
  - 終了後に裏で動き続ける隠しサービスや常駐プロセスは**一切残しません**。
  - ユーザーに無断で Windows スタートアップへ登録することは**一切ありません**（自動起動はデフォルト OFF、手動切替のみ）。
  - Windows の `hosts` ファイル・DNS 設定・プロキシ設定・ファイアウォール設定を恒久的に書き換えることは**一切ありません**。
  - ブラウザ・Discord・OBS・YouTube など無関係なアプリには**一切遅延をかけません**（常に `0ms` バイパス）。
  - コードの難読化・暗号化ペイロード・UPX 圧縮は**一切使用していません**（`--noupx`、`relay_server.py` と `ui.html` の全行をそのまま確認可能。不安な場合はソース版 `start.bat` から直接実行できます）。
  - 外部・インターネット側へポートを公開することは**一切ありません**（Web UI は `127.0.0.1:9090` のローカル専用）。
  - 終了後にドライバーを残すことは**ありません**（`Ctrl+C` で即座にパケットを解放し、署名済み `WinDivert64.sys` を安全にアンロードします）。

### 主な機能（`v2.1.1-beta`）
- **Make Vladivostok Ping 1ms（複数IP / CIDR・プローブ応答モード対応・デフォルトON）**: Delayタブから複数IPやCIDR（例：`5.101.218.31, 5.101.218.35` / `5.101.218.0/24`）を指定でき、宛先ごとのNAT管理と **`Probe (0x01->0x02)`** / **`Raw Echo`** 切替、`Out | In | Probes | RTT` 統計に対応。
- **厳格ホワイトリスト（VDK / NSK のみ）＆ 1クリックプロファイル / `PF2` 同期コード**: 許可都市以外の全 UDP を自動遮断。`VDK Only` / `VDK + NSK` / `Monitor 0ms` をワンクリック切替でき、フレンドと同期コードで設定を揃えることも可能です。
- **FACEIT AC 検出＆反映カウントダウン + 音声／Windows 通知**: `faceitservice.exe` の測定波（UDP 27015）を自動検知し、反映目安（約10分）と `SYNC: READY` 通知を表示します。
- **フルスクリーン HD レーダー ＆ 主要24本の海底・陸上光ケーブル表示**: `Route Trace` と `Live FACEIT` を切替可能。日本・韓国・中国・台湾・SEA・モンゴル・ロシア〜欧州を結ぶ主要24ケーブル（`RJCN` / `HSCS` / `RJK` / `KJCN` / `SJC2` / `ASE` / `ADC` / `TEA` / `TTK Eurasia` 等）の3グループ個別表示、15カ所の CLS、`Focus Asia`、昼夜ライン、配信者向け **`🔒 Privacy`** モードを搭載。
- **15パケット CQS ストレステスト（`Bench`）＆ `Share Card PNG`（`Card`）**: VVO / NSK の CQS スコア（S〜D）を計測し、X / Discord 共有用の `800×420` カード画像を1クリック生成。
- **充実の回線診断 ＆ 日本ISPサポート**: `Network Doctor`（IPv6・Wi-Fi 検出含む）、`DNS Race`、`MTU 1472`、`Bufferbloat`、`6リージョン比較`、最大5人対応の **パーティPing診断**、主要日本ISP（NURO光 / NTT / auひかり / SoftBank光）向け問い合わせテンプレート、ExitLag ハバロフスク経路リマインダーを搭載。
- **配信者・上級者向け機能**: 4種のUIテーマ、`Mini-HUD`、`Ctrl+K` コマンドパレット、透明 **OBS オーバーレイ (`/obs`)**、オプションのグローバルホットキー（デフォルトOFF）。

> [!TIP]
> **マッチ中の終了は任意（必須ではありません）。** `cs2.exe` の通信は自動で `0ms` バイパスされるため、起動したままでも試合に影響しません。気になる場合は `Ctrl+C`、`緊急リセット (PANIC 0ms)`、プロセスタブの **Auto-Safe (`cs2.exe`)**、またはオプションのグローバルホットキーで一時停止できます。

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
