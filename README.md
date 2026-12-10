<div align="center">
  <img src="pathfinder-upper.png" alt="PATHFINDER" width="96" />
  <h1>PATHFINDER — WinDivert GeoIP Relay v2.0</h1>
  <p>
    <strong>Transparent Windows GeoIP server delay controller for FACEIT (JA / EN Web UI)</strong><br />
    <sub>Prioritize Vladivostok / Novosibirsk at 0 ms while pushing unwanted server regions to +1000 ms.</sub>
  </p>
  <p>
    <img src="https://img.shields.io/badge/status-BETA%20TEST-f59e0b?style=for-the-badge" alt="Beta Status" />
    <img src="https://img.shields.io/badge/version-v2.0.3--beta-22c55e?style=for-the-badge" alt="Version" />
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

> [!WARNING]
> **BETA TEST NOTICE / ベータテスト中**
> This tool is currently in **public beta (`v2.0.3-beta`)**. Features, UI, and GeoIP rules may change between updates. If you find any bugs or routing quirks, please open an Issue!
> 本ツールは現在 **ベータテスト中（v2.0.3-beta）** です。不具合や気づいた点があれば Issue にてお知らせください。

---

## Choose Your Download / ダウンロード版の選び方

Every GitHub Release includes **two packages** — pick whichever you prefer:

| Package | Best For | Requirements | Antivirus Notes |
|---|---|---|---|
| **`PathfinderRelay-v2.0.3-beta-exe.zip`** | Quick plug-and-play (double-click `PathfinderRelay.exe`) | Windows 10/11 (Admin UAC) | Unsigned `.exe` may trigger SmartScreen / false positives |
| **`PathfinderRelay-v2.0.3-beta-source.zip`** | Transparent open-source run (double-click `start.bat`) | Windows 10/11 + Python 3.9+ | **Zero** `.exe` AV false positives; 100% readable source |

---

## English Guide

### What It Does (and Does NOT Do)
- **What it does**: Uses Windows `WinDivert` (UDP-only filter, keeping FACEIT AC `TCP 443` auth untouched) + an offline MaxMind `GeoLite2-City.mmdb` database (with rate-limited HTTP city fallback + local cache) to either **DROP (`100% loss / cqs: 0`, default)** or **DELAY (`+1000 ms`)** UDP ping probes to unwanted server regions for `faceitservice.exe` / `faceitclient.exe`. Always protects DNS (`UDP 53`) and `bypass_ips`.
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
> FACEIT Anti-Cheat (`faceitservice.exe`) probes servers on startup/intervals and FACEIT's backend uses a rolling CQS window. After changing region rules, restart FACEIT AC once and **wait 5–10 minutes** before refreshing the server list.

> [!TIP]
> **Vladivostok ping ~200 ms?**
> If your ping to Vladivostok is somehow ~200 ms (due to ISP BGP detouring), either route **FACEIT** through **ExitLag** (`RU Khabarovsk` / `RU Vladivostok`) or contact your ISP about routing.

### Quick Start

1. **EXE version (`PathfinderRelay-v2.0.3-beta-exe.zip`)**:
   - Extract the zip and run **`PathfinderRelay.exe`** (accept Administrator UAC).
   - The **PATHFINDER Web UI** opens automatically at `http://127.0.0.1:9090/`.
2. **Source / `start.bat` version (`PathfinderRelay-v2.0.3-beta-source.zip`)**:
   - Extract the zip and double-click **`start.bat`**.
   - It automatically requests Admin UAC, installs `pydivert`, `geoip2`, `requests`, downloads `GeoLite2-City.mmdb` if missing, and opens the Web UI.

### Usage Workflow
1. In the Web UI (`JA / EN` switch top-right), toggle **`Allow Vladivostok`** / **`Allow Novosibirsk`**, click any server row to toggle **`DROP 100%` / `BAN +1000ms`** vs **`ALLOW 0ms`**, or switch live between **`DROP (100% loss)`** and **`DELAY (+1000ms)`** mode.
   - Tip: In the **Live** tab, you can also copy auto-discovered `/24` subnets as WireGuard `AllowedIPs` for split-tunneling.
2. **Restart FACEIT Anti-Cheat once** and **wait 5–10 minutes** for FACEIT's server bars to refresh.
3. **As soon as you find a match**, close the console (`Ctrl+C`) or click **PANIC RESET (0ms)**.

### CLI Control (`pc_ctl.py`)
```powershell
python pc_ctl.py status
python pc_ctl.py on --delay 1000
python pc_ctl.py off
python pc_ctl.py rules delayed_cities "Novosibirsk" --mode remove --save
python pc_ctl.py process-filter add cs2.exe --save
python pc_ctl.py panic
```

### Building the `.exe` Yourself
Run **`build_exe.bat`** — builds a clean `--onedir --noupx --uac-admin` package (`dist\PathfinderRelay\PathfinderRelay.exe` + `.zip`).

---

## 日本語ガイド

### PATHFINDER とは？
ブラウザ拡張機能では制御できなくなった FACEIT アンチチートのサーバー測定通信（`faceitservice.exe` / `faceitclient.exe`）を対象に、Windows の `WinDivert` とオフライン GeoIP データベース（`GeoLite2-City.mmdb`）を使って、**不要な地域のサーバーだけに +1000ms のネットワーク遅延を追加する**ローカルツールです。

- **行うこと**: 対象プロセスの通信先 IP の地域を判別し、BAN 設定した地域にだけ遅延を追加します。ウラジオストク（優先 0ms）やブラウザ・Discord などの無関係なアプリは常に **0ms** のままです。
- **行わないこと**: ゲームメモリの読取・改ざん、DLL インジェクト、通信内容の閲覧・書き換えは一切行いません。

> [!IMPORTANT]
> **マッチが見つかったら、忘れずにこのプログラムを終了（コンソールで `Ctrl+C`）または `緊急リセット (PANIC 0ms)` を押してください！**
> `Ctrl+C` で終了すると保持中のパケットを即座に解放し、WinDivert ドライバーを安全にアンロードします。

> [!NOTE]
> **FACEIT 上の Ping 表示はすぐには更新されません！**
> FACEIT アンチチート（`faceitservice.exe`）は起動時や一定間隔でサーバー測定を行い、サーバー側のスコアも移動平均で更新されます。ルールを変更した後はアンチチートを1回再起動し、**5〜10分ほど待ってから**ページを更新してください。

> [!TIP]
> **ウラジオストクの ping が 200ms 前後になる場合**
> プロバイダの経路（ルーティング）によってウラジオストクが 200ms 前後になってしまう場合は、**FACEIT に対して ExitLag**（`RU Khabarovsk` / `RU Vladivostok`）を使用するか、ご利用のプロバイダに経路について問い合わせてみてください。

### クイックスタート

1. **EXE 版（`PathfinderRelay-v2.0.3-beta-exe.zip`）**:
   - 解凍して **`PathfinderRelay.exe`** を実行します（管理者権限の確認で「はい」）。
   - 自動的にブラウザで **PATHFINDER Web UI**（`http://127.0.0.1:9090/`）が開きます。
2. **`start.bat`（ソース）版（`PathfinderRelay-v2.0.3-beta-source.zip`）**:
   - Python 3.9+ が入っていれば **`start.bat`** をダブルクリックするだけです（管理者権限取得・パッケージ導入・`GeoLite2-City.mmdb` 取得・UI 起動まで自動）。

### 使い方
1. Web UI（右上で `JA / EN` 切替可能）で各サーバー行をクリックして **BAN（+1000ms） / 許可（0ms）** を設定します。
   - **ウラジオストク**はデフォルトで `0ms` 優先です。
   - **ノボシビルスク許可**スイッチでノボシビルスクの許可 / BAN をワンクリック切替できます。
2. ルール変更後は **FACEIT アンチチートを1回再起動** し、**5〜10分** ほど待ってページを更新します。
3. **マッチが見つかったら、必ずコンソールを `Ctrl+C` で閉じる（または `緊急リセット` を押す）** ようにしてください。

---

## 📜 ライセンス (License)

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

*Disclaimer: This project is an independent community enhancement tool for CS2 players in Japan and the Far East, and is not officially affiliated with or endorsed by FACEIT. Use at your own risk.*
