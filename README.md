<div align="center">
  <img src="pathfinder-upper.png" alt="PATHFINDER" width="96" />
  <h1>PATHFINDER — WinDivert GeoIP Relay v2.0.4-beta</h1>
  <p>
    <strong>Transparent Windows GeoIP server filter & interactive HD Route Radar for FACEIT (JA / EN Web UI)</strong><br />
    <sub>Prioritize Vladivostok / Novosibirsk at 0 ms, drop or delay unwanted regions, and visualize your real ISP route in HD.</sub>
  </p>
  <p>
    <img src="https://img.shields.io/badge/status-BETA%20TEST-f59e0b?style=for-the-badge" alt="Beta Status" />
    <img src="https://img.shields.io/badge/version-v2.0.4--beta-22c55e?style=for-the-badge" alt="Version" />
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
  <sub><b>Live FACEIT Radar:</b> Real-time visualization of FACEIT Anti-Cheat <code>UDP 27015</code> server probes — <b>DROP 100%</b> (red) on unwanted regions while keeping <b>Vladivostok at 0ms</b> (green), with built-in <b>Strict Whitelist</b> &amp; <b>Privacy Mode</b>.</sub>
</p>

<p align="center">
  <img src="assets/demo-tokyo-route-compare.png" alt="PATHFINDER Route Radar Before vs After (Tokyo Demo)" width="880" />
  <br />
  <sub><b>Route Radar (Before vs After):</b> Save your baseline route to visually compare ISP detour routing vs direct subsea / ExitLag routing (with rDNS POP correction, "Why This Server?" Hop Inspector, and 1-click HD PNG export).</sub>
</p>

---

> [!WARNING]
> **BETA TEST NOTICE / ベータテスト中**
> This tool is currently in **public beta (`v2.0.4-beta`)**. Features, UI, and GeoIP rules may change between updates. If you find any bugs or routing quirks, click the **Debug** button in the footer and open an Issue!
> 本ツールは現在 **ベータテスト中（v2.0.4-beta）** です。不具合や気づいた点があれば、フッターの **Debug** ボタンからレポートをコピーして Issue にてお知らせください。

---

## Choose Your Download / ダウンロード版の選び方

Every GitHub Release includes **two packages** — pick whichever you prefer:

| Package | Best For | Requirements | Antivirus Notes |
|---|---|---|---|
| **`PathfinderRelay-v2.0.4-beta-exe.zip`** | Quick plug-and-play (double-click `PathfinderRelay.exe`) | Windows 10/11 (Admin UAC) | Unsigned `.exe` may trigger SmartScreen / false positives |
| **`PathfinderRelay-v2.0.4-beta-source.zip`** | Transparent open-source run (double-click `start.bat`) | Windows 10/11 + Python 3.9+ | **Zero** `.exe` AV false positives; 100% readable source |

---

## Key Features (v2.0.4-beta+)

- **DROP 100% / DELAY +1000ms Live Switch**: Push unwanted FACEIT regions straight to `OUT_OF_BOUNDS` (`cqs: 0 / 100% loss`) or `+1000ms` delay without restarting. Always protects DNS (`UDP 53`) and `bypass_ips`.
- **Strict Whitelist (`VDK / NSK only`)**: One-click future-proof mode that automatically blocks **any** external UDP packet from target processes outside your allowed cities (`Vladivostok` / `Novosibirsk`) — even if FACEIT adds brand-new server countries later.
- **FACEIT AC Wave Tracker + Sync Countdown**: Detects live `faceitservice.exe` (`UDP 27015`) ping waves locally (`AC ACTIVE • wave Xs ago`) and shows a ~10-minute refresh countdown after rule changes.
- **Interactive Fullscreen HD World Map (`Route Trace` ↔ `Live FACEIT`)**:
  - **Route Trace mode**: Visualizes your real tracert path to **Vladivostok Main (`.35`)**, **Vladivostok Alt (`.160`)**, and **Novosibirsk (`.199.1`)** with Great-Circle arcs, delta latency badges, 0%-CPU static canvas (smooth even without GPU hardware acceleration), HD `1280×680` **Save PNG** export, and the **"Why This Server?" Hop Inspector**.
  - **Live FACEIT mode**: Plots every live `UDP 27015` FACEIT server probe on the world map in real time (Red = `DROP/BAN`, Green = `ALLOW 0ms`, Grey = `PASS`).
- **Async rDNS IATA POP Corrector**: Automatically resolves router PTR hostnames (e.g. `be6.core1.sto1.he.net` → Stockholm) so Tier-1 backbones aren't misplotted at their US headquarters.
- **Real-Time VVO & NSK Monitor + ISP Report**: Live **Ping + Jitter (`±ms`) + Packet Loss (`%`)** for VVO Main, VVO Alt, and NSK, plus 1-click JA/EN **ISP Routing Report** export.
- **WireGuard Split-Tunnel Helper & Auto-Safe**: Auto-collects discovered `/24` subnets per region into ready-to-paste `AllowedIPs = ...`, plus optional **Auto-Safe** (pauses to `0ms` automatically while `cs2.exe` is running).

---

## English Guide

### What It Does (and Does NOT Do)
- **What it does**: Uses Windows `WinDivert` (UDP-only filter, keeping FACEIT AC `TCP 443` auth untouched) + an offline MaxMind `GeoLite2-City.mmdb` database (with rate-limited HTTP city fallback + local cache) to **DROP (`100% loss / cqs: 0`, default)** or **DELAY (`+1000 ms`)** UDP ping probes to unwanted server regions for `faceitservice.exe` / `faceitclient.exe`. Always protects DNS (`UDP 53`) and `bypass_ips`.
- **What it does NOT do**:
  - Does **NOT** read or modify game memory.
  - Does **NOT** inject DLLs or hook any process.
  - Does **NOT** inspect or alter packet contents.
  - Does **NOT** lag browsers, Discord, or other apps (`unmatched_action: "bypass"` -> `0 ms`).

> [!IMPORTANT]
> **Do not forget to close this program (`Ctrl+C` in the console) or click `PANIC RESET (0ms)` as soon as you find a match!**
> Pressing `Ctrl+C` immediately flushes all held packets and safely unloads the WinDivert driver.

> [!NOTE]
> **Pings do NOT update instantly on FACEIT!**
> FACEIT Anti-Cheat (`faceitservice.exe`) probes servers on startup/intervals and FACEIT's backend uses a rolling CQS window. After changing region rules, restart FACEIT AC once and **wait 5–10 minutes** (watch the built-in **AC Wave Tracker & Sync Countdown**) before refreshing the server list.

> [!TIP]
> **Vladivostok ping ~200 ms?**
> Click **`Trace`** in the VVO status bar to open the **HD Route Radar** and see which country/hop is detouring your traffic. Either route **FACEIT** through **ExitLag** (`RU Khabarovsk` / `RU Vladivostok`) or click **ISP Report** to contact your ISP.

### Quick Start

1. **EXE version (`PathfinderRelay-v2.0.4-beta-exe.zip`)**:
   - Extract the zip and run **`PathfinderRelay.exe`** (accept Administrator UAC).
   - The **PATHFINDER Web UI** opens automatically at `http://127.0.0.1:9090/`.
2. **Source / `start.bat` version (`PathfinderRelay-v2.0.4-beta-source.zip`)**:
   - Extract the zip and double-click **`start.bat`**.
   - It automatically requests Admin UAC, installs `pydivert`, `geoip2`, `requests`, downloads `GeoLite2-City.mmdb` if missing, and opens the Web UI.

### Usage Workflow
1. In the Web UI (`JA / EN` switch top-right), toggle **`Allow Vladivostok`** / **`Allow Novosibirsk`**, optionally enable **`Strict Whitelist (VDK / NSK only)`**, and choose **`DROP (100% loss)`** or **`DELAY (+1000ms)`**.
2. **Restart FACEIT Anti-Cheat once** — confirm the top bar switches to **`FACEIT AC ACTIVE`**, and wait **5–10 minutes** for FACEIT's server bars to refresh.
3. **As soon as you find a match**, close the console (`Ctrl+C`) or click **PANIC RESET (0ms)** (or enable **Auto-Safe** in the Process tab).

### CLI Control (`pc_ctl.py`)
```powershell
python pc_ctl.py status
python pc_ctl.py on --delay 1000
python pc_ctl.py off
python pc_ctl.py rules delayed_cities "Novosibirsk" --mode remove --save
python pc_ctl.py process-filter add cs2.exe --save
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
  <sub><b>ルート比較レーダー（改善前 vs 改善後）:</b> ベースライン保存機能で、ISP の迂回ルート（破線）と直通海底ケーブル / ExitLag 適用後のルートを同じ地図上で比較できます（rDNS自動補正・ホップ解説パネル・高画質PNG保存対応）。</sub>
</p>

### PATHFINDER とは？
ブラウザ拡張機能では制御できなくなった FACEIT アンチチートのサーバー測定通信（`faceitservice.exe` / `faceitclient.exe`）を対象に、Windows の `WinDivert` とオフライン GeoIP データベース（`GeoLite2-City.mmdb`）を使って、**不要な地域のサーバーだけを DROP（100%ロス）または +1000ms 遅延させる**ローカルツールです。

- **行うこと**: 対象プロセスの UDP 通信先 IP の地域を判別し、BAN 設定した地域だけをブロック/遅延します。ウラジオストク（優先 0ms）・ノボシビルスク（切替可）やブラウザ・Discord などの無関係なアプリは常に **0ms** のままです。
- **行わないこと**: ゲームメモリの読取・改ざん、DLL インジェクト、通信内容の閲覧・書き換えは一切行いません。

### 主な新機能（v2.0.4-beta+）
- **厳格ホワイトリスト（VDK / NSK のみ）**: 許可都市以外の全 UDP サーバー通信を自動遮断。今後 FACEIT が新しい国のサーバーを追加しても漏れません。
- **FACEIT AC 検出＆反映カウントダウン**: `faceitservice.exe` の測定波（UDP 27015）を自動検知し、ルール変更後の反映目安（約10分）を表示します。
- **フルスクリーン HD ルートレーダー ＆ Live FACEIT マップ**:
  - **Route Trace モード**: ウラジオストク（Main `.35` / Alt `.160`）およびノヴォシビルスク（`.199.1`）までの実経路を世界地図に描画。rDNS 自動補正、「なぜこのサーバーを経由？」解説パネル、高画質 **PNG保存** に対応。
  - **Live FACEIT モード**: アンチチートが測定中の全サーバーを地図上にリアルタイム表示（赤 = BAN、緑 = 0ms許可）。
- **リアルタイム Ping / Jitter / Packet Loss 監視 ＆ ISP報告文生成**: VVO・NSK の品質を常時監視し、迂回ルート検出時はワンクリックでプロバイダ向け報告文をコピーできます。

> [!IMPORTANT]
> **マッチが見つかったら、忘れずにこのプログラムを終了（コンソールで `Ctrl+C`）または `緊急リセット (PANIC 0ms)` を押してください！**
> `Ctrl+C` で終了すると保持中のパケットを即座に解放し、WinDivert ドライバーを安全にアンロードします。

> [!NOTE]
> **FACEIT 上の Ping 表示はすぐには更新されません！**
> ルールを変更した後はアンチチートを1回再起動し、上部の **FACEIT AC 検出済み** 表示と **反映カウントダウン（5〜10分）** を待ってからページを更新してください。

> [!TIP]
> **ウラジオストクの ping が 200ms 前後になる場合**
> 上部バーの **`Trace`** を押すと迂回している国・中継地点が世界地図で一目で分かります。**FACEIT に対して ExitLag**（`RU Khabarovsk` / `RU Vladivostok`）を使用するか、**ISP報告文** ボタンからプロバイダへ経路改善を相談してください。

### クイックスタート

1. **EXE 版（`PathfinderRelay-v2.0.4-beta-exe.zip`）**:
   - 解凍して **`PathfinderRelay.exe`** を実行します（管理者権限の確認で「はい」）。
   - 自動的にブラウザで **PATHFINDER Web UI**（`http://127.0.0.1:9090/`）が開きます。
2. **`start.bat`（ソース）版（`PathfinderRelay-v2.0.4-beta-source.zip`）**:
   - Python 3.9+ が入っていれば **`start.bat`** をダブルクリックするだけです（管理者権限取得・パッケージ導入・`GeoLite2-City.mmdb` 取得・UI 起動まで自動）。

---

## 📜 ライセンス (License)

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

*Disclaimer: This project is an independent community enhancement tool for CS2 players in Japan and the Far East, and is not officially affiliated with or endorsed by FACEIT. Use at your own risk.*
