#!/usr/bin/env python3
"""
Local Windows controller for relay_server.py (WinDivert + GeoIP interceptor).
Supports status, on, off, delay, push, live rule edits, and instant 0 ms panic reset.
Uses only the Python 3 standard library.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from typing import Any, Dict, Optional


def load_token_from_config(config_path: str) -> str:
    if not os.path.isfile(config_path):
        return ""
    try:
        with open(config_path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        return str(data.get("control", {}).get("auth_token", ""))
    except (OSError, ValueError):
        return ""


def api_request(
    base_url: str,
    token: str,
    method: str,
    path: str,
    payload: Optional[Dict[str, Any]] = None,
    timeout: float = 5.0,
) -> Dict[str, Any]:
    url = base_url.rstrip("/") + path
    body_bytes: Optional[bytes] = None
    headers = {"Authorization": f"Bearer {token}"}
    if payload is not None:
        body_bytes = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"

    req = urllib.request.Request(url, data=body_bytes, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")
        print(f"HTTP {exc.code}: {err_body}", file=sys.stderr)
        sys.exit(1)
    except urllib.error.URLError as exc:
        print(f"Connection failed ({url}): {exc.reason}", file=sys.stderr)
        sys.exit(1)


def print_status(resp: Dict[str, Any]) -> None:
    st = resp.get("status", resp)
    delayed = st.get("delayed_rules", {})
    vp = st.get("visual_ping", {})
    pf = st.get("process_filter", {})
    mmdb_info = (
        f"loaded (nodes={st.get('mmdb_node_count', 0)}, built={st.get('mmdb_build_date', 'unknown')})"
        if st.get("mmdb_loaded")
        else "not loaded (HTTP fallback)"
    )
    vp_override = vp.get("display_ping_override_ms")
    vp_summary = (
        f"enabled={vp.get('enabled', False)} "
        f"offset={vp.get('visual_ping_offset_ms', 0):+d}ms "
        f"override={f'{vp_override}ms' if vp_override is not None else 'none'} "
        f"min={vp.get('min_display_ping_ms', 1)}ms (display-only)"
    )
    pf_targets = ", ".join(pf.get("target_processes", [])) or "(none)"
    pf_summary = (
        f"enabled={pf.get('enabled', False)} "
        f"unmatched={pf.get('unmatched_action', 'bypass')} "
        f"match_icmp={pf.get('match_icmp', False)} | targets=[{pf_targets}]"
    )
    print(
        f"Global Enabled    : {st.get('global_enabled')} (ban_mode={st.get('ban_mode', 'delay')})\n"
        f"Real Extra Delay  : +{st.get('extra_delay_ms')} ms ({st.get('delay_direction')})\n"
        f"Process Filter    : {pf_summary}\n"
        f"Socket Mapper     : backend={st.get('socket_mapper_backend', 'unknown')} tcp_ports={st.get('cached_tcp_sockets', 0)} udp_ports={st.get('cached_udp_sockets', 0)}\n"
        f"Visual Ping       : {vp_summary}\n"
        f"GeoIP Mode        : {st.get('geoip_mode', 'unknown')} | MMDB: {mmdb_info}\n"
        f"GeoIP Cache       : total={st.get('cached_ips', 0)} (pos={st.get('cache_positive', 0)}, neg={st.get('cache_negative', 0)}) | mmdb_hits={st.get('mmdb_hits', 0)} partial_city_misses={st.get('mmdb_partial_city_misses', 0)} mmdb_misses={st.get('mmdb_misses', 0)} http_enriched={st.get('http_city_enriched', 0)} http_hits={st.get('http_hits', 0)} 429s={st.get('http_rate_limited', 0)}\n"
        f"Seen External IPs : {st.get('seen_external_ips', 0)} | Discovered Regions: {len(st.get('discovered_regions', {}))}\n"
        f"Packets           : total={st.get('packets_total', 0)} delayed={st.get('packets_delayed', 0)} dropped={st.get('packets_dropped', 0)} bypassed_proc={st.get('packets_bypassed_process', 0)} held={st.get('held_packets', 0)}\n"
        f"Bypass Cities     : {', '.join(st.get('bypass_cities', [])) or '(none)'}\n"
        f"Bypass IPs        : {len(st.get('bypass_ips', []))} entries\n"
        f"Delayed Countries : {', '.join(delayed.get('countries', [])) or '(none)'}\n"
        f"Delayed Cities    : {', '.join(delayed.get('cities', [])) or '(none)'}\n"
        f"Delayed IPs       : {', '.join(delayed.get('ips', [])) or '(none)'}"
    )
    peers = st.get("telemetry_peers", [])
    if peers:
        print("-" * 88)
        print(f"{'IP':<16} {'LOCATION':<28} {'REAL DELAY':<12} {'MEASURED RTT':<14} {'DISPLAY PING'}")
        print("-" * 88)
        for p in peers:
            m_val = p.get("measured_rtt_ms")
            d_val = p.get("display_ping_ms")
            m_str = f"{m_val:.1f} ms" if m_val is not None else "pending"
            d_str = f"{d_val:.1f} ms" if d_val is not None else "pending"
            r_str = f"+{p.get('real_delay_ms', 0)} ms"
            loc = str(p.get("location", "Unknown"))[:27]
            print(f"{p.get('ip', ''):<16} {loc:<28} {r_str:<12} {m_str:<14} {d_str}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Local controller for WinDivert GeoIP relay_server.py"
    )
    parser.add_argument(
        "--url",
        default=os.environ.get("RELAY_CTL_URL", "http://127.0.0.1:9090"),
        help="Control API base URL (default: http://127.0.0.1:9090)",
    )
    parser.add_argument(
        "--token",
        default=os.environ.get("RELAY_CTL_TOKEN", ""),
        help="Bearer auth token (default: $RELAY_CTL_TOKEN or auth_token in config.json)",
    )
    parser.add_argument(
        "--config",
        default="config.json",
        help="Local config.json path used for token lookup and push (default: config.json)",
    )
    parser.add_argument("--json", action="store_true", help="Print raw JSON response")

    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status", help="Show live interceptor status, GeoIP cache, and rules")

    p_push = sub.add_parser("push", help="Push policy fields from local config.json")
    p_push.add_argument("--file", default=None, help="Path to JSON file (default: --config)")
    p_push.add_argument("--save", action="store_true", help="Persist pushed config on disk")

    p_on = sub.add_parser("on", help="Enable delay globally (default +1000 ms)")
    p_on.add_argument(
        "--delay",
        type=int,
        default=1000,
        help="Set extra_delay_ms when enabling (default: 1000)",
    )
    p_on.add_argument("--save", action="store_true", help="Persist change on disk")

    p_off = sub.add_parser("off", help="Disable delay globally and flush held packets")
    p_off.add_argument("--save", action="store_true", help="Persist change on disk")

    p_delay = sub.add_parser("delay", help="Set explicit extra_delay_ms or ban_mode (delay/drop)")
    p_delay.add_argument("ms", type=int, help="Delay in milliseconds")
    p_delay.add_argument(
        "--mode",
        dest="ban_mode",
        choices=("delay", "drop"),
        default=None,
        help="Ban mode: 'delay' (+ms) or 'drop' (100%% loss / cqs 0)",
    )
    p_delay.add_argument(
        "--direction",
        choices=("split", "outbound", "inbound"),
        default=None,
        help="Optional delay_direction override",
    )
    p_delay.add_argument("--save", action="store_true", help="Persist change on disk")

    p_rules = sub.add_parser("rules", help="Add, remove, or replace GeoIP/IP rule entries live")
    p_rules.add_argument(
        "target",
        choices=(
            "bypass_cities",
            "bypass_ips",
            "delayed_countries",
            "delayed_cities",
            "delayed_ips",
        ),
        help="Rule list to modify",
    )
    p_rules.add_argument("values", nargs="+", help="One or more cities, countries, or IP/CIDRs")
    p_rules.add_argument(
        "--mode",
        choices=("add", "remove", "replace"),
        default="add",
        help="Update mode (default: add)",
    )
    p_rules.add_argument("--save", action="store_true", help="Persist change on disk")

    p_vp = sub.add_parser(
        "visual-ping",
        help="Configure display-only visual ping adjustment (never alters real packet delay)",
    )
    p_vp.add_argument(
        "state",
        choices=("on", "off", "reset"),
        help="Enable, disable, or reset visual ping display adjustment",
    )
    p_vp.add_argument(
        "--offset",
        type=int,
        default=None,
        help="Visual offset in ms added to measured RTT (e.g. -20 or 10)",
    )
    p_vp.add_argument(
        "--override",
        type=int,
        default=None,
        help="Fixed display ping override in ms (takes precedence over --offset)",
    )
    p_vp.add_argument(
        "--clear-override",
        action="store_true",
        help="Clear display_ping_override_ms so --offset is used instead",
    )
    p_vp.add_argument(
        "--min",
        dest="min_ms",
        type=int,
        default=None,
        help="Minimum clamped display ping in ms (default: 1)",
    )
    p_vp.add_argument("--save", action="store_true", help="Persist change on disk")

    p_pf = sub.add_parser(
        "process-filter",
        help="Manage target process (.exe) filtering so browsers/unrelated apps stay unlagged",
    )
    p_pf.add_argument(
        "action",
        choices=("on", "off", "add", "remove", "replace", "set"),
        help="Toggle process filtering or modify target_processes",
    )
    p_pf.add_argument(
        "processes",
        nargs="*",
        help="Executable names (e.g. cs2.exe faceit.exe) for add/remove/replace",
    )
    p_pf.add_argument(
        "--unmatched",
        choices=("bypass", "apply_rules"),
        default=None,
        help="Action for unmatched processes (default: bypass)",
    )
    p_pf.add_argument(
        "--match-icmp",
        choices=("true", "false"),
        default=None,
        help="Whether to apply delay rules to ICMP packets when process_filter is enabled",
    )
    p_pf.add_argument("--save", action="store_true", help="Persist change on disk")

    sub.add_parser(
        "panic",
        aliases=["reset"],
        help="Instant panic reset: 0 ms real delay + flush all held packets immediately",
    )

    args = parser.parse_args()
    token = args.token or load_token_from_config(args.config)
    if not token:
        print("Error: Provide --token, set RELAY_CTL_TOKEN, or keep config.json nearby.", file=sys.stderr)
        sys.exit(1)

    if args.cmd == "status":
        resp = api_request(args.url, token, "GET", "/status")
    elif args.cmd in ("panic", "reset"):
        resp = api_request(args.url, token, "POST", "/panic", {})
    elif args.cmd == "push":
        src_path = args.file or args.config
        with open(src_path, "r", encoding="utf-8") as fh:
            cfg = json.load(fh)
        payload = {
            "delay": cfg.get("delay", {}),
            "visual_ping": cfg.get("visual_ping", {}),
            "process_filter": cfg.get("process_filter", {}),
            "bypass_cities": cfg.get("bypass_cities", []),
            "bypass_ips": cfg.get("bypass_ips", []),
            "delayed_rules": cfg.get("delayed_rules", {}),
            "save": bool(args.save),
        }
        resp = api_request(args.url, token, "POST", "/config", payload)
    elif args.cmd == "on":
        payload = {
            "global_enabled": True,
            "extra_delay_ms": max(0, args.delay),
            "save": bool(args.save),
        }
        resp = api_request(args.url, token, "POST", "/toggle", payload)
    elif args.cmd == "off":
        payload = {
            "global_enabled": False,
            "save": bool(args.save),
        }
        resp = api_request(args.url, token, "POST", "/toggle", payload)
    elif args.cmd == "delay":
        payload: Dict[str, Any] = {
            "extra_delay_ms": max(0, args.ms),
            "save": bool(args.save),
        }
        if args.ban_mode:
            payload["ban_mode"] = args.ban_mode
        if args.direction:
            payload["delay_direction"] = args.direction
        resp = api_request(args.url, token, "POST", "/toggle", payload)
    elif args.cmd == "rules":
        payload = {
            "target": args.target,
            "mode": args.mode,
            "values": args.values,
            "save": bool(args.save),
        }
        resp = api_request(args.url, token, "POST", "/rules", payload)
    elif args.cmd == "visual-ping":
        if args.state == "reset":
            payload = {
                "enabled": False,
                "visual_ping_offset_ms": 0,
                "display_ping_override_ms": None,
                "min_display_ping_ms": 1,
                "save": bool(args.save),
            }
        else:
            payload = {
                "enabled": args.state == "on",
                "save": bool(args.save),
            }
            if args.offset is not None:
                payload["visual_ping_offset_ms"] = args.offset
            if args.clear_override:
                payload["display_ping_override_ms"] = None
            elif args.override is not None:
                payload["display_ping_override_ms"] = max(0, args.override)
            if args.min_ms is not None:
                payload["min_display_ping_ms"] = max(0, args.min_ms)
        resp = api_request(args.url, token, "POST", "/visual-ping", payload)
    elif args.cmd == "process-filter":
        payload = {"save": bool(args.save)}
        if args.action == "on":
            payload["enabled"] = True
        elif args.action == "off":
            payload["enabled"] = False
        elif args.action in ("add", "remove", "replace"):
            if not args.processes:
                parser.error(f"process-filter {args.action} requires one or more .exe names")
            payload["mode"] = args.action
            payload["target_processes"] = args.processes
        if args.unmatched is not None:
            payload["unmatched_action"] = args.unmatched
        if args.match_icmp is not None:
            payload["match_icmp"] = args.match_icmp == "true"
        resp = api_request(args.url, token, "POST", "/process-filter", payload)
    else:
        parser.error(f"Unknown command: {args.cmd}")
        return

    if args.json:
        print(json.dumps(resp, indent=2))
    else:
        print_status(resp)


if __name__ == "__main__":
    main()
