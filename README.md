# PATHFINDER — WinDivert GeoIP Relay v2.0

A lightweight, transparent Windows network-level GeoIP delay controller with a built-in local Web UI (`JA / EN`) and CLI (`pc_ctl.py`).

Instead of browser extensions (which no longer affect FACEIT Anti-Cheat's server ping checks), **PATHFINDER** uses Windows `WinDivert` + an offline MaxMind `GeoLite2-City.mmdb` database to add configurable network latency (`+1000 ms` by default) **only** to selected server regions for `faceitservice.exe` / `faceitclient.exe`, while keeping priority cities (e.g. **Vladivostok**), browsers, and all other applications at `0 ms`.

> [English Guide](#english-guide) | [日本語ガイド](#日本語ガイド)

---

## English Guide

### What It Does (and Does NOT Do)
- **What it does**: Inspects destination IPs of packets sent by configured target processes (`faceitservice.exe`, `faceitclient.exe`), resolves Country/City offline via `GeoLite2-City.mmdb` (with rate-limited HTTP city fallback + local cache), and delays packets to banned regions by `+1000 ms` before reinjecting them cleanly.
- **What it does NOT do**:
  - Does **NOT** read or modify game memory.
  - Does **NOT** inject DLLs or hook any process.
  - Does **NOT** inspect or alter packet payloads.
  - Does **NOT** slow down browsers, Discord, or other unrelated apps (`unmatched_action: "bypass"` -> `0 ms`).

> [!IMPORTANT]
> **Do not forget to close this program (`Ctrl+C` in the console) or click `PANIC RESET (0ms)` as soon as you find a match!**
> Pressing `Ctrl+C` immediately flushes all held packets and unloads the WinDivert driver so your connection returns to normal with zero packet loss.

> [!NOTE]
> **Pings do NOT update instantly on FACEIT!**
> FACEIT Anti-Cheat (`faceitservice.exe`) probes servers on startup/intervals and FACEIT's backend uses a rolling CQS window. After changing region rules, restart FACEIT AC once and **wait 5–10 minutes** before refreshing the server list.

> [!TIP]
> **Vladivostok ping ~200 ms?**
> If your ping to Vladivostok is somehow ~200 ms (due to ISP BGP detouring), either route **FACEIT** through **ExitLag** (`RU Khabarovsk` / `RU Vladivostok`) or contact your ISP about routing.

### Quick Start

#### Option 1: Prebuilt Release (`.zip`)
1. Download and extract `PathfinderRelay.zip`.
2. Run **`PathfinderRelay.exe`** (accept the Administrator UAC prompt required by WinDivert).
3. The **PATHFINDER Web UI** opens automatically at `http://127.0.0.1:9090/`.

#### Option 2: Run from Source (Python 3.9+)
1. Double-click **`start.bat`** (automatically requests Administrator privileges, installs `pydivert`, `geoip2`, `requests` if needed, downloads `GeoLite2-City.mmdb` if missing, and opens the Web UI).
2. Or run manually from an **Administrator PowerShell**:
   ```powershell
   pip install pydivert geoip2 requests
   python relay_server.py -c config.json --open-ui
   ```

### Usage Workflow
1. Open **PATHFINDER** and choose which regions to ban (`BAN +1000ms`) or allow (`ALLOW 0ms`) in the Web UI (`JA / EN` switch in the top right).
   - **Vladivostok** is prioritized at `0 ms` by default.
   - Use the **Allow Novosibirsk** toggle to quickly include or ban Novosibirsk.
   - Click any server row to toggle it, or use **Ban All / Allow All**.
2. **Restart FACEIT Anti-Cheat once** so it sends a fresh ping burst, then wait **5–10 minutes** for FACEIT's rolling CQS server bars to refresh.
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
Run **`build_exe.bat`** — it builds a clean `--onedir --noupx --uac-admin` package (`dist\PathfinderRelay\PathfinderRelay.exe` + `dist\PathfinderRelay.zip`) using PyInstaller.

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

#### 方法 1: リリース版（`.zip`）を使う
1. `PathfinderRelay.zip` を解凍します。
2. **`PathfinderRelay.exe`** を実行します（WinDivert に必要な管理者権限の確認ダイアログで「はい」を押してください）。
3. ブラウザで自動的に **PATHFINDER Web UI**（`http://127.0.0.1:9090/`）が開きます。

#### 方法 2: ソースコードから実行する（Python 3.9+）
1. **`start.bat`** をダブルクリックします（管理者権限の取得、必要パッケージのインストール、`GeoLite2-City.mmdb` の自動取得、Web UI 起動まで自動で行います）。

### 使い方
1. Web UI（右上で `JA / EN` 切替可能）でサーバーの **BAN（+1000ms） / 許可（0ms）** を設定します。
   - **ウラジオストク**はデフォルトで `0ms` 優先です。
   - **ノボシビルスク許可**スイッチでノボシビルスクの許可 / BAN をワンクリックで切り替えられます。
   - 一覧の各行クリック、または **全てBAN / 全て許可** で一括切り替えできます。
2. サーバー一覧のバーが更新されない場合は **FACEIT アンチチートを1回再起動** し、FACEIT 側の測定値が更新されるまで **5〜10分** ほど待ってください。
3. **マッチが見つかったら、必ずコンソールを `Ctrl+C` で閉じる（または `緊急リセット` を押す）** ようにしてください。

---

### Disclaimer
This project is provided for network routing diagnostics and educational purposes. Use responsibly and at your own risk.
