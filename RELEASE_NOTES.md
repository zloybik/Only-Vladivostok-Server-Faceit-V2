# 🚀 PATHFINDER — WinDivert GeoIP Relay `v2.1.1-beta`

> **Local UDP Redirect (Multi-IP & CIDR) + Protocol-Aware Probe Responder**
> **ローカルUDPリダイレクト（複数IP・CIDR対応）＋ プローブ応答モード搭載**

---

## 📦 Downloads / ダウンロード

| Package | Description | Best For |
|---|---|---|
| **`PathfinderRelay-v2.1.1-beta-exe.zip`** | Standalone Windows `.exe` (`PathfinderRelay.exe` + `WinDivert64.sys` + `GeoLite2-City.mmdb`) | Quick plug-and-play (Admin UAC) |
| **`PathfinderRelay-v2.1.1-beta-source.zip`** | Full open-source Python bundle (`start.bat` auto-setup) | Zero AV false positives; 100% readable code |

---

# 🇬🇧 Changelog — `v2.1.1-beta` (English)

## ✨ What's New
- **Local UDP Redirect (`LocalUdpRedirector`)**: User-space UDP NAT/DNAT engine inside `relay_server.py` that redirects matching outbound UDP probes to a local loopback responder (`127.0.0.1:<port>`) and injects replies back inbound with recalculated IPv4/UDP checksums and original source IP/port (`<1ms` RTT, zero loopback recursion).
- **Multi-IP & CIDR Subnet Support**: Configure multiple target IPs and/or CIDR ranges (e.g. `5.101.218.31, 5.101.218.35` or `5.101.218.0/24`) in both `config.json` (`target_ips`) and the Web UI, with per-destination NAT tracking so concurrent probes across pool nodes never collide.
- **Protocol-Aware Probe Responder (`probe` / `echo`)**:
  - **`Probe (0x01->0x02)` (default)**: Responds to 32-byte `0xf0 0x01 0x01 0x20` UDP probes by flipping the message type byte (`0x01` → `0x02`) while preserving session ID, sequence number, and microsecond timestamp verbatim (with automatic echo fallback for custom test packets).
  - **`Raw Echo`**: Plain UDP echo mode for general loopback testing.
- **Web UI Controls (Delay Tab)**: Added **Make Vladivostok Ping 1ms** card with multi-line IP/CIDR editor, local port input, mode selector (`Probe` / `Raw Echo`), live toggle, and real-time `Out | In | Probes | RTT` counters.
- **Ready Out of the Box**: Enabled by default (`enabled: true`, `local_port: 27999`, `target_ports: [27015]`, `target_ips: ["5.101.218.31", "5.101.218.35"]`) with zero debug console spam.

---

# 🇯🇵 変更履歴 — `v2.1.1-beta` (日本語)

## ✨ 新機能・改善点
- **ローカルUDPリダイレクト (`LocalUdpRedirector`)**: 対象IP宛の送信UDPプローブをローカルのループバック応答リスナー (`127.0.0.1:<port>`) へDNAT転送し、元の送信元IP/ポートと再計算済みチェックサムで即座にインバウンド返送（`<1ms` RTT・ループバック再帰なし）。
- **複数IP・CIDRサブネット対応**: `config.json` (`target_ips`) および Web UI から複数のIPやCIDR（例：`5.101.218.31, 5.101.218.35` / `5.101.218.0/24`）を指定可能。宛先ごとのNAT管理により、プール内ノードが切り替わっても競合しません。
- **プローブ応答モード (`Probe` / `Raw Echo`)**:
  - **`Probe (0x01->0x02)`（デフォルト）**: 32バイトのプローブパケット（`0xf0 0x01 0x01 0x20`）に対して、セッションID・シーケンス番号・タイムスタンプを保持したままタイプバイトのみ `0x01` → `0x02` に変換して応答（任意パケットは自動でEchoフォールバック）。
  - **`Raw Echo`**: 汎用テスト用の単純エコー応答モード。
- **Web UI カード追加（Delayタブ）**: **Make Vladivostok Ping 1ms** カードを追加。複数IP/CIDR入力欄、ローカルポート設定、応答モード切替、`Out | In | Probes | RTT` リアルタイム統計に対応。
- **初期設定で即動作**: デフォルトON（`enabled: true`、`local_port: 27999`、`target_ports: [27015]`）、余計なデバッグ出力なし。
