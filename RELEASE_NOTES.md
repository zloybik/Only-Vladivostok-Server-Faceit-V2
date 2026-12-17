# 🚀 PATHFINDER — WinDivert GeoIP Relay `v2.2.3-beta`

> **True 1-Click Self-Updater (`Update & Restart`) + Optional `Auto-Update on Launch` (Works on Both EXE & Source)**
> **1クリック自動アップデート（`Update & Restart`）＆ 起動時自動アップデート機能を追加（EXE版・Source版の両方に対応）**

---

## 📦 Downloads / ダウンロード

| Package | Description | Best For |
|---|---|---|
| **`PathfinderRelay-v2.2.3-beta-exe.zip`** | Standalone Windows `.exe` (`PathfinderRelay.exe` + `WinDivert64.sys` + `GeoLite2-City.mmdb`) | Quick plug-and-play (Admin UAC) |
| **`PathfinderRelay-v2.2.3-beta-source.zip`** | Full open-source Python bundle (`start.bat` + `run_no_exe.ps1`) | **Zero Smart App Control / AV blocks** on fresh Windows 11 |

---

# 🇬🇧 What's New in `v2.2.3-beta` (English)

- **1-Click `Update & Restart` Self-Updater**:
  - Automatically selects the right release archive (`*-exe.zip` for `PathfinderRelay.exe`, `*-source.zip` for Python source), downloads & verifies ZIP integrity, **preserves your existing `config.json`**, gracefully unloads `WinDivert`, replaces files, restarts the new version, and auto-reloads the Web UI.
- **Optional `Auto-Update on Launch` Toggle**:
  - Enable in the **Process** tab (*Windows, OBS & API Tools*) to automatically download, install, and restart whenever a newer GitHub Release is published.
- **All `v2.2.2-beta` Fixes Included**:
  - `Allow Novosibirsk = OFF` (`VDK Only`) now always takes priority over the 1ms responder, default `DROP 95% (+1000ms)` with configurable `Loss %`, and clean default `config.json`.

---

# 🇯🇵 `v2.2.3-beta` 更新内容 (日本語)

- **1クリック自動アップデート（`Update & Restart`）**:
  - 実行形式に合わせて最新リリースの ZIP（EXE版は `*-exe.zip`、Python版は `*-source.zip`）を自動選択してダウンロード・整合性チェックを行い、**既存の `config.json` を保持したまま** `WinDivert` を安全終了 → ファイル上書き → 自動再起動 → Web UI 自動リロードまで全自動で完了します。
- **起動時自動アップデート（`Auto-Update on Launch`）**:
  - **Process** タブから ON にすると、起動時に新しい GitHub リリースを検知した際、自動でダウンロード・更新・再起動します。
- **`v2.2.2-beta` の修正も含む**:
  - `VDK Only`（`Allow Novosibirsk` OFF）時にノヴォシビルスクが 1ms 応答されない修正、新デフォルト `DROP 95% (+1000ms)`、`Loss %` 変更 UI を搭載。
