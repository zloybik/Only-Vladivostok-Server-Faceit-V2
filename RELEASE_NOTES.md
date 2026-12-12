# 🚀 PATHFINDER — WinDivert GeoIP Relay `v2.1.0-beta`

> **The Biggest Update Yet — 9 Waves of New Features, Zero Extra Dependencies**
> **過去最大級の大型アップデート — 外部ライブラリ追加ゼロで全9ウェーブの新機能を搭載**

<p align="center">
  <img src="https://raw.githubusercontent.com/zloybik/Only-Vladivostok-Server-Faceit-V2/main/assets/demo-tokyo-live-faceit.png" alt="PATHFINDER Live FACEIT Radar" width="840" />
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/zloybik/Only-Vladivostok-Server-Faceit-V2/main/assets/demo-tokyo-route-compare.png" alt="PATHFINDER Route Radar Before vs After" width="840" />
</p>

---

## 📦 Downloads / ダウンロード

| Package | Description | Best For |
|---|---|---|
| **`PathfinderRelay-v2.1.0-beta-exe.zip`** | Standalone Windows `.exe` (`PathfinderRelay.exe` + `WinDivert64.sys` + `GeoLite2-City.mmdb`) | Quick plug-and-play (Admin UAC) |
| **`PathfinderRelay-v2.1.0-beta-source.zip`** | Full open-source Python bundle (`start.bat` auto-setup) | Zero AV false positives; 100% readable code |

---

# 🇬🇧 Full Changelog — `v2.1.0-beta` (English)

## 1. 🗺️ Interactive HD Radar & Northeast Asia Cartography
- **Live FACEIT Radar Mode (`Route Trace` ↔ `Live FACEIT`)**: Plots every live `faceitservice.exe` (`UDP 27015`) server probe on the world map in real time — **Red** (`DROP/BAN`), **Green** (`ALLOW 0ms`), **Grey** (`PASS`) — with accurate burst-safe measured RTT pings, real user origin (`YOU (City)`), and 1-click **`⛶ Radar`** button in the header.
- **Northeast Asia Subsea & Terrestrial Cables (`Cables ▾`)**: 10 real official routes linking **Japan, South Korea, China, Taiwan & Mongolia ↔ Vladivostok** (`RJCN`, `HSCS`, `RJK`, `KJCN`, `EAC / APCN-2`, `CN-RU Fiber`, `APG / TSE-1`, `Taiwan Strait`, `Trans-Mongolian`, `Mongolia-China`) with **individual per-cable checkboxes**, **`All ON / All OFF`**, and **`i` Info Cards** (owners, length, RFS year, typical RTT).
- **Cable Landing Stations**: Displays real CLS markers (`Nakhodka`, `Naoetsu`, `Ishikari`, `Busan`, `Fukuoka`, `Okinawa`, `Taipei`, `Shanghai`) when zoomed into Northeast Asia.
- **`Focus Asia` Camera Button**: 1-click zoom framing Japan, Korea, China, Taiwan, Mongolia & Vladivostok.
- **4 Map Tile Styles**: Switch live between **`Dark`** (Esri Dark Gray Canvas), **`Satellite`** (Esri World Imagery), **`Topo`**, and **`Offline Grid`** (0 network requests).
- **Before vs After Baseline Comparison (`Save Baseline`)**: Save your current detoured route, switch ExitLag/VPN, re-Trace, and compare both routes on the same map (old route in red dashed line + `-184ms saved vs Baseline!` badge).
- **Real-Time `🌗 Day/Night` Solar Terminator**: Accurate live UTC sunlight/night shadow across the world map.
- **`Rings` (Isochrone Fiber Latency Rings)**: Toggle `~25ms`, `~50ms`, and `~100ms` theoretical fiber-optic radius rings around your location.
- **`Shift+Click` Fiber Ruler**: Click any 2 points on the map to measure Great-Circle distance (km) + theoretical minimum fiber RTT.
- **Server Heatmap, Layer Filters & `▶ Replay`**: Visual heatmap glow on frequently probed banned servers, quick **`BAN` / `ALLOW` / `PASS`** layer toggles, and animated **`▶ Replay`** of the latest AC probe wave.
- **Custom IP / Domain Trace (`Custom IP`)**: Trace and plot any custom IPv4 or domain directly on the HD World Map.
- **Node Search (`Find node...`) & Dynamic Scale Bar**: Jump directly to any city/IP on the map; live `km` scale bar adapts to zoom.
- **HD PNG Export (Route & Live FACEIT) + `@Tag` Watermark + `🎥 5s` WebM Clip Recorder**: Export `1280×680` HD posters from both Route Trace and Live FACEIT modes with optional custom `@handle`, or record a 5-second `.webm` radar clip directly from the canvas.
- **Streamer `🔒 Privacy` Mode**: Hides your real city (`YOU (Hidden)`), masks first-hop ISP IP (`xxx.xxx.xxx.xxx`), and hides ISP/ASN info across the UI and PNG exports.

## 2. 🛡️ Core Network Engine, Profiles & Safety
- **Strict Whitelist Mode (`VDK / NSK only`)**: Future-proof toggle that auto-blocks **any** external UDP server outside your allowed cities (always protecting DNS `UDP 53` and `bypass_ips`), so newly added FACEIT regions can never leak through.
- **FACEIT AC Wave Tracker + ~10m Sync Countdown**: Detects live `UDP 27015` probe waves locally (`FACEIT AC ACTIVE • wave Xs ago • #N`) and counts down the ~10-minute CQS refresh window (`Sync ~MM:SS` → `SYNC: READY`).
- **Web Audio Sound Alerts (`🔔 / 🔕`) + Native Windows Toast**: Zero-file synthesized chimes & Windows notifications on AC wave detection and `SYNC: READY`.
- **1-Click Quick Profiles (`⚡ VDK Only` / `🌏 VDK + NSK` / `🛡️ Monitor 0ms`)**: Instant preset switching at the top of the Servers tab.
- **Custom Profiles (Strictly VDK/NSK-only)**: Save, apply, and delete your own named VDK/NSK configurations.
- **Party Sync Code (`PF2-...`)**: Copy a compact sync code (e.g. `PF2-V1-N0-DROP-S1`) and share with friends so the entire party uses identical rules in 1 click.
- **Auto-Resume Timer after PANIC (`Manual / 30m / 45m / 60m`)**: Automatically re-arms your filter after a match if you forget.
- **Auto-Safe Exit Cooldown**: Automatically re-arms the filter 10 seconds after `cs2.exe` exits.
- **Advanced Delay Controls**:
  - **Ping Floor (ms)**: Natural target ping floor in `DELAY` mode.
  - **NSK Soft Delay (ms)**: Apply a gentle `+ms` delay to Novosibirsk while keeping Europe on `DROP 100%`.
  - **Jitter (±ms) & Simulated Loss (%)**: Optional realistic jitter/loss simulation in `DELAY` mode.
  - **Dry-Run (Shadow Mode)**: Log `SHADOW DROP` / `SHADOW DELAY` verdicts without actually blocking or delaying packets.
- **Optional Configurable Global Hotkeys (OFF & empty by default)**: Safe WinAPI `RegisterHotKey` (no keyboard hooks) with live key recorder in the Process tab for in-game **PANIC (0ms)** and **Resume**.
- **WireGuard `/22 (agg)` Subnet Aggregator + 1-Click `/24` Copy**: Compact `/22` CIDR aggregation for WireGuard Split-Tunnel + `/24` quick copy button on every Live server row.
- **Config Backup / Restore & Clear GeoIP Cache**: Export/import sanitized `config.json` backups and wipe `geoip_cache.json` in 1 click.

## 3. 🩺 Diagnostics, Benchmarks & ISP Tools
- **15-Packet CQS Stress Benchmark (`Bench`)**: Parallel 15-packet stress test on `VVO Main (.35)`, `VVO Alt (.160)`, and `NSK (.199)` — computes FACEIT-like **CQS Score (0–100)**, **Grade (`S / A / B / C / D`)**, **Min / Avg / P95 / Max / Jitter / Loss**, plus a **Ping Distribution Histogram**.
- **`800×420` Share Card PNG (`Card`)**: Generates a clean dark cyberpunk connection card (no personal IP/city) ready for X / Discord.
- **Multi-Friend Party Ping Advisor (26 Regions + Editable ISP Ping)**: Supports up to **4 friends (5-stack)** across Japan, East Asia, Russia, CIS & Europe with editable per-friend ISP ping overrides and 1-click preset apply.
- **1-Click `Network Doctor`**: Full self-check (`Admin & WinDivert`, `GeoIP MMDB`, `Internet / DNS 1.1.1.1`, `FACEIT AC`, `Vladivostok Route`, `Filter Engine`, **`IPv6 Leak Guard`**, and **`Wi-Fi vs Ethernet Detector`**) with overall `GRADE S / A / B / C`.
- **Full Diagnostics Suite (Live Tab)**:
  - **`🌐 DNS Race`**: Compare Cloudflare (`1.1.1.1`), Google (`8.8.8.8`), Quad9 (`9.9.9.9`), and Yandex (`77.88.8.8`).
  - **`🔬 MTU 1472 Check`**: Detects fragmentation / MTU blackholes toward Vladivostok.
  - **`⚡ Bufferbloat Test`**: Compares idle vs loaded VVO ping (`Grade A+` to `C`).
  - **`🆚 6-Region Ping Race`**: Parallel ping race across `Vladivostok`, `Novosibirsk`, `Singapore`, `Moscow`, `Stockholm`, and `Frankfurt`.
  - **`🧹 Flush DNS`** (`ipconfig /flushdns`), **`🔀 Default Routes`** (`route print 0.0.0.0`), **`🔍 AC Sockets`** (live FACEIT/CS2 UDP socket table), and **`🧪 Full Audit`** (runs everything at once).
- **Smart ExitLag Khabarovsk Reminder & Cheat-Sheet**: Detects `exitlag.exe` automatically — if ExitLag is running while VVO is still slow/detoured, reminds you to verify the `RU Khabarovsk / Vladivostok` route.
- **Japan ISP Tools**: Auto **ISP / ASN Detector**, built-in **🇯🇵 JP ISP Reference Table** (`NURO光`, `auひかり`, `NTT/OCN`, `SoftBank光`, `Rakuten`, `Starlink`), and **Japanese ISP Ticket Templates** with auto-attached `tracert`.
- **Live Ping Sparkline + Rolling Avg (`1m / 5m / 15m`) + Route Shift Alert + Spike Logger**: Tracks up to 240 ping samples, alerts on sudden `≥40ms` BGP route shifts, and logs loss/jitter spikes.
- **Opt-in `📄 HTML Health Report` & `24h Local Log` (OFF by default)**: Export a standalone dark HTML diagnostic report on demand.

## 4. ⚡ UX, Streamer & Pro Integrations
- **4 UI Themes (`🎨`)**: `Dark`, `FACEIT Orange`, `Cyber Cyan`, `Sakura JP`.
- **Compact `Mini-HUD` Mode (`Mini`)**: Shrinks the dashboard to a 300px widget for a second monitor.
- **Quick Command Palette (`Ctrl+K`) & Keyboard Shortcuts**: Press `Ctrl+K` to run any command, or use `R` (Radar), `T` (Trace), `B` (Bench), `P` (Privacy), `Space` (Refresh).
- **Live Console Viewer + Search + Pinned Servers**: Real-time filtered packet log (`ALL / DROP / ALLOW` + search box) in the browser, with `📌 Vladivostok / Novosibirsk` pinned to the top of Live Servers.
- **Personal Best (`PB`) Ping Record**, **Session Uptime**, **Live RAM Usage (MB)** in footer, and **First-Time Setup & Interactive FAQ** (`?`).
- **Live PPS Graph & UDP Port Metadata**: Real-time Dropped vs Allowed packets/sec bar chart + top UDP ports and average packet sizes (headers only, zero payload inspection).
- **Transparent OBS Browser Source Overlay (`/obs`)**: Supports custom themes & compact mode (`/obs?theme=orange|cyan|sakura&compact=1`).
- **Local REST API Docs (`/api-docs`)**, **CSV / JSON Telemetry Export**, **`📦 Issue Bundle`**, **`🔐 Regen Token`**, **UI Polling Rate (`1s–5s`)**, **Mobile-Responsive Layout**, **Windows Autostart Toggle**, **Hide/Show Console**, **1-Click `Auto-DL` Self-Updater**, and **`--safe` Startup Flag**.

## 5. 🐛 Key Fixes Since `v2.0.4-beta`
- Fixed passive UDP RTT burst-overlap bug (arming wave timer before `process_filter` so the very first packet `t0` of new sockets is never missed).
- Fixed `Save PNG` blank tiles caused by multi-style tile cache key mismatch.
- Fixed map drag jitter (preventing background cache redraw mid-drag) and eliminated redundant 1.5s Live Map redraws on CPU-only browsers.
- Disabled HTTP caching (`Cache-Control: no-store`) on Web UI so browser updates apply immediately.
- Auto-start `Trace` when switching to `Route Trace` or empty `Main / Alt / NSK` tabs.

---

# 🇯🇵 詳細チェンジログ — `v2.1.0-beta`（日本語）

<p align="center">
  <img src="https://raw.githubusercontent.com/zloybik/Only-Vladivostok-Server-Faceit-V2/main/assets/demo-tokyo-live-faceit-ja.png" alt="PATHFINDER ライブ FACEIT 監視レーダー" width="840" />
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/zloybik/Only-Vladivostok-Server-Faceit-V2/main/assets/demo-tokyo-route-compare-ja.png" alt="PATHFINDER ルート比較レーダー" width="840" />
</p>

## 1. 🗺️ HD レーダー ＆ 北東アジア海底ケーブルマップ
- **ライブ FACEIT 監視モード（`Route Trace` ↔ `Live FACEIT`）**: `faceitservice.exe`（`UDP 27015`）の全測定サーバーを世界地図にリアルタイム描画（赤 = `DROP/BAN`、緑 = `0ms許可`、灰 = `PASS`）。実測Ping表示、ヒートマップ、`BAN / ALLOW / PASS` レイヤー切替、`▶ Replay` 再生機能を搭載。
- **北東アジア10本の実在ケーブル表示（`Cables ▾`）**: **日本・韓国・中国・台湾・モンゴル ↔ ウラジオストク** の主要10ルート（`RJCN`, `HSCS`, `RJK`, `KJCN`, `EAC/APCN-2`, `CN-RU Fiber`, `APG/TSE-1`, `Taiwan Strait`, `Trans-Mongolian`, `Mongolia-China`）を**個別にON/OFF**可能。`i` ボタンで所有者・距離・目安Pingを表示、ズーム時は陸揚局（CLS）も表示。
- **`Focus Asia`・4種の地図スタイル・`🌗 昼夜ライン`・`Rings`・`Shift+Click 定規`**: ワンクリックで北東アジアへフォーカス、`Dark / Satellite / Topo / Offline Grid` 切替、リアルタイム昼夜境界線、`25/50/100ms` 理論遅延リング、任意2点間の距離＆光ファイバー最小Ping計測に対応。
- **改善前 vs 改善後ベースライン比較 ＆ カスタムIP追跡**: 現在の迂回ルートを保存し、ExitLag / VPN 切替後のルートと同じ地図上で比較（`-184ms saved` 表示）。任意のIP/ドメインの経路追跡にも対応。
- **高画質 PNG 保存 / 5秒 WebM クリップ録画 / `🔒 Privacy` 配信者モード**: `@Tag` 透かし入りの PNG 出力、5秒動画録画、自分の都市・1ホップ目IP・ISP名を完全に隠すプライバシーモードを搭載。

## 2. 🛡️ フィルター機能 ＆ 安全設計
- **厳格ホワイトリスト（VDK / NSK のみ）**: 許可都市以外の全外部 UDP を自動遮断（DNS `UDP 53` と `bypass_ips` は常時保護）。将来 FACEIT が新リージョンを追加しても漏れません。
- **FACEIT AC 検出 ＆ 反映カウントダウン + 音声／Windows 通知**: AC の測定波（UDP 27015）を自動検知し、反映目安（約10分）のカウントダウンと `SYNC: READY` 時の音声チャイム／Windows トースト通知を実行。
- **1クリックプロファイル ＆ `PF2` パーティ設定同期コード**: `⚡ VDK Only` / `🌏 VDK + NSK` / `🛡️ Monitor 0ms` の即時切替、カスタムプロファイル保存（VDK/NSK限定）、フレンドと設定を1秒で揃えられる `PF2-...` 同期コードを搭載。
- **高度な制御オプション**: PANIC 後の **Auto-Resume タイマー（30/45/60分）**、CS2 終了後の自動復帰クールダウン、**Ping Floor**、**NSK ソフト遅延**、**Jitter / Loss シミュレーター**、**Dry-Run（シャドウモード）**、**設定バックアップ＆復元**、**GeoIP キャッシュ削除**、**オプションのグローバルホットキー（デフォルトOFF・未設定）**、WireGuard `/22` 集約＆`/24` 1クリックコピー。

## 3. 🩺 ストレステスト・回線診断・日本ISPサポート
- **15パケット CQS ストレステスト（`Bench`）＆ `Share Card PNG`（`Card`）**: VVO Main / Alt / NSK の **CQS スコア（0–100 / S〜D評価）**・P95・Jitter・Loss・遅延分布ヒストグラムを計測し、X / Discord 共有用の `800×420` カード画像を1クリック生成。
- **最大5人対応 パーティPing診断（26地域＋ISP実測上書き）**: 日本・アジア・ロシア・欧州の26都市から最大4人のフレンドを追加してパーティ最大Pingをシミュレーション。
- **1クリック `Network Doctor` ＆ 総合診断ツール**: 管理者権限・WinDivert・GeoIP・DNS・**IPv6 漏れ検知**・**Wi-Fi / 有線判定**・AC・VVO経路を一括診断。さらに `DNS Race`、`MTU 1472`、`Bufferbloat`、`6リージョン比較`、`Flush DNS`、`Default Routes`、`AC Sockets`、`Full Audit`、**日本の主要ISP目安表（NURO / au / NTT / SoftBank / Rakuten / Starlink）**、**ISP別問い合わせテンプレート**、**ExitLag ハバロフスク経路リマインダー**、任意出力の **HTML ヘルスレポート** を搭載。

## 4. ⚡ UI・配信者向けプロ機能
- **4種のUIテーマ（`Dark / FACEIT / Cyan / Sakura`）**、**`Mini-HUD` モード**、**`Ctrl+K` コマンドパレット**、キーボードショートカット、**ブラウザ内 Live Console（検索付き）**、**自己ベストPing（`PB`）記録**、**稼働時間＆RAM使用量表示**。
- **Live PPS グラフ ＆ UDP ポート統計**、テーマ変更対応の **透明 OBS オーバーレイ（`/obs`）**、**ローカル REST API ドキュメント（`/api-docs`）**、**CSV / JSON エクスポート**、**Windows 自動起動トグル**、**コンソール表示/非表示**、**`Auto-DL` アップデーター**、**`--safe` 起動フラグ**。

---

> ⚠️ **Reminder / ご注意**: Close PATHFINDER (`Ctrl+C`) or press **PANIC RESET (0ms)** as soon as you find a match. Pings take 5–10 minutes to refresh on FACEIT after restarting Anti-Cheat.
