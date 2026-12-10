## PATHFINDER v2.0.4-beta — Interactive Route Radar Update

> **日本語の説明は下部にあります / Japanese release notes are below.**

### Packages
- **`PathfinderRelay-v2.0.4-beta-exe.zip`** — Standalone Windows build (double-click `PathfinderRelay.exe`, no Python required).
- **`PathfinderRelay-v2.0.4-beta-source.zip`** — Open-source package (double-click `start.bat`, requires Python 3.9+, zero AV false positives).

### What's New in v2.0.4-beta
- **Interactive Fullscreen HD World Route Radar (`Fullscreen`)**:
  - Real dark world map (Esri World Dark Gray Canvas, zero API key) with **Great-Circle geodesic arcs**, latency jump badges (`+55ms`, `+142ms`), live FACEIT server network layer, and smooth **pan & scroll-to-zoom (up to 18x)**.
  - Ultra-light **60fps animated packet pulses & Vladivostok radar sweep** over a 0%-CPU static map layer (silky-smooth even with browser hardware acceleration disabled!).
  - **1-Click HD Poster Export (`Save PNG`)**: Exports a crisp `1280×680` route map PNG with pings, total distance vs direct distance, detour ratio, and hop chain — ready to share in Discord, X/Twitter, or ISP support tickets.
- **"Why This Server?" Route & Hop Inspector**: Click any hop on the map or bottom bar to fly-zoom to that router and see a live status badge (`GOOD` / `TRANSIT` / `BAD`) with an explanation of why your ISP routed traffic there.
- **rDNS IATA POP Corrector**: Automatically resolves router PTR hostnames (e.g. `be6.core1.sto1.he.net` → **Stockholm**) to fix GeoIP headquarters mismatches (such as European routers falsely shown in the United States).
- **Separate On-Demand Novosibirsk (`NSK .199`) Trace**: Trace Novosibirsk (`146.185.199.1`) separately alongside **Vladivostok Main (.35)** and **Alt (.160)**, with full session caching for instant comparison.

> **IMPORTANT**: Close the app (`Ctrl+C`) or click **PANIC RESET** as soon as you find a match. After changing rules, restart FACEIT Anti-Cheat once and wait **5–10 minutes** for FACEIT ping bars to refresh.

---

### パッケージ内容（日本語）
- **`PathfinderRelay-v2.0.4-beta-exe.zip`** — Windows 単体実行版（`PathfinderRelay.exe` をダブルクリックするだけ・Python 不要）。
- **`PathfinderRelay-v2.0.4-beta-source.zip`** — オープンソース版（`start.bat` をダブルクリック・Python 3.9 以上が必要・ウイルス対策ソフトの誤検知なし）。

### v2.0.4-beta の主な変更点
- **フルスクリーン HD ルートレーダーマップ (`Fullscreen`)**:
  - リアルなダーク世界地図（APIキー不要）上に、地球の曲率に沿った **大圏アーク**、区間ごとの遅延増加バッジ（`+55ms`, `+142ms`）、FACEIT サーバー網を表示。ホイールズーム（最大 18 倍）＆ドラッグ移動に対応しました。
  - **ハードウェアアクセラレーション OFF 環境でも超軽量・60fps** で動く DOM パルス＆レーダー演出を採用。
  - **高画質 PNG 画像保存 (`PNG保存`)**: ピン・総距離・迂回倍率・経由都市をまとめた `1280×680` のポスター画像をワンクリックで保存できます（X/Twitter 共有やプロバイダへの問い合わせに最適）。
- **「なぜこのサーバーを経由？」ルート診断インスペクター**: 地図上の点や下のホップをクリックすると自動でズームし、ステータス（`最良` / `中継` / `ヤバい`）と経由理由・対策を表示します。
- **rDNS (PTR) 物理拠点自動補正**: ルーターのホスト名（例: `sto1.he.net` → ストックホルム）から実際の物理拠点を判定し、GeoIP の本社誤表示（欧州ルーターが米国表示になる問題など）を自動修正します。
- **ノヴォシビルスク (`NSK .199`) 単独ルート計測**: ウラジオストク `Main (.35)` / `Alt (.160)` に加え、ノヴォシビルスク（`146.185.199.1`）も個別にトレース＆セッション内キャッシュ比較できるようになりました。

> **重要**: マッチが見つかったら **PANIC RESET** を押すか `Ctrl+C` でアプリを終了してください。設定変更後は FACEIT アンチチートを 1 回再起動し、Ping が更新されるまで **5〜10 分** お待ちください。
