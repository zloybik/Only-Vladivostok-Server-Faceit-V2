# 🚀 PATHFINDER — WinDivert GeoIP Relay `v2.2.2-beta` (Hotfix)

> **Hotfix: Banned Cities (e.g. `Novosibirsk` OFF / `VDK Only`) Now Always Respect Ban Rules Over 1ms Responder + Clean Default Config**
> **ホットフィックス：`VDK Only`（`Allow Novosibirsk` OFF）時にノヴォシビルスクが 1ms 応答されないよう修正＆デフォルト設定を VDK のみに統一**

---

## 📦 Downloads / ダウンロード

| Package | Description | Best For |
|---|---|---|
| **`PathfinderRelay-v2.2.2-beta-exe.zip`** | Standalone Windows `.exe` (`PathfinderRelay.exe` + `WinDivert64.sys` + `GeoLite2-City.mmdb`) | Quick plug-and-play (Admin UAC) |
| **`PathfinderRelay-v2.2.2-beta-source.zip`** | Full open-source Python bundle (`start.bat` + `run_no_exe.ps1`) | **Zero Smart App Control / AV blocks** on fresh Windows 11 |

---

# 🇬🇧 What's Fixed in `v2.2.2-beta` (English)

- **Fixed `Allow Novosibirsk = OFF` (`VDK Only`) Still Getting `1ms`**:
  - `LocalUdpRedirector` now checks `PolicyEngine.is_geo_city_banned()` before spoofing `1ms`.
  - Turning **Allow Novosibirsk** OFF (or clicking **`VDK Only`**) on the **Servers** tab now immediately routes Novosibirsk to **`DROP 95% (+1000ms)`** instead of replying `1ms` — no manual edits in the Delay tab needed.
- **Clean Default `config.json`**:
  - `local_udp_redirect.auto_geoip_cities` now defaults strictly to `["Vladivostok"]`.
- **Release Pipeline Safety (`release.bat`)**:
  - Automatically strips all personal Discord/Telegram webhook credentials before packaging release ZIPs.

---

# 🇯🇵 `v2.2.2-beta` 修正内容 (日本語)

- **`Allow Novosibirsk = OFF`（`VDK Only`）でもノヴォシビルスクが `1ms` になる不具合を修正**:
  - `LocalUdpRedirector` が `1ms` 応答を行う前に `PolicyEngine` の BAN 状態を確認するようになりました。
  - **Servers** タブで **`VDK Only`** または **`Allow Novosibirsk` OFF** にするだけで、Delay タブを手動変更しなくてもノヴォシビルスクが確実に **`DROP 95% (+1000ms)`** になります。
- **デフォルト設定の統一**:
  - `local_udp_redirect.auto_geoip_cities` の初期値を `["Vladivostok"]` のみに変更しました。
- **リリース自動化スクリプト（`release.bat`）の安全性強化**:
  - ZIP 作成時に個人の Discord / Telegram Webhook 設定を自動で空にする処理を追加しました。
