<div align="center">
  <img src="pathfinder-upper.png" alt="PATHFINDER" width="96" />
  <h1>PATHFINDER — WinDivert GeoIP Relay v2.1.1-beta</h1>
  <p>
    <strong>Transparent Windows GeoIP server filter, Live FACEIT Radar &amp; Northeast Asia Route Diagnostics (JA / EN Web UI)</strong><br />
    <sub>Prioritize Vladivostok / Novosibirsk at 0 ms, drop or delay unwanted regions, visualize real ISP routes &amp; subsea cables in HD.</sub>
  </p>
  <p>
    <img src="https://img.shields.io/badge/status-BETA%20TEST-f59e0b?style=for-the-badge" alt="Beta Status" />
    <img src="https://img.shields.io/badge/version-v2.1.1--beta-22c55e?style=for-the-badge" alt="Version" />
    <img src="https://img.shields.io/badge/platform-Windows%2010%2F11-3b82f6?style=for-the-badge" alt="Windows" />
    <img src="https://img.shields.io/badge/UI-JA%20%2F%20EN-111111?style=for-the-badge" alt="JA / EN UI" />
  </p>
  <p>
    <a href="#english-guide"><strong>English Guide</strong></a> &nbsp;·&nbsp;
    <a href="#日本語ガイド"><strong>日本語ガイド</strong></a> &nbsp;·&nbsp;
    <a href="https://github.com/zloybik/Only-Vladivostok-Server-Faceit-V2/releases"><strong>Download Releases</strong></a>
  </p>
</div>

---

## Visual Preview — Interactive HD Route Radar & Live FACEIT Map

<p align="center">
  <img src="assets/demo-tokyo-live-faceit.png" alt="PATHFINDER Live FACEIT Radar (Tokyo Demo)" width="880" />
  <br />
  <sub><b>Live FACEIT Radar:</b> Real-time map of FACEIT Anti-Cheat <code>UDP 27015</code> server probes — <b>DROP 100%</b> (red) on unwanted regions while keeping <b>Vladivostok at 0ms</b> (green), with <b>Strict Whitelist</b>, <b>Northeast Asia Cables</b>, and <b>Privacy Mode</b>.</sub>
</p>

<p align="center">
  <img src="assets/demo-tokyo-route-compare.png" alt="PATHFINDER Route Radar Before vs After (Tokyo Demo)" width="880" />
  <br />
  <sub><b>Route Radar (Before vs After):</b> Save your baseline route to visually compare ISP detour routing vs direct subsea / ExitLag routing (with rDNS POP correction, "Why This Server?" Hop Inspector, HD PNG export &amp; 5s WebM clip recording).</sub>
</p>

---

> [!WARNING]
> **BETA TEST NOTICE / ベータテスト中**
> This tool is currently in **public beta (`v2.1.1-beta`)**. If you find any bugs or routing quirks, click **Debug** (or **Issue Bundle** in the Process tab) and open an Issue!
> 本ツールは現在 **ベータテスト中（v2.1.1-beta）** です。不具合や気づいた点があれば **Debug** または **Issue Bundle** からレポートを取得して Issue にてお知らせください。

---

## Choose Your Download / ダウンロード版の選び方

Every GitHub Release includes **two packages** — pick whichever you prefer:

| Package | Best For | Requirements | Antivirus Notes |
|---|---|---|---|
| **`PathfinderRelay-v2.1.1-beta-exe.zip`** | Quick plug-and-play (double-click `PathfinderRelay.exe`) | Windows 10/11 (Admin UAC) | Unsigned `.exe` may trigger SmartScreen / false positives |
| **`PathfinderRelay-v2.1.1-beta-source.zip`** | Transparent open-source run (double-click `start.bat`) | Windows 10/11 + Python 3.9+ | **Zero** `.exe` AV false positives; 100% readable source |

---

## Key Features (`v2.1.1-beta`)

### 🗺️ Interactive HD Radar & Northeast Asia Cartography
- **Dual-Mode HD World Map (`Route Trace` ↔ `Live FACEIT`)**: Switch between interactive GeoIP traceroute visualization (`VVO Main .35`, `VVO Alt .160`, `NSK .199`, or any **`Custom IP`**) and live `UDP 27015` FACEIT AC probe monitoring with heatmap glow, layer filters (`BAN` / `ALLOW` / `PASS`), and **`▶ Replay`** wave animation.
- **Northeast Asia & Trans-Eurasian Cables (`Cables ▾`)**: Individual checkboxes + info cards (`i`) for **24 real official cables** across 3 groups (**Japan, Korea & Far East**, **China, Taiwan & SEA**, **Russia & Trans-Eurasian** — `RJCN`, `HSCS`, `RJK`, `KJCN`, `C2C`, `FNAL`, `NCP`, `TPE`, `EAC/APCN-2`, `APG/TSE-1`, `SJC`, `SJC2`, `ASE`, `ADC`, `JUPITER`, `JGA-North`, `CN-RU`, `Trans-Mongolian`, `TEA`, `TTK Eurasia`, `DREAM`, `Far East FOCL`, etc.) + 15 Cable Landing Stations & **`Focus Asia`** camera button.
- **Pro Map Tools**: 4 map styles (`Dark` / `Satellite` / `Topo` / `Offline Grid`), real-time **`🌗 Day/Night`** solar terminator, **`Rings`** (`25/50/100ms` fiber radius), **`Shift+Click` Fiber Ruler**, **Before/After Baseline Comparison**, **Async rDNS IATA POP Corrector**, **`@Tag` Watermark**, **HD PNG Export**, **`🎥 5s` WebM Clip Recorder**, and **Streamer `🔒 Privacy` Mode**.

### 🛡️ Network Filter, Profiles & Safety
- **DROP 100% / DELAY +1000ms + Strict Whitelist (`VDK / NSK only`)**: Push unwanted regions straight to `OUT_OF_BOUNDS` (`cqs: 0 / 100% loss`) or delay them live without restarting. **Strict Whitelist** auto-blocks any external UDP server outside your allowed cities (always protecting DNS `UDP 53` and `bypass_ips`).
- **FACEIT AC Wave Tracker + ~10m Sync Countdown + Alerts**: Detects live `faceitservice.exe` (`UDP 27015`) waves locally, shows a ~10-minute CQS refresh countdown, and plays optional Web Audio chimes (`🔔`) + native Windows Toast notifications on **`SYNC: READY`**.
- **1-Click Quick Profiles (`VDK Only` / `VDK + NSK` / `Monitor 0ms`)**, **Custom VDK/NSK Profiles**, and **Party Sync Code (`PF2-...`)** to sync settings with friends in 1 click.
- **Make Vladivostok Ping 1ms (Multi-IP / CIDR + Probe Responder — ON by default)**: Built-in user-space UDP DNAT engine (`Delay` tab) supporting multiple target IPs and CIDR subnets (e.g. `5.101.218.31, 5.101.218.35` or `5.101.218.0/24`), per-destination NAT tracking, and selectable **`Probe (0x01->0x02)`** / **`Raw Echo`** local loopback responder with live `Out | In | Probes | RTT` counters.
- **Advanced Engine Controls**: **Auto-Resume after PANIC** (`30/45/60m`), **Auto-Safe (`cs2.exe`)** with exit cooldown, **Ping Floor**, **NSK Soft Delay**, **Jitter/Loss Simulator**, **Dry-Run (Shadow Mode)**, **Optional Configurable Global Hotkeys** (OFF & empty by default, WinAPI `RegisterHotKey`), **WireGuard `/24` & `/22 (agg)` exporter**, **Config Backup/Import**, and **Clear GeoIP Cache**.

### 🩺 Diagnostics, Benchmarks & ISP Tools
- **15-Packet CQS Stress Benchmark (`Bench`) + `800×420` Share Card PNG (`Card`)**: Computes FACEIT-like **CQS Score (0–100 / Grade S–D)**, Min/Avg/P95/Max/Jitter/Loss, Ping Distribution Histogram, and generates a shareable PNG card for X / Discord.
- **Multi-Friend Party Ping Advisor**: 26 regions across Japan, Asia, Russia, CIS & Europe with editable ISP ping overrides and up to 4 friends (5-stack simulation).
- **1-Click `Network Doctor` & Full Diagnostics Suite**: Checks Admin/WinDivert, GeoIP MMDB, DNS, **IPv6 Leak Guard**, **Wi-Fi vs Ethernet**, AC waves, and VVO route — plus **`DNS Race`**, **`MTU 1472`**, **`Bufferbloat`**, **`6-Region Ping Race`**, **`Flush DNS`**, **`Default Routes`**, **`AC Sockets`**, **`Full Audit`**, **Auto ISP/ASN**, **JP ISP Reference**, **JP ISP Ticket Templates (`NURO / NTT / au / SoftBank`)**, **ExitLag Khabarovsk Smart Reminder**, and **Opt-in HTML Health Report**.

### ⚡ Streamer & Pro UX
- **4 UI Themes (`Dark / FACEIT / Cyan / Sakura`)**, **`Mini-HUD` Mode**, **`Ctrl+K` Command Palette**, **Live Console Viewer + Search**, **Live PPS Graph & UDP Port Metadata**, **Transparent OBS Browser Source Overlay (`/obs?theme=dark|orange|cyan|sakura&compact=1`)**, **Local REST API Docs (`/api-docs`)**, **CSV/JSON Export**, **Autostart toggle**, **Hide/Show Console**, **`Auto-DL` Self-Updater**, **`--safe` flag**, and **Live RAM Monitor**.

---

## English Guide

### 🛡️ Is This Safe for FACEIT AC & VAC? (Technical Breakdown)
PATHFINDER operates **purely at the Windows network layer (WFP / WinDivert)** — the exact same OS-level networking layer used by legitimate tools like **ExitLag, GearUP, Wireshark, and Windows Firewall**.

| Anti-Cheat Check | PATHFINDER Behavior |
|---|---|
| **Process Memory (`ReadProcessMemory` / `WriteProcessMemory`)** | **Never touched.** Does not open handles to `cs2.exe`, `faceitclient.exe`, or `FACEITService`. |
| **DLL Injection / API Hooking / Overlay Injection** | **None.** The UI runs in your normal web browser (`127.0.0.1:9090`), never injected into CS2. |
| **Kernel Driver Signing** | Uses only the official **Microsoft-signed `WinDivert64.sys`** (standard WFP callout driver, not an unsigned/custom rootkit driver). |
| **`cs2.exe` Process Isolation** | **100% bypassed (`0 ms`).** Only `faceitservice.exe` / `faceitclient.exe` are in `target_processes`; `cs2.exe` traffic is never touched. |
| **FACEIT AC Auth & Heartbeat (`TCP 443`)** | **100% untouched.** The WinDivert filter is UDP-only and never blocks, delays, or inspects AC authentication. |
| **FACEIT AC Service & Binaries** | **Never tampered with.** Never kills, suspends, patches, or modifies `FACEITService` or any AC drivers/files. |
| **CS2 / Steam / VAC Game Files** | **100% untouched.** Zero edits to game folders, VPKs, configs, or launch options. |
| **Input / Mouse / Keyboard Hooks** | **Zero automation.** No `SendInput`, no recoil scripts, no low-level keyboard/mouse hooks (optional hotkeys are OFF by default and use standard Windows `RegisterHotKey`). |
| **DirectX / Vulkan / Screen Reading** | **None.** Never hooks DX11/DX12/Vulkan or captures game frames/screenshots. |
| **In-Game Match Traffic** | **Zero interference.** Match gameplay packets from `cs2.exe` pass natively at `0 ms` with zero modification. |
| **During Live Matches** | **Optional to close.** Because `cs2.exe` is already bypassed at `0 ms`, closing is not strictly required — though you can still press `Ctrl+C` or enable **Auto-Safe** if you prefer zero background tools in-match. |
| **Secure Boot / HVCI / Test Signing** | **100% compatible.** Does **NOT** ask you to disable Secure Boot, Memory Integrity (HVCI), TPM 2.0, or enable Test Signing Mode — all FACEIT AC security requirements stay fully enabled. |
| **HWID / MAC / Windows Registry** | **Never touched.** Zero spoofing or modification of hardware IDs, MAC addresses, disk serials, or system registry keys. |
| **Standard Windows WFP Architecture** | Uses the exact same **Windows Filtering Platform (WFP)** networking API as Windows Firewall, ExitLag, GearUP, and NetLimiter. |
| **No Competitive / In-Game Advantage** | Only influences **which official FACEIT region** you connect to (just like router geo-filtering or VPN routing) — zero effect on aim, visuals, movement, or match gameplay. |
| **No Remote Code / Hidden Payloads** | Never downloads or executes remote DLLs or hidden binaries; every rule runs locally in plain Python. |
| **Code Transparency** | **100% Open Source (`--noupx`).** No obfuscation or encrypted blobs — audit every line in `relay_server.py` or run directly from Python source (`start.bat`). |

> [!NOTE]
> *As with any third-party network utility, no developer can give a 100% official guarantee on FACEIT's behalf. PATHFINDER is 100% open-source so you can audit every line of `relay_server.py` yourself.*

<details>
<summary><strong>🔍 Click to expand: 105 Technical Reasons Why PATHFINDER Does Not Trigger FACEIT AC / VAC</strong></summary>

#### A. Process & Memory Isolation (1–15)
1. Never calls `OpenProcess` on `cs2.exe`.
2. Never calls `OpenProcess` on `faceitclient.exe` or `faceitservice.exe`.
3. Never calls `ReadProcessMemory` on any game or Anti-Cheat process.
4. Never calls `WriteProcessMemory` on any game or Anti-Cheat process.
5. Never calls `VirtualAllocEx` or `VirtualProtectEx` in any external process.
6. Never scans RAM signatures, offsets, entity lists, or view matrices.
7. Never accesses `client.dll`, `engine2.dll`, `tier0.dll`, or `schemasystem.dll`.
8. Never touches `steam.exe`, `steamservice.exe`, or `gameoverlayrenderer64.dll`.
9. Never attaches a debugger (`DebugActiveProcess` / `NtDebugActiveProcess`).
10. Never suspends or resumes external threads (`SuspendThread` / `ResumeThread`).
11. Never hijacks thread contexts (`GetThreadContext` / `SetThreadContext`).
12. Never reads PEB/TEB structures of other processes.
13. Never dumps process memory or creates minidumps of CS2 or FACEIT AC.
14. Never enumerates or tampers with internal handles of `FACEITService`.
15. Keeps `cs2.exe` completely excluded from `target_processes` (`unmatched_action: "bypass"` -> `0 ms`).

#### B. Zero Injection & Hooking (16–28)
16. Never performs `LoadLibrary` / `CreateRemoteThread` DLL injection.
17. Never uses manual-mapped DLLs or reflective shellcode loaders.
18. Never uses `SetWindowsHookEx` (`WH_KEYBOARD_LL`, `WH_MOUSE_LL`, `WH_CBT`, or `WH_GETMESSAGE`).
19. Never uses `QueueUserAPC` or early-bird APC injection.
20. Never installs IAT (Import Address Table) hooks in any process.
21. Never installs EAT (Export Address Table) or inline/detour/trampoline hooks.
22. Never installs VMT (Virtual Method Table) hooks in CS2 engine interfaces.
23. Never uses `AppInit_DLLs` or IFEO (Image File Execution Options) registry hijacking.
24. Never hijacks DLL search order (no proxy `d3d11.dll`, `dxgi.dll`, or `version.dll`).
25. Never injects an in-game overlay into CS2 (UI runs purely in your normal browser at `127.0.0.1:9090`).
26. Never modifies `convar` values or executes hidden console commands in CS2.
27. Never hooks Winsock (`ws2_32.dll`) inside `cs2.exe` or `faceitservice.exe`.
28. Never spawns child processes inside Steam or CS2 process trees.

#### C. Kernel, Driver & Windows Security Compliance (29–40)
29. Uses only the official **Microsoft EV-signed `WinDivert64.sys`** WFP callout driver.
30. Never loads custom unsigned kernel drivers.
31. Never exploits vulnerable third-party drivers (zero BYOVD / kdmapper techniques).
32. Never requires disabling **Secure Boot**.
33. Never requires disabling **HVCI / Core Isolation (Memory Integrity)**.
34. Never requires disabling **TPM 2.0** or **VBS (Virtualization-Based Security)**.
35. Never requires enabling Windows **Test Signing Mode** (`bcdedit /set testsigning on`).
36. Never requires disabling **Driver Signature Enforcement (DSE)**.
37. Never patches the Windows kernel, `ntoskrnl.exe`, or PatchGuard.
38. Never installs a custom hypervisor, ring-1 rootkit, or EFI/bootkit module.
39. Never disables or excludes itself from Windows Defender / Tamper Protection automatically.
40. Cleanly unloads the `WinDivert` handle and flushes all packets immediately upon exit (`Ctrl+C`).

#### D. FACEIT Anti-Cheat & Service Integrity (41–50)
41. Never stops, restarts, or kills `FACEITService` or `faceit.sys`.
42. Never modifies, patches, or renames any files in `C:\Program Files\FACEIT AC`.
43. Never blocks, delays, or interferes with FACEIT AC authentication (`TCP 443`).
44. Never blocks or delays FACEIT AC heartbeat or update connections.
45. Never intercepts TLS/SSL certificates or performs HTTPS MITM decryption.
46. Never modifies FACEIT AC Windows service permissions or startup configuration.
47. Never hides its own process, window, or driver from FACEIT AC (100% transparent).
48. Never attempts to bypass FACEIT AC hardware/OS integrity checks.
49. Never reads or steals FACEIT JWT tokens, session cookies, or login credentials.
50. Uses the exact same Windows Filtering Platform (WFP) layer as legitimate tools like ExitLag, GearUP, Wireshark, and Windows Firewall.

#### E. CS2, Steam & VAC File Integrity (51–60)
51. Never modifies any `.vpk` game archives or maps in Counter-Strike 2.
52. Never modifies `cs2.exe` or any binaries in `game/bin/win64/`.
53. Never edits your `autoexec.cfg`, `config.cfg`, or Steam `userdata` files.
54. Never alters CS2 Steam launch options (`-insecure`, `-allow_third_party_software`, etc. are NOT needed).
55. Never touches Steam's `GameInfo.gi`, shader cache, or VAC modules.
56. Never interacts with Steamworks API or Valve Anti-Cheat (VAC) processes.
57. Never modifies CS2 demo files, replays, or game state integration (`gamestate_integration_*.cfg`).
58. Never reads CS2 console logs (`console.log`) to extract match info.
59. Never spoofs SteamID, Steam account status, or CS2 trust factor data.
60. Works identically whether CS2 is running or closed (closing in-match is completely optional).

#### F. Zero Gameplay, Visual or Input Automation (61–72)
61. Zero aimbot, silent aim, or aim-assist logic.
62. Zero triggerbot or automated firing logic.
63. Zero recoil control (RCS) or mouse-movement scripting.
64. Zero bunnyhop (bhop), strafe-helper, or movement automation.
65. Zero wallhack, ESP, glow, chams, radar hack, or player-position tracking.
66. Zero skin changer, inventory unlocker, or cosmetic memory edits.
67. Never calls `SendInput`, `mouse_event`, or `keybd_event`.
68. Never hooks DirectX 11, DirectX 12, Vulkan, or DWM to capture game frames.
69. Never performs pixel-bot color scanning or screen-grabbing (`BitBlt` / DXGI Desktop Duplication).
70. Never uses Arduino, KMBox, DMA cards, or spoofed HID USB devices.
71. Optional Global Hotkeys are OFF & empty by default and only use standard Windows `RegisterHotKey` for PANIC/Resume.
72. Grants zero in-game mechanical advantage — only helps select which official FACEIT server region you queue on.

#### G. Network, Routing & Match Traffic Hygiene (73–85)
73. Operates strictly on UDP packets — all TCP traffic (web, Steam, FACEIT auth, Discord) is untouched.
74. Always protects DNS (`UDP 53`) so internet resolution never breaks.
75. Always bypasses private/LAN/loopback subnets (`127.0.0.0/8`, `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`).
76. Never lags browsers, Discord, OBS, YouTube, Spotify, or any non-FACEIT app (`0 ms` bypass).
77. Never manipulates CS2 match server gameplay packets (`cs2.exe` is excluded from filtering).
78. Never performs lag-switching, packet flooding, or DDoS against game servers or players.
79. Never modifies your Windows `hosts` file.
80. Never modifies system-wide Windows DNS servers or proxy settings.
81. Never creates permanent Windows Firewall rules (`netsh advfirewall` is untouched).
82. Never alters Windows routing tables (`route add` is never called).
83. Web UI binds strictly to `127.0.0.1:9090` (never exposed to LAN or the public internet).
84. Optional **Auto-Safe (`cs2.exe`)** can automatically pause filtering whenever CS2 is open.
85. 1-click **PANIC RESET (`0ms`)** instantly flushes all queues and restores 100% raw traffic.

#### H. Hardware, Identity & Privacy Safety (86–95)
86. Never spoofs HWID, motherboard serials, SMBIOS tables, or disk UUIDs.
87. Never spoofs network adapter MAC addresses.
88. Never modifies Windows machine GUIDs or anti-cheat registry keys.
89. Never accesses your webcam, microphone, or clipboard without explicit user action (Copy buttons).
90. Never scans your personal folders, browser profiles, passwords, or Discord tokens.
91. Never sends telemetry, analytics, or crash dumps to any developer server.
92. Never leaves hidden Windows services or background daemons running after exit.
93. Never enables Windows autostart without your explicit manual toggle (OFF by default).
94. Includes **Streamer `🔒 Privacy` Mode** to mask your city, ISP, and first-hop IP on screen and in PNG exports.
95. Works 100% locally offline with MaxMind `GeoLite2-City.mmdb`.

#### I. Open-Source & Build Transparency (96–105)
96. 100% open-source under the MIT License — every line of `relay_server.py`, `ui.html`, and `pc_ctl.py` is public on GitHub.
97. Zero code obfuscation, zero encrypted strings, zero hidden bytecode loaders.
98. Built with PyInstaller `--noupx` (no UPX packing, avoiding common packer heuristics).
99. Includes a pure source package (`PathfinderRelay-*-source.zip` + `start.bat`) so you never even have to run an `.exe`.
100. Includes `build_exe.bat` so anyone can compile `PathfinderRelay.exe` themselves from source and verify the exact output.
101. Never downloads or executes remote DLLs or opaque scripts at runtime.
102. Uses only 3 well-known, audited Python libraries (`pydivert`, `geoip2`, `requests`) — zero obscure dependencies.
103. All configuration is stored in a plain, human-readable `config.json` right next to the app.
104. Clean uninstall: just delete the folder — zero leftover files in `System32` or Windows registry.
105. Built openly for the JP / Far East CS2 community with public Git commit history and verifiable releases.

</details>

### What It Does (and Does NOT Do)
- **What it does**: Uses Windows `WinDivert` (UDP-only filter, keeping FACEIT AC `TCP 443` auth untouched) + an offline MaxMind `GeoLite2-City.mmdb` database (with rate-limited HTTP city fallback + local cache) to **DROP (`100% loss / cqs: 0`, default)** or **DELAY (`+1000 ms`)** UDP ping probes to unwanted server regions for `faceitservice.exe` / `faceitclient.exe`. Always protects DNS (`UDP 53`) and `bypass_ips`.
- **What it does NOT do (Safety & Transparency — 100% Verifiable Open Source)**:
  - Does **NOT** read, write, or scan `cs2.exe` or FACEIT Anti-Cheat memory.
  - Does **NOT** inject DLLs, hook APIs/functions, or attach a debugger to any game or Anti-Cheat process.
  - Does **NOT** stop, kill, restart, patch, or tamper with `FACEITService` or any Anti-Cheat files/drivers.
  - Does **NOT** touch, modify, or replace any Counter-Strike 2 / Steam / VAC game files, configs, or launch options.
  - Does **NOT** affect in-game CS2 match gameplay, aim, hitreg, movement, or server tickrate (designed to be closed or reset via `PANIC 0ms` / `Auto-Safe` once a match is found).
  - Does **NOT** interfere with FACEIT Anti-Cheat authentication (`TCP 443`), HTTPS traffic, or DNS (`UDP 53`).
  - Does **NOT** install low-level keyboard/mouse hooks or keyloggers (optional Global Hotkeys are OFF & empty by default and use standard Windows `RegisterHotKey`).
  - Does **NOT** ask for, read, or access your FACEIT account, browser cookies, JWT tokens, Discord tokens, or Steam credentials.
  - Does **NOT** capture screenshots, monitor your screen, or access your microphone, webcam, or personal files.
  - Does **NOT** send analytics, telemetry, crash dumps, or personal data to any developer server (100% local on `127.0.0.1:9090`).
  - Does **NOT** run hidden background services or persistent daemons after you close it.
  - Does **NOT** enable Windows autostart behind your back (autostart is OFF by default and only toggled manually by you).
  - Does **NOT** modify your Windows `hosts` file, system DNS settings, system proxy, or permanent Windows Firewall rules.
  - Does **NOT** lag browsers, Discord, OBS, YouTube, or other apps (`unmatched_action: "bypass"` -> `0 ms`).
  - Does **NOT** use code obfuscation, encrypted payloads, or UPX packing (`--noupx`; every single line is plain readable Python in `relay_server.py` and `ui.html` — or run `start.bat` directly from source).
  - Does **NOT** open any external/public network ports (the Web UI binds strictly to `127.0.0.1:9090`, unreachable from the internet).
  - Does **NOT** leave `WinDivert` loaded after exit (pressing `Ctrl+C` flushes all packets and cleanly unloads the signed `WinDivert64.sys` driver).

> [!TIP]
> **Closing during a match is optional.** Because `cs2.exe` is automatically bypassed at `0 ms`, you do not have to close PATHFINDER when a match starts — though if you prefer zero background tools while playing, you can press `Ctrl+C`, click `PANIC RESET (0ms)`, enable **Auto-Safe (`cs2.exe`)**, or use an optional **Global Hotkey** in the Process tab.

> [!NOTE]
> **Pings do NOT update instantly on FACEIT!**
> After changing region rules, restart FACEIT AC once and **wait 5–10 minutes** (watch the built-in **AC Wave Tracker & Sync Countdown**) before refreshing the server list.

> [!TIP]
> **Vladivostok ping ~200 ms?**
> Click **`Trace`** in the VVO status bar to open the **HD Route Radar** and see which country/hop is detouring your traffic. Either route **FACEIT** through **ExitLag** (`RU Khabarovsk` / `RU Vladivostok`) or copy a ready-made **ISP Ticket** in the Live tab.

### Quick Start
1. **EXE version (`PathfinderRelay-v2.1.1-beta-exe.zip`)**:
   - Extract the zip and run **`PathfinderRelay.exe`** (accept Administrator UAC).
   - The **PATHFINDER Web UI** opens automatically at `http://127.0.0.1:9090/`.
2. **Source / `start.bat` version (`PathfinderRelay-v2.1.1-beta-source.zip`)**:
   - Extract the zip and double-click **`start.bat`**.
   - It automatically requests Admin UAC, installs `pydivert`, `geoip2`, `requests`, downloads `GeoLite2-City.mmdb` if missing, and opens the Web UI.

### CLI, OBS & Local API
- **OBS Overlay**: Add a Browser Source pointing to `http://127.0.0.1:9090/obs?theme=dark` (`420×90`).
- **Local API Docs**: Open `http://127.0.0.1:9090/api-docs`.
- **CLI Control (`pc_ctl.py`)**:
```powershell
python pc_ctl.py status
python pc_ctl.py on --delay 1000
python pc_ctl.py off
python pc_ctl.py rules delayed_cities "Novosibirsk" --mode remove --save
python pc_ctl.py panic
```

### Building Locally
- Run **`build_exe.bat`** to build a clean `--onedir --noupx --uac-admin` package (`dist\PathfinderRelay\PathfinderRelay.exe`).
- Run **`release.bat`** to package both `-exe.zip` and `-source.zip` into `release_out/`.

---

## 日本語ガイド

<p align="center">
  <img src="assets/demo-tokyo-live-faceit-ja.png" alt="PATHFINDER ライブ FACEIT 監視レーダー（東京デモ）" width="880" />
  <br />
  <sub><b>ライブ FACEIT 監視レーダー:</b> FACEIT アンチチート（<code>UDP 27015</code>）の測定波を世界地図へリアルタイム描画。不要リージョンを <b>DROP 100%</b>（赤）で遮断しつつ、<b>ウラジオストクを 0ms 許可</b>（緑）で最優先化します。</sub>
</p>

<p align="center">
  <img src="assets/demo-tokyo-route-compare-ja.png" alt="PATHFINDER ルート比較レーダー（東京デモ）" width="880" />
  <br />
  <sub><b>ルート比較レーダー（改善前 vs 改善後）:</b> ベースライン保存機能で、ISP の迂回ルート（破線）と直通海底ケーブル / ExitLag 適用後のルートを同じ地図上で比較できます（rDNS自動補正・ホップ解説パネル・高画質PNG保存・5秒WebM録画対応）。</sub>
</p>

### 🛡️ FACEIT アンチチート・VAC に対する安全性について（技術的な仕組み）
PATHFINDER は **ExitLag・GearUP・Wireshark・Windows ファイアウォールと同じ Windows 標準のネットワーク層（WFP / WinDivert）** のみで動作します。ゲーム本体やアンチチート本体には一切触れません。

| アンチチートが監視する項目 | PATHFINDER の挙動 |
|---|---|
| **プロセスメモリ読取・書換** | **一切なし。** `cs2.exe` / `faceitclient.exe` / `FACEITService` のメモリやハンドルを開きません。 |
| **DLL インジェクト / フック / 画面オーバーレイ注入** | **一切なし。** UI は通常のブラウザ（`127.0.0.1:9090`）で動作し、CS2 には注入されません。 |
| **カーネルドライバーの署名** | **Microsoft 署名済みの公式 `WinDivert64.sys`** のみ使用（未署名・独自ドライバー不使用）。 |
| **`cs2.exe` プロセスの完全分離** | **完全バイパス（`0ms`）。** 対象は `faceitservice.exe` / `faceitclient.exe` のみで、`cs2.exe` の通信には一切干渉しません。 |
| **FACEIT AC 認証・ハートビート（`TCP 443`）** | **完全に無干渉。** UDP のみを対象とし、AC の認証・維持通信は一切止めません。 |
| **FACEIT AC サービス・ファイル** | **一切改ざんなし。** `FACEITService` や AC ドライバーの停止・パッチ・変更を行いません。 |
| **CS2 / Steam / VAC ゲームファイル** | **完全に無変更。** ゲームフォルダ・VPK・コンフィグ・起動オプションには一切触れません。 |
| **マウス／キーボード入力・マクロ** | **一切なし。** `SendInput`・リコイル制御・低レベルフック不使用（オプションのホットキーはデフォルトOFF・標準 `RegisterHotKey` のみ）。 |
| **DirectX / Vulkan / 画面読み取り** | **一切なし。** 描画フックやゲーム画面のキャプチャを行いません。 |
| **試合中のゲーム通信** | **一切無干渉。** `cs2.exe` の試合パケットは一切変更されず `0ms` のまま通過します。 |
| **試合中の終了について** | **終了は任意（必須ではありません）。** `cs2.exe` は自動で `0ms` バイパスされるため起動したままでも問題ありませんが、気になる場合は `Ctrl+C` や **Auto-Safe** で一時停止できます。 |
| **Secure Boot / HVCI / テスト署名** | **完全対応。** Secure Boot・コア分離（HVCI）・TPM 2.0 の無効化やテスト署名モードは**一切不要**。FACEIT AC のセキュリティ要件をすべて有効なまま動作します。 |
| **HWID / MAC / レジストリ** | **一切無変更。** ハードウェアID・MACアドレス・ディスクシリアル・レジストリの偽装や変更は一切行いません。 |
| **Windows 標準 WFP 方式** | Windows ファイアウォール・ExitLag・GearUP・NetLimiter と同じ **Windows Filtering Platform (WFP)** を使用しており、FACEIT AC ドライバーと競合しません。 |
| **試合の公平性への影響** | ルーターの地域フィルターや VPN 経路選択と同様、**公式 FACEIT サーバーの接続地域選定のみ**に作用し、エイム・視界・挙動などのゲームプレイには一切影響しません。 |
| **外部コード実行なし** | リモートからの DLL 取得や隠しバイナリ実行は一切なく、すべての処理がローカルの Python コード内で完結します。 |
| **コードの透明性** | **100% オープンソース（`--noupx`）。** 難読化・暗号化なし。`relay_server.py` の全行を確認でき、ソース版（`start.bat`）からの直接実行も可能です。 |

> [!NOTE]
> *すべてのサードパーティ製ネットワークツールと同様、FACEIT 公式による 100% の保証はありませんが、本ツールは完全オープンソースのため `relay_server.py` の全コードを誰でも確認できます。*

<details>
<summary><strong>🔍 クリックして展開: FACEIT AC / VAC に引っかからない 105 の技術的理由</strong></summary>

#### A. プロセス・メモリの完全分離 (1–15)
1. `cs2.exe` に対して `OpenProcess` を一切呼び出しません。
2. `faceitclient.exe` / `faceitservice.exe` に対しても `OpenProcess` を一切呼び出しません。
3. ゲームやアンチチートに対する `ReadProcessMemory` を一切行いません。
4. ゲームやアンチチートに対する `WriteProcessMemory` を一切行いません。
5. 外部プロセスへの `VirtualAllocEx` / `VirtualProtectEx` を一切行いません。
6. RAM シグネチャ、オフセット、エンティティリスト、ビュー行列のスキャンを一切行いません。
7. `client.dll` / `engine2.dll` / `tier0.dll` / `schemasystem.dll` に一切アクセスしません。
8. `steam.exe` / `steamservice.exe` / `gameoverlayrenderer64.dll` に一切触れません。
9. デバッガ接続（`DebugActiveProcess` 等）を一切行いません。
10. 外部スレッドの停止・再開（`SuspendThread` / `ResumeThread`）を一切行いません。
11. スレッドコンテキストの取得・改ざん（`GetThreadContext` / `SetThreadContext`）を一切行いません。
12. 他プロセスの PEB / TEB 構造体を読み取りません。
13. CS2 や FACEIT AC のメモリダンプ／ミニダンプを一切作成しません。
14. `FACEITService` の内部ハンドルを列挙・操作しません。
15. `cs2.exe` は `target_processes` から完全に除外されており、常に `0ms` バイパスされます。

#### B. インジェクト・フック完全不使用 (16–28)
16. `LoadLibrary` / `CreateRemoteThread` による DLL インジェクトを一切行いません。
17. マニュアルマップ DLL やシェルコードローダーを一切使用しません。
18. `SetWindowsHookEx`（`WH_KEYBOARD_LL` / `WH_MOUSE_LL` / `WH_CBT` 等）を一切使用しません。
19. `QueueUserAPC` などの APC インジェクションを一切行いません。
20. IAT（インポートアドレステーブル）フックを一切行いません。
21. EAT フック・インラインフック・トランポリンフックを一切行いません。
22. CS2 エンジン内部の VMT フックを一切行いません。
23. `AppInit_DLLs` や IFEO レジストリ乗っ取りを一切行いません。
24. プロキシ DLL（`d3d11.dll` / `dxgi.dll` / `version.dll` 等）を一切配置しません。
25. CS2 画面へのオーバーレイ注入を行いません（UI は通常ブラウザの `127.0.0.1:9090` のみ）。
26. CS2 の `convar` 改ざんや隠しコンソールコマンド実行を行いません。
27. `cs2.exe` や `faceitservice.exe` 内の Winsock（`ws2_32.dll`）をフックしません。
28. Steam や CS2 のプロセスツリー配下に子プロセスを生成しません。

#### C. カーネル・ドライバー・Windows セキュリティ要件への完全準拠 (29–40)
29. **Microsoft EV 署名済みの公式 `WinDivert64.sys`**（WFP コールアウトドライバー）のみ使用します。
30. 未署名の独自カーネルドライバーを一切ロードしません。
31. 脆弱ドライバー悪用（BYOVD / kdmapper 等）を一切行いません。
32. **Secure Boot** の無効化を一切要求しません。
33. **HVCI / コア分離（メモリ整合性）** の無効化を一切要求しません。
34. **TPM 2.0** や **VBS** の無効化を一切要求しません。
35. Windows **テスト署名モード**（`bcdedit /set testsigning on`）を一切要求しません。
36. ドライバー署名強制（DSE）の解除を一切要求しません。
37. Windows カーネル（`ntoskrnl.exe`）や PatchGuard へのパッチを一切行いません。
38. ハイパーバイザー・リング-1・EFI ブートキットを一切使用しません。
39. Windows Defender や改ざん防止を勝手に無効化・除外登録しません。
40. 終了時（`Ctrl+C`）に即座にパケットを解放し、`WinDivert` ハンドルを安全にアンロードします。

#### D. FACEIT AC・サービス整合性の維持 (41–50)
41. `FACEITService` や `faceit.sys` を停止・再起動・強制終了しません。
42. `C:\Program Files\FACEIT AC` 配下のファイルを一切変更・改ざんしません。
43. FACEIT AC の認証通信（`TCP 443`）を一切ブロック・遅延しません。
44. FACEIT AC のハートビートやアップデート通信を一切妨害しません。
45. TLS/SSL 証明書の差し替えや HTTPS MITM 復号を一切行いません。
46. FACEIT AC サービスの権限や起動設定を一切変更しません。
47. 自プロセス・ウィンドウ・ドライバーを FACEIT AC から隠蔽しません（100%透明動作）。
48. FACEIT AC のハードウェア・OS 整合性チェックの回避を一切試みません。
49. FACEIT の JWT トークン・Cookie・ログイン情報を一切読み取りません。
50. ExitLag・GearUP・Wireshark・Windows ファイアウォールと同一の Windows 標準 WFP 層のみで動作します。

#### E. CS2・Steam・VAC ファイルの完全無変更 (51–60)
51. CS2 の `.vpk` ファイルやマップデータを一切改ざんしません。
52. `cs2.exe` や `game/bin/win64/` 内のバイナリを一切変更しません。
53. `autoexec.cfg` / `config.cfg` / Steam `userdata` を一切編集しません。
54. CS2 の起動オプション（`-insecure` / `-allow_third_party_software` 等）の変更は一切不要です。
55. `GameInfo.gi`・シェーダーキャッシュ・VAC モジュールに一切触れません。
56. Steamworks API や VAC プロセスと一切やり取りしません。
57. CS2 デモファイルや `gamestate_integration_*.cfg` に一切触れません。
58. `console.log` を監視して試合情報を抜くような処理を行いません。
59. SteamID・アカウント状態・トラストファクター関連データを偽装しません。
60. CS2 起動中・終了中のどちらでも同一に動作します（試合中の終了は任意です）。

#### F. ゲームプレイ・映像・入力の自動化ゼロ (61–72)
61. エイムボット・サイレントエイム・エイムアシスト機能を一切含みません。
62. トリガーボット・自動射撃機能を一切含みません。
63. リコイル制御（RCS）やマウス移動スクリプトを一切含みません。
64. バニーホップ（bhop）・ストレイフ補助などの移動自動化を一切含みません。
65. ウォールハック・ESP・グロー・チャム・レーダーハックを一切含みません。
66. スキンチェンジャーやインベントリ改ざん機能を一切含みません。
67. `SendInput`・`mouse_event`・`keybd_event` を一切呼び出しません。
68. DirectX 11 / 12・Vulkan・DWM をフックしてゲーム画面を取得しません。
69. ピクセルボットの色判定や画面キャプチャ（`BitBlt` / DXGI）を行いません。
70. Arduino・KMBox・DMA カード・偽装 HID デバイスを一切使用しません。
71. オプションのグローバルホットキーはデフォルト OFF・未設定で、標準 `RegisterHotKey` のみ使用します。
72. 試合中の操作や撃ち合いに一切有利を与えず、公式 FACEIT サーバーの接続地域選定のみに作用します。

#### G. ネットワーク・試合通信の健全性 (73–85)
73. 対象は UDP のみで、すべての TCP 通信（Web・Steam・FACEIT 認証・Discord）は無干渉です。
74. DNS（`UDP 53`）を常に保護し、名前解決を壊しません。
75. プライベート・LAN・ループバック（`127.0.0.0/8`, `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`）を常にバイパスします。
76. ブラウザ・Discord・OBS・YouTube・Spotify など無関係なアプリは常に `0ms` です。
77. `cs2.exe` の試合サーバー通信パケットを一切操作しません。
78. ラグスイッチ・パケットフラッド・サーバー攻撃の機能を一切含みません。
79. Windows の `hosts` ファイルを一切書き換えません。
80. システム全体の DNS 設定やプロキシ設定を一切変更しません。
81. Windows ファイアウォールに恒久的なルール（`netsh advfirewall`）を追加しません。
82. Windows のルーティングテーブル（`route add`）を一切書き換えません。
83. Web UI は `127.0.0.1:9090` 専用で、LAN やインターネットには公開されません。
84. オプションの **Auto-Safe（`cs2.exe`）** を使えば CS2 起動中に自動一時停止できます。
85. **PANIC RESET（`0ms`）** でいつでも1クリック即座に全通信を完全スルーに戻せます。

#### H. ハードウェア・プライバシー・OS の清潔さ (86–95)
86. HWID・マザーボードシリアル・SMBIOS・ディスク UUID を一切偽装しません。
87. ネットワークアダプタの MAC アドレスを一切変更しません。
88. Windows の MachineGuid やアンチチート関連レジストリを一切編集しません。
89. Web カメラ・マイク・クリップボードへ無断アクセスしません（Copy ボタン操作時のみ）。
90. 個人フォルダ・ブラウザプロファイル・パスワード・Discord トークンを読み取りません。
91. 開発者サーバーへのテレメトリ・解析データ・クラッシュログ送信を一切行いません。
92. 終了後に裏で動き続ける隠し Windows サービスや常駐デーモンを一切残しません。
93. ユーザーの許可なく Windows 自動起動へ登録しません（デフォルト OFF）。
94. 配信者向け **`🔒 Privacy` モード** で都市名・ISP・初段IPを画面やPNG出力から隠せます。
95. MaxMind `GeoLite2-City.mmdb` によりオフライン完結で高速判定します。

#### I. オープンソース・ビルドの透明性 (96–105)
96. MIT ライセンスの 100% オープンソースで、`relay_server.py` / `ui.html` / `pc_ctl.py` の全行を GitHub 上で公開しています。
97. コードの難読化・文字列暗号化・隠しバイトコードローダーを一切使用していません。
98. PyInstaller `--noupx` でビルドしており、不要なパッカー圧縮による誤検知を避けています。
99. 純粋なソース版（`PathfinderRelay-*-source.zip` + `start.bat`）も配布しており、`.exe` を使わずに実行できます。
100. `build_exe.bat` を同梱しているため、誰でも自分の手でソースから `PathfinderRelay.exe` をビルドして検証できます。
101. 実行時に外部から未知の DLL やスクリプトをダウンロード実行しません。
102. 依存ライブラリは実績ある 3 つのみ（`pydivert`, `geoip2`, `requests`）。
103. 全設定は平文で読める `config.json` に保存されます。
104. アンインストールはフォルダを消すだけ — `System32` やレジストリにゴミを残しません。
105. 日本・極東の CS2 コミュニティ向けに公開 Git 履歴と検証可能なリリースで開発されています。

</details>

### PATHFINDER とは？
ブラウザ拡張機能では制御できなくなった FACEIT アンチチートのサーバー測定通信（`faceitservice.exe` / `faceitclient.exe`）を対象に、Windows の `WinDivert` とオフライン GeoIP データベース（`GeoLite2-City.mmdb`）を使って、**不要な地域のサーバーだけを DROP（100%ロス）または +1000ms 遅延させる**ローカルツールです。

- **行うこと**: 対象プロセスの UDP 通信先 IP の地域を判別し、BAN 設定した地域だけをブロック/遅延します。ウラジオストク（優先 0ms）・ノボシビルスク（切替可）やブラウザ・Discord などの無関係なアプリは常に **0ms** のままです。
- **行わないこと（安全性・透明性 — 100%確認可能なオープンソース）**:
  - `cs2.exe` や FACEIT アンチチートのメモリ読取・書換・スキャンは**一切行いません**。
  - DLL インジェクト、API フック、ゲーム／アンチチートプロセスへのアタッチ・デバッグ接続は**一切行いません**。
  - `FACEITService` やアンチチート本体・ドライバーの停止・再起動・パッチ・改ざんは**一切行いません**。
  - Counter-Strike 2 / Steam / VAC のゲームファイル・設定ファイル・起動オプションの書き換えは**一切行いません**。
  - 試合中のゲームプレイ（エイム・当たり判定・挙動など）には**一切関与しません**（マッチ発見後は終了または `PANIC 0ms` / `Auto-Safe` で即解除）。
  - FACEIT アンチチートの認証通信（`TCP 443`）、HTTPS 通信、DNS（`UDP 53`）には**一切干渉しません**。
  - 低レベルキーボード／マウスフックやキーロガーは**一切組み込んでいません**（オプションのグローバルホットキーはデフォルト OFF・未設定で、Windows 標準の `RegisterHotKey` のみ使用）。
  - FACEIT アカウント・ブラウザ Cookie・JWT トークン・Discord トークン・Steam 認証情報の入力や取得は**一切行いません**。
  - 画面の監視・スクリーンショット取得・マイク／カメラ・個人ファイルへのアクセスは**一切行いません**。
  - 開発者サーバーへのテレメトリ送信・クラッシュログ送信・個人情報収集は**一切行いません**（`127.0.0.1:9090` 上で100%ローカル動作）。
  - 終了後に裏で動き続ける隠しサービスや常駐プロセスは**一切残しません**。
  - ユーザーに無断で Windows スタートアップへ登録することは**一切ありません**（自動起動はデフォルト OFF、手動切替のみ）。
  - Windows の `hosts` ファイル・DNS 設定・プロキシ設定・ファイアウォール設定を恒久的に書き換えることは**一切ありません**。
  - ブラウザ・Discord・OBS・YouTube など無関係なアプリには**一切遅延をかけません**（常に `0ms` バイパス）。
  - コードの難読化・暗号化ペイロード・UPX 圧縮は**一切使用していません**（`--noupx`、`relay_server.py` と `ui.html` の全行をそのまま確認可能。不安な場合はソース版 `start.bat` から直接実行できます）。
  - 外部・インターネット側へポートを公開することは**一切ありません**（Web UI は `127.0.0.1:9090` のローカル専用）。
  - 終了後にドライバーを残すことは**ありません**（`Ctrl+C` で即座にパケットを解放し、署名済み `WinDivert64.sys` を安全にアンロードします）。

### 主な機能（`v2.1.1-beta`）
- **Make Vladivostok Ping 1ms（複数IP / CIDR・プローブ応答モード対応・デフォルトON）**: Delayタブから複数IPやCIDR（例：`5.101.218.31, 5.101.218.35` / `5.101.218.0/24`）を指定でき、宛先ごとのNAT管理と **`Probe (0x01->0x02)`** / **`Raw Echo`** 切替、`Out | In | Probes | RTT` 統計に対応。
- **厳格ホワイトリスト（VDK / NSK のみ）＆ 1クリックプロファイル / `PF2` 同期コード**: 許可都市以外の全 UDP を自動遮断。`VDK Only` / `VDK + NSK` / `Monitor 0ms` をワンクリック切替でき、フレンドと同期コードで設定を揃えることも可能です。
- **FACEIT AC 検出＆反映カウントダウン + 音声／Windows 通知**: `faceitservice.exe` の測定波（UDP 27015）を自動検知し、反映目安（約10分）と `SYNC: READY` 通知を表示します。
- **フルスクリーン HD レーダー ＆ 主要24本の海底・陸上光ケーブル表示**: `Route Trace` と `Live FACEIT` を切替可能。日本・韓国・中国・台湾・SEA・モンゴル・ロシア〜欧州を結ぶ主要24ケーブル（`RJCN` / `HSCS` / `RJK` / `KJCN` / `SJC2` / `ASE` / `ADC` / `TEA` / `TTK Eurasia` 等）の3グループ個別表示、15カ所の CLS、`Focus Asia`、昼夜ライン、配信者向け **`🔒 Privacy`** モードを搭載。
- **15パケット CQS ストレステスト（`Bench`）＆ `Share Card PNG`（`Card`）**: VVO / NSK の CQS スコア（S〜D）を計測し、X / Discord 共有用の `800×420` カード画像を1クリック生成。
- **充実の回線診断 ＆ 日本ISPサポート**: `Network Doctor`（IPv6・Wi-Fi 検出含む）、`DNS Race`、`MTU 1472`、`Bufferbloat`、`6リージョン比較`、最大5人対応の **パーティPing診断**、主要日本ISP（NURO光 / NTT / auひかり / SoftBank光）向け問い合わせテンプレート、ExitLag ハバロフスク経路リマインダーを搭載。
- **配信者・上級者向け機能**: 4種のUIテーマ、`Mini-HUD`、`Ctrl+K` コマンドパレット、透明 **OBS オーバーレイ (`/obs`)**、オプションのグローバルホットキー（デフォルトOFF）。

> [!TIP]
> **マッチ中の終了は任意（必須ではありません）。** `cs2.exe` の通信は自動で `0ms` バイパスされるため、起動したままでも試合に影響しません。気になる場合は `Ctrl+C`、`緊急リセット (PANIC 0ms)`、プロセスタブの **Auto-Safe (`cs2.exe`)**、またはオプションのグローバルホットキーで一時停止できます。

> [!NOTE]
> **FACEIT 上の Ping 表示はすぐには更新されません！**
> ルールを変更した後はアンチチートを1回再起動し、上部の **FACEIT AC 検出済み** 表示と **反映カウントダウン（5〜10分）** を待ってからページを更新してください。

### クイックスタート
1. **EXE 版（`PathfinderRelay-v2.1.1-beta-exe.zip`）**:
   - 解凍して **`PathfinderRelay.exe`** を実行します（管理者権限の確認で「はい」）。
   - 自動的にブラウザで **PATHFINDER Web UI**（`http://127.0.0.1:9090/`）が開きます。
2. **`start.bat`（ソース）版（`PathfinderRelay-v2.1.1-beta-source.zip`）**:
   - Python 3.9+ が入っていれば **`start.bat`** をダブルクリックするだけです（管理者権限取得・パッケージ導入・`GeoLite2-City.mmdb` 取得・UI 起動まで自動）。

---

## 📜 ライセンス (License)

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

*Disclaimer: This project is an independent community enhancement tool for CS2 players in Japan and the Far East, and is not officially affiliated with or endorsed by FACEIT. Use at your own risk.*
