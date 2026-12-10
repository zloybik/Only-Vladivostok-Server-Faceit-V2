## PATHFINDER v2.0.3-beta (Public Beta / パブリックベータ)

> **日本語の説明は下部にあります / Japanese release notes are below.**

### Packages
- **`PathfinderRelay-v2.0.3-beta-exe.zip`** — Standalone Windows build (double-click `PathfinderRelay.exe`, no Python required).
- **`PathfinderRelay-v2.0.3-beta-source.zip`** — Open-source package (double-click `start.bat`, requires Python 3.9+, zero AV false positives).

### What's New in v2.0.3-beta
- **Live Route Monitor (VVO & NSK)**: Displays real-time **Ping + Jitter (±ms) + Packet Loss (%)** for both **Vladivostok** (`5.101.218.35` / `5.101.218.160`) and **Novosibirsk** (`146.185.199.1`), with automatic **Direct / Normal / Detour** detection.
- **Parallel Dual GeoIP Traceroute (`Trace`)**: Traces both **Main (.35 — FACEIT ping check)** and **Alt (.160 — closer to actual in-game ping)** simultaneously, saves both results for the session so you can click to compare hops without re-running, and includes a **1-click ISP Support Report** copy button.
- **Live GeoIP Database Updater**: Added **Update DB** button in the footer + automatic 14-day background refresh for `GeoLite2-City.mmdb` (with non-ASCII Windows path fix).
- **Auto-Safe (`cs2.exe`) Toggle**: Optional background watcher (OFF by default) that automatically pauses filtering to `0ms` while `cs2.exe` is running.
- **1-Click `Debug` Report**: Footer **Debug** button copies a clean diagnostic summary (version, mode, MMDB date, VVO/NSK ping stats, active rules, recent peers) for fast troubleshooting.
- **Unicode & `start.bat` Fix**: Fixed `start.bat` UAC elevation and Python auto-detection on Japanese/non-ASCII Windows paths (e.g. `デスクトップ`).

> **IMPORTANT**: Close the app (`Ctrl+C`) or click **PANIC RESET** as soon as you find a match. After changing rules, restart FACEIT Anti-Cheat once and wait **5–10 minutes** for FACEIT ping bars to refresh.

---

### パッケージ内容（日本語）
- **`PathfinderRelay-v2.0.3-beta-exe.zip`** — Windows 単体実行版（`PathfinderRelay.exe` をダブルクリックするだけ・Python 不要）。
- **`PathfinderRelay-v2.0.3-beta-source.zip`** — オープンソース版（`start.bat` をダブルクリック・Python 3.9 以上が必要・ウイルス対策ソフトの誤検知なし）。

### v2.0.3-beta の主な変更点
- **VVO & NSK リアルタイム回線モニター**: ウラジオストク（`5.101.218.35` / `5.101.218.160`）とノヴォシビルスク（`146.185.199.1`）の **Ping・ジッター (±ms)・パケットロス (%)** を常時表示し、直通ケーブル / 通常 / 迂回ルートを自動判定します。
- **Main / Alt 並列 GeoIP 経路トレース (`Trace`)**: FACEIT の事前 Ping 測定サーバー（`Main .35`）と実際の試合中の Ping に近いサーバー（`Alt .160`）を同時にトレースしてセッション中保存。タブ切替でホップを比較でき、**プロバイダ問い合わせ文コピー**ボタンも搭載しました。
- **GeoIP データベース更新機能**: フッターの **DB更新** ボタンから `GeoLite2-City.mmdb` を手動更新できるほか、14日ごとに自動で最新版をチェックします。
- **Auto-Safe (`cs2.exe` 自動停止)**: CS2 起動中に自動で `0ms` に一時停止するオプションを追加しました（デフォルト OFF）。
- **ワンクリック `Debug` レポート**: フッターの **Debug** ボタンでバグ報告・トラブル相談用の診断情報をコピーできます。
- **`start.bat` 修正**: 日本語フォルダ名（`デスクトップ` など）環境での管理者権限昇格と Python 自動検出の不具合を修正しました。

> **重要**: マッチが見つかったら **PANIC RESET** を押すか `Ctrl+C` でアプリを終了してください。設定変更後は FACEIT アンチチートを 1 回再起動し、Ping が更新されるまで **5〜10 分** お待ちください。
