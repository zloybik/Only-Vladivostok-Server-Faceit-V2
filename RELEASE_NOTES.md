# 🚀 PATHFINDER — WinDivert GeoIP Relay `v2.2.5-beta` (Hotfix)

> **Hotfix: Clear ExitLag Warning (CS2 Only — Never on FACEIT AC) & Updated In-Match Optional Notice**
> **ホットフィックス：ExitLag 競合警告を正確に修正（FACEIT AC ではなく CS2 のみに適用）＆ マッチ中終了は任意である旨を反映**

---

## 📦 Downloads / ダウンロード

| Package | Description | Best For |
|---|---|---|
| **`PathfinderRelay-v2.2.5-beta-exe.zip`** | Standalone Windows `.exe` (`PathfinderRelay.exe` + `WinDivert64.sys` + `GeoLite2-City.mmdb`) | Quick plug-and-play (Admin UAC) |
| **`PathfinderRelay-v2.2.5-beta-source.zip`** | Full open-source Python bundle (`start.bat` + `run_no_exe.ps1`) | **Zero Smart App Control / AV blocks** on fresh Windows 11 |

> 💡 **Already on `v2.2.3-beta+`?** Just click **`Update & Restart`** in the green update banner at the top of the Web UI!

---

# 🇬🇧 What's Fixed in `v2.2.5-beta` (English)

- **Fixed Misleading ExitLag Banner & Hints**:
  - Previously, the yellow ExitLag banner suggested routing FACEIT through ExitLag, which hides real FACEIT server IPs from WinDivert and breaks server blocking.
  - Now, when ExitLag is detected, PATHFINDER clearly warns: **Do NOT route FACEIT / FACEIT AC through ExitLag — apply ExitLag ONLY to CS2 (`cs2.exe`)**.
- **Updated Console Banner & In-Match UI Hints (EN + JA)**:
  - Replaced outdated "must close with Ctrl+C" warnings with the accurate note that **`cs2.exe` is automatically bypassed at `0ms`** (closing during a match is optional).

---

# 🇯🇵 `v2.2.5-beta` 修正内容 (日本語)

- **ExitLag 検出時の警告メッセージを修正**:
  - 旧バージョンの黄色バナーが「FACEIT を ExitLag 経由にする」よう案内してしまい、サーバー遮断が効かなくなる誤解を招いていたため修正しました。
  - ExitLag 起動中は **「FACEIT / FACEIT AC には適用せず、CS2 (`cs2.exe`) のみに適用してください」** と明確に案内します。
- **マッチ中の終了に関する案内を更新（日英）**:
  - `cs2.exe` は自動で `0ms` バイパスされるため、マッチ中の `Ctrl+C` 終了は **任意（必須ではない）** である旨にコンソール・UI 表示を統一しました。
