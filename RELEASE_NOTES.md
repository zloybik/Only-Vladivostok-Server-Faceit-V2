# 🚀 PATHFINDER — WinDivert GeoIP Relay `v2.2.1-beta` (Hotfix)

> **Hotfix: Smart `DROP 95% + 1000ms` Default — Forces Instant FACEIT API Cache Refresh (`Out of bounds`)**
> **ホットフィックス：デフォルトを `DROP 95% + 1000ms` に最適化 — FACEIT API の古いキャッシュを即座に上書きして確実に `Out of bounds` 化**

---

## 📦 Downloads / ダウンロード

| Package | Description | Best For |
|---|---|---|
| **`PathfinderRelay-v2.2.1-beta-exe.zip`** | Standalone Windows `.exe` (`PathfinderRelay.exe` + `WinDivert64.sys` + `GeoLite2-City.mmdb`) | Quick plug-and-play (Admin UAC) |
| **`PathfinderRelay-v2.2.1-beta-source.zip`** | Full open-source Python bundle (`start.bat` + `run_no_exe.ps1`) | **Zero Smart App Control / AV blocks** on fresh Windows 11 |

---

# 🇬🇧 What's Fixed in `v2.2.1-beta` (English)

- **Smart `DROP 95% (+1000ms)` Default Mode**:
  - Previously, hard `DROP 100%` caused FACEIT's backend to receive 0 probe replies and sometimes keep stale cached pings (`measured_at`) for hours.
  - Now, **DROP mode defaults to `95%` deterministic packet loss** and delays the 1 surviving probe per wave by **`+1000ms`** (inbound replies are never double-dropped).
  - Result: FACEIT immediately records **~1,000+ ms ping + 95% packet loss + CQS 0 (`Out of bounds`)** and overwrites stale `measured_at` cache on the very first AC wave.
- **Configurable Drop Loss % (`1%–100%`)**:
  - New quick presets **`90%` `95%` `98%` `99%` `100%`** + custom `1–100%` input directly under the **DROP** button on the **Servers** tab.
- **Zero Packet-#1 Leak on `UDP 27015`**:
  - Synchronous socket-to-PID lookup on brand-new `UDP 27015` sockets ensures the very first probe packet is never missed.
- **UI & Stability Fixes**:
  - Fixed `DELAY` mode button defaulting cleanly to `+1000ms` when switching from `0ms`.
  - Fixed Windows UTF-8 subprocess decode error (`UnicodeDecodeError`) and masked Discord/Telegram webhook fields with a `👁` toggle.

---

# 🇯🇵 `v2.2.1-beta` 修正内容 (日本語)

- **`DROP 95% (+1000ms)` を新デフォルトに設定**:
  - 従来の `DROP 100%` ではサーバー応答が 0 件になるため、FACEIT 側の API が古い計測キャッシュ（`measured_at`）を残し続けるケースがありました。
  - 新デフォルトでは **95% を確実にドロップ** し、波ごとに通過する 1 パケットに **`+1000ms`** の遅延を付与（戻りのパケットは二重ドロップしません）。
  - これにより FACEIT 側が即座に **Ping 1,000ms 超・Packet loss 95%・CQS 0（`Out of bounds`）** を記録し、最初の 1 波で確実にキャッシュを上書きします。
- **Drop Loss %（`1〜100%`）のリアルタイム変更 UI を追加**:
  - **Servers** タブの `DROP` ボタン直下に **`90%` `95%` `98%` `99%` `100%`** プリセットと手動入力欄を追加。
- **その他修正**:
  - 新規 `UDP 27015` ソケットの 1 パケット目漏れを防止する同期 PID ルックアップを追加。
  - `DELAY` モード切替時のデフォルト遅延修正、Windows 環境での `UnicodeDecodeError` 修正、Discord/Telegram 通知欄のマスク表示対応。
