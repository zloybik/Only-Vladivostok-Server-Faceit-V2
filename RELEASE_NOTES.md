# 🚀 PATHFINDER — WinDivert GeoIP Relay `v2.2.4-beta` (Hotfix)

> **Hotfix: Fixed MaxMind GeoIP Mislabeling of Novosibirsk Subnet `152.89.199.0/24` (Previously Tagged as Moscow)**
> **ホットフィックス：MaxMind GeoIP がノヴォシビルスクのサブネット `152.89.199.0/24` を誤ってモスクワ判定する問題を修正**

---

## 📦 Downloads / ダウンロード

| Package | Description | Best For |
|---|---|---|
| **`PathfinderRelay-v2.2.4-beta-exe.zip`** | Standalone Windows `.exe` (`PathfinderRelay.exe` + `WinDivert64.sys` + `GeoLite2-City.mmdb`) | Quick plug-and-play (Admin UAC) |
| **`PathfinderRelay-v2.2.4-beta-source.zip`** | Full open-source Python bundle (`start.bat` + `run_no_exe.ps1`) | **Zero Smart App Control / AV blocks** on fresh Windows 11 |

> 💡 **Already on `v2.2.3-beta`?** Just click **`Update & Restart`** in the green update banner at the top of the Web UI!

---

# 🇬🇧 What's Fixed in `v2.2.4-beta` (English)

- **Authoritative FACEIT Subnet GeoIP Overrides (`GeoIPResolver._SUBNET_OVERRIDES`)**:
  - MaxMind `GeoLite2-City.mmdb` falsely labeled FACEIT's Novosibirsk `RS-CASTLES` subnet (`152.89.199.0/24`, e.g. `152.89.199.125`) as `Moscow`, causing **~51% packet loss** on Novosibirsk even when **`VDK + NSK`** (`Allow Novosibirsk = ON`) was selected.
  - Added authoritative subnet overrides (applied before `.mmdb` and cache):
    - `152.89.199.0/24` → **`Russia / Novosibirsk`**
    - `146.185.199.0/24` → **`Russia / Novosibirsk`**
    - `5.101.218.0/24` → **`Russia / Vladivostok`**
  - Both **`VDK + NSK`** (clean `0%` loss) and **`VDK Only`** (clean `95%` loss / `Out of bounds`) now match the entire Novosibirsk pool accurately.

---

# 🇯🇵 `v2.2.4-beta` 修正内容 (日本語)

- **FACEIT 公式サブネットの GeoIP 誤判定を修正（優先オーバーライド追加）**:
  - MaxMind `GeoLite2-City.mmdb` がノヴォシビルスクの `RS-CASTLES` 帯域（`152.89.199.0/24`）を誤って `Moscow` と判定していたため、**`VDK + NSK`**（ノヴォシビルスク許可）設定時でも約 51% のパケットロスが発生する不具合を修正しました。
  - `.mmdb` やキャッシュより優先して以下のサブネットを正確に判定します：
    - `152.89.199.0/24` → **`Russia / Novosibirsk`**
    - `146.185.199.0/24` → **`Russia / Novosibirsk`**
    - `5.101.218.0/24` → **`Russia / Vladivostok`**
