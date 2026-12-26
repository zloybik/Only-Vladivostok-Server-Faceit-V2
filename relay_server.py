#!/usr/bin/env python3
"""
Transparent Windows IPv4 packet-level interceptor and GeoIP delay engine.
Uses pydivert (WinDivert) for TCP/UDP/ICMP interception, MaxMind GeoLite2-City
(.mmdb) with HTTP fallback + in-memory cache for GeoIP classification, and a
local HTTP/JSON control API (127.0.0.1:9090) for live updates and panic reset.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import copy
import ctypes
from dataclasses import dataclass
from datetime import datetime, timezone
import heapq
import hmac
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import ipaddress
import json
import logging
import os
import random
import re
import secrets
import signal
import socket
import struct
import subprocess
import sys
import threading
import time
import traceback
from typing import Any, Callable, Dict, List, Optional, Set, Tuple
import unicodedata
from urllib.parse import urlparse
import webbrowser

try:
    import pydivert
except ImportError:
    pydivert = None  # type: ignore[assignment]

try:
    import geoip2.database
    import geoip2.errors
except ImportError:
    geoip2 = None  # type: ignore[assignment]

try:
    import requests
except ImportError:
    requests = None  # type: ignore[assignment]

try:
    import psutil
except ImportError:
    psutil = None  # type: ignore[assignment]


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("windivert-relay")
logging.getLogger("pydivert").setLevel(logging.WARNING)


class Ansi:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[90m"
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    CYAN = "\033[96m"
    WHITE = "\033[97m"


def enable_windows_ansi() -> None:
    """Enable ANSI escape colors and set a clean console window title on Windows."""
    if os.name != "nt":
        return
    try:
        kernel32 = ctypes.WinDLL("kernel32.dll")
        # STD_OUTPUT_HANDLE = -11, ENABLE_VIRTUAL_TERMINAL_PROCESSING = 0x0004
        handle = kernel32.GetStdHandle(-11)
        mode = ctypes.c_uint32()
        if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
            kernel32.SetConsoleMode(handle, mode.value | 0x0004)
        kernel32.SetConsoleTitleW(f"PATHFINDER - WinDivert GeoIP Relay v{APP_VERSION}")
    except Exception:
        pass

PRIVATE_OR_SPECIAL_NETS = (
    ipaddress.IPv4Network("127.0.0.0/8"),
    ipaddress.IPv4Network("10.0.0.0/8"),
    ipaddress.IPv4Network("172.16.0.0/12"),
    ipaddress.IPv4Network("192.168.0.0/16"),
    ipaddress.IPv4Network("169.254.0.0/16"),
    ipaddress.IPv4Network("100.64.0.0/10"),
    ipaddress.IPv4Network("224.0.0.0/4"),
    ipaddress.IPv4Network("240.0.0.0/4"),
)


def is_windows_admin() -> bool:
    if os.name != "nt":
        return False
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def is_private_or_special_ipv4(ip_str: str) -> bool:
    try:
        ip_obj = ipaddress.IPv4Address(ip_str)
    except ValueError:
        return True
    for net in PRIVATE_OR_SPECIAL_NETS:
        if ip_obj in net:
            return True
    return False


APP_VERSION = "2.2.5-beta"


def _norm_geo_name(name: str) -> str:
    """Normalize country/city names case-insensitively and strip diacritics (e.g. Turkiye)."""
    nfkd = unicodedata.normalize("NFKD", str(name).strip())
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch)).lower()

if getattr(sys, "frozen", False):
    SCRIPT_DIR = os.path.dirname(os.path.abspath(sys.executable))
else:
    SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

DEFAULT_MMDB_URLS = [
    "https://github.com/P3TERX/GeoLite.mmdb/raw/download/GeoLite2-City.mmdb",
    "https://raw.githubusercontent.com/P3TERX/GeoLite.mmdb/download/GeoLite2-City.mmdb",
]


def open_mmdb_reader(path: str) -> Any:
    """Load an MMDB via Python Unicode file I/O (MODE_FD) so non-ASCII Windows paths work."""
    with open(path, "rb") as fh:
        buf = io.BytesIO(fh.read())
    return geoip2.database.Reader(buf, mode=geoip2.database.MODE_FD)


def resolve_local_path(path_str: str) -> str:
    """Resolve relative paths against the script directory first, then CWD."""
    if os.path.isabs(path_str):
        return path_str
    script_candidate = os.path.join(SCRIPT_DIR, path_str)
    if os.path.isfile(script_candidate):
        return script_candidate
    cwd_candidate = os.path.abspath(path_str)
    if os.path.isfile(cwd_candidate):
        return cwd_candidate
    return script_candidate


def download_mmdb(dest_path: str, urls: List[str], timeout_sec: float = 30.0) -> bool:
    """Download GeoLite2-City.mmdb from free mirror URLs and validate before replacing."""
    os.makedirs(os.path.dirname(os.path.abspath(dest_path)), exist_ok=True)
    tmp_path = f"{dest_path}.download.tmp"

    for url in urls:
        log.info("Downloading GeoLite2-City.mmdb from %s ...", url)
        try:
            if requests is not None:
                with requests.get(url, stream=True, timeout=timeout_sec) as resp:
                    resp.raise_for_status()
                    with open(tmp_path, "wb") as fh:
                        for chunk in resp.iter_content(chunk_size=1024 * 256):
                            if chunk:
                                fh.write(chunk)
            else:
                import urllib.request

                req = urllib.request.Request(
                    url, headers={"User-Agent": "Mozilla/5.0"}
                )
                with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
                    with open(tmp_path, "wb") as fh:
                        while True:
                            chunk = resp.read(1024 * 256)
                            if not chunk:
                                break
                            fh.write(chunk)

            if os.path.getsize(tmp_path) < 1024 * 1024:
                raise ValueError("Downloaded file is unexpectedly small (< 1 MB)")

            # Validate the downloaded MMDB if geoip2 is installed.
            if geoip2 is not None:
                with open_mmdb_reader(tmp_path) as test_reader:
                    meta = test_reader.metadata()
                    log.info(
                        "Validated downloaded MMDB: type=%s nodes=%d",
                        meta.database_type,
                        meta.node_count,
                    )

            os.replace(tmp_path, dest_path)
            log.info("Saved GeoLite2-City.mmdb to %s", dest_path)
            return True
        except Exception as exc:
            log.warning("Download failed from %s: %s", url, exc)
            if os.path.exists(tmp_path):
                try:
                    os.remove(tmp_path)
                except OSError:
                    pass
    return False


@dataclass(frozen=True)
class GeoInfo:
    country: str
    city: str
    source: str
    is_positive: bool = True
    lat: Optional[float] = None
    lon: Optional[float] = None

    @property
    def has_country(self) -> bool:
        return bool(self.country and self.country.lower() != "unknown")

    @property
    def has_city(self) -> bool:
        return bool(self.city and self.city.lower() != "unknown")

    def display(self) -> str:
        c = self.country or "Unknown"
        ct = self.city or "Unknown"
        return f"{c} / {ct}"


@dataclass(frozen=True)
class _CacheEntry:
    info: GeoInfo
    expires_at: Optional[float]  # monotonic seconds; None = permanent


class GeoIPResolver:
    """Offline MaxMind .mmdb resolver with HTTP city-enrichment fallback, rate limiting, and persistent cache."""

    # Known FACEIT server subnets that MaxMind GeoLite2-City mislabels (e.g. RS-CASTLES NSK -> Moscow).
    _SUBNET_OVERRIDES: List[Tuple[ipaddress.IPv4Network, GeoInfo]] = [
        (
            ipaddress.IPv4Network("152.89.199.0/24"),
            GeoInfo(
                country="Russia",
                city="Novosibirsk",
                source="override",
                is_positive=True,
                lat=55.0411,
                lon=82.9344,
            ),
        ),
        (
            ipaddress.IPv4Network("146.185.199.0/24"),
            GeoInfo(
                country="Russia",
                city="Novosibirsk",
                source="override",
                is_positive=True,
                lat=55.0411,
                lon=82.9344,
            ),
        ),
        (
            ipaddress.IPv4Network("5.101.218.0/24"),
            GeoInfo(
                country="Russia",
                city="Vladivostok",
                source="override",
                is_positive=True,
                lat=43.1056,
                lon=131.8735,
            ),
        ),
    ]

    def __init__(self, geo_cfg: Dict[str, Any]) -> None:
        raw_mmdb = str(geo_cfg.get("mmdb_path", "GeoLite2-City.mmdb"))
        self.mmdb_path = resolve_local_path(raw_mmdb)
        raw_cache = str(geo_cfg.get("cache_file", "")).strip()
        self.cache_file = resolve_local_path(raw_cache) if raw_cache else ""
        self.auto_download = bool(geo_cfg.get("auto_download_if_missing", False))
        self.auto_update_days = max(0, int(geo_cfg.get("auto_update_days", 14)))
        self.download_urls = list(geo_cfg.get("mmdb_download_urls", DEFAULT_MMDB_URLS))

        self.http_fallback_enabled = bool(geo_cfg.get("http_fallback_enabled", True))
        self.http_fallback_url = str(
            geo_cfg.get(
                "http_fallback_url",
                "http://ip-api.com/json/{ip}?fields=status,message,country,city,lat,lon",
            )
        )
        self.http_timeout = float(geo_cfg.get("http_timeout_sec", 3.0))
        self.http_max_retries = max(1, int(geo_cfg.get("http_max_retries", 2)))
        self.http_min_interval = max(0.0, float(geo_cfg.get("http_min_interval_sec", 1.4)))
        self.negative_cache_ttl = max(30.0, float(geo_cfg.get("negative_cache_ttl_sec", 3600)))
        self.error_cache_ttl = max(15.0, float(geo_cfg.get("error_cache_ttl_sec", 300)))

        self._lock = threading.Lock()
        self._cache: Dict[str, _CacheEntry] = {}
        self._pending: Dict[str, Optional[GeoInfo]] = {}
        self._cache_dirty: bool = False
        self._http_rate_lock = threading.Lock()
        self._last_http_ts: float = 0.0
        self._rate_limited_until: float = 0.0

        self._reader: Any = None
        self.mmdb_loaded: bool = False
        self.mmdb_type: str = ""
        self.mmdb_node_count: int = 0
        self.mmdb_build_date: str = ""
        self.mmdb_size_mb: float = 0.0

        self.mmdb_hits: int = 0
        self.mmdb_partial_city_misses: int = 0
        self.mmdb_misses: int = 0
        self.http_hits: int = 0
        self.http_city_enriched: int = 0
        self.http_rate_limited: int = 0
        self.mmdb_updating: bool = False
        self.mmdb_update_status: str = ""

        self._executor = ThreadPoolExecutor(max_workers=2, thread_name_prefix="geoip")
        self.self_bypass_ips: Set[str] = set()

        self._resolve_fallback_host_ips()
        self._load_disk_cache()
        self._load_mmdb()

    def _load_disk_cache(self) -> None:
        if not self.cache_file or not os.path.isfile(self.cache_file):
            return
        try:
            with open(self.cache_file, "r", encoding="utf-8") as fh:
                raw = json.load(fh)
            if not isinstance(raw, dict):
                return
            now_wall = time.time()
            now_mono = time.monotonic()
            loaded = 0
            with self._lock:
                for ip_str, item in raw.items():
                    if not isinstance(item, dict):
                        continue
                    exp_wall = item.get("expires_epoch")
                    if exp_wall is not None:
                        rem = float(exp_wall) - now_wall
                        if rem <= 0.0:
                            continue
                        exp_mono: Optional[float] = now_mono + rem
                    else:
                        exp_mono = None
                    info = GeoInfo(
                        country=str(item.get("country") or "Unknown"),
                        city=str(item.get("city") or "Unknown"),
                        source=str(item.get("source") or "cache"),
                        is_positive=bool(item.get("is_positive", True)),
                        lat=(float(item["lat"]) if item.get("lat") is not None else None),
                        lon=(float(item["lon"]) if item.get("lon") is not None else None),
                    )
                    self._cache[ip_str] = _CacheEntry(info=info, expires_at=exp_mono)
                    loaded += 1
            if loaded:
                log.debug("Loaded %d cached GeoIP entries from %s", loaded, self.cache_file)
        except Exception as exc:
            log.warning("Could not load GeoIP cache file %s: %s", self.cache_file, exc)

    def save_disk_cache(self) -> None:
        if not self.cache_file:
            return
        now_wall = time.time()
        now_mono = time.monotonic()
        snapshot: Dict[str, Any] = {}
        with self._lock:
            if not self._cache_dirty:
                return
            for ip_str, entry in self._cache.items():
                # Persist HTTP-enriched and negative entries (local MMDB hits are already instant).
                if entry.info.source == "mmdb":
                    continue
                if entry.expires_at is not None:
                    rem = entry.expires_at - now_mono
                    if rem <= 0.0:
                        continue
                    exp_wall: Optional[float] = now_wall + rem
                else:
                    exp_wall = None
                snapshot[ip_str] = {
                    "country": entry.info.country,
                    "city": entry.info.city,
                    "source": entry.info.source,
                    "is_positive": entry.info.is_positive,
                    "lat": entry.info.lat,
                    "lon": entry.info.lon,
                    "expires_epoch": exp_wall,
                }
            self._cache_dirty = False

        tmp_path = f"{self.cache_file}.tmp"
        try:
            with open(tmp_path, "w", encoding="utf-8") as fh:
                json.dump(snapshot, fh, indent=2)
                fh.write("\n")
            os.replace(tmp_path, self.cache_file)
        except OSError as exc:
            log.warning("Could not save GeoIP cache file %s: %s", self.cache_file, exc)

    def _resolve_fallback_host_ips(self) -> None:
        if not self.http_fallback_enabled:
            return
        parsed = urlparse(self.http_fallback_url)
        host = parsed.hostname
        if not host:
            return
        try:
            infos = socket.getaddrinfo(host, None, socket.AF_INET)
            for info in infos:
                self.self_bypass_ips.add(info[4][0])
        except OSError:
            pass

    def _load_mmdb(self) -> None:
        initial_cache = self.cache_size()
        if geoip2 is None:
            log.warning(
                "GeoIP FALLBACK: geoip2 package not installed; using HTTP fallback API | cache_entries=%d",
                initial_cache,
            )
            return

        if not os.path.isfile(self.mmdb_path) and self.auto_download:
            log.info(
                "GeoLite2-City.mmdb missing at %s; attempting auto-download...",
                self.mmdb_path,
            )
            download_mmdb(self.mmdb_path, self.download_urls)

        if not os.path.isfile(self.mmdb_path):
            log.warning(
                "GeoIP FALLBACK: GeoLite2-City.mmdb not found at %s (using HTTP fallback API) | cache_entries=%d",
                self.mmdb_path,
                initial_cache,
            )
            return

        try:
            reader = open_mmdb_reader(self.mmdb_path)
            meta = reader.metadata()
            self._reader = reader
            self.mmdb_loaded = True
            self.mmdb_type = str(getattr(meta, "database_type", "GeoLite2-City"))
            self.mmdb_node_count = int(getattr(meta, "node_count", 0))
            build_epoch = int(getattr(meta, "build_epoch", 0))
            if build_epoch > 0:
                self.mmdb_build_date = datetime.fromtimestamp(
                    build_epoch, tz=timezone.utc
                ).strftime("%Y-%m-%d")
            else:
                self.mmdb_build_date = "unknown"
            self.mmdb_size_mb = round(os.path.getsize(self.mmdb_path) / (1024 * 1024), 2)
            log.debug(
                "GeoIP READY: Loaded %s (type=%s, nodes/subnets=%d, built=%s, size=%.2f MB) | HTTP city fallback=%s | cache_entries=%d",
                self.mmdb_path,
                self.mmdb_type,
                self.mmdb_node_count,
                self.mmdb_build_date,
                self.mmdb_size_mb,
                "enabled" if self.http_fallback_enabled else "disabled",
                initial_cache,
            )
            # Auto-update in background if local MMDB is older than auto_update_days.
            if self.auto_update_days > 0 and build_epoch > 0:
                age_days = (time.time() - build_epoch) / 86400.0
                if age_days >= self.auto_update_days:
                    log.info(
                        "GeoLite2-City.mmdb is %.0f days old (>= %d); refreshing in background...",
                        age_days,
                        self.auto_update_days,
                    )
                    self.update_mmdb_async()
        except Exception as exc:
            log.warning(
                "GeoIP FALLBACK: Failed to open %s (%s); using HTTP fallback API | cache_entries=%d",
                self.mmdb_path,
                exc,
                initial_cache,
            )
            self._reader = None
            self.mmdb_loaded = False

    @property
    def mode(self) -> str:
        if self._reader is not None:
            fb = "+http_city_fallback" if self.http_fallback_enabled else ""
            return f"mmdb{fb} ({os.path.basename(self.mmdb_path)})"
        if self.http_fallback_enabled:
            return "http_fallback"
        return "disabled"

    def cache_size(self) -> int:
        with self._lock:
            return len(self._cache)

    def is_process_running(self, exe_name: str) -> bool:
        target = exe_name.strip().lower()
        if not target:
            return False
        with self._lock:
            return target in self._running_names

    def update_mmdb_async(self) -> bool:
        """Download and hot-reload GeoLite2-City.mmdb in a background thread."""
        with self._lock:
            if self.mmdb_updating:
                return False
            self.mmdb_updating = True
            self.mmdb_update_status = "downloading"
        threading.Thread(
            target=self._update_mmdb_worker, name="mmdb-updater", daemon=True
        ).start()
        return True

    def _update_mmdb_worker(self) -> None:
        try:
            ok = download_mmdb(self.mmdb_path, self.download_urls)
            if not ok or geoip2 is None:
                with self._lock:
                    self.mmdb_update_status = "failed"
                return
            new_reader = open_mmdb_reader(self.mmdb_path)
            meta = new_reader.metadata()
            build_epoch = int(getattr(meta, "build_epoch", 0))
            build_date = (
                datetime.fromtimestamp(build_epoch, tz=timezone.utc).strftime("%Y-%m-%d")
                if build_epoch > 0
                else "unknown"
            )
            old_reader = self._reader
            with self._lock:
                self._reader = new_reader
                self.mmdb_loaded = True
                self.mmdb_type = str(getattr(meta, "database_type", "GeoLite2-City"))
                self.mmdb_node_count = int(getattr(meta, "node_count", 0))
                self.mmdb_build_date = build_date
                self.mmdb_size_mb = round(os.path.getsize(self.mmdb_path) / (1024 * 1024), 2)
                # Drop negative/partial cache entries so they re-resolve against the fresh DB.
                self._cache = {
                    k: v for k, v in self._cache.items() if v.info.is_positive
                }
                self.mmdb_update_status = f"updated ({build_date})"
            if old_reader is not None:
                try:
                    old_reader.close()
                except Exception:
                    pass
            print(
                f"\n{Ansi.BOLD}{Ansi.GREEN}GeoIP DB UPDATED:{Ansi.RESET} "
                f"hot-reloaded {self.mmdb_node_count:,} nodes (built {build_date}).\n",
                flush=True,
            )
        except Exception as exc:
            log.warning("GeoIP DB hot-reload failed: %s", exc)
            with self._lock:
                self.mmdb_update_status = "failed"
        finally:
            with self._lock:
                self.mmdb_updating = False

    def stats(self) -> Dict[str, Any]:
        with self._lock:
            pos = sum(1 for e in self._cache.values() if e.info.is_positive)
            neg = len(self._cache) - pos
            updating = self.mmdb_updating
            upd_status = self.mmdb_update_status
        return {
            "geoip_mode": self.mode,
            "mmdb_loaded": self.mmdb_loaded,
            "mmdb_node_count": self.mmdb_node_count,
            "mmdb_build_date": self.mmdb_build_date,
            "mmdb_updating": updating,
            "mmdb_update_status": upd_status,
            "cached_ips": pos + neg,
            "cache_positive": pos,
            "cache_negative": neg,
            "mmdb_hits": self.mmdb_hits,
            "mmdb_partial_city_misses": self.mmdb_partial_city_misses,
            "mmdb_misses": self.mmdb_misses,
            "http_hits": self.http_hits,
            "http_city_enriched": self.http_city_enriched,
            "http_rate_limited": self.http_rate_limited,
        }

    def _put_cache(self, ip_str: str, info: GeoInfo, ttl_sec: Optional[float]) -> None:
        expires = (time.monotonic() + ttl_sec) if ttl_sec is not None else None
        with self._lock:
            self._cache[ip_str] = _CacheEntry(info=info, expires_at=expires)
            if info.source != "mmdb":
                self._cache_dirty = True

    def lookup(
        self,
        ip_str: str,
        on_async_resolved: Optional[Callable[[str, GeoInfo], None]] = None,
    ) -> Optional[GeoInfo]:
        # 0. Authoritative subnet overrides for mislabeled FACEIT pools (always wins over mmdb/cache).
        try:
            ip_obj = ipaddress.IPv4Address(ip_str)
            for net, ov_info in self._SUBNET_OVERRIDES:
                if ip_obj in net:
                    return ov_info
        except ValueError:
            pass

        now = time.monotonic()
        with self._lock:
            entry = self._cache.get(ip_str)
            if entry is not None:
                if entry.expires_at is None or entry.expires_at > now:
                    return entry.info
                del self._cache[ip_str]
            if ip_str in self._pending:
                return self._pending[ip_str]

        # 1. Fast offline lookup when local .mmdb is loaded.
        partial_info: Optional[GeoInfo] = None
        if self._reader is not None:
            mmdb_country, mmdb_city, mmdb_lat, mmdb_lon = self._lookup_mmdb(ip_str)
            if mmdb_country and mmdb_city:
                # Both country and city resolved cleanly offline -> never call HTTP API.
                self.mmdb_hits += 1
                info = GeoInfo(
                    country=mmdb_country,
                    city=mmdb_city,
                    source="mmdb",
                    is_positive=True,
                    lat=mmdb_lat,
                    lon=mmdb_lon,
                )
                self._put_cache(ip_str, info, ttl_sec=None)
                return info

            if mmdb_country:
                self.mmdb_partial_city_misses += 1
                partial_info = GeoInfo(
                    country=mmdb_country,
                    city="Unknown",
                    source="mmdb_partial",
                    is_positive=False,
                    lat=mmdb_lat,
                    lon=mmdb_lon,
                )
            else:
                self.mmdb_misses += 1

        # 2. Fallback to non-blocking background HTTP lookup when .mmdb is missing or city is unknown.
        if self.http_fallback_enabled:
            with self._lock:
                if ip_str in self._pending:
                    return self._pending[ip_str]
                self._pending[ip_str] = partial_info
            self._executor.submit(
                self._lookup_http_worker, ip_str, partial_info, on_async_resolved
            )
            return partial_info

        # 3. Cache partial or negative miss when HTTP fallback is disabled.
        miss_info = partial_info or GeoInfo(
            country="Unknown", city="Unknown", source="mmdb_miss", is_positive=False
        )
        self._put_cache(ip_str, miss_info, ttl_sec=self.negative_cache_ttl)
        return miss_info

    def _lookup_mmdb(self, ip_str: str) -> Tuple[str, str, Optional[float], Optional[float]]:
        try:
            resp = self._reader.city(ip_str)
            country = str(resp.country.name or "").strip()
            city = str(resp.city.name or "").strip()
            lat = getattr(resp.location, "latitude", None)
            lon = getattr(resp.location, "longitude", None)
            lat_f = round(float(lat), 4) if lat is not None else None
            lon_f = round(float(lon), 4) if lon is not None else None
            return country, city, lat_f, lon_f
        except Exception:
            return "", "", None, None

    @staticmethod
    def _parse_http_geo_json(
        data: Dict[str, Any],
    ) -> Tuple[str, str, Optional[float], Optional[float], bool]:
        """Support ip-api.com (country/city/lat/lon/status) and freeipapi.com."""
        if "status" in data and str(data.get("status", "")).lower() != "success":
            return "", "", None, None, False
        country = str(data.get("country") or data.get("countryName") or "").strip()
        city = str(data.get("city") or data.get("cityName") or "").strip()
        if country.lower() in ("-", "unknown", "none"):
            country = ""
        if city.lower() in ("-", "unknown", "none"):
            city = ""
        raw_lat = data.get("lat") if data.get("lat") is not None else data.get("latitude")
        raw_lon = data.get("lon") if data.get("lon") is not None else data.get("longitude")
        try:
            lat_f = round(float(raw_lat), 4) if raw_lat is not None else None
            lon_f = round(float(raw_lon), 4) if raw_lon is not None else None
        except (TypeError, ValueError):
            lat_f, lon_f = None, None
        return country, city, lat_f, lon_f, True

    def _wait_rate_limit_slot(self) -> bool:
        """Respect minimum interval and 429 cooldown. Returns False if currently rate-limited."""
        with self._http_rate_lock:
            now = time.monotonic()
            if now < self._rate_limited_until:
                return False
            wait_sec = (self._last_http_ts + self.http_min_interval) - now
            if wait_sec > 0.0:
                time.sleep(wait_sec)
            self._last_http_ts = time.monotonic()
            return True

    def _lookup_http_worker(
        self,
        ip_str: str,
        partial_info: Optional[GeoInfo],
        on_async_resolved: Optional[Callable[[str, GeoInfo], None]],
    ) -> None:
        base_country = (
            partial_info.country
            if (partial_info is not None and partial_info.has_country)
            else "Unknown"
        )
        info = GeoInfo(
            country=base_country,
            city="Unknown",
            source="mmdb+http_error" if base_country != "Unknown" else "http_error",
            is_positive=False,
        )
        ttl: Optional[float] = self.error_cache_ttl
        url = self.http_fallback_url.format(ip=ip_str)

        try:
            for attempt in range(self.http_max_retries):
                if not self._wait_rate_limit_slot():
                    self.http_rate_limited += 1
                    info = GeoInfo(
                        country=base_country,
                        city="Unknown",
                        source="http_rate_limited",
                        is_positive=False,
                    )
                    ttl = self.error_cache_ttl
                    break

                status_code = 0
                headers: Dict[str, str] = {}
                data: Dict[str, Any] = {}

                try:
                    if requests is not None:
                        resp = requests.get(url, timeout=self.http_timeout)
                        status_code = resp.status_code
                        headers = {k.lower(): v for k, v in resp.headers.items()}
                        if status_code == 200:
                            data = resp.json()
                    else:
                        import urllib.error
                        import urllib.request

                        try:
                            with urllib.request.urlopen(url, timeout=self.http_timeout) as resp:
                                status_code = resp.status
                                headers = {k.lower(): v for k, v in resp.headers.items()}
                                if status_code == 200:
                                    data = json.loads(resp.read().decode("utf-8"))
                        except urllib.error.HTTPError as he:
                            status_code = he.code
                            headers = {k.lower(): v for k, v in he.headers.items()}
                except Exception:
                    if attempt + 1 < self.http_max_retries:
                        time.sleep(0.5 * (attempt + 1))
                        continue
                    break

                if status_code == 429:
                    self.http_rate_limited += 1
                    retry_after = float(
                        headers.get("retry-after") or headers.get("x-ttl") or 60.0
                    )
                    with self._http_rate_lock:
                        self._rate_limited_until = time.monotonic() + max(5.0, retry_after)
                    log.warning(
                        "HTTP GeoIP rate-limited (429); backing off %.0fs and caching fallback result.",
                        retry_after,
                    )
                    info = GeoInfo(
                        country=base_country,
                        city="Unknown",
                        source="http_rate_limited",
                        is_positive=False,
                    )
                    ttl = max(self.error_cache_ttl, retry_after)
                    break

                if status_code == 200:
                    api_country, api_city, api_lat, api_lon, ok = self._parse_http_geo_json(data)
                    if ok and (api_country or api_city):
                        final_country = api_country or base_country
                        final_city = api_city or "Unknown"
                        final_lat = (
                            api_lat
                            if api_lat is not None
                            else (partial_info.lat if partial_info is not None else None)
                        )
                        final_lon = (
                            api_lon
                            if api_lon is not None
                            else (partial_info.lon if partial_info is not None else None)
                        )
                        self.http_hits += 1
                        if api_city:
                            self.http_city_enriched += 1
                        source = (
                            "mmdb+http"
                            if (partial_info is not None and partial_info.has_country)
                            else "http"
                        )
                        has_both = (final_country != "Unknown") and (final_city != "Unknown")
                        info = GeoInfo(
                            country=final_country,
                            city=final_city,
                            source=source,
                            is_positive=has_both,
                            lat=final_lat,
                            lon=final_lon,
                        )
                        ttl = None if has_both else self.negative_cache_ttl
                    else:
                        info = GeoInfo(
                            country=base_country,
                            city="Unknown",
                            source="http_unknown",
                            is_positive=False,
                        )
                        ttl = self.negative_cache_ttl
                    break

                if status_code >= 500 and attempt + 1 < self.http_max_retries:
                    time.sleep(0.5 * (attempt + 1))
                    continue
                break
        finally:
            self._put_cache(ip_str, info, ttl_sec=ttl)
            with self._lock:
                self._pending.pop(ip_str, None)
            if self.http_hits > 0 and self.http_hits % 5 == 0:
                self.save_disk_cache()
            if on_async_resolved is not None:
                try:
                    on_async_resolved(ip_str, info)
                except Exception:
                    pass

    def close(self) -> None:
        self._executor.shutdown(wait=False, cancel_futures=True)
        self.save_disk_cache()
        if self._reader is not None:
            try:
                self._reader.close()
            except Exception:
                pass
            self._reader = None

    def clear_cache(self) -> int:
        with self._lock:
            cleared = len(self._cache)
            self._cache.clear()
        try:
            if self.cache_path and os.path.isfile(self.cache_path):
                os.remove(self.cache_path)
        except OSError:
            pass
        return cleared


class _MIB_TCPROW_OWNER_PID(ctypes.Structure):
    _fields_ = [
        ("dwState", ctypes.c_uint32),
        ("dwLocalAddr", ctypes.c_uint32),
        ("dwLocalPort", ctypes.c_uint32),
        ("dwRemoteAddr", ctypes.c_uint32),
        ("dwRemotePort", ctypes.c_uint32),
        ("dwOwningPid", ctypes.c_uint32),
    ]


class _MIB_UDPROW_OWNER_PID(ctypes.Structure):
    _fields_ = [
        ("dwLocalAddr", ctypes.c_uint32),
        ("dwLocalPort", ctypes.c_uint32),
        ("dwOwningPid", ctypes.c_uint32),
    ]


class _PROCESSENTRY32W(ctypes.Structure):
    _fields_ = [
        ("dwSize", ctypes.c_uint32),
        ("cntUsage", ctypes.c_uint32),
        ("th32ProcessID", ctypes.c_uint32),
        ("th32DefaultHeapID", ctypes.c_void_p),
        ("th32ModuleID", ctypes.c_uint32),
        ("cntThreads", ctypes.c_uint32),
        ("th32ParentProcessID", ctypes.c_uint32),
        ("pcPriClassBase", ctypes.c_long),
        ("dwFlags", ctypes.c_uint32),
        ("szExeFile", ctypes.c_wchar * 260),
    ]


class ProcessSocketMapper:
    """
    Background Windows socket-to-PID-to-process-name mapper.
    Uses GetExtendedTcpTable / GetExtendedUdpTable + CreateToolhelp32Snapshot
    (with optional psutil fallback). Never opens/reads process memory or hooks
    any target process, and never blocks the WinDivert packet loop.
    """

    AF_INET = 2
    TCP_TABLE_OWNER_PID_ALL = 5
    UDP_TABLE_OWNER_PID = 1
    TH32CS_SNAPPROCESS = 0x00000002
    ERROR_INSUFFICIENT_BUFFER = 122

    def __init__(
        self, refresh_interval_ms: int = 250, cache_ttl_sec: float = 5.0
    ) -> None:
        self.refresh_interval_sec = max(0.05, refresh_interval_ms / 1000.0)
        self.cache_ttl_sec = max(1.0, float(cache_ttl_sec))

        self._lock = threading.Lock()
        self._tcp_ports: Dict[int, Tuple[int, str, float]] = {}
        self._udp_ports: Dict[int, Tuple[int, str, float]] = {}
        self._pid_names: Dict[int, str] = {}
        self._running_names: Set[str] = set()

        self._stop_event = threading.Event()
        self._wake_event = threading.Event()
        self._backend = "win32" if os.name == "nt" else ("psutil" if psutil else "none")
        self._last_refresh_count = 0

        self._iphlpapi: Any = None
        self._kernel32: Any = None
        if os.name == "nt":
            self._init_win32()

        self._thread = threading.Thread(
            target=self._refresh_loop, name="process-socket-mapper", daemon=True
        )
        self._thread.start()

    def _init_win32(self) -> None:
        try:
            self._iphlpapi = ctypes.WinDLL("iphlpapi.dll")
            self._iphlpapi.GetExtendedTcpTable.argtypes = [
                ctypes.c_void_p,
                ctypes.POINTER(ctypes.c_uint32),
                ctypes.c_int,
                ctypes.c_uint32,
                ctypes.c_int,
                ctypes.c_uint32,
            ]
            self._iphlpapi.GetExtendedTcpTable.restype = ctypes.c_uint32

            self._iphlpapi.GetExtendedUdpTable.argtypes = [
                ctypes.c_void_p,
                ctypes.POINTER(ctypes.c_uint32),
                ctypes.c_int,
                ctypes.c_uint32,
                ctypes.c_int,
                ctypes.c_uint32,
            ]
            self._iphlpapi.GetExtendedUdpTable.restype = ctypes.c_uint32

            self._kernel32 = ctypes.WinDLL("kernel32.dll")
            self._kernel32.CreateToolhelp32Snapshot.argtypes = [
                ctypes.c_uint32,
                ctypes.c_uint32,
            ]
            self._kernel32.CreateToolhelp32Snapshot.restype = ctypes.c_void_p
            self._kernel32.Process32FirstW.argtypes = [
                ctypes.c_void_p,
                ctypes.POINTER(_PROCESSENTRY32W),
            ]
            self._kernel32.Process32FirstW.restype = ctypes.c_int
            self._kernel32.Process32NextW.argtypes = [
                ctypes.c_void_p,
                ctypes.POINTER(_PROCESSENTRY32W),
            ]
            self._kernel32.Process32NextW.restype = ctypes.c_int
            self._kernel32.CloseHandle.argtypes = [ctypes.c_void_p]
            self._kernel32.CloseHandle.restype = ctypes.c_int
        except Exception as exc:
            log.warning("Win32 socket table init failed (%s); falling back to psutil.", exc)
            self._iphlpapi = None
            self._kernel32 = None
            self._backend = "psutil" if psutil is not None else "none"

    def _snapshot_pid_names_win32(self) -> Dict[int, str]:
        names: Dict[int, str] = {}
        if self._kernel32 is None:
            return names
        invalid_handle = ctypes.c_void_p(-1).value
        snap = self._kernel32.CreateToolhelp32Snapshot(self.TH32CS_SNAPPROCESS, 0)
        if not snap or snap == invalid_handle:
            return names
        try:
            entry = _PROCESSENTRY32W()
            entry.dwSize = ctypes.sizeof(_PROCESSENTRY32W)
            ok = self._kernel32.Process32FirstW(snap, ctypes.byref(entry))
            while ok:
                exe = str(entry.szExeFile).strip().lower()
                if exe:
                    names[int(entry.th32ProcessID)] = exe
                ok = self._kernel32.Process32NextW(snap, ctypes.byref(entry))
        finally:
            self._kernel32.CloseHandle(snap)
        return names

    def _get_table_win32(self, is_tcp: bool) -> List[Tuple[int, int]]:
        if self._iphlpapi is None:
            return []
        fn = (
            self._iphlpapi.GetExtendedTcpTable
            if is_tcp
            else self._iphlpapi.GetExtendedUdpTable
        )
        table_class = (
            self.TCP_TABLE_OWNER_PID_ALL if is_tcp else self.UDP_TABLE_OWNER_PID
        )
        row_cls = _MIB_TCPROW_OWNER_PID if is_tcp else _MIB_UDPROW_OWNER_PID
        row_size = ctypes.sizeof(row_cls)

        buf_size = ctypes.c_uint32(0)
        ret = fn(None, ctypes.byref(buf_size), 0, self.AF_INET, table_class, 0)
        if ret != self.ERROR_INSUFFICIENT_BUFFER or buf_size.value == 0:
            return []

        buf = ctypes.create_string_buffer(buf_size.value)
        ret = fn(buf, ctypes.byref(buf_size), 0, self.AF_INET, table_class, 0)
        if ret != 0:
            return []

        count = ctypes.c_uint32.from_buffer(buf, 0).value
        results: List[Tuple[int, int]] = []
        offset = 4
        max_offset = len(buf)
        for _ in range(count):
            if offset + row_size > max_offset:
                break
            row = row_cls.from_buffer(buf, offset)
            local_port = socket.ntohs(row.dwLocalPort & 0xFFFF)
            pid = int(row.dwOwningPid)
            if local_port > 0 and pid > 0:
                results.append((local_port, pid))
            offset += row_size
        return results

    def _refresh_once(self) -> None:
        now = time.monotonic()
        tcp_rows: List[Tuple[int, int]] = []
        udp_rows: List[Tuple[int, int]] = []
        pid_names: Dict[int, str] = {}

        if self._iphlpapi is not None and self._kernel32 is not None:
            pid_names = self._snapshot_pid_names_win32()
            tcp_rows = self._get_table_win32(is_tcp=True)
            udp_rows = self._get_table_win32(is_tcp=False)
        elif psutil is not None:
            try:
                for p in psutil.process_iter(["pid", "name"]):
                    if p.info.get("name"):
                        pid_names[int(p.info["pid"])] = str(p.info["name"]).lower()
                for conn in psutil.net_connections(kind="inet4"):
                    if conn.laddr and conn.pid:
                        if conn.type == socket.SOCK_STREAM:
                            tcp_rows.append((int(conn.laddr.port), int(conn.pid)))
                        elif conn.type == socket.SOCK_DGRAM:
                            udp_rows.append((int(conn.laddr.port), int(conn.pid)))
            except Exception:
                pass

        cutoff = now - self.cache_ttl_sec
        with self._lock:
            self._pid_names = pid_names
            self._running_names = set(pid_names.values())
            for port, pid in tcp_rows:
                name = pid_names.get(pid, "")
                if name:
                    self._tcp_ports[port] = (pid, name, now)
            for port, pid in udp_rows:
                name = pid_names.get(pid, "")
                if name:
                    self._udp_ports[port] = (pid, name, now)

            # Expire stale socket cache entries
            self._tcp_ports = {
                p: v for p, v in self._tcp_ports.items() if v[2] >= cutoff
            }
            self._udp_ports = {
                p: v for p, v in self._udp_ports.items() if v[2] >= cutoff
            }
            self._last_refresh_count = len(self._tcp_ports) + len(self._udp_ports)

    def _refresh_loop(self) -> None:
        while not self._stop_event.is_set():
            try:
                self._refresh_once()
            except Exception:
                pass
            self._wake_event.wait(timeout=self.refresh_interval_sec)
            self._wake_event.clear()

    def lookup(self, proto: str, local_port: int) -> Tuple[Optional[int], str]:
        """O(1) non-blocking cache lookup. Triggers background refresh on miss."""
        if local_port <= 0:
            return None, ""
        with self._lock:
            table = self._tcp_ports if proto == "TCP" else self._udp_ports
            entry = table.get(local_port)
        if entry is not None:
            return entry[0], entry[1]
        # Signal background thread to refresh immediately without blocking this packet.
        self._wake_event.set()
        return None, ""

    def lookup_sync(self, proto: str, local_port: int) -> Tuple[Optional[int], str]:
        """Cache lookup with instant synchronous refresh on miss (prevents packet #1 leaks on UDP 27015)."""
        if local_port <= 0:
            return None, ""
        with self._lock:
            table = self._tcp_ports if proto == "TCP" else self._udp_ports
            entry = table.get(local_port)
        if entry is not None:
            return entry[0], entry[1]
        try:
            self._refresh_once()
        except Exception:
            pass
        with self._lock:
            table = self._tcp_ports if proto == "TCP" else self._udp_ports
            entry = table.get(local_port)
        if entry is not None:
            return entry[0], entry[1]
        return None, ""

    def is_process_running(self, exe_name: str) -> bool:
        target = exe_name.strip().lower()
        if not target:
            return False
        with self._lock:
            return target in self._running_names

    def stats(self) -> Dict[str, Any]:
        with self._lock:
            return {
                "socket_mapper_backend": self._backend,
                "cached_tcp_sockets": len(self._tcp_ports),
                "cached_udp_sockets": len(self._udp_ports),
            }

    def stop(self) -> None:
        self._stop_event.set()
        self._wake_event.set()
        self._thread.join(timeout=1.5)


class ProcessFilter:
    """Thread-safe configurable target executable filter."""

    def __init__(self, config: Dict[str, Any], save_fn: Callable[[], None]) -> None:
        self._config = config
        self._save_fn = save_fn
        self._lock = threading.RLock()
        self.enabled: bool = True
        self.target_processes: Set[str] = set()
        self.unmatched_action: str = "bypass"
        self.match_icmp: bool = False
        self._load_from_config()

    def _load_from_config(self) -> None:
        with self._lock:
            pcfg = self._config.get("process_filter", {})
            self.enabled = bool(pcfg.get("enabled", True))
            self.target_processes = {
                str(p).strip().lower()
                for p in pcfg.get("target_processes", [])
                if str(p).strip()
            }
            unmatched = str(pcfg.get("unmatched_action", "bypass")).strip().lower()
            if unmatched not in ("bypass", "apply_rules"):
                unmatched = "bypass"
            self.unmatched_action = unmatched
            self.match_icmp = bool(pcfg.get("match_icmp", False))

    def should_apply_delay_rules(self, proto: str, process_name: str) -> Tuple[bool, str]:
        """Return (should_evaluate_geoip_rules, reason_tag)."""
        with self._lock:
            if not self.enabled:
                return True, "filter_off"
            if proto == "ICMP":
                if self.match_icmp:
                    return True, "icmp_matched"
                return (self.unmatched_action == "apply_rules"), "icmp_unmatched"
            pname = process_name.strip().lower()
            if pname and pname in self.target_processes:
                return True, f"proc:{pname}"
            return (self.unmatched_action == "apply_rules"), (
                f"unmatched:{pname or 'unknown'}"
            )

    def replace_from_dict(self, pcfg: Dict[str, Any], save: bool = False) -> Dict[str, Any]:
        with self._lock:
            self._config["process_filter"] = copy.deepcopy(pcfg)
            self._load_from_config()
            if save:
                self._save_fn()
            return self.snapshot()

    def update(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        with self._lock:
            pcfg = self._config.setdefault(
                "process_filter",
                {
                    "enabled": True,
                    "target_processes": [],
                    "unmatched_action": "bypass",
                    "match_icmp": False,
                    "refresh_interval_ms": 250,
                    "cache_ttl_sec": 5.0,
                },
            )
            if "enabled" in payload:
                pcfg["enabled"] = bool(payload["enabled"])
            if "unmatched_action" in payload:
                ua = str(payload["unmatched_action"]).strip().lower()
                if ua not in ("bypass", "apply_rules"):
                    raise ValueError("unmatched_action must be 'bypass' or 'apply_rules'")
                pcfg["unmatched_action"] = ua
            if "match_icmp" in payload:
                pcfg["match_icmp"] = bool(payload["match_icmp"])
            if "target_processes" in payload:
                vals = payload["target_processes"]
                if not isinstance(vals, list):
                    raise ValueError("target_processes must be a list of strings")
                clean = [str(v).strip().lower() for v in vals if str(v).strip()]
                mode = str(payload.get("mode", "replace")).strip().lower()
                current = [str(v).strip().lower() for v in pcfg.get("target_processes", [])]
                if mode == "replace":
                    pcfg["target_processes"] = clean
                elif mode == "add":
                    seen = set(current)
                    pcfg["target_processes"] = current + [c for c in clean if c not in seen]
                elif mode == "remove":
                    rem = set(clean)
                    pcfg["target_processes"] = [c for c in current if c not in rem]
                else:
                    raise ValueError("mode must be 'replace', 'add', or 'remove'")

            self._load_from_config()
            if payload.get("save"):
                self._save_fn()
            return self.snapshot()

    def snapshot(self) -> Dict[str, Any]:
        with self._lock:
            return {
                "enabled": self.enabled,
                "target_processes": sorted(self.target_processes),
                "unmatched_action": self.unmatched_action,
                "match_icmp": self.match_icmp,
            }


class VisualPingDisplay:
    """
    Display-only ping formatter/adjuster for logs, status output, and telemetry.
    Completely decoupled from PolicyEngine and PacketDelayQueue; never alters
    real packet delay or WinDivert release timers.
    """

    def __init__(self, config: Dict[str, Any], save_fn: Callable[[], None]) -> None:
        self._config = config
        self._save_fn = save_fn
        self._lock = threading.RLock()
        self.enabled: bool = False
        self.visual_ping_offset_ms: int = 0
        self.display_ping_override_ms: Optional[int] = None
        self.min_display_ping_ms: int = 1
        self._load_from_config()

    def _load_from_config(self) -> None:
        with self._lock:
            vcfg = self._config.get("visual_ping", {})
            self.enabled = bool(vcfg.get("enabled", False))
            self.visual_ping_offset_ms = int(vcfg.get("visual_ping_offset_ms", 0))
            override = vcfg.get("display_ping_override_ms")
            self.display_ping_override_ms = (
                None if override is None else max(0, int(override))
            )
            self.min_display_ping_ms = max(0, int(vcfg.get("min_display_ping_ms", 1)))

    def replace_from_dict(self, vcfg: Dict[str, Any], save: bool = False) -> Dict[str, Any]:
        with self._lock:
            self._config["visual_ping"] = copy.deepcopy(vcfg)
            self._load_from_config()
            if save:
                self._save_fn()
            return self.snapshot()

    def update(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        with self._lock:
            vcfg = self._config.setdefault(
                "visual_ping",
                {
                    "enabled": False,
                    "visual_ping_offset_ms": 0,
                    "display_ping_override_ms": None,
                    "min_display_ping_ms": 1,
                },
            )
            if "enabled" in payload:
                vcfg["enabled"] = bool(payload["enabled"])
            if "visual_ping_offset_ms" in payload:
                vcfg["visual_ping_offset_ms"] = int(payload["visual_ping_offset_ms"])
            if "display_ping_override_ms" in payload:
                ov = payload["display_ping_override_ms"]
                vcfg["display_ping_override_ms"] = None if ov is None else max(0, int(ov))
            if "min_display_ping_ms" in payload:
                vcfg["min_display_ping_ms"] = max(0, int(payload["min_display_ping_ms"]))

            self._load_from_config()
            if payload.get("save"):
                self._save_fn()
            return self.snapshot()

    def compute_display_ping_ms(
        self, measured_rtt_ms: Optional[float]
    ) -> Optional[float]:
        with self._lock:
            if not self.enabled:
                return round(measured_rtt_ms, 1) if measured_rtt_ms is not None else None
            if self.display_ping_override_ms is not None:
                return float(max(self.min_display_ping_ms, self.display_ping_override_ms))
            if measured_rtt_ms is None:
                return None
            adjusted = measured_rtt_ms + self.visual_ping_offset_ms
            return round(float(max(self.min_display_ping_ms, adjusted)), 1)

    def format_ping_metrics(self, measured_rtt_ms: Optional[float]) -> str:
        measured_str = (
            f"{measured_rtt_ms:.1f}ms" if measured_rtt_ms is not None else "pending"
        )
        display_ms = self.compute_display_ping_ms(measured_rtt_ms)
        with self._lock:
            is_enabled = self.enabled
            is_override = self.display_ping_override_ms is not None
        if not is_enabled:
            return f"measured={measured_str}"
        display_str = f"{display_ms:.1f}ms" if display_ms is not None else "pending"
        tag = "override" if is_override else "visual"
        return f"measured={measured_str}, display={display_str} ({tag})"

    def snapshot(self) -> Dict[str, Any]:
        with self._lock:
            return {
                "enabled": self.enabled,
                "visual_ping_offset_ms": self.visual_ping_offset_ms,
                "display_ping_override_ms": self.display_ping_override_ms,
                "min_display_ping_ms": self.min_display_ping_ms,
            }


class PolicyEngine:
    """Thread-safe GeoIP + IP/CIDR policy state supporting live control updates."""

    def __init__(self, config: Dict[str, Any], config_path: str) -> None:
        self.config_path = config_path
        self.config: Dict[str, Any] = copy.deepcopy(config)
        self._lock = threading.RLock()

        self.global_enabled: bool = True
        self.ban_mode: str = "delay"  # "delay" or "drop"
        self.strict_whitelist: bool = False
        self.dry_run: bool = False
        self.extra_delay_ms: int = 1000
        self.ping_floor_ms: int = 0
        self.jitter_ms: int = 0
        self.loss_pct: int = 0
        self.drop_loss_pct: int = 95
        self._drop_credits: Dict[str, float] = {}
        self.delay_direction: str = "outbound"
        self.city_custom_delays: Dict[str, int] = {}
        self.rules_changed_ts: float = time.monotonic()
        self.panic_resume_at: float = 0.0
        self._pre_panic_ban_mode: str = "drop"
        self._pre_panic_delay_ms: int = 1000

        self.bypass_cities: Set[str] = set()
        self.bypass_networks: List[ipaddress.IPv4Network] = []
        self.delayed_countries: Set[str] = set()
        self.delayed_cities: Set[str] = set()
        self.delayed_networks: List[ipaddress.IPv4Network] = []

        self._discovered_dirty: bool = False
        self._last_discovered_save: float = 0.0
        self._flush_callback: Optional[Callable[[], None]] = None
        self._config_history: List[Dict[str, Any]] = []
        self._rebuild()

    def set_flush_callback(self, cb: Callable[[], None]) -> None:
        self._flush_callback = cb

    def _trigger_flush(self) -> None:
        if self._flush_callback is not None:
            self._flush_callback()

    @staticmethod
    def _parse_ipv4_nets(entries: List[str]) -> List[ipaddress.IPv4Network]:
        nets: List[ipaddress.IPv4Network] = []
        for raw in entries:
            item = str(raw).strip()
            if not item or item.startswith("#"):
                continue
            try:
                net = ipaddress.ip_network(item, strict=False)
                if isinstance(net, ipaddress.IPv4Network):
                    nets.append(net)
            except ValueError:
                log.warning("Ignoring invalid IPv4/CIDR entry: %s", item)
        return nets

    def _rebuild(self) -> None:
        with self._lock:
            delay_cfg = self.config.get("delay", {})
            self.global_enabled = bool(delay_cfg.get("global_enabled", True))
            bmode = str(delay_cfg.get("ban_mode", "delay")).strip().lower()
            if bmode not in ("delay", "drop"):
                bmode = "delay"
            self.ban_mode = bmode
            self.strict_whitelist = bool(delay_cfg.get("strict_whitelist", False))
            self.dry_run = bool(delay_cfg.get("dry_run", False))
            self.extra_delay_ms = max(0, int(delay_cfg.get("extra_delay_ms", 1000)))
            self.ping_floor_ms = max(0, min(1500, int(delay_cfg.get("ping_floor_ms", 0))))
            self.jitter_ms = max(0, min(500, int(delay_cfg.get("jitter_ms", 0))))
            self.loss_pct = max(0, min(100, int(delay_cfg.get("loss_pct", 0))))
            self.drop_loss_pct = max(1, min(100, int(delay_cfg.get("drop_loss_pct", 95))))
            raw_cd = delay_cfg.get("city_custom_delays", {})
            if isinstance(raw_cd, dict):
                self.city_custom_delays = {
                    _norm_geo_name(k): max(0, int(v))
                    for k, v in raw_cd.items()
                    if str(k).strip() and int(v) > 0
                }
            else:
                self.city_custom_delays = {}
            direction = str(delay_cfg.get("delay_direction", "outbound")).lower()
            if direction not in ("split", "outbound", "inbound"):
                direction = "outbound"
            self.delay_direction = direction

            self.bypass_cities = {
                _norm_geo_name(c)
                for c in self.config.get("bypass_cities", [])
                if str(c).strip()
            }
            self.bypass_networks = self._parse_ipv4_nets(
                self.config.get("bypass_ips", [])
            )

            delayed_cfg = self.config.get("delayed_rules", {})
            self.delayed_countries = {
                _norm_geo_name(c)
                for c in delayed_cfg.get("countries", [])
                if str(c).strip()
            }
            self.delayed_cities = {
                _norm_geo_name(c)
                for c in delayed_cfg.get("cities", [])
                if str(c).strip()
            }
            self.delayed_networks = self._parse_ipv4_nets(
                delayed_cfg.get("ips", [])
            )

    def evaluate(
        self,
        ip_str: str,
        geo: Optional[GeoInfo],
        proto: str = "",
        port: int = 0,
        is_outbound: Optional[bool] = None,
    ) -> Tuple[int, str, str]:
        """Return (total_rtt_delay_ms, verdict['pass'|'delay'|'drop'], action_label)."""
        # Always protect DNS (UDP 53) regardless of ban_mode or rules.
        if proto == "UDP" and port == 53:
            return 0, "pass", "BYPASS 0 ms (dns:53)"

        try:
            ip_obj = ipaddress.IPv4Address(ip_str)
        except ValueError:
            return 0, "pass", "PASS (non-ipv4)"

        with self._lock:
            for net in self.bypass_networks:
                if ip_obj in net:
                    return 0, "pass", "BYPASS 0 ms (bypass_ip)"

            city_l = _norm_geo_name(geo.city) if geo else ""
            country_l = _norm_geo_name(geo.country) if geo else ""

            if city_l and city_l in self.bypass_cities:
                return 0, "pass", f"BYPASS 0 ms (city:{geo.city})"

            if not self.global_enabled:
                return 0, "pass", "PASS 0 ms (global_off)"

            # Per-city custom soft delay (e.g. Novosibirsk +120ms) takes priority over global DROP
            if city_l and city_l in self.city_custom_delays:
                c_ms = self.city_custom_delays[city_l]
                if c_ms > 0:
                    prefix = "SHADOW DELAY" if self.dry_run else "DELAY"
                    return c_ms, "delay", f"{prefix} +{c_ms} ms (soft:{geo.city})"

            if self.ban_mode == "delay" and self.extra_delay_ms <= 0:
                return 0, "pass", "PASS 0 ms (0ms)"

            matched_reason: Optional[str] = None
            for net in self.delayed_networks:
                if ip_obj in net:
                    matched_reason = "ip"
                    break

            if matched_reason is None and city_l and city_l in self.delayed_cities:
                matched_reason = f"city:{geo.city}"

            if matched_reason is None and country_l and country_l in self.delayed_countries:
                matched_reason = f"country:{geo.country}"

            if matched_reason is None and self.strict_whitelist and proto == "UDP":
                matched_reason = "strict:whitelist"

            if matched_reason is not None:
                if self.ban_mode == "drop":
                    dlp = self.drop_loss_pct
                    if dlp >= 100:
                        prefix = "SHADOW DROP" if self.dry_run else "DROP 100%"
                        return 0, "drop", f"{prefix} ({matched_reason})"
                    if is_outbound is False:
                        # Let inbound replies to intentionally allowed probes pass through
                        # (so partial loss e.g. 95%/99% does not double-drop on inbound).
                        eff_ms = self.extra_delay_ms
                        if eff_ms > 0:
                            prefix = "SHADOW REPLY" if self.dry_run else f"DROP {dlp}% REPLY"
                            return eff_ms, "delay", f"{prefix} ({matched_reason})"
                        return 0, "pass", f"DROP {dlp}% REPLY ({matched_reason})"
                    if is_outbound is None:
                        prefix = "SHADOW DROP" if self.dry_run else f"DROP {dlp}%"
                        return 0, "drop", f"{prefix} ({matched_reason})"
                    if len(self._drop_credits) > 4096:
                        self._drop_credits.clear()
                    credit = self._drop_credits.get(ip_str, 0.0) + (100 - dlp)
                    if credit >= 100.0:
                        self._drop_credits[ip_str] = credit - 100.0
                        eff_ms = self.extra_delay_ms
                        if eff_ms > 0:
                            prefix = "SHADOW PASS" if self.dry_run else f"DROP {dlp}% PASS +{eff_ms}ms"
                            return eff_ms, "delay", f"{prefix} ({matched_reason})"
                        prefix = "SHADOW PASS" if self.dry_run else f"DROP {dlp}% PASS"
                        return 0, "pass", f"{prefix} ({matched_reason})"
                    self._drop_credits[ip_str] = credit
                    prefix = "SHADOW DROP" if self.dry_run else f"DROP {dlp}%"
                    return 0, "drop", f"{prefix} ({matched_reason})"
                if self.loss_pct > 0 and random.random() * 100.0 < self.loss_pct:
                    prefix = "SHADOW LOSS" if self.dry_run else "DROP SIM"
                    return 0, "drop", f"{prefix} {self.loss_pct}% ({matched_reason})"
                eff_ms = self.extra_delay_ms
                if self.jitter_ms > 0:
                    eff_ms = max(1, int(round(eff_ms + random.uniform(-self.jitter_ms, self.jitter_ms))))
                prefix = "SHADOW DELAY" if self.dry_run else "DELAY"
                return (
                    eff_ms,
                    "delay",
                    f"{prefix} +{eff_ms} ms ({matched_reason})",
                )

            return 0, "pass", "PASS 0 ms"

    def is_geo_city_banned(self, geo: Optional[GeoInfo]) -> bool:
        """Return True if this GeoIP city is currently banned by PolicyEngine."""
        if geo is None or not geo.city:
            return False
        city_l = _norm_geo_name(geo.city)
        with self._lock:
            if not self.global_enabled:
                return False
            if city_l in self.bypass_cities:
                return False
            if city_l in self.delayed_cities:
                return True
            if self.strict_whitelist:
                return True
            return False

    def packet_delay_sec(self, total_delay_ms: int, is_outbound: bool) -> float:
        if total_delay_ms <= 0:
            return 0.0
        with self._lock:
            direction = self.delay_direction
        total_sec = total_delay_ms / 1000.0
        if direction == "outbound":
            return total_sec if is_outbound else 0.0
        if direction == "inbound":
            return 0.0 if is_outbound else total_sec
        return total_sec / 2.0

    def panic_reset(self, auto_resume_min: int = 0) -> Dict[str, Any]:
        with self._lock:
            if self.global_enabled:
                self._pre_panic_ban_mode = self.ban_mode
                self._pre_panic_delay_ms = max(1000, self.extra_delay_ms)
            self.config.setdefault("delay", {})["global_enabled"] = False
            self.config["delay"]["extra_delay_ms"] = 0
            self.config["delay"]["ban_mode"] = "delay"
            mins = max(0, min(240, int(auto_resume_min or 0)))
            self.panic_resume_at = (time.monotonic() + mins * 60.0) if mins > 0 else 0.0
            self._rebuild()
        self._trigger_flush()
        log.warning(
            "PANIC RESET triggered: global_enabled=False, held packets flushed (auto_resume=%dm)",
            mins,
        )
        return self.status_snapshot()

    def check_auto_resume(self) -> bool:
        with self._lock:
            if self.panic_resume_at <= 0.0 or time.monotonic() < self.panic_resume_at:
                return False
            self.panic_resume_at = 0.0
            dcfg = self.config.setdefault("delay", {})
            dcfg["global_enabled"] = True
            dcfg["ban_mode"] = self._pre_panic_ban_mode or "drop"
            dcfg["extra_delay_ms"] = self._pre_panic_delay_ms or 1000
            self.rules_changed_ts = time.monotonic()
            self._rebuild()
        print(
            f"\n{Ansi.BOLD}{Ansi.GREEN}AUTO-RESUME:{Ansi.RESET} "
            f"PANIC timer expired -> filter re-armed ({self.ban_mode.upper()}).\n",
            flush=True,
        )
        return True

    def apply_toggle(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        should_flush = False
        with self._lock:
            delay_cfg = self.config.setdefault("delay", {})
            if "global_enabled" in payload:
                new_global = bool(payload["global_enabled"])
                if not new_global:
                    should_flush = True
                else:
                    self.panic_resume_at = 0.0
                delay_cfg["global_enabled"] = new_global

            if "ban_mode" in payload:
                new_mode = str(payload["ban_mode"]).strip().lower()
                if new_mode not in ("delay", "drop"):
                    raise ValueError("ban_mode must be 'delay' or 'drop'")
                if new_mode != self.ban_mode:
                    should_flush = True
                delay_cfg["ban_mode"] = new_mode

            if "strict_whitelist" in payload:
                new_strict = bool(payload["strict_whitelist"])
                if new_strict != self.strict_whitelist:
                    should_flush = True
                delay_cfg["strict_whitelist"] = new_strict

            if "dry_run" in payload:
                new_dry = bool(payload["dry_run"])
                if new_dry != self.dry_run:
                    should_flush = True
                delay_cfg["dry_run"] = new_dry

            if "jitter_ms" in payload:
                delay_cfg["jitter_ms"] = max(0, min(500, int(payload["jitter_ms"])))

            if "ping_floor_ms" in payload:
                delay_cfg["ping_floor_ms"] = max(0, min(1500, int(payload["ping_floor_ms"])))

            if "loss_pct" in payload:
                delay_cfg["loss_pct"] = max(0, min(100, int(payload["loss_pct"])))

            if "drop_loss_pct" in payload:
                new_dlp = max(1, min(100, int(payload["drop_loss_pct"])))
                if new_dlp != self.drop_loss_pct:
                    self._drop_credits.clear()
                    should_flush = True
                delay_cfg["drop_loss_pct"] = new_dlp

            if "nsk_custom_delay_ms" in payload:
                nsk_ms = max(0, min(3000, int(payload["nsk_custom_delay_ms"])))
                cd = delay_cfg.setdefault("city_custom_delays", {})
                if nsk_ms > 0:
                    cd["novosibirsk"] = nsk_ms
                else:
                    cd.pop("novosibirsk", None)
                should_flush = True

            if "extra_delay_ms" in payload:
                new_ms = max(0, int(payload["extra_delay_ms"]))
                if new_ms < self.extra_delay_ms or new_ms == 0:
                    should_flush = True
                delay_cfg["extra_delay_ms"] = new_ms

            if "delay_direction" in payload:
                direction = str(payload["delay_direction"]).lower()
                if direction not in ("split", "outbound", "inbound"):
                    raise ValueError("delay_direction must be 'split', 'outbound', or 'inbound'")
                delay_cfg["delay_direction"] = direction

            self.rules_changed_ts = time.monotonic()
            self._rebuild()
            if payload.get("save"):
                self.save_to_disk()

        if should_flush:
            self._trigger_flush()
        return self.status_snapshot()

    def update_rules(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        target = str(payload.get("target", "")).strip().lower()
        mode = str(payload.get("mode", "add")).strip().lower()
        values = payload.get("values")
        if not isinstance(values, list):
            raise ValueError("Payload requires 'values' (list[str])")
        clean_vals = [str(v).strip() for v in values if str(v).strip()]

        with self._lock:
            delayed_cfg = self.config.setdefault(
                "delayed_rules", {"countries": [], "cities": [], "ips": []}
            )
            if target == "bypass_cities":
                current = list(self.config.get("bypass_cities", []))
            elif target == "bypass_ips":
                current = list(self.config.get("bypass_ips", []))
            elif target == "delayed_countries":
                current = list(delayed_cfg.get("countries", []))
            elif target == "delayed_cities":
                current = list(delayed_cfg.get("cities", []))
            elif target == "delayed_ips":
                current = list(delayed_cfg.get("ips", []))
            else:
                raise ValueError(
                    "target must be one of: bypass_cities, bypass_ips, "
                    "delayed_countries, delayed_cities, delayed_ips"
                )

            if mode == "replace":
                updated = clean_vals
            elif mode == "add":
                seen = {x.lower() for x in current}
                updated = current + [v for v in clean_vals if v.lower() not in seen]
            elif mode == "remove":
                rem = {x.lower() for x in clean_vals}
                updated = [v for v in current if v.lower() not in rem]
            else:
                raise ValueError("mode must be 'replace', 'add', or 'remove'")

            if target == "bypass_cities":
                self.config["bypass_cities"] = updated
            elif target == "bypass_ips":
                self.config["bypass_ips"] = updated
            elif target == "delayed_countries":
                delayed_cfg["countries"] = updated
            elif target == "delayed_cities":
                delayed_cfg["cities"] = updated
            elif target == "delayed_ips":
                delayed_cfg["ips"] = updated

            self.rules_changed_ts = time.monotonic()
            self._rebuild()
            if payload.get("save"):
                self.save_to_disk()

        self._trigger_flush()
        return self.status_snapshot()

    def replace_policy(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        with self._lock:
            if "delay" in payload and isinstance(payload["delay"], dict):
                self.config["delay"] = copy.deepcopy(payload["delay"])
            if "bypass_cities" in payload and isinstance(payload["bypass_cities"], list):
                self.config["bypass_cities"] = list(payload["bypass_cities"])
            if "bypass_ips" in payload and isinstance(payload["bypass_ips"], list):
                self.config["bypass_ips"] = list(payload["bypass_ips"])
            if "delayed_rules" in payload and isinstance(payload["delayed_rules"], dict):
                self.config["delayed_rules"] = copy.deepcopy(payload["delayed_rules"])
            self.rules_changed_ts = time.monotonic()
            self._rebuild()
            if payload.get("save"):
                self.save_to_disk()

        self._trigger_flush()
        return self.status_snapshot()

    def record_discovered_ip(self, ip_str: str, geo: Optional[GeoInfo]) -> None:
        """Record discovered external IPs and /24 subnets by region for WireGuard Split-Tunnel."""
        if geo is None or not geo.has_country:
            return
        try:
            ip_obj = ipaddress.IPv4Address(ip_str)
            subnet_24 = str(ipaddress.IPv4Network(f"{ip_str}/24", strict=False))
        except ValueError:
            return

        region_key = geo.display()
        should_save = False
        with self._lock:
            for net in self.bypass_networks:
                if ip_obj in net:
                    return
            disc = self.config.setdefault("discovered_regions", {})
            bucket = disc.setdefault(region_key, {"ips": [], "subnets_24": []})
            changed = False
            if ip_str not in bucket["ips"]:
                bucket["ips"].append(ip_str)
                bucket["ips"].sort()
                changed = True
            if subnet_24 not in bucket["subnets_24"]:
                bucket["subnets_24"].append(subnet_24)
                bucket["subnets_24"].sort()
                changed = True
            if changed:
                self._discovered_dirty = True
                now = time.monotonic()
                if now - self._last_discovered_save >= 10.0:
                    self._last_discovered_save = now
                    self._discovered_dirty = False
                    should_save = True
        if should_save:
            try:
                self.save_to_disk(quiet=True)
            except OSError:
                pass

    def flush_discovered_to_disk(self) -> None:
        with self._lock:
            if not self._discovered_dirty:
                return
            self._discovered_dirty = False
        try:
            self.save_to_disk(quiet=True)
        except OSError:
            pass

    def clear_discovered(self) -> Dict[str, Any]:
        with self._lock:
            self.config["discovered_regions"] = {}
            self._discovered_dirty = False
            self.save_to_disk(quiet=True)
        return self.status_snapshot()

    def save_to_disk(self, quiet: bool = False) -> None:
        try:
            if os.path.isfile(self.config_path):
                with open(self.config_path, "r", encoding="utf-8") as prev_fh:
                    prev_cfg = json.load(prev_fh)
                self._config_history.append(prev_cfg)
                if len(self._config_history) > 3:
                    self._config_history = self._config_history[-3:]
        except Exception:
            pass
        tmp_path = f"{self.config_path}.tmp"
        with open(tmp_path, "w", encoding="utf-8") as fh:
            json.dump(self.config, fh, indent=2)
            fh.write("\n")
        os.replace(tmp_path, self.config_path)
        if not quiet:
            log.info("Saved updated config to %s", self.config_path)

    def undo_config(self) -> Dict[str, Any]:
        with self._lock:
            if not self._config_history:
                raise ValueError("No config backup available to undo")
            prev = self._config_history.pop()
            self.config.clear()
            self.config.update(prev)
            self.rules_changed_ts = time.monotonic()
            self._rebuild()
            tmp_path = f"{self.config_path}.tmp"
            with open(tmp_path, "w", encoding="utf-8") as fh:
                json.dump(self.config, fh, indent=2)
                fh.write("\n")
            os.replace(tmp_path, self.config_path)
        self._trigger_flush()
        return self.status_snapshot()

    def update_city_delay(self, city: str, delay_ms: int) -> Dict[str, Any]:
        c_key = _norm_geo_name(city)
        if not c_key:
            raise ValueError("City name is required")
        ms = max(0, min(3000, int(delay_ms or 0)))
        with self._lock:
            cd = self.config.setdefault("delay", {}).setdefault("city_custom_delays", {})
            if ms > 0:
                cd[c_key] = ms
            else:
                cd.pop(c_key, None)
            self.rules_changed_ts = time.monotonic()
            self._rebuild()
            self.save_to_disk(quiet=True)
        self._trigger_flush()
        return self.status_snapshot()

    def learn_whitelist(self, ips: List[str]) -> Dict[str, Any]:
        valid: List[str] = []
        for raw in ips:
            s = str(raw or "").strip()
            try:
                ipaddress.IPv4Address(s)
                valid.append(s)
            except ValueError:
                continue
        with self._lock:
            cur = list(self.config.get("bypass_ips", []))
            seen = {x.lower() for x in cur}
            added = 0
            for ip_s in valid:
                if ip_s.lower() not in seen:
                    cur.append(ip_s)
                    seen.add(ip_s.lower())
                    added += 1
            if added:
                self.config["bypass_ips"] = cur
                self.rules_changed_ts = time.monotonic()
                self._rebuild()
                self.save_to_disk(quiet=True)
        if added:
            self._trigger_flush()
        return {"added": added, "status": self.status_snapshot()}

    def update_webhook(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        with self._lock:
            wcfg = self.config.setdefault(
                "webhook",
                {
                    "enabled": False,
                    "discord_url": "",
                    "telegram_token": "",
                    "telegram_chat_id": "",
                    "on_sync_ready": True,
                    "on_ac_wave": False,
                },
            )
            if "enabled" in payload:
                wcfg["enabled"] = bool(payload["enabled"])
            if "discord_url" in payload:
                wcfg["discord_url"] = str(payload["discord_url"] or "").strip()
            if "telegram_token" in payload:
                wcfg["telegram_token"] = str(payload["telegram_token"] or "").strip()
            if "telegram_chat_id" in payload:
                wcfg["telegram_chat_id"] = str(payload["telegram_chat_id"] or "").strip()
            if "on_sync_ready" in payload:
                wcfg["on_sync_ready"] = bool(payload["on_sync_ready"])
            if "on_ac_wave" in payload:
                wcfg["on_ac_wave"] = bool(payload["on_ac_wave"])
            if payload.get("save", True):
                self.save_to_disk(quiet=True)
            return dict(wcfg)

    def send_webhook(self, title: str, message: str, force: bool = False) -> Dict[str, Any]:
        wcfg = self.config.get("webhook", {})
        if not force and not wcfg.get("enabled"):
            return {"ok": False, "skipped": True}
        sent: List[str] = []
        errors: List[str] = []
        d_url = str(wcfg.get("discord_url", "")).strip()
        if d_url.startswith("https://"):
            try:
                body = {"content": f"**{title}**\n{message}"}
                if requests is not None:
                    r = requests.post(d_url, json=body, timeout=5)
                    if r.status_code < 300:
                        sent.append("discord")
                    else:
                        errors.append(f"discord HTTP {r.status_code}")
                else:
                    import urllib.request
                    req = urllib.request.Request(
                        d_url,
                        data=json.dumps(body).encode("utf-8"),
                        headers={"Content-Type": "application/json"},
                        method="POST",
                    )
                    with urllib.request.urlopen(req, timeout=5):
                        sent.append("discord")
            except Exception as exc:
                errors.append(f"discord: {exc}")
        tg_tok = str(wcfg.get("telegram_token", "")).strip()
        tg_chat = str(wcfg.get("telegram_chat_id", "")).strip()
        if tg_tok and tg_chat:
            try:
                t_url = f"https://api.telegram.org/bot{tg_tok}/sendMessage"
                body = {"chat_id": tg_chat, "text": f"{title}\n{message}"}
                if requests is not None:
                    r = requests.post(t_url, json=body, timeout=5)
                    if r.status_code < 300:
                        sent.append("telegram")
                    else:
                        errors.append(f"telegram HTTP {r.status_code}")
            except Exception as exc:
                errors.append(f"telegram: {exc}")
        return {"ok": bool(sent) and not errors, "sent": sent, "errors": errors}

    def manage_profiles(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Create/delete/apply custom profiles strictly limited to VDK & NSK."""
        action = str(payload.get("action", "")).strip().lower()
        name = str(payload.get("name", "")).strip()[:40]
        with self._lock:
            profiles = self.config.setdefault("custom_profiles", [])
            if not isinstance(profiles, list):
                profiles = []
                self.config["custom_profiles"] = profiles

            if action == "save":
                if not name:
                    raise ValueError("Profile name is required")
                byp = {_norm_geo_name(c) for c in self.config.get("bypass_cities", [])}
                dc = {_norm_geo_name(c) for c in self.config.get("delayed_rules", {}).get("cities", [])}
                prof = {
                    "name": name,
                    "allow_vdk": ("vladivostok" in byp) or ("vladivostok" not in dc and not self.strict_whitelist),
                    "allow_nsk": ("novosibirsk" in byp) or ("novosibirsk" not in dc and not self.strict_whitelist),
                    "ban_mode": self.ban_mode,
                    "extra_delay_ms": self.extra_delay_ms,
                    "nsk_custom_delay_ms": self.city_custom_delays.get("novosibirsk", 0),
                    "strict_whitelist": self.strict_whitelist,
                    "dry_run": self.dry_run,
                }
                profiles[:] = [p for p in profiles if str(p.get("name", "")).lower() != name.lower()]
                profiles.append(prof)
                self.save_to_disk(quiet=True)
            elif action == "delete":
                profiles[:] = [p for p in profiles if str(p.get("name", "")).lower() != name.lower()]
                self.save_to_disk(quiet=True)
            elif action == "apply":
                target = next((p for p in profiles if str(p.get("name", "")).lower() == name.lower()), None)
                if target is None:
                    raise ValueError(f"Profile not found: {name}")
                # Enforce VDK/NSK-only constraint
                byp = []
                dc = [c for c in self.config.get("delayed_rules", {}).get("cities", []) if _norm_geo_name(c) not in ("vladivostok", "novosibirsk")]
                if target.get("allow_vdk", True):
                    byp.append("Vladivostok")
                else:
                    dc.append("Vladivostok")
                if target.get("allow_nsk", False):
                    byp.append("Novosibirsk")
                else:
                    dc.append("Novosibirsk")
                self.config["bypass_cities"] = byp
                self.config.setdefault("delayed_rules", {})["cities"] = dc
                dcfg = self.config.setdefault("delay", {})
                dcfg["global_enabled"] = True
                dcfg["ban_mode"] = target.get("ban_mode", "drop")
                dcfg["extra_delay_ms"] = int(target.get("extra_delay_ms", 1000))
                dcfg["strict_whitelist"] = bool(target.get("strict_whitelist", False))
                dcfg["dry_run"] = bool(target.get("dry_run", False))
                nsk_ms = max(0, int(target.get("nsk_custom_delay_ms", 0)))
                cd = dcfg.setdefault("city_custom_delays", {})
                if nsk_ms > 0:
                    cd["novosibirsk"] = nsk_ms
                else:
                    cd.pop("novosibirsk", None)
                self.rules_changed_ts = time.monotonic()
                self._rebuild()
                self.save_to_disk(quiet=True)
            else:
                raise ValueError("action must be 'save', 'delete', or 'apply'")
        self._trigger_flush()
        return self.status_snapshot()

    def export_backup(self) -> Dict[str, Any]:
        with self._lock:
            out = copy.deepcopy(self.config)
            if "control" in out and isinstance(out["control"], dict):
                out["control"] = {k: v for k, v in out["control"].items() if k != "auth_token"}
            return out

    def import_backup(self, data: Dict[str, Any]) -> Dict[str, Any]:
        if not isinstance(data, dict):
            raise ValueError("Backup must be a JSON object")
        with self._lock:
            for key in ("delay", "auto_safe", "hotkeys", "custom_profiles", "bypass_cities", "delayed_rules"):
                if key in data:
                    self.config[key] = copy.deepcopy(data[key])
            self.rules_changed_ts = time.monotonic()
            self._rebuild()
            self.save_to_disk()
        self._trigger_flush()
        return self.status_snapshot()

    def status_snapshot(self) -> Dict[str, Any]:
        with self._lock:
            delayed_cfg = self.config.get("delayed_rules", {})
            rem_panic = (
                max(0, int(round(self.panic_resume_at - time.monotonic())))
                if self.panic_resume_at > 0.0
                else 0
            )
            return {
                "global_enabled": self.global_enabled,
                "ban_mode": self.ban_mode,
                "strict_whitelist": self.strict_whitelist,
                "dry_run": self.dry_run,
                "extra_delay_ms": self.extra_delay_ms,
                "ping_floor_ms": self.ping_floor_ms,
                "jitter_ms": self.jitter_ms,
                "loss_pct": self.loss_pct,
                "drop_loss_pct": self.drop_loss_pct,
                "nsk_custom_delay_ms": self.city_custom_delays.get("novosibirsk", 0),
                "delay_direction": self.delay_direction,
                "panic_resume_in_sec": rem_panic,
                "rules_changed_ago_sec": round(
                    max(0.0, time.monotonic() - self.rules_changed_ts), 1
                ),
                "custom_profiles": copy.deepcopy(self.config.get("custom_profiles", [])),
                "bypass_cities": list(self.config.get("bypass_cities", [])),
                "bypass_ips": list(self.config.get("bypass_ips", [])),
                "delayed_rules": {
                    "countries": list(delayed_cfg.get("countries", [])),
                    "cities": list(delayed_cfg.get("cities", [])),
                    "ips": list(delayed_cfg.get("ips", [])),
                },
                "discovered_regions": copy.deepcopy(
                    self.config.get("discovered_regions", {})
                ),
            }


class PacketDelayQueue:
    """Non-blocking min-heap release queue that reinjects held WinDivert packets."""

    def __init__(
        self,
        send_fn: Callable[[Any], None],
        max_held_packets: int = 16384,
    ) -> None:
        self._send_fn = send_fn
        self._max_held = max_held_packets
        self._cond = threading.Condition()
        self._heap: List[Tuple[float, int, Any]] = []
        self._seq = 0
        self._stop = False
        self._thread = threading.Thread(
            target=self._run, name="packet-delay-release", daemon=True
        )
        self._thread.start()

    def held_count(self) -> int:
        with self._cond:
            return len(self._heap)

    def enqueue(self, packet: Any, delay_sec: float) -> None:
        if delay_sec <= 0.0:
            self._send_fn(packet)
            return

        release_ts = time.monotonic() + delay_sec
        with self._cond:
            if self._stop or len(self._heap) >= self._max_held:
                # Never blackhole packets if queue is full or shutting down.
                pass
            else:
                self._seq += 1
                heapq.heappush(self._heap, (release_ts, self._seq, packet))
                self._cond.notify()
                return
        self._send_fn(packet)

    def flush_all(self) -> int:
        """Immediately release and reinject every held packet."""
        drained: List[Tuple[float, int, Any]] = []
        with self._cond:
            while self._heap:
                drained.append(heapq.heappop(self._heap))
            self._cond.notify()

        for _, _, pkt in drained:
            self._send_fn(pkt)
        return len(drained)

    def stop_and_flush(self) -> None:
        with self._cond:
            self._stop = True
            self._cond.notify_all()
        self.flush_all()
        self._thread.join(timeout=2.0)

    def _run(self) -> None:
        while True:
            ready: List[Any] = []
            with self._cond:
                while not self._heap and not self._stop:
                    self._cond.wait(timeout=0.25)

                if self._stop and not self._heap:
                    return

                now = time.monotonic()
                while self._heap and self._heap[0][0] <= now:
                    ready.append(heapq.heappop(self._heap)[2])

                if not ready and self._heap and not self._stop:
                    wait_sec = max(0.0, self._heap[0][0] - now)
                    self._cond.wait(timeout=min(wait_sec, 0.25))

            for pkt in ready:
                self._send_fn(pkt)


def _packet_proto_and_port(packet: Any) -> Tuple[str, int]:
    if packet.tcp is not None:
        port = packet.dst_port if packet.is_outbound else packet.src_port
        return "TCP", int(port or 0)
    if packet.udp is not None:
        port = packet.dst_port if packet.is_outbound else packet.src_port
        return "UDP", int(port or 0)
    if packet.icmp is not None:
        return "ICMP", 0
    return "OTHER", 0


def _build_ipv4_udp_raw(
    src_ip: str,
    src_port: int,
    dst_ip: str,
    dst_port: int,
    payload: bytes,
) -> bytes:
    """Build a minimal valid IPv4 + UDP packet (checksums=0 for WinDivert recalculation)."""
    udp_len = 8 + len(payload)
    total_len = 20 + udp_len
    ip_hdr = struct.pack(
        "!BBHHHBBH4s4s",
        0x45,  # Version 4, IHL 5 (20 bytes)
        0,
        total_len,
        random.randint(1, 65535),
        0x4000,  # Don't Fragment
        64,  # TTL
        17,  # Protocol UDP
        0,  # Header checksum (recalculated by WinDivert)
        socket.inet_aton(src_ip),
        socket.inet_aton(dst_ip),
    )
    udp_hdr = struct.pack("!HHHH", src_port & 0xFFFF, dst_port & 0xFFFF, udp_len, 0)
    return ip_hdr + udp_hdr + payload


class LocalUdpRedirector:
    """
    User-space NAT/DNAT for redirecting outbound UDP traffic destined for target_ip
    (e.g. 5.101.218.35) to a local UDP listener on 127.0.0.1:<local_port> and injecting
    replies back inbound as if they came from target_ip:<orig_dst_port> (<1ms RTT).

    Zero loopback recursion: WinDivert uses '!loopback and ip and udp', so local
    127.0.0.1 proxy/echo sockets are never re-intercepted, while inbound replies are
    injected directly to the client's original interface with recalculated checksums.
    """

    def __init__(
        self,
        config: Dict[str, Any],
        save_fn: Callable[[], None],
    ) -> None:
        self._config = config
        self._save_fn = save_fn
        self._lock = threading.RLock()
        self._stop_event = threading.Event()
        self._inject_fn: Optional[Callable[[bytes, Any], None]] = None
        self._geoip_fn: Optional[Callable[[str], Optional[GeoInfo]]] = None
        self._is_banned_fn: Optional[Callable[[Optional[GeoInfo]], bool]] = None

        self.enabled: bool = True
        self.target_ip: str = "5.101.218.31"
        self.target_specs: List[str] = ["5.101.218.31", "5.101.218.35"]
        self._exact_ips: Set[str] = {"5.101.218.31", "5.101.218.35"}
        self._target_nets: List[ipaddress.IPv4Network] = []
        self.target_ports: Set[int] = {27015}
        self.local_host: str = "127.0.0.1"
        self.local_port: int = 27999
        self.echo_enabled: bool = True
        self.responder_mode: str = "probe"  # "probe" (0x01->0x02) or "echo"
        self.target_ping_ms: int = 0  # 0 = instant (<1ms), 1..100 = custom simulated RTT
        self.jitter_ms: float = 0.0
        self.humanize_curve: bool = False
        self.auto_geoip_cities: List[str] = []  # e.g. ["Vladivostok"], ["Novosibirsk"]
        self._auto_geoip_cities_l: Set[str] = set()
        self.auto_disable_min: int = 0
        self._disable_at_ts: float = 0.0

        # NAT table: (client_ip, client_src_port, orig_dst_ip, orig_dst_port) -> (proxy_sock, interface, sent_ts)
        self._nat_by_client: Dict[
            Tuple[str, int, str, int], Tuple[socket.socket, Any, float]
        ] = {}
        self._proxy_port_to_target: Dict[int, str] = {}
        self._redirected_out: int = 0
        self._injected_in: int = 0
        self._probe_replies: int = 0
        self._last_log_ts: float = 0.0
        self._last_rtt_ms: Optional[float] = None

        self._echo_sock: Optional[socket.socket] = None
        self._echo_thread: Optional[threading.Thread] = None
        self._load_from_config()
        if self.enabled and self.echo_enabled:
            self._ensure_echo_server()

    def set_inject_fn(self, fn: Callable[[bytes, Any], None]) -> None:
        self._inject_fn = fn

    def set_geoip_fn(self, fn: Callable[[str], Optional[GeoInfo]]) -> None:
        self._geoip_fn = fn

    def set_is_banned_fn(self, fn: Callable[[Optional[GeoInfo]], bool]) -> None:
        self._is_banned_fn = fn

    @staticmethod
    def _parse_target_specs(
        raw_val: Any,
    ) -> Tuple[List[str], Set[str], List[ipaddress.IPv4Network]]:
        tokens: List[str] = []
        if isinstance(raw_val, str):
            tokens = [t.strip() for t in re.split(r"[\s,;]+", raw_val) if t.strip()]
        elif isinstance(raw_val, (list, tuple, set)):
            for item in raw_val:
                if item is None:
                    continue
                for t in re.split(r"[\s,;]+", str(item)):
                    t = t.strip()
                    if t:
                        tokens.append(t)

        specs: List[str] = []
        exact_ips: Set[str] = set()
        nets: List[ipaddress.IPv4Network] = []
        seen: Set[str] = set()
        for tok in tokens:
            if "/" in tok:
                try:
                    net = ipaddress.IPv4Network(tok, strict=False)
                except ValueError:
                    continue
                norm = str(net)
                if norm in seen:
                    continue
                seen.add(norm)
                specs.append(norm)
                if net.prefixlen == 32:
                    exact_ips.add(str(net.network_address))
                else:
                    nets.append(net)
            else:
                try:
                    ip_obj = ipaddress.IPv4Address(tok)
                except ValueError:
                    continue
                norm = str(ip_obj)
                if norm in seen:
                    continue
                seen.add(norm)
                specs.append(norm)
                exact_ips.add(norm)
        return specs, exact_ips, nets

    def _matches_target_ip(self, remote_ip: str) -> bool:
        geo = self._geoip_fn(remote_ip) if self._geoip_fn is not None else None
        # Never spoof 1ms for a city that is currently banned on the Servers tab
        # (e.g. when Allow Novosibirsk is OFF / VDK Only is selected).
        if self._is_banned_fn is not None and self._is_banned_fn(geo):
            return False
        if remote_ip in self._exact_ips:
            return True
        if self._target_nets:
            try:
                ip_obj = ipaddress.IPv4Address(remote_ip)
            except ValueError:
                return False
            for net in self._target_nets:
                if ip_obj in net:
                    return True
        if self._auto_geoip_cities_l and geo is not None:
            if geo.city and geo.city.strip().lower() in self._auto_geoip_cities_l:
                return True
        return False

    def _load_from_config(self) -> None:
        with self._lock:
            rcfg = self._config.get("local_udp_redirect", {})
            self.enabled = bool(rcfg.get("enabled", True))
            raw_targets = rcfg.get("target_ips")
            if not raw_targets:
                raw_targets = rcfg.get("target_ip", "5.101.218.35")
            specs, exact_ips, nets = self._parse_target_specs(raw_targets)
            self.target_specs = specs
            self._exact_ips = exact_ips
            self._target_nets = nets
            self.target_ip = specs[0] if specs else ""
            raw_ports = rcfg.get("target_ports", [27015])
            self.target_ports = {
                int(p) for p in raw_ports if str(p).isdigit() and 1 <= int(p) <= 65535
            }
            self.local_host = str(rcfg.get("local_host", "127.0.0.1")).strip() or "127.0.0.1"
            self.local_port = max(1024, min(65535, int(rcfg.get("local_port", 27999))))
            self.echo_enabled = bool(rcfg.get("echo_enabled", True))
            mode = str(rcfg.get("responder_mode", "probe")).strip().lower()
            self.responder_mode = mode if mode in ("probe", "echo") else "probe"
            self.target_ping_ms = max(0, min(150, int(rcfg.get("target_ping_ms", 0) or 0)))
            self.jitter_ms = max(0.0, min(20.0, float(rcfg.get("jitter_ms", 0.0) or 0.0)))
            self.humanize_curve = bool(rcfg.get("humanize_curve", False))
            raw_cities = rcfg.get("auto_geoip_cities", [])
            if isinstance(raw_cities, str):
                raw_cities = [c.strip() for c in raw_cities.split(",") if c.strip()]
            self.auto_geoip_cities = [str(c).strip() for c in (raw_cities or []) if str(c).strip()]
            self._auto_geoip_cities_l = {c.lower() for c in self.auto_geoip_cities}
            self.auto_disable_min = max(0, min(240, int(rcfg.get("auto_disable_min", 0) or 0)))
            if self.enabled and self.auto_disable_min > 0 and self._disable_at_ts <= 0:
                self._disable_at_ts = time.monotonic() + self.auto_disable_min * 60.0
            elif not self.enabled or self.auto_disable_min == 0:
                self._disable_at_ts = 0.0

    def _stop_echo_server(self) -> None:
        sock = self._echo_sock
        self._echo_sock = None
        if sock is not None:
            try:
                sock.close()
            except Exception:
                pass

    def _ensure_echo_server(self) -> None:
        if self._echo_sock is not None:
            return
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sock.bind((self.local_host, self.local_port))
            sock.settimeout(0.5)
            self._echo_sock = sock
            self._echo_thread = threading.Thread(
                target=self._echo_loop,
                args=(sock,),
                name="local-udp-echo",
                daemon=True,
            )
            self._echo_thread.start()
            log.info(
                "Local UDP responder started on %s:%d (targets=%s, mode=%s)",
                self.local_host,
                self.local_port,
                ", ".join(self.target_specs) if self.target_specs else "none",
                self.responder_mode,
            )
        except OSError as exc:
            log.warning(
                "Could not bind local UDP responder on %s:%d (%s); external listener assumed.",
                self.local_host,
                self.local_port,
                exc,
            )

    def _build_reply_payload(self, data: bytes) -> Tuple[bytes, str]:
        """Build response payload for 32-byte probe packets (0x01 -> 0x02) or fallback echo."""
        if (
            self.responder_mode == "probe"
            and len(data) == 32
            and data[0] == 0xF0
            and data[1] == 0x01
            and data[2] == 0x01
            and data[3] == 0x20
        ):
            reply = bytearray(data)
            reply[1] = 0x02
            return bytes(reply), "probe"
        if self.responder_mode == "probe":
            return data, "echo-fallback"
        return data, "echo"

    def _compute_reply_delay_sec(self) -> float:
        base_ms = float(self.target_ping_ms)
        if base_ms <= 0.0:
            return 0.0
        jit = float(self.jitter_ms)
        if self.humanize_curve:
            sigma = jit if jit > 0.0 else max(0.6, min(2.5, base_ms * 0.06))
            delay_ms = random.gauss(base_ms, sigma)
        elif jit > 0.0:
            delay_ms = base_ms + random.uniform(-jit, jit)
        else:
            delay_ms = base_ms
        return max(0.0005, delay_ms / 1000.0)

    def _echo_loop(self, sock: socket.socket) -> None:
        def _send_delayed(s: socket.socket, pkt: bytes, dst: Any) -> None:
            try:
                if not self._stop_event.is_set() and self._echo_sock is s:
                    s.sendto(pkt, dst)
            except OSError:
                pass

        while not self._stop_event.is_set() and self._echo_sock is sock:
            try:
                data, addr = sock.recvfrom(65535)
                if not data:
                    continue
                reply, kind = self._build_reply_payload(data)
                delay_s = self._compute_reply_delay_sec()
                if delay_s > 0.0008:
                    t = threading.Timer(delay_s, _send_delayed, args=(sock, reply, addr))
                    t.daemon = True
                    t.start()
                else:
                    sock.sendto(reply, addr)
                now = time.monotonic()
                should_log = False
                with self._lock:
                    if kind == "probe":
                        self._probe_replies += 1
                        count = self._probe_replies
                    else:
                        count = self._injected_in + 1
                    if count == 1 or count % 10 == 0 or (now - self._last_log_ts) >= 2.0:
                        self._last_log_ts = now
                        should_log = True
                    target_ip = self._proxy_port_to_target.get(addr[1], self.target_ip)
                if should_log:
                    if kind == "probe":
                        sess_hex = data[8:16].hex()
                        seq = int.from_bytes(data[16:24], "big")
                        ts_us = int.from_bytes(data[24:32], "big")
                        log.debug(
                            "[LOCAL-RESPONDER] probe 0x01->0x02 target=%s seq=%d sess=%s ts=%dus (total=%d)",
                            target_ip,
                            seq,
                            sess_hex,
                            ts_us,
                            count,
                        )
                    else:
                        log.debug(
                            "[LOCAL-RESPONDER] %s target=%s len=%d (total=%d)",
                            kind,
                            target_ip,
                            len(reply),
                            count,
                        )
            except socket.timeout:
                continue
            except OSError:
                break

    def should_redirect(self, packet: Any, proto: str, remote_ip: str, port: int) -> bool:
        if not self.enabled or proto != "UDP" or not packet.is_outbound:
            return False
        if self._disable_at_ts > 0.0 and time.monotonic() >= self._disable_at_ts:
            with self._lock:
                self.enabled = False
                self._disable_at_ts = 0.0
                self._config.setdefault("local_udp_redirect", {})["enabled"] = False
            log.info("Make Vladivostok Ping 1ms auto-disabled by timer.")
            return False
        if self.target_ports and port not in self.target_ports:
            return False
        if not self._matches_target_ip(remote_ip):
            return False
        return True

    def self_test(self) -> Dict[str, Any]:
        """Send a real 32-byte 0x01 probe packet to target_ip:27015 and verify 0x02 reply."""
        target = self.target_ip or "5.101.218.31"
        if "/" in target:
            try:
                net = ipaddress.IPv4Network(target, strict=False)
                target = str(next(net.hosts(), net.network_address))
            except ValueError:
                target = "5.101.218.31"
        port = sorted(self.target_ports)[0] if self.target_ports else 27015
        sess = os.urandom(8)
        seq_b = (1).to_bytes(8, "big")
        ts_b = int(time.monotonic() * 1_000_000).to_bytes(8, "big")
        probe = bytes([0xF0, 0x01, 0x01, 0x20, 0, 0, 0, 0]) + sess + seq_b + ts_b
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(1.5)
        try:
            t0 = time.perf_counter()
            s.sendto(probe, (target, port))
            data, from_addr = s.recvfrom(1024)
            rtt_ms = round((time.perf_counter() - t0) * 1000.0, 2)
            ok = (
                len(data) == 32
                and data[0] == 0xF0
                and data[1] == 0x02
                and data[8:32] == probe[8:32]
            )
            return {
                "ok": ok,
                "target_ip": target,
                "from_ip": from_addr[0],
                "port": from_addr[1],
                "rtt_ms": rtt_ms,
                "reply_type": f"0x{data[1]:02x}" if len(data) > 1 else "none",
                "reply_len": len(data),
                "enabled": self.enabled,
            }
        except socket.timeout:
            return {
                "ok": False,
                "target_ip": target,
                "port": port,
                "error": "Timeout (1.5s) - check if 'Make Vladivostok Ping 1ms' is ON",
                "enabled": self.enabled,
            }
        except OSError as exc:
            return {"ok": False, "target_ip": target, "port": port, "error": str(exc), "enabled": self.enabled}
        finally:
            try:
                s.close()
            except Exception:
                pass

    def handle_outbound(self, packet: Any) -> None:
        """Forward outbound UDP payload to 127.0.0.1:<local_port> and inject reply inbound."""
        client_ip = str(packet.src_addr)
        client_port = int(packet.src_port or 0)
        orig_dst_ip = str(packet.dst_addr)
        orig_dst_port = int(packet.dst_port or 0)
        iface = packet.interface
        payload = bytes(packet.udp.payload) if packet.udp and packet.udp.payload else b""
        if not client_port or not orig_dst_port or not orig_dst_ip:
            return

        now = time.monotonic()
        key = (client_ip, client_port, orig_dst_ip, orig_dst_port)
        with self._lock:
            if self.echo_enabled and self._echo_sock is None:
                self._ensure_echo_server()
            entry = self._nat_by_client.get(key)
            if entry is None:
                psock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                psock.bind((self.local_host, 0))
                psock.settimeout(0.5)
                proxy_port = int(psock.getsockname()[1])
                self._nat_by_client[key] = (psock, iface, now)
                self._proxy_port_to_target[proxy_port] = orig_dst_ip
                threading.Thread(
                    target=self._reply_reader_loop,
                    args=(key, psock, proxy_port),
                    name=f"udp-nat-{client_port}",
                    daemon=True,
                ).start()
            else:
                psock = entry[0]
                self._nat_by_client[key] = (psock, iface, now)
            self._redirected_out += 1
            dest = (self.local_host, self.local_port)

        try:
            psock.sendto(payload, dest)
        except OSError:
            pass

    def _reply_reader_loop(
        self,
        key: Tuple[str, int, str, int],
        psock: socket.socket,
        proxy_port: int,
    ) -> None:
        client_ip, client_port, orig_dst_ip, orig_dst_port = key
        idle_ticks = 0
        try:
            while not self._stop_event.is_set():
                try:
                    reply_data, _ = psock.recvfrom(65535)
                except socket.timeout:
                    idle_ticks += 1
                    if idle_ticks >= 60:  # 30s idle NAT cleanup
                        break
                    continue
                except OSError:
                    break

                idle_ticks = 0
                with self._lock:
                    entry = self._nat_by_client.get(key)
                    if entry is None:
                        break
                    _, iface, sent_ts = entry
                    rtt_ms = round((time.monotonic() - sent_ts) * 1000.0, 2)
                    self._last_rtt_ms = rtt_ms
                    self._injected_in += 1

                if self._inject_fn is not None:
                    raw_pkt = _build_ipv4_udp_raw(
                        src_ip=orig_dst_ip,
                        src_port=orig_dst_port,
                        dst_ip=client_ip,
                        dst_port=client_port,
                        payload=reply_data,
                    )
                    self._inject_fn(raw_pkt, iface)
        finally:
            with self._lock:
                cur = self._nat_by_client.get(key)
                if cur is not None and cur[0] is psock:
                    self._nat_by_client.pop(key, None)
                self._proxy_port_to_target.pop(proxy_port, None)
            try:
                psock.close()
            except Exception:
                pass

    def update(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        with self._lock:
            rcfg = self._config.setdefault(
                "local_udp_redirect",
                {
                    "enabled": True,
                    "target_ip": "5.101.218.31",
                    "target_ips": ["5.101.218.31", "5.101.218.35"],
                    "target_ports": [27015],
                    "local_host": "127.0.0.1",
                    "local_port": 27999,
                    "echo_enabled": True,
                    "responder_mode": "probe",
                },
            )
            port_changed = False
            if "enabled" in payload:
                rcfg["enabled"] = bool(payload["enabled"])
            if "target_ips" in payload:
                specs, _, _ = self._parse_target_specs(payload["target_ips"])
                rcfg["target_ips"] = specs
                rcfg["target_ip"] = specs[0] if specs else ""
            elif "target_ip" in payload:
                specs, _, _ = self._parse_target_specs(payload["target_ip"])
                rcfg["target_ips"] = specs
                rcfg["target_ip"] = specs[0] if specs else ""
            if "local_port" in payload:
                new_p = max(1024, min(65535, int(payload["local_port"])))
                if new_p != self.local_port:
                    port_changed = True
                rcfg["local_port"] = new_p
            if "echo_enabled" in payload:
                rcfg["echo_enabled"] = bool(payload["echo_enabled"])
            if "responder_mode" in payload:
                m = str(payload["responder_mode"] or "probe").strip().lower()
                if m in ("probe", "echo"):
                    rcfg["responder_mode"] = m
            if "target_ping_ms" in payload:
                rcfg["target_ping_ms"] = max(0, min(150, int(payload["target_ping_ms"] or 0)))
            if "jitter_ms" in payload:
                rcfg["jitter_ms"] = max(0.0, min(20.0, float(payload["jitter_ms"] or 0.0)))
            if "humanize_curve" in payload:
                rcfg["humanize_curve"] = bool(payload["humanize_curve"])
            if "auto_geoip_cities" in payload:
                cval = payload["auto_geoip_cities"]
                if isinstance(cval, str):
                    cval = [x.strip() for x in cval.split(",") if x.strip()]
                rcfg["auto_geoip_cities"] = [str(x).strip() for x in (cval or []) if str(x).strip()]
            if "auto_disable_min" in payload:
                adm = max(0, min(240, int(payload["auto_disable_min"] or 0)))
                rcfg["auto_disable_min"] = adm
                self._disable_at_ts = (time.monotonic() + adm * 60.0) if (adm > 0 and rcfg.get("enabled", self.enabled)) else 0.0
            self._load_from_config()
            if port_changed or not self.enabled or not self.echo_enabled:
                self._stop_echo_server()
            if self.enabled and self.echo_enabled:
                self._ensure_echo_server()
            if payload.get("save"):
                self._save_fn()
            return self.snapshot()

    def snapshot(self) -> Dict[str, Any]:
        with self._lock:
            rem_sec = 0
            if self.enabled and self._disable_at_ts > 0.0:
                rem_sec = max(0, int(self._disable_at_ts - time.monotonic()))
            return {
                "enabled": self.enabled,
                "target_ip": self.target_ip,
                "target_ips": list(self.target_specs),
                "target_ports": sorted(self.target_ports),
                "local_host": self.local_host,
                "local_port": self.local_port,
                "echo_enabled": self.echo_enabled,
                "responder_mode": self.responder_mode,
                "target_ping_ms": self.target_ping_ms,
                "jitter_ms": self.jitter_ms,
                "humanize_curve": self.humanize_curve,
                "auto_geoip_cities": list(self.auto_geoip_cities),
                "auto_disable_min": self.auto_disable_min,
                "auto_disable_rem_sec": rem_sec,
                "redirected_out": self._redirected_out,
                "injected_in": self._injected_in,
                "probe_replies": self._probe_replies,
                "last_rtt_ms": self._last_rtt_ms,
                "active_mappings": len(self._nat_by_client),
            }

    def stop(self) -> None:
        self._stop_event.set()
        self._stop_echo_server()
        with self._lock:
            socks = [v[0] for v in self._nat_by_client.values()]
            self._nat_by_client.clear()
        for s in socks:
            try:
                s.close()
            except Exception:
                pass


class WinDivertInterceptor:
    """Transparent Windows network-layer interceptor with GeoIP logging and delay."""

    def __init__(
        self,
        config: Dict[str, Any],
        engine: PolicyEngine,
        resolver: GeoIPResolver,
        visual_ping: VisualPingDisplay,
        process_filter: ProcessFilter,
        local_redirector: Optional[LocalUdpRedirector] = None,
    ) -> None:
        self.config = config
        self.engine = engine
        self.resolver = resolver
        self.visual_ping = visual_ping
        self.process_filter = process_filter
        self.local_redirector = local_redirector
        if self.local_redirector is not None:
            self.local_redirector.set_inject_fn(self.inject_raw_inbound)
            self.local_redirector.set_geoip_fn(self.resolver.lookup)
            self.local_redirector.set_is_banned_fn(self.engine.is_geo_city_banned)
        self._session_start_ts: float = time.monotonic()
        self._known_ips_at_start: Set[str] = set()
        for _rk, _rv in (config.get("discovered_regions", {}) or {}).items():
            if isinstance(_rv, dict):
                for _ip in _rv.get("ips", []) or []:
                    self._known_ips_at_start.add(str(_ip))

        icfg = config.get("interceptor", {})
        self.filter_str = str(
            icfg.get(
                "windivert_filter",
                "!loopback and ip and udp",
            )
        )
        self.queue_len = int(icfg.get("queue_len", 8192))
        self.queue_time_ms = int(icfg.get("queue_time_ms", 2000))
        self.max_held_packets = int(icfg.get("max_held_packets", 16384))

        pcfg = config.get("process_filter", {})
        self.socket_mapper = ProcessSocketMapper(
            refresh_interval_ms=int(pcfg.get("refresh_interval_ms", 250)),
            cache_ttl_sec=float(pcfg.get("cache_ttl_sec", 5.0)),
        )

        self._send_lock = threading.Lock()
        self._handle: Any = None
        self._stop_event = threading.Event()
        self._capture_thread: Optional[threading.Thread] = None

        self._seen_lock = threading.Lock()
        self._logged_state: Dict[str, Tuple[str, str, str]] = {}
        self._outbound_probe_ts: Dict[str, float] = {}
        self._last_peer_pkt_ts: Dict[str, float] = {}
        self._burst_cooldown_until: Dict[str, float] = {}
        self._measured_rtt_ms: Dict[str, float] = {}
        self._peer_telemetry: Dict[str, Dict[str, Any]] = {}
        self._packets_total = 0
        self._packets_delayed = 0
        self._packets_dropped = 0
        self._packets_bypassed_process = 0
        self._last_ac_wave_ts: float = 0.0
        self._ac_wave_count: int = 0
        self._started_ts: float = time.monotonic()
        self._recent_logs: List[Dict[str, Any]] = []
        self._pps_sec_bucket: int = int(time.monotonic())
        self._pps_cur_drop: int = 0
        self._pps_cur_allow: int = 0
        self._pps_history: List[Dict[str, int]] = []
        self._port_stats: Dict[int, Dict[str, int]] = {}

        self.delay_queue = PacketDelayQueue(
            send_fn=self._safe_send, max_held_packets=self.max_held_packets
        )
        self.engine.set_flush_callback(self.delay_queue.flush_all)

    def _safe_send(self, packet: Any) -> None:
        with self._send_lock:
            if self._handle is not None:
                try:
                    self._handle.send(packet, recalculate_checksum=False)
                except Exception:
                    pass

    def inject_raw_inbound(self, raw_bytes: bytes, interface: Any) -> None:
        """Inject a constructed IPv4+UDP reply packet inbound with checksum recalculation."""
        if pydivert is None:
            return
        with self._send_lock:
            if self._handle is not None:
                try:
                    pkt = pydivert.Packet(
                        raw_bytes,
                        interface,
                        pydivert.Direction.INBOUND,
                    )
                    self._handle.send(pkt, recalculate_checksum=True)
                except Exception as exc:
                    log.debug("Inbound injection failed: %s", exc)

    def _record_rtt_sample(
        self,
        ip_str: str,
        is_outbound: bool,
        geo: Optional[GeoInfo],
        real_delay_ms: int,
        verdict: str = "pass",
        action: str = "PASS 0 ms",
        proto: str = "UDP",
        port: int = 0,
    ) -> Optional[float]:
        """Passive RTT estimator for telemetry/logs only (never affects real delay)."""
        now = time.monotonic()
        measured: Optional[float] = None
        with self._seen_lock:
            last_pkt = self._last_peer_pkt_ts.get(ip_str, 0.0)
            self._last_peer_pkt_ts[ip_str] = now

            if is_outbound:
                # Only arm RTT timer on the first packet of a fresh burst (no in-flight packets)
                # so overlapping UDP probe bursts never produce fake RTT % interval artifacts.
                pending_ts = self._outbound_probe_ts.get(ip_str)
                if pending_ts is not None and (now - pending_ts) > 3.0:
                    self._outbound_probe_ts.pop(ip_str, None)
                    pending_ts = None
                if (
                    verdict != "drop"
                    and pending_ts is None
                    and now >= self._burst_cooldown_until.get(ip_str, 0.0)
                    and (now - last_pkt) >= 1.5
                ):
                    self._outbound_probe_ts[ip_str] = now
                measured = self._measured_rtt_ms.get(ip_str)
            else:
                sent_ts = self._outbound_probe_ts.pop(ip_str, None)
                if sent_ts is not None:
                    sample_ms = (now - sent_ts) * 1000.0
                    if 1.0 <= sample_ms <= 3000.0:
                        prev = self._measured_rtt_ms.get(ip_str)
                        measured = (
                            sample_ms
                            if prev is None
                            else (prev * 0.5 + sample_ms * 0.5)
                        )
                        self._measured_rtt_ms[ip_str] = measured
                    # Ignore remaining packets from this burst until traffic goes quiet
                    self._burst_cooldown_until[ip_str] = now + 2.5
                if measured is None:
                    measured = self._measured_rtt_ms.get(ip_str)

            prev_hits = int((self._peer_telemetry.get(ip_str) or {}).get("hits", 0))
            self._peer_telemetry[ip_str] = {
                "ip": ip_str,
                "location": geo.display() if geo is not None else "Unknown / Unknown",
                "lat": geo.lat if geo is not None else None,
                "lon": geo.lon if geo is not None else None,
                "verdict": verdict,
                "action": action,
                "proto": proto,
                "port": port,
                "hits": prev_hits + 1,
                "is_new": ip_str not in self._known_ips_at_start,
                "real_delay_ms": real_delay_ms,
                "measured_rtt_ms": round(measured, 1) if measured is not None else None,
                "last_seen": now,
            }
        return measured

    def _log_ip(
        self,
        ip_str: str,
        proto: str,
        port: int,
        process_name: str,
        geo: GeoInfo,
        action: str,
        measured_rtt_ms: Optional[float] = None,
        enriched: bool = False,
    ) -> None:
        proc_label = process_name or "unknown"
        state = (proc_label, geo.display(), action)
        with self._seen_lock:
            prev = self._logged_state.get(ip_str)
            if prev == state:
                return
            if prev is not None and not enriched:
                return
            self._logged_state[ip_str] = state
            if measured_rtt_ms is None:
                measured_rtt_ms = self._measured_rtt_ms.get(ip_str)

        ping_str = self.visual_ping.format_ping_metrics(measured_rtt_ms)
        if enriched:
            suffix = f" {Ansi.CYAN}(HTTP enriched){Ansi.RESET}"
        elif geo.source == "mmdb_partial":
            suffix = f" {Ansi.DIM}(enriching city...){Ansi.RESET}"
        else:
            suffix = ""

        if action.startswith("DROP"):
            act_color = Ansi.BOLD + Ansi.RED
        elif action.startswith("DELAY"):
            act_color = Ansi.RED
        elif action.startswith("BYPASS"):
            act_color = Ansi.GREEN
        else:
            act_color = Ansi.DIM

        ts = time.strftime("%H:%M:%S")
        with self._seen_lock:
            self._recent_logs.insert(
                0,
                {
                    "t": ts,
                    "ip": ip_str,
                    "proto": proto,
                    "port": port,
                    "proc": proc_label,
                    "loc": geo.display(),
                    "action": action,
                },
            )
            del self._recent_logs[80:]
        print(
            f"{Ansi.DIM}{ts}{Ansi.RESET} "
            f"{Ansi.WHITE}{ip_str:<15}{Ansi.RESET} "
            f"{Ansi.CYAN}{proto:<4} {port:<5}{Ansi.RESET} "
            f"{Ansi.DIM}{proc_label:<18}{Ansi.RESET} "
            f"{geo.display():<26} "
            f"{act_color}{action}{Ansi.RESET}"
            f"{suffix}",
            flush=True,
        )

    def is_process_running(self, exe_name: str) -> bool:
        target = exe_name.strip().lower()
        if not target:
            return False
        with self._lock:
            return target in self._running_names

    def stats(self) -> Dict[str, Any]:
        now = time.monotonic()
        with self._seen_lock:
            seen_count = len(self._logged_state)
            recent_raw = sorted(
                self._peer_telemetry.values(),
                key=lambda item: item["last_seen"],
                reverse=True,
            )[:45]
            last_wave_ts = self._last_ac_wave_ts
            wave_count = self._ac_wave_count
        telemetry_peers: List[Dict[str, Any]] = []
        for item in recent_raw:
            m_rtt = item["measured_rtt_ms"]
            telemetry_peers.append(
                {
                    "ip": item["ip"],
                    "location": item["location"],
                    "lat": item.get("lat"),
                    "lon": item.get("lon"),
                    "verdict": item.get("verdict", "pass"),
                    "action": item.get("action", "PASS 0 ms"),
                    "proto": item.get("proto", "UDP"),
                    "port": item.get("port", 0),
                    "hits": int(item.get("hits", 1)),
                    "last_seen_ago_sec": round(max(0.0, now - item["last_seen"]), 1),
                    "real_delay_ms": item["real_delay_ms"],
                    "measured_rtt_ms": m_rtt,
                    "display_ping_ms": self.visual_ping.compute_display_ping_ms(m_rtt),
                }
            )
        data = self.resolver.stats()
        data.update(self.socket_mapper.stats())
        data.update(
            {
                "seen_external_ips": seen_count,
                "held_packets": self.delay_queue.held_count(),
                "packets_total": self._packets_total,
                "packets_delayed": self._packets_delayed,
                "packets_dropped": self._packets_dropped,
                "packets_bypassed_process": self._packets_bypassed_process,
                "uptime_sec": int(max(0.0, now - self._started_ts)),
                "windivert_active": self._handle is not None,
                "ram_mb": get_process_ram_mb(),
                "recent_logs": list(self._recent_logs[:50]),
                "pps_history": list(self._pps_history[-30:]),
                "port_stats": sorted(
                    [
                        {
                            "port": p,
                            "count": st["count"],
                            "avg_bytes": int(round(st["bytes"] / max(1, st["count"]))),
                        }
                        for p, st in self._port_stats.items()
                    ],
                    key=lambda x: x["count"],
                    reverse=True,
                )[:8],
                "ac_status": {
                    "detected": wave_count > 0,
                    "wave_count": wave_count,
                    "last_wave_ago_sec": (
                        round(max(0.0, now - last_wave_ts), 1)
                        if last_wave_ts > 0.0
                        else None
                    ),
                },
                "process_filter": self.process_filter.snapshot(),
                "exitlag_running": (
                    self.socket_mapper.is_process_running("exitlag.exe")
                    or self.socket_mapper.is_process_running("exitlagservice.exe")
                ),
                "visual_ping": self.visual_ping.snapshot(),
                "telemetry_peers": telemetry_peers,
            }
        )
        return data

    def start(self) -> None:
        if pydivert is None:
            raise RuntimeError(
                "pydivert is not installed. Run: pip install pydivert geoip2 requests"
            )
        if not is_windows_admin():
            raise PermissionError(
                "Administrator privileges are required for WinDivert. "
                "Please run PowerShell as Administrator."
            )

        self._handle = pydivert.WinDivert(self.filter_str)
        self._handle.open()
        try:
            self._handle.set_param(pydivert.Param.QUEUE_LEN, self.queue_len)
            self._handle.set_param(pydivert.Param.QUEUE_TIME, self.queue_time_ms)
        except Exception as exc:
            log.warning("Could not tune WinDivert queue params: %s", exc)

        self._capture_thread = threading.Thread(
            target=self._capture_loop, name="windivert-capture", daemon=False
        )
        self._capture_thread.start()
        log.debug("WinDivert started with filter: %s", self.filter_str)

    def _capture_loop(self) -> None:
        while not self._stop_event.is_set():
            try:
                packet = self._handle.recv()
            except Exception:
                # Expected when self._handle.close() is called on shutdown.
                break

            self._packets_total += 1
            remote_ip = packet.dst_addr if packet.is_outbound else packet.src_addr

            # Always pass private/loopback/special subnets and our own GeoIP fallback API immediately.
            if (
                not remote_ip
                or is_private_or_special_ipv4(remote_ip)
                or remote_ip in self.resolver.self_bypass_ips
            ):
                self._safe_send(packet)
                continue

            proto, port = _packet_proto_and_port(packet)

            # Optional local UDP DNAT redirect (e.g. 5.101.218.35 -> 127.0.0.1:<local_port>)
            if (
                self.local_redirector is not None
                and self.local_redirector.should_redirect(packet, proto, remote_ip, port)
            ):
                self.local_redirector.handle_outbound(packet)
                continue

            # Arm RTT wave timer BEFORE process_filter so the very first UDP 27015 packet
            # of a brand-new socket (before ProcessSocketMapper's 250ms cache refresh)
            # records the true t0 instead of matching a later packet against an earlier reply.
            if proto == "UDP" and port == 27015:
                now_raw = time.monotonic()
                with self._seen_lock:
                    prev_raw = self._last_peer_pkt_ts.get(remote_ip, 0.0)
                    if packet.is_outbound:
                        pending = self._outbound_probe_ts.get(remote_ip)
                        if pending is not None and (now_raw - pending) > 3.0:
                            self._outbound_probe_ts.pop(remote_ip, None)
                            pending = None
                        if (
                            pending is None
                            and now_raw >= self._burst_cooldown_until.get(remote_ip, 0.0)
                            and (now_raw - prev_raw) >= 1.5
                        ):
                            self._outbound_probe_ts[remote_ip] = now_raw
                    self._last_peer_pkt_ts[remote_ip] = now_raw

            # Resolve local socket -> PID -> process_name.
            # For UDP 27015 (FACEIT AC probes), use synchronous refresh on cache miss
            # so packet #1 of a brand-new socket can never leak past DROP 100%.
            local_port = 0
            if proto in ("TCP", "UDP"):
                local_port = int(
                    (packet.src_port if packet.is_outbound else packet.dst_port) or 0
                )
            if proto == "UDP" and port == 27015:
                _, process_name = self.socket_mapper.lookup_sync(proto, local_port)
            else:
                _, process_name = self.socket_mapper.lookup(proto, local_port)

            should_apply, _ = self.process_filter.should_apply_delay_rules(
                proto, process_name
            )
            if not should_apply:
                self._packets_bypassed_process += 1
                self._safe_send(packet)
                continue

            if proto == "UDP" and port == 27015:
                now_wave = time.monotonic()
                with self._seen_lock:
                    if now_wave - self._last_ac_wave_ts > 15.0:
                        self._ac_wave_count += 1
                    self._last_ac_wave_ts = now_wave

            def _on_async_geo(
                resolved_ip: str,
                resolved_geo: GeoInfo,
                _proc: str = process_name,
                _proto: str = proto,
                _port: int = port,
            ) -> None:
                self.engine.record_discovered_ip(resolved_ip, resolved_geo)
                d_ms, verd, act = self.engine.evaluate(
                    resolved_ip, resolved_geo, proto=_proto, port=_port
                )
                with self._seen_lock:
                    entry = self._peer_telemetry.get(resolved_ip)
                    if entry is not None:
                        entry["location"] = resolved_geo.display()
                        entry["lat"] = resolved_geo.lat
                        entry["lon"] = resolved_geo.lon
                        entry["verdict"] = verd
                        entry["action"] = act
                        entry["real_delay_ms"] = d_ms
                self._log_ip(
                    resolved_ip, _proto, _port, _proc, resolved_geo, act, enriched=True
                )

            geo = self.resolver.lookup(remote_ip, on_async_resolved=_on_async_geo)
            if geo is not None:
                self.engine.record_discovered_ip(remote_ip, geo)
            total_delay_ms, verdict, action = self.engine.evaluate(
                remote_ip, geo, proto=proto, port=port, is_outbound=packet.is_outbound
            )
            measured_rtt = self._record_rtt_sample(
                remote_ip,
                packet.is_outbound,
                geo,
                total_delay_ms,
                verdict=verdict,
                action=action,
                proto=proto,
                port=port,
            )

            if geo is not None:
                self._log_ip(
                    remote_ip,
                    proto,
                    port,
                    process_name,
                    geo,
                    action,
                    measured_rtt_ms=measured_rtt,
                    enriched=False,
                )

            if proto == "UDP" and port > 0:
                pkt_len = len(packet.raw) if getattr(packet, "raw", None) else 0
                cur_sec = int(time.monotonic())
                with self._seen_lock:
                    if cur_sec != self._pps_sec_bucket:
                        self._pps_history.append(
                            {"drop": self._pps_cur_drop, "allow": self._pps_cur_allow}
                        )
                        if len(self._pps_history) > 30:
                            del self._pps_history[:-30]
                        self._pps_sec_bucket = cur_sec
                        self._pps_cur_drop = 0
                        self._pps_cur_allow = 0
                    if verdict in ("drop", "delay"):
                        self._pps_cur_drop += 1
                    else:
                        self._pps_cur_allow += 1
                    ps = self._port_stats.setdefault(port, {"count": 0, "bytes": 0})
                    ps["count"] += 1
                    ps["bytes"] += pkt_len

            if self.engine.ping_floor_ms > 0 and verdict == "delay" and measured_rtt is not None:
                total_delay_ms = max(10, int(self.engine.ping_floor_ms - measured_rtt))

            if self.engine.dry_run:
                self._safe_send(packet)
                continue

            if verdict == "drop":
                self._packets_dropped += 1
                continue

            delay_sec = self.engine.packet_delay_sec(total_delay_ms, packet.is_outbound)
            if verdict == "delay" and delay_sec > 0.0:
                self._packets_delayed += 1
                self.delay_queue.enqueue(packet, delay_sec)
            else:
                self._safe_send(packet)

    def stop(self) -> None:
        self._stop_event.set()
        # 1. Flush all held packets back into the stack BEFORE closing WinDivert.
        flushed = self.delay_queue.flush_all()
        if flushed:
            log.info("Flushed %d held packets before shutdown.", flushed)
        self.delay_queue.stop_and_flush()

        # 2. Close WinDivert handle so Windows networking immediately returns to normal.
        with self._send_lock:
            handle = self._handle
            self._handle = None
        if handle is not None:
            try:
                handle.close()
            except Exception:
                pass

        if self._capture_thread is not None:
            self._capture_thread.join(timeout=2.0)
        self.engine.flush_discovered_to_disk()
        self.socket_mapper.stop()
        self.resolver.close()
        log.info("WinDivert handle closed cleanly; normal network traffic restored.")

    def restart_handle(self) -> bool:
        """Re-open WinDivert handle cleanly after network adapter/VPN changes."""
        if pydivert is None:
            return False
        self.delay_queue.flush_all()
        with self._send_lock:
            old = self._handle
            self._handle = None
        if old is not None:
            try:
                old.close()
            except Exception:
                pass
        if self._capture_thread is not None:
            self._capture_thread.join(timeout=1.5)
        self._stop_event.clear()
        new_handle = pydivert.WinDivert(
            self.filter_str,
            layer=pydivert.Layer.NETWORK,
            priority=0,
            flags=0,
        )
        new_handle.open()
        try:
            new_handle.set_param(pydivert.Param.QUEUE_LEN, self.queue_len)
            new_handle.set_param(pydivert.Param.QUEUE_TIME, self.queue_time_ms)
        except Exception:
            pass
        with self._send_lock:
            self._handle = new_handle
        self._capture_thread = threading.Thread(
            target=self._capture_loop, name="windivert-capture", daemon=True
        )
        self._capture_thread.start()
        log.info("WinDivert handle restarted cleanly.")
        return True


def _parse_version_tuple(tag: str) -> Tuple[int, ...]:
    lower = str(tag).lower()
    nums = [int(x) for x in re.findall(r"\d+", lower)]
    if not nums:
        return (0, 0, 0, 0)
    while len(nums) < 3:
        nums.append(0)
    # Stable release (1) sorts higher than pre-release like -beta/-rc (0)
    is_prerelease = any(tok in lower for tok in ("alpha", "beta", "rc", "dev"))
    return tuple(nums[:3]) + (0 if is_prerelease else 1,)


class UpdateChecker:
    """Non-blocking background GitHub Releases update checker & self-updater."""

    def __init__(self, updater_cfg: Dict[str, Any]) -> None:
        self.enabled = bool(updater_cfg.get("enabled", True))
        self.auto_apply = bool(updater_cfg.get("auto_apply", False))
        self.github_repo = str(
            updater_cfg.get("github_repo", "zloybik/Only-Vladivostok-Server-Faceit-V2")
        ).strip()
        self.timeout_sec = float(updater_cfg.get("timeout_sec", 5.0))
        self._lock = threading.Lock()
        self._apply_lock = threading.Lock()
        self._shutdown_cb: Optional[Callable[[], None]] = None
        pkg_kind = "exe" if getattr(sys, "frozen", False) else "source"
        self._state: Dict[str, Any] = {
            "enabled": self.enabled,
            "auto_apply": self.auto_apply,
            "package_kind": pkg_kind,
            "current_version": APP_VERSION,
            "github_repo": self.github_repo,
            "repo_url": f"https://github.com/{self.github_repo}" if self.github_repo else "",
            "status": "idle" if self.enabled else "disabled",
            "update_available": False,
            "latest_version": "",
            "release_url": "",
            "download_url": "",
            "exe_download_url": "",
            "source_download_url": "",
            "applying": False,
            "apply_status": "",
        }

    def set_shutdown_callback(self, cb: Callable[[], None]) -> None:
        self._shutdown_cb = cb

    def set_auto_apply(self, enabled: bool) -> None:
        with self._lock:
            self.auto_apply = bool(enabled)
            self._state["auto_apply"] = self.auto_apply

    def trigger_check(self) -> None:
        if not self.enabled or not self.github_repo:
            return
        threading.Thread(
            target=self._check_worker, name="github-update-check", daemon=True
        ).start()

    def _fetch_json(self, url: str, headers: Dict[str, str]) -> Tuple[int, Any]:
        if requests is not None:
            resp = requests.get(url, headers=headers, timeout=self.timeout_sec)
            return resp.status_code, (resp.json() if resp.status_code == 200 else None)
        import urllib.error
        import urllib.request

        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout_sec) as resp:
                return resp.status, (
                    json.loads(resp.read().decode("utf-8")) if resp.status == 200 else None
                )
        except urllib.error.HTTPError as he:
            return he.code, None

    def _download_file(self, url: str, dest_path: str) -> Tuple[bool, str]:
        headers = {"User-Agent": f"PathfinderRelay/{APP_VERSION}"}
        try:
            if requests is not None:
                with requests.get(url, headers=headers, timeout=90.0, stream=True) as resp:
                    if resp.status_code != 200:
                        return False, f"HTTP {resp.status_code}"
                    with open(dest_path, "wb") as fh:
                        for chunk in resp.iter_content(chunk_size=65536):
                            if chunk:
                                fh.write(chunk)
                return True, ""
            import urllib.request

            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=90.0) as resp:
                if resp.status != 200:
                    return False, f"HTTP {resp.status}"
                with open(dest_path, "wb") as fh:
                    while True:
                        buf = resp.read(65536)
                        if not buf:
                            break
                        fh.write(buf)
            return True, ""
        except Exception as exc:
            return False, str(exc)

    def apply_update(self) -> Dict[str, Any]:
        """Download matching release ZIP, verify, extract (preserving config.json), stage updater & restart."""
        import shutil
        import tempfile
        import zipfile

        if os.name != "nt":
            return {"ok": False, "message": "Auto-update is only supported on Windows"}
        if not self._apply_lock.acquire(blocking=False):
            return {"ok": False, "message": "Update is already in progress"}

        try:
            with self._lock:
                dl_url = str(self._state.get("download_url") or "")
                latest_ver = str(self._state.get("latest_version") or "latest")
                pkg_kind = str(self._state.get("package_kind") or "source")
                self._state["applying"] = True
                self._state["apply_status"] = f"Downloading {latest_ver} ({pkg_kind})..."

            if not dl_url or not dl_url.lower().endswith(".zip"):
                return {
                    "ok": False,
                    "message": "No downloadable .zip asset found in the latest GitHub Release",
                }

            app_dir = os.path.abspath(get_app_dir())
            pid = os.getpid()
            stage_root = os.path.join(tempfile.gettempdir(), f"pf_update_{pid}")
            shutil.rmtree(stage_root, ignore_errors=True)
            os.makedirs(stage_root, exist_ok=True)
            zip_path = os.path.join(stage_root, "update.zip")
            extract_dir = os.path.join(stage_root, "extracted")
            os.makedirs(extract_dir, exist_ok=True)

            ok, err = self._download_file(dl_url, zip_path)
            if not ok:
                shutil.rmtree(stage_root, ignore_errors=True)
                return {"ok": False, "message": f"Download failed: {err}"}

            with self._lock:
                self._state["apply_status"] = "Verifying & extracting archive..."

            try:
                with zipfile.ZipFile(zip_path, "r") as zf:
                    bad = zf.testzip()
                    if bad is not None:
                        raise ValueError(f"Corrupt ZIP member: {bad}")
                    for member in zf.infolist():
                        norm = os.path.normpath(member.filename)
                        if norm.startswith("..") or os.path.isabs(norm):
                            raise ValueError(f"Unsafe ZIP path: {member.filename}")
                    zf.extractall(extract_dir)
            except Exception as exc:
                shutil.rmtree(stage_root, ignore_errors=True)
                return {"ok": False, "message": f"Invalid archive: {exc}"}

            # Unwrap single top-level folder if present
            src_dir = extract_dir
            entries = [e for e in os.listdir(extract_dir) if e != "__MACOSX"]
            if len(entries) == 1 and os.path.isdir(os.path.join(extract_dir, entries[0])):
                candidate = os.path.join(extract_dir, entries[0])
                if os.path.exists(os.path.join(candidate, "relay_server.py")) or os.path.exists(
                    os.path.join(candidate, "PathfinderRelay.exe")
                ):
                    src_dir = candidate

            # Always preserve the user's existing config.json (webhooks, profiles, rules)
            if os.path.exists(os.path.join(app_dir, "config.json")):
                staged_cfg = os.path.join(src_dir, "config.json")
                if os.path.exists(staged_cfg):
                    try:
                        os.remove(staged_cfg)
                    except OSError:
                        pass

            if getattr(sys, "frozen", False):
                restart_cmd = f'start "" "{sys.executable}"'
            else:
                entry_py = os.path.join(app_dir, "relay_server.py")
                restart_cmd = f'start "" "{sys.executable}" "{entry_py}"'

            bat_path = os.path.join(tempfile.gettempdir(), f"pf_apply_update_{pid}.bat")
            bat_content = (
                "@echo off\r\n"
                "chcp 65001 >nul\r\n"
                "title PATHFINDER Auto-Updater\r\n"
                f"echo Updating PATHFINDER to {latest_ver}...\r\n"
                ":wait_loop\r\n"
                f'tasklist /FI "PID eq {pid}" 2>nul | find "{pid}" >nul\r\n'
                "if not errorlevel 1 (\r\n"
                "    timeout /t 1 /nobreak >nul\r\n"
                "    goto wait_loop\r\n"
                ")\r\n"
                "timeout /t 1 /nobreak >nul\r\n"
                f'xcopy /E /Y /I /Q "{src_dir}\\*" "{app_dir}\\" >nul\r\n'
                f'cd /d "{app_dir}"\r\n'
                f"{restart_cmd}\r\n"
                f'rmdir /S /Q "{stage_root}" >nul 2>&1\r\n'
                'del "%~f0" >nul 2>&1\r\n'
            )
            with open(bat_path, "w", encoding="utf-8") as fh:
                fh.write(bat_content)

            with self._lock:
                self._state["apply_status"] = f"Applying {latest_ver} & restarting..."

            creation_flags = getattr(subprocess, "CREATE_NEW_CONSOLE", 0x00000010)
            subprocess.Popen(
                ["cmd.exe", "/c", bat_path],
                creationflags=creation_flags,
                close_fds=True,
            )

            def _delayed_exit() -> None:
                time.sleep(1.2)
                try:
                    if self._shutdown_cb is not None:
                        self._shutdown_cb()
                except Exception:
                    pass
                os._exit(0)

            threading.Thread(target=_delayed_exit, name="self-update-exit", daemon=True).start()
            return {
                "ok": True,
                "restarting": True,
                "version": latest_ver,
                "package_kind": pkg_kind,
            }
        finally:
            with self._lock:
                self._state["applying"] = False
            self._apply_lock.release()

    def _check_worker(self) -> None:
        headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": f"PathfinderRelay/{APP_VERSION}",
        }
        try:
            # Prefer latest stable release; fall back to newest pre-release if only betas exist.
            status_code, data = self._fetch_json(
                f"https://api.github.com/repos/{self.github_repo}/releases/latest",
                headers,
            )
            if status_code == 404:
                status_code, rel_list = self._fetch_json(
                    f"https://api.github.com/repos/{self.github_repo}/releases?per_page=1",
                    headers,
                )
                if status_code == 200 and isinstance(rel_list, list) and rel_list:
                    data = rel_list[0]
                else:
                    with self._lock:
                        self._state["status"] = "no_releases"
                        self._state["update_available"] = False
                    return

            if status_code != 200 or not isinstance(data, dict):
                with self._lock:
                    self._state["status"] = "check_failed"
                return

            tag = str(data.get("tag_name") or "").strip()
            html_url = str(
                data.get("html_url")
                or f"https://github.com/{self.github_repo}/releases/latest"
            )
            exe_url = ""
            src_url = ""
            any_zip = ""
            for asset in data.get("assets", []) or []:
                aname = str(asset.get("name", "")).lower()
                burl = str(asset.get("browser_download_url") or "")
                if not burl:
                    continue
                if aname.endswith("-exe.zip") or aname.endswith(".exe"):
                    exe_url = burl
                elif aname.endswith("-source.zip"):
                    src_url = burl
                if aname.endswith(".zip") and not any_zip:
                    any_zip = burl

            is_frozen = bool(getattr(sys, "frozen", False))
            if is_frozen:
                dl_url = exe_url or any_zip or html_url
            else:
                dl_url = src_url or any_zip or html_url

            is_newer = _parse_version_tuple(tag) > _parse_version_tuple(APP_VERSION)
            with self._lock:
                self._state["latest_version"] = tag
                self._state["release_url"] = html_url
                self._state["download_url"] = dl_url
                self._state["exe_download_url"] = exe_url
                self._state["source_download_url"] = src_url
                self._state["update_available"] = is_newer
                self._state["status"] = "update_available" if is_newer else "up_to_date"
                should_auto = is_newer and self.auto_apply

            if is_newer:
                print(
                    f"\n{Ansi.BOLD}{Ansi.YELLOW}UPDATE AVAILABLE:{Ansi.RESET} "
                    f"{Ansi.GREEN}{tag}{Ansi.RESET} (current v{APP_VERSION}) -> "
                    f"{Ansi.CYAN}{html_url}{Ansi.RESET}\n",
                    flush=True,
                )
                if should_auto:
                    app_dir = os.path.abspath(get_app_dir())
                    if os.path.isdir(os.path.join(app_dir, ".git")):
                        log.info(
                            "Auto-update skipped inside git dev repo (use Web UI 'Update & Restart' button to apply)."
                        )
                    else:
                        print(
                            f"{Ansi.BOLD}{Ansi.GREEN}AUTO-UPDATING to {tag}...{Ansi.RESET}\n",
                            flush=True,
                        )
                        res = self.apply_update()
                        if not res.get("ok"):
                            log.warning("Auto-update failed: %s", res.get("message"))
        except Exception:
            with self._lock:
                self._state["status"] = "offline"

    def snapshot(self) -> Dict[str, Any]:
        with self._lock:
            return dict(self._state)


# IATA / backbone POP codes in reverse-DNS router names (fixes GeoIP HQ mismatches like he.net -> Omaha)
_RDNS_POP_MAP: Dict[str, Tuple[str, str, float, float]] = {
    "sto": ("Sweden", "Stockholm", 59.3293, 18.0686),
    "arn": ("Sweden", "Stockholm", 59.3293, 18.0686),
    "fra": ("Germany", "Frankfurt", 50.1109, 8.6821),
    "ams": ("The Netherlands", "Amsterdam", 52.3676, 4.9041),
    "lon": ("United Kingdom", "London", 51.5074, -0.1278),
    "lhr": ("United Kingdom", "London", 51.5074, -0.1278),
    "hel": ("Finland", "Helsinki", 60.1695, 24.9354),
    "waw": ("Poland", "Warsaw", 52.2297, 21.0122),
    "par": ("France", "Paris", 48.8566, 2.3522),
    "cdg": ("France", "Paris", 48.8566, 2.3522),
    "prg": ("Czechia", "Prague", 50.0755, 14.4378),
    "vie": ("Austria", "Vienna", 48.2082, 16.3738),
    "mad": ("Spain", "Madrid", 40.4168, -3.7038),
    "mil": ("Italy", "Milan", 45.4642, 9.1900),
    "zrh": ("Switzerland", "Zurich", 47.3769, 8.5417),
    "cph": ("Denmark", "Copenhagen", 55.6761, 12.5683),
    "osl": ("Norway", "Oslo", 59.9139, 10.7522),
    "ist": ("Turkey", "Istanbul", 41.0082, 28.9784),
    "buc": ("Romania", "Bucharest", 44.4268, 26.1025),
    "otp": ("Romania", "Bucharest", 44.4268, 26.1025),
    "mow": ("Russia", "Moscow", 55.7558, 37.6173),
    "msk": ("Russia", "Moscow", 55.7558, 37.6173),
    "led": ("Russia", "Saint Petersburg", 59.9343, 30.3351),
    "spb": ("Russia", "Saint Petersburg", 59.9343, 30.3351),
    "ovb": ("Russia", "Novosibirsk", 55.0411, 82.9344),
    "nsk": ("Russia", "Novosibirsk", 55.0411, 82.9344),
    "svx": ("Russia", "Yekaterinburg", 56.8389, 60.6057),
    "ekb": ("Russia", "Yekaterinburg", 56.8389, 60.6057),
    "khv": ("Russia", "Khabarovsk", 48.4827, 135.0838),
    "vvo": ("Russia", "Vladivostok", 43.1155, 131.8855),
    "ala": ("Kazakhstan", "Almaty", 43.2220, 76.8512),
    "nqz": ("Kazakhstan", "Astana", 51.1694, 71.4491),
    "tse": ("Kazakhstan", "Astana", 51.1694, 71.4491),
    "gyd": ("Azerbaijan", "Baku", 40.4093, 49.8671),
    "bak": ("Azerbaijan", "Baku", 40.4093, 49.8671),
    "tyo": ("Japan", "Tokyo", 35.6762, 139.6503),
    "nrt": ("Japan", "Tokyo", 35.6762, 139.6503),
    "hnd": ("Japan", "Tokyo", 35.6762, 139.6503),
    "osa": ("Japan", "Osaka", 34.6937, 135.5023),
    "kix": ("Japan", "Osaka", 34.6937, 135.5023),
    "sel": ("South Korea", "Seoul", 37.5665, 126.9780),
    "icn": ("South Korea", "Seoul", 37.5665, 126.9780),
    "hkg": ("Hong Kong", "Hong Kong", 22.3193, 114.1694),
    "sin": ("Singapore", "Singapore", 1.3521, 103.8198),
    "tpe": ("Taiwan", "Taipei", 25.0330, 121.5654),
    "syd": ("Australia", "Sydney", -33.8688, 151.2093),
    "lax": ("United States", "Los Angeles", 34.0522, -118.2437),
    "sjc": ("United States", "San Jose", 37.3382, -121.8863),
    "sfo": ("United States", "San Francisco", 37.7749, -122.4194),
    "fmt": ("United States", "Fremont", 37.5485, -121.9886),
    "sea": ("United States", "Seattle", 47.6062, -122.3321),
    "nyc": ("United States", "New York", 40.7128, -74.0060),
    "jfk": ("United States", "New York", 40.7128, -74.0060),
    "ewr": ("United States", "Newark", 40.7357, -74.1724),
    "chi": ("United States", "Chicago", 41.8781, -87.6298),
    "ord": ("United States", "Chicago", 41.8781, -87.6298),
    "iad": ("United States", "Ashburn", 39.0438, -77.4874),
    "ash": ("United States", "Ashburn", 39.0438, -77.4874),
    "dfw": ("United States", "Dallas", 32.7767, -96.7970),
}


def _parse_rdns_pop(hostname: str) -> Optional[Tuple[str, str, float, float]]:
    """Extract real physical router POP from PTR hostname (e.g. be6.core1.sto1.he.net -> Stockholm)."""
    host = str(hostname or "").strip().lower()
    if not host:
        return None
    for part in re.split(r"[.\-]", host):
        m = re.match(r"^([a-z]{3})\d*$", part)
        if m:
            code = m.group(1)
            if code in _RDNS_POP_MAP:
                return _RDNS_POP_MAP[code]
    return None


class VladivostokProbe:
    """Background ICMP ping + on-demand dual GeoIP tracert diagnostic & ISP report builder."""

    @staticmethod
    def _empty_trace(ip_str: str) -> Dict[str, Any]:
        return {
            "ip": ip_str,
            "running": False,
            "summary": "",
            "hops": [],
            "details": {},
            "checked_at": "",
        }

    def __init__(self, probe_cfg: Dict[str, Any], resolver: GeoIPResolver) -> None:
        self.enabled = bool(probe_cfg.get("enabled", True))
        self.target_ip = str(probe_cfg.get("target_ip", "5.101.218.35")).strip()
        self.compare_ip = str(probe_cfg.get("compare_ip", "5.101.218.160")).strip()
        self.nsk_ip = str(probe_cfg.get("nsk_ip", "146.185.199.1")).strip()
        self.interval_sec = max(15.0, float(probe_cfg.get("interval_sec", 60.0)))
        self.timeout_ms = max(500, int(probe_cfg.get("timeout_ms", 1500)))
        self._resolver = resolver

        self._lock = threading.Lock()
        self._stop_event = threading.Event()
        self._wake_event = threading.Event()
        self._state: Dict[str, Any] = {
            "enabled": self.enabled,
            "target_ip": self.target_ip,
            "compare_ip": self.compare_ip,
            "nsk_ip": self.nsk_ip,
            "ping_ms": None,
            "jitter_ms": None,
            "loss_pct": None,
            "compare_ping_ms": None,
            "compare_jitter_ms": None,
            "compare_loss_pct": None,
            "nsk_ping_ms": None,
            "nsk_jitter_ms": None,
            "nsk_loss_pct": None,
            "tier": "checking" if self.enabled else "disabled",
            "checked_at": "",
            "user_geo": None,
            "history": [],
            "spike_log": [],
            "benchmark": {
                "running": False,
                "checked_at": "",
                "nodes": {},
            },
            "trace_running": False,
            "traces": {
                "main": self._empty_trace(self.target_ip),
                "alt": self._empty_trace(self.compare_ip),
                "nsk": self._empty_trace(self.nsk_ip),
                "custom": self._empty_trace(""),
            },
        }
        self._thread: Optional[threading.Thread] = None
        if self.enabled and self.target_ip:
            self._thread = threading.Thread(
                target=self._loop, name="vvo-probe", daemon=True
            )
            self._thread.start()

    def trigger_now(self) -> None:
        if self.enabled:
            self._wake_event.set()

    def trigger_trace(self, which: str = "both", custom_ip: str = "") -> None:
        mode = str(which or "both").strip().lower()
        targets: List[Tuple[str, str]] = []
        if mode == "custom" and custom_ip:
            raw_t = str(custom_ip).strip()
            try:
                resolved = socket.gethostbyname(raw_t)
                targets.append(("custom", resolved))
            except Exception:
                targets.append(("custom", raw_t))
        elif mode == "both":
            if self.target_ip:
                targets.append(("main", self.target_ip))
            if self.compare_ip:
                targets.append(("alt", self.compare_ip))
        elif mode == "all":
            if self.target_ip:
                targets.append(("main", self.target_ip))
            if self.compare_ip:
                targets.append(("alt", self.compare_ip))
            if self.nsk_ip:
                targets.append(("nsk", self.nsk_ip))
        elif mode == "nsk" and self.nsk_ip:
            targets.append(("nsk", self.nsk_ip))
        elif mode == "alt" and self.compare_ip:
            targets.append(("alt", self.compare_ip))
        elif self.target_ip:
            targets.append(("main", self.target_ip))

        to_launch: List[Tuple[str, str]] = []
        with self._lock:
            for sel, dest_ip in targets:
                slot = self._state["traces"].get(sel)
                if slot is not None and slot.get("running"):
                    continue
                self._state["traces"][sel] = {
                    "ip": dest_ip,
                    "running": True,
                    "summary": f"Tracing {sel.upper()} ({dest_ip})...",
                    "hops": [],
                    "details": {},
                    "checked_at": "",
                }
                to_launch.append((sel, dest_ip))
            self._state["trace_running"] = any(
                t.get("running") for t in self._state["traces"].values()
            )

        for sel, dest_ip in to_launch:
            threading.Thread(
                target=self._trace_worker,
                args=(sel, dest_ip),
                name=f"vvo-tracert-{sel}",
                daemon=True,
            ).start()

    def _trace_worker(self, sel: str, dest_ip: str) -> None:
        hops: List[Dict[str, Any]] = []
        summary = "Trace failed"
        details: Dict[str, Any] = {}
        try:
            if os.name != "nt":
                summary = "Windows only"
                return

            # Refresh quick ping stats for this node.
            node_stats = self._run_ping_stats(dest_ip, count=4)
            if node_stats["ping_ms"] is not None:
                with self._lock:
                    if sel == "alt":
                        self._state["compare_ping_ms"] = node_stats["ping_ms"]
                        self._state["compare_jitter_ms"] = node_stats["jitter_ms"]
                        self._state["compare_loss_pct"] = node_stats["loss_pct"]
                    elif sel == "nsk":
                        self._state["nsk_ping_ms"] = node_stats["ping_ms"]
                        self._state["nsk_jitter_ms"] = node_stats["jitter_ms"]
                        self._state["nsk_loss_pct"] = node_stats["loss_pct"]
                    else:
                        self._state["ping_ms"] = node_stats["ping_ms"]
                        self._state["jitter_ms"] = node_stats["jitter_ms"]
                        self._state["loss_pct"] = node_stats["loss_pct"]

            creation_flags = 0x08000000  # CREATE_NO_WINDOW
            proc = subprocess.Popen(
                ["tracert", "-d", "-h", "20", "-w", "600", dest_ip],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                creationflags=creation_flags,
            )
            assert proc.stdout is not None
            prev_rtt: Optional[int] = None
            max_jump = 0
            max_jump_hop = 0
            max_jump_ip = ""
            rdns_threads: List[threading.Thread] = []

            for raw_line in proc.stdout:
                if self._stop_event.is_set():
                    proc.terminate()
                    break
                line = raw_line.decode("utf-8", errors="ignore").strip()
                m_hop = re.match(r"^(\d+)\s+(.+)$", line)
                if not m_hop:
                    continue
                hop_num = int(m_hop.group(1))
                rest = m_hop.group(2)
                ip_match = re.search(r"(\d{1,3}(?:\.\d{1,3}){3})", rest)
                hop_ip = ip_match.group(1) if ip_match else "*"

                rtts: List[int] = []
                for tok in re.findall(r"(<\s*1|\d+)\s*ms", rest, re.IGNORECASE):
                    rtts.append(1 if "<" in tok else int(tok))
                avg_rtt = int(round(sum(rtts) / len(rtts))) if rtts else None

                loc = "Timeout"
                hop_lat: Optional[float] = None
                hop_lon: Optional[float] = None
                hop_entry: Dict[str, Any] = {
                    "hop": hop_num,
                    "ip": hop_ip,
                    "rtt_ms": avg_rtt,
                    "location": loc,
                    "lat": hop_lat,
                    "lon": hop_lon,
                    "rdns": "",
                }

                if hop_ip != "*":
                    if is_private_or_special_ipv4(hop_ip):
                        hop_entry["location"] = "LAN / Carrier"
                    else:
                        def _on_hop_enriched(
                            _ip: str, _geo: GeoInfo, _entry: Dict[str, Any] = hop_entry
                        ) -> None:
                            with self._lock:
                                if _entry.get("rdns_corrected"):
                                    return
                                _entry["location"] = _geo.display()
                                if _geo.lat is not None and _geo.lon is not None:
                                    _entry["lat"] = _geo.lat
                                    _entry["lon"] = _geo.lon

                        geo = self._resolver.lookup(
                            hop_ip, on_async_resolved=_on_hop_enriched
                        )
                        hop_entry["location"] = geo.display() if geo is not None else "Resolving..."
                        if geo is not None:
                            hop_entry["lat"] = geo.lat
                            hop_entry["lon"] = geo.lon

                        # Async PTR (rDNS) lookup to fix GeoIP HQ mismatches (e.g. sto1.he.net -> Stockholm)
                        if hop_ip != dest_ip:
                            def _rdns_worker(
                                _ip: str = hop_ip, _entry: Dict[str, Any] = hop_entry
                            ) -> None:
                                try:
                                    ptr_host = socket.gethostbyaddr(_ip)[0]
                                except Exception:
                                    return
                                pop = _parse_rdns_pop(ptr_host)
                                with self._lock:
                                    _entry["rdns"] = ptr_host
                                    if pop is not None:
                                        c_name, city_name, p_lat, p_lon = pop
                                        _entry["location"] = f"{c_name} / {city_name}"
                                        _entry["lat"] = p_lat
                                        _entry["lon"] = p_lon
                                        _entry["rdns_corrected"] = True

                            rt = threading.Thread(
                                target=_rdns_worker, name=f"rdns-{hop_num}", daemon=True
                            )
                            rt.start()
                            rdns_threads.append(rt)

                if avg_rtt is not None and prev_rtt is not None:
                    jump = avg_rtt - prev_rtt
                    if jump > max_jump:
                        max_jump = jump
                        max_jump_hop = hop_num
                        max_jump_ip = hop_ip
                if avg_rtt is not None:
                    prev_rtt = avg_rtt

                hops.append(hop_entry)
                with self._lock:
                    self._state["traces"][sel]["hops"] = list(hops)

                # Stop cleanly once target IP is reached (avoids duplicate final hops).
                if hop_ip == dest_ip:
                    try:
                        proc.terminate()
                    except Exception:
                        pass
                    break

            try:
                proc.wait(timeout=3.0)
            except Exception:
                pass

            # Give fast PTR lookups a brief moment to finish before summarizing detour countries.
            for rt in rdns_threads:
                rt.join(timeout=0.35)

            detour_countries: List[str] = []
            with self._lock:
                for item in hops:
                    loc_s = str(item.get("location") or "")
                    if "/" in loc_s and loc_s != "LAN / Carrier":
                        c_part = loc_s.split("/", 1)[0].strip()
                        c_low = _norm_geo_name(c_part)
                        if c_low and c_low not in ("unknown", "japan", "russia", "south korea", "korea"):
                            if c_part not in detour_countries:
                                detour_countries.append(c_part)

            if detour_countries:
                diag_code = "detour"
                summary = f"Detour via {', '.join(detour_countries[:3])}"
            elif max_jump >= 90:
                diag_code = "high_jump"
                summary = f"Large +{max_jump}ms jump at hop #{max_jump_hop}"
            elif prev_rtt is not None and prev_rtt < 48:
                diag_code = "direct"
                summary = f"Direct route ({prev_rtt}ms, {len(hops)} hops)"
            elif prev_rtt is not None:
                diag_code = "normal"
                summary = f"Route finished ({prev_rtt}ms, {len(hops)} hops)"
            else:
                diag_code = "timeout"
                summary = f"Completed ({len(hops)} hops)"

            details = {
                "diagnosis_code": diag_code,
                "detour_countries": detour_countries,
                "max_jump_ms": max_jump,
                "max_jump_hop": max_jump_hop,
                "max_jump_ip": max_jump_ip,
                "final_rtt_ms": prev_rtt,
                "hop_count": len(hops),
                "trace_target": sel,
                "target_ip": dest_ip,
            }
        except Exception as exc:
            summary = f"Trace error: {exc}"
        finally:
            with self._lock:
                slot = self._state["traces"][sel]
                slot["running"] = False
                slot["summary"] = summary
                slot["hops"] = list(hops)
                slot["details"] = details
                slot["checked_at"] = time.strftime("%H:%M:%S")
                self._state["trace_running"] = any(
                    t.get("running") for t in self._state["traces"].values()
                )

    def _run_ping_stats(self, ip_target: str, count: int = 4) -> Dict[str, Any]:
        empty: Dict[str, Any] = {"ping_ms": None, "jitter_ms": None, "loss_pct": None}
        if os.name != "nt" or not ip_target:
            return empty
        n_pkts = max(2, int(count))
        try:
            creation_flags = 0x08000000  # CREATE_NO_WINDOW
            proc = subprocess.run(
                ["ping", "-n", str(n_pkts), "-w", str(self.timeout_ms), ip_target],
                capture_output=True,
                timeout=max(6.0, (self.timeout_ms * (n_pkts + 2)) / 1000.0),
                creationflags=creation_flags,
            )
            text = proc.stdout.decode("utf-8", errors="ignore")
            samples: List[int] = []
            for line in text.splitlines():
                if ip_target not in line:
                    continue
                if "<1ms" in line.lower():
                    samples.append(1)
                    continue
                m = re.search(r"[=<]\s*(\d+)\s*ms", line, re.IGNORECASE)
                if m:
                    samples.append(int(m.group(1)))
            received = min(n_pkts, len(samples))
            loss_pct = int(round(((n_pkts - received) / n_pkts) * 100))
            if samples:
                avg_ms = int(round(sum(samples) / len(samples)))
                if len(samples) >= 2:
                    diffs = [abs(samples[i] - samples[i - 1]) for i in range(1, len(samples))]
                    jitter_ms = int(round(sum(diffs) / len(diffs)))
                else:
                    jitter_ms = 0
                return {"ping_ms": avg_ms, "jitter_ms": jitter_ms, "loss_pct": loss_pct}
            return {"ping_ms": None, "jitter_ms": None, "loss_pct": 100}
        except Exception:
            return empty

    def _run_ping_once(self, ip_target: str) -> Optional[int]:
        return self._run_ping_stats(ip_target, count=2)["ping_ms"]

    def trigger_benchmark(self) -> None:
        with self._lock:
            if self._state["benchmark"].get("running"):
                return
            self._state["benchmark"] = {
                "running": True,
                "checked_at": "",
                "nodes": {},
            }
        threading.Thread(
            target=self._benchmark_worker, name="vvo-benchmark", daemon=True
        ).start()

    def _run_benchmark_node(self, ip_target: str, count: int = 15) -> Dict[str, Any]:
        empty: Dict[str, Any] = {
            "ip": ip_target,
            "min_ms": None,
            "avg_ms": None,
            "p95_ms": None,
            "max_ms": None,
            "jitter_ms": None,
            "loss_pct": 100,
            "cqs": 0,
            "grade": "D",
            "samples": [],
        }
        if os.name != "nt" or not ip_target:
            return empty
        n_pkts = max(5, int(count))
        try:
            creation_flags = 0x08000000  # CREATE_NO_WINDOW
            proc = subprocess.run(
                ["ping", "-n", str(n_pkts), "-w", "1000", ip_target],
                capture_output=True,
                timeout=max(20.0, n_pkts * 1.5 + 4.0),
                creationflags=creation_flags,
            )
            text = proc.stdout.decode("utf-8", errors="ignore")
            samples: List[int] = []
            for line in text.splitlines():
                if ip_target not in line:
                    continue
                if "<1ms" in line.lower():
                    samples.append(1)
                    continue
                m = re.search(r"[=<]\s*(\d+)\s*ms", line, re.IGNORECASE)
                if m:
                    samples.append(int(m.group(1)))
            received = min(n_pkts, len(samples))
            loss_pct = int(round(((n_pkts - received) / n_pkts) * 100))
            if not samples:
                return empty
            ordered = sorted(samples)
            min_ms = ordered[0]
            max_ms = ordered[-1]
            avg_ms = int(round(sum(samples) / len(samples)))
            p95_idx = min(len(ordered) - 1, int(round(0.95 * (len(ordered) - 1))))
            p95_ms = ordered[p95_idx]
            if len(samples) >= 2:
                diffs = [abs(samples[i] - samples[i - 1]) for i in range(1, len(samples))]
                jitter_ms = round(sum(diffs) / len(diffs), 1)
            else:
                jitter_ms = 0.0
            # FACEIT-like Connection Quality Score (0-100)
            score = 100.0 - max(0.0, (avg_ms - 20.0) * 0.52) - (jitter_ms * 1.6) - (loss_pct * 7.5)
            cqs = int(max(0, min(100, round(score))))
            if cqs >= 85:
                grade = "S"
            elif cqs >= 70:
                grade = "A"
            elif cqs >= 50:
                grade = "B"
            elif cqs >= 30:
                grade = "C"
            else:
                grade = "D"
            return {
                "ip": ip_target,
                "min_ms": min_ms,
                "avg_ms": avg_ms,
                "p95_ms": p95_ms,
                "max_ms": max_ms,
                "jitter_ms": jitter_ms,
                "loss_pct": loss_pct,
                "cqs": cqs,
                "grade": grade,
                "samples": samples,
            }
        except Exception:
            return empty

    def _benchmark_worker(self) -> None:
        targets: List[Tuple[str, str]] = []
        if self.target_ip:
            targets.append(("main", self.target_ip))
        if self.compare_ip:
            targets.append(("alt", self.compare_ip))
        if self.nsk_ip:
            targets.append(("nsk", self.nsk_ip))

        results: Dict[str, Dict[str, Any]] = {}

        def _run_one(key: str, ip_str: str) -> None:
            results[key] = self._run_benchmark_node(ip_str, count=15)

        workers = [
            threading.Thread(target=_run_one, args=(k, ip), daemon=True)
            for k, ip in targets
        ]
        for w in workers:
            w.start()
        for w in workers:
            w.join(timeout=30.0)

        with self._lock:
            self._state["benchmark"] = {
                "running": False,
                "checked_at": time.strftime("%H:%M:%S"),
                "nodes": results,
            }

    def _fetch_user_geo(self) -> None:
        if requests is None:
            return
        try:
            resp = requests.get(
                "http://ip-api.com/json/?fields=status,country,city,lat,lon,isp,org,as",
                timeout=3.5,
            )
            if resp.status_code == 200:
                data = resp.json()
                if (
                    isinstance(data, dict)
                    and data.get("status") == "success"
                    and isinstance(data.get("lat"), (int, float))
                    and isinstance(data.get("lon"), (int, float))
                ):
                    with self._lock:
                        self._state["user_geo"] = {
                            "city": str(data.get("city") or "").strip(),
                            "country": str(data.get("country") or "").strip(),
                            "isp": str(data.get("isp") or data.get("org") or "").strip(),
                            "asn": str(data.get("as") or "").strip(),
                            "lat": float(data["lat"]),
                            "lon": float(data["lon"]),
                        }
        except Exception:
            pass

    def run_dns_race(self) -> List[Dict[str, Any]]:
        servers = [
            ("Cloudflare", "1.1.1.1"),
            ("Google", "8.8.8.8"),
            ("Quad9", "9.9.9.9"),
            ("Yandex", "77.88.8.8"),
        ]
        out: List[Dict[str, Any]] = []
        lock = threading.Lock()

        def _one(name: str, ip_s: str) -> None:
            st = self._run_ping_stats(ip_s, count=3)
            with lock:
                out.append({"name": name, "ip": ip_s, "ping_ms": st["ping_ms"], "loss_pct": st["loss_pct"]})

        threads = [threading.Thread(target=_one, args=s, daemon=True) for s in servers]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=6.0)
        out.sort(key=lambda x: x["ping_ms"] if x["ping_ms"] is not None else 9999)
        return out

    def run_mtu_check(self) -> Dict[str, Any]:
        target = self.target_ip or "5.101.218.35"
        if os.name != "nt":
            return {"target": target, "max_payload": None, "mtu": None, "status": "windows_only"}
        for payload_sz in (1472, 1452, 1420, 1380):
            try:
                proc = subprocess.run(
                    ["ping", "-n", "2", "-f", "-l", str(payload_sz), "-w", "1200", target],
                    capture_output=True,
                    timeout=5.0,
                    creationflags=0x08000000,
                )
                txt = proc.stdout.decode("utf-8", errors="ignore").lower()
                if proc.returncode == 0 and "fragmented" not in txt and ("ms" in txt):
                    return {
                        "target": target,
                        "max_payload": payload_sz,
                        "mtu": payload_sz + 28,
                        "status": "ok" if payload_sz == 1472 else "reduced",
                    }
            except Exception:
                pass
        return {"target": target, "max_payload": None, "mtu": None, "status": "blocked"}

    def run_bufferbloat_test(self) -> Dict[str, Any]:
        target = self.target_ip or "5.101.218.35"
        idle = self._run_ping_stats(target, count=3)
        loaded_res: Dict[str, Any] = {}

        def _load_worker() -> None:
            if requests is None:
                return
            try:
                requests.get("https://speed.cloudflare.com/__down?bytes=2500000", timeout=4.0)
            except Exception:
                pass

        lt = threading.Thread(target=_load_worker, daemon=True)
        lt.start()
        time.sleep(0.25)
        loaded = self._run_ping_stats(target, count=4)
        lt.join(timeout=4.5)
        idle_ms = idle.get("ping_ms")
        load_ms = loaded.get("ping_ms")
        bloat = (load_ms - idle_ms) if (idle_ms is not None and load_ms is not None) else None
        if bloat is None:
            grade = "?"
        elif bloat <= 10:
            grade = "A+"
        elif bloat <= 25:
            grade = "A"
        elif bloat <= 60:
            grade = "B"
        else:
            grade = "C"
        loaded_res = {"idle_ms": idle_ms, "loaded_ms": load_ms, "bloat_ms": bloat, "grade": grade}
        return loaded_res

    def run_ping_race(self) -> List[Dict[str, Any]]:
        regions = [
            ("Vladivostok", self.target_ip or "5.101.218.35"),
            ("Novosibirsk", self.nsk_ip or "146.185.199.1"),
            ("Singapore", "51.79.162.102"),
            ("Moscow", "92.38.138.34"),
            ("Stockholm", "212.102.62.129"),
            ("Frankfurt", "57.129.24.99"),
        ]
        out: List[Dict[str, Any]] = []
        lock = threading.Lock()

        def _one(name: str, ip_s: str) -> None:
            st = self._run_ping_stats(ip_s, count=3)
            with lock:
                out.append({"region": name, "ip": ip_s, "ping_ms": st["ping_ms"], "jitter_ms": st["jitter_ms"], "loss_pct": st["loss_pct"]})

        threads = [threading.Thread(target=_one, args=r, daemon=True) for r in regions]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=7.0)
        out.sort(key=lambda x: x["ping_ms"] if x["ping_ms"] is not None else 9999)
        return out

    def _loop(self) -> None:
        threading.Thread(
            target=self._fetch_user_geo, name="user-geo-lookup", daemon=True
        ).start()
        while not self._stop_event.is_set():
            results: Dict[str, Dict[str, Any]] = {}
            targets = [("main", self.target_ip)]
            if self.compare_ip:
                targets.append(("alt", self.compare_ip))
            if self.nsk_ip:
                targets.append(("nsk", self.nsk_ip))

            def _probe_one(key: str, ip_str: str) -> None:
                results[key] = self._run_ping_stats(ip_str, count=4)

            workers = [
                threading.Thread(target=_probe_one, args=(k, ip), daemon=True)
                for k, ip in targets
            ]
            for w in workers:
                w.start()
            for w in workers:
                w.join(timeout=10.0)

            main_s = results.get("main", {"ping_ms": None, "jitter_ms": None, "loss_pct": None})
            alt_s = results.get("alt", {"ping_ms": None, "jitter_ms": None, "loss_pct": None})
            nsk_s = results.get("nsk", {"ping_ms": None, "jitter_ms": None, "loss_pct": None})
            rtt = main_s["ping_ms"]
            if rtt is None:
                tier = "timeout"
            elif rtt < 48:
                tier = "direct"
            elif rtt <= 115:
                tier = "normal"
            else:
                tier = "detour"
            with self._lock:
                self._state["ping_ms"] = main_s["ping_ms"]
                self._state["jitter_ms"] = main_s["jitter_ms"]
                self._state["loss_pct"] = main_s["loss_pct"]
                self._state["compare_ping_ms"] = alt_s["ping_ms"]
                self._state["compare_jitter_ms"] = alt_s["jitter_ms"]
                self._state["compare_loss_pct"] = alt_s["loss_pct"]
                self._state["nsk_ping_ms"] = nsk_s["ping_ms"]
                self._state["nsk_jitter_ms"] = nsk_s["jitter_ms"]
                self._state["nsk_loss_pct"] = nsk_s["loss_pct"]
                self._state["tier"] = tier
                ts_now = time.strftime("%H:%M:%S")
                self._state["checked_at"] = ts_now
                hist = self._state.setdefault("history", [])
                loss_max = max(main_s["loss_pct"] or 0, nsk_s["loss_pct"] or 0)
                jit_max = max(main_s["jitter_ms"] or 0, nsk_s["jitter_ms"] or 0)
                hist.append(
                    {
                        "t": ts_now,
                        "vvo": main_s["ping_ms"],
                        "nsk": nsk_s["ping_ms"],
                        "loss": loss_max,
                    }
                )
                if len(hist) > 240:
                    del hist[:-240]
                if loss_max > 0 or jit_max >= 15:
                    spikes = self._state.setdefault("spike_log", [])
                    spikes.insert(
                        0,
                        {
                            "t": ts_now,
                            "vvo": main_s["ping_ms"],
                            "nsk": nsk_s["ping_ms"],
                            "jitter": jit_max,
                            "loss": loss_max,
                        },
                    )
                    del spikes[30:]
            self._wake_event.wait(timeout=self.interval_sec)
            self._wake_event.clear()

    def snapshot(self) -> Dict[str, Any]:
        with self._lock:
            return copy.deepcopy(self._state)

    def stop(self) -> None:
        self._stop_event.set()
        self._wake_event.set()
        if self._thread is not None:
            self._thread.join(timeout=1.5)


class AutoSafeWatcher:
    """Optional background watcher that pauses filtering when cs2.exe is running (OFF by default)."""

    def __init__(
        self,
        config: Dict[str, Any],
        engine: PolicyEngine,
        socket_mapper: ProcessSocketMapper,
        save_fn: Callable[[], None],
    ) -> None:
        self._config = config
        self._engine = engine
        self._socket_mapper = socket_mapper
        self._save_fn = save_fn
        self._lock = threading.RLock()
        self._stop_event = threading.Event()

        self.enabled: bool = False
        self.game_process: str = "cs2.exe"
        self.game_running: bool = False
        self.paused_by_game: bool = False
        self._load_from_config()

        self._thread = threading.Thread(
            target=self._loop, name="auto-safe-watcher", daemon=True
        )
        self._thread.start()

    def _load_from_config(self) -> None:
        with self._lock:
            acfg = self._config.get("auto_safe", {})
            self.enabled = bool(acfg.get("enabled", False))
            self.game_process = str(acfg.get("game_process", "cs2.exe")).strip().lower() or "cs2.exe"
            self.auto_resume_sec = max(0, min(120, int(acfg.get("auto_resume_sec", 10))))
            self._exited_ts: float = 0.0

    def update(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        with self._lock:
            acfg = self._config.setdefault(
                "auto_safe", {"enabled": False, "game_process": "cs2.exe"}
            )
            if "enabled" in payload:
                acfg["enabled"] = bool(payload["enabled"])
            if "game_process" in payload:
                gp = str(payload["game_process"]).strip().lower()
                if gp:
                    acfg["game_process"] = gp
            self._load_from_config()
            if not self.enabled:
                self.paused_by_game = False
            if payload.get("save"):
                self._save_fn()
            return self.snapshot()

    def _loop(self) -> None:
        while not self._stop_event.is_set():
            with self._lock:
                enabled = self.enabled
                proc_name = self.game_process
                was_paused = self.paused_by_game

            running = self._socket_mapper.is_process_running(proc_name)
            with self._lock:
                self.game_running = running

            if enabled:
                if running and not was_paused and self._engine.global_enabled:
                    self._engine.apply_toggle({"global_enabled": False, "save": False})
                    with self._lock:
                        self.paused_by_game = True
                        self._exited_ts = 0.0
                    print(
                        f"\n{Ansi.BOLD}{Ansi.YELLOW}AUTO-SAFE:{Ansi.RESET} "
                        f"{proc_name} detected -> filter paused (0 ms).\n",
                        flush=True,
                    )
                elif not running and was_paused:
                    now_t = time.monotonic()
                    if self._exited_ts <= 0.0:
                        self._exited_ts = now_t
                    if (now_t - self._exited_ts) >= self.auto_resume_sec:
                        self._engine.apply_toggle({"global_enabled": True, "save": False})
                        with self._lock:
                            self.paused_by_game = False
                            self._exited_ts = 0.0
                        print(
                            f"\n{Ansi.BOLD}{Ansi.GREEN}AUTO-SAFE:{Ansi.RESET} "
                            f"{proc_name} exited ({self.auto_resume_sec}s cooldown) -> filter re-armed.\n",
                            flush=True,
                        )
            self._engine.check_auto_resume()

            self._stop_event.wait(timeout=1.0)

    def snapshot(self) -> Dict[str, Any]:
        with self._lock:
            return {
                "enabled": self.enabled,
                "game_process": self.game_process,
                "game_running": self.game_running,
                "paused_by_game": self.paused_by_game,
            }

    def stop(self) -> None:
        self._stop_event.set()
        self._thread.join(timeout=1.5)


_HOTKEY_MODS: Dict[str, int] = {
    "ALT": 0x0001,
    "CTRL": 0x0002,
    "CONTROL": 0x0002,
    "SHIFT": 0x0004,
    "WIN": 0x0008,
    "META": 0x0008,
}

_HOTKEY_VKS: Dict[str, int] = {
    **{f"F{i}": 0x6F + i for i in range(1, 13)},
    **{chr(c): c for c in range(ord("A"), ord("Z") + 1)},
    **{str(d): 0x30 + d for d in range(10)},
    "HOME": 0x24,
    "END": 0x23,
    "INSERT": 0x2D,
    "DELETE": 0x2E,
    "PAUSE": 0x13,
    "PAGEUP": 0x21,
    "PAGEDOWN": 0x22,
}


def _parse_hotkey_combo(combo: str) -> Optional[Tuple[int, int]]:
    raw = str(combo or "").strip()
    if not raw:
        return None
    parts = [p.strip().upper() for p in raw.split("+") if p.strip()]
    if not parts:
        return None
    mods = 0x4000  # MOD_NOREPEAT
    vk: Optional[int] = None
    for part in parts:
        if part in _HOTKEY_MODS:
            mods |= _HOTKEY_MODS[part]
        elif part in _HOTKEY_VKS:
            vk = _HOTKEY_VKS[part]
        else:
            return None
    if vk is None:
        return None
    return mods, vk


class GlobalHotkeyManager:
    """Optional user-configured WinAPI RegisterHotKey listener (OFF & empty by default)."""

    def __init__(
        self,
        config: Dict[str, Any],
        engine: PolicyEngine,
        save_fn: Callable[[], None],
    ) -> None:
        self._config = config
        self._engine = engine
        self._save_fn = save_fn
        self._lock = threading.Lock()
        self._stop_event = threading.Event()
        self._reload_event = threading.Event()

        self.enabled: bool = False
        self.panic_combo: str = ""
        self.resume_combo: str = ""
        self.active_panic: bool = False
        self.active_resume: bool = False
        self.last_error: str = ""
        self._load_from_config()

        self._thread = threading.Thread(
            target=self._loop, name="global-hotkeys", daemon=True
        )
        self._thread.start()

    def _load_from_config(self) -> None:
        hcfg = self._config.get("hotkeys", {})
        self.enabled = bool(hcfg.get("enabled", False))
        self.panic_combo = str(hcfg.get("panic", "")).strip()
        self.resume_combo = str(hcfg.get("resume", "")).strip()

    def update(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        with self._lock:
            hcfg = self._config.setdefault(
                "hotkeys", {"enabled": False, "panic": "", "resume": ""}
            )
            if "enabled" in payload:
                hcfg["enabled"] = bool(payload["enabled"])
            if "panic" in payload:
                hcfg["panic"] = str(payload["panic"] or "").strip()
            if "resume" in payload:
                hcfg["resume"] = str(payload["resume"] or "").strip()
            self._load_from_config()
            if payload.get("save"):
                self._save_fn()
        self._reload_event.set()
        time.sleep(0.08)
        return self.snapshot()

    def _loop(self) -> None:
        if os.name != "nt":
            return
        user32 = ctypes.windll.user32
        WM_HOTKEY = 0x0312
        PM_REMOVE = 0x0001
        ID_PANIC = 1
        ID_RESUME = 2

        class MSG(ctypes.Structure):
            _fields_ = [
                ("hwnd", ctypes.c_void_p),
                ("message", ctypes.c_uint),
                ("wParam", ctypes.c_size_t),
                ("lParam", ctypes.c_ssize_t),
                ("time", ctypes.c_uint),
                ("pt_x", ctypes.c_long),
                ("pt_y", ctypes.c_long),
            ]

        def _unregister_all() -> None:
            try:
                user32.UnregisterHotKey(None, ID_PANIC)
            except Exception:
                pass
            try:
                user32.UnregisterHotKey(None, ID_RESUME)
            except Exception:
                pass
            with self._lock:
                self.active_panic = False
                self.active_resume = False

        def _apply_bindings() -> None:
            _unregister_all()
            with self._lock:
                enabled = self.enabled
                p_str = self.panic_combo
                r_str = self.resume_combo
                self.last_error = ""
            if not enabled:
                return
            errs: List[str] = []
            ok_p = False
            ok_r = False
            if p_str:
                parsed = _parse_hotkey_combo(p_str)
                if parsed is None:
                    errs.append(f"Invalid panic key: {p_str}")
                elif user32.RegisterHotKey(None, ID_PANIC, parsed[0], parsed[1]):
                    ok_p = True
                else:
                    errs.append(f"Key already in use: {p_str}")
            if r_str:
                parsed = _parse_hotkey_combo(r_str)
                if parsed is None:
                    errs.append(f"Invalid resume key: {r_str}")
                elif user32.RegisterHotKey(None, ID_RESUME, parsed[0], parsed[1]):
                    ok_r = True
                else:
                    errs.append(f"Key already in use: {r_str}")
            with self._lock:
                self.active_panic = ok_p
                self.active_resume = ok_r
                self.last_error = "; ".join(errs)

        _apply_bindings()
        msg = MSG()
        try:
            while not self._stop_event.is_set():
                if self._reload_event.is_set():
                    self._reload_event.clear()
                    _apply_bindings()
                while user32.PeekMessageW(ctypes.byref(msg), None, 0, 0, PM_REMOVE):
                    if msg.message == WM_HOTKEY:
                        if msg.wParam == ID_PANIC:
                            self._engine.panic_reset()
                            print(
                                f"\n{Ansi.BOLD}{Ansi.YELLOW}HOTKEY PANIC:{Ansi.RESET} "
                                f"Global filter paused (0 ms).\n",
                                flush=True,
                            )
                        elif msg.wParam == ID_RESUME:
                            self._engine.apply_toggle(
                                {"global_enabled": True, "ban_mode": "drop", "save": False}
                            )
                            print(
                                f"\n{Ansi.BOLD}{Ansi.GREEN}HOTKEY RESUME:{Ansi.RESET} "
                                f"Global filter active (DROP 100%).\n",
                                flush=True,
                            )
                self._stop_event.wait(timeout=0.05)
        finally:
            _unregister_all()

    def snapshot(self) -> Dict[str, Any]:
        with self._lock:
            return {
                "enabled": self.enabled,
                "panic": self.panic_combo,
                "resume": self.resume_combo,
                "active_panic": self.active_panic,
                "active_resume": self.active_resume,
                "error": self.last_error,
            }

    def stop(self) -> None:
        self._stop_event.set()
        self._thread.join(timeout=1.5)


def get_process_ram_mb() -> float:
    if os.name != "nt":
        return 0.0
    try:
        class _PMC(ctypes.Structure):
            _fields_ = [
                ("cb", ctypes.c_uint32),
                ("PageFaultCount", ctypes.c_uint32),
                ("PeakWorkingSetSize", ctypes.c_size_t),
                ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t),
                ("PeakPagefileUsage", ctypes.c_size_t),
            ]
        pmc = _PMC()
        pmc.cb = ctypes.sizeof(_PMC)
        hproc = ctypes.windll.kernel32.GetCurrentProcess()
        if ctypes.windll.psapi.GetProcessMemoryInfo(hproc, ctypes.byref(pmc), pmc.cb):
            return round(pmc.WorkingSetSize / (1024.0 * 1024.0), 1)
    except Exception:
        pass
    return 0.0


def send_windows_toast(title: str, message: str) -> None:
    """Zero-dependency Windows toast/balloon notification via PowerShell."""
    if os.name != "nt":
        return
    t_safe = str(title or "PATHFINDER").replace("'", "").replace('"', "")[:64]
    m_safe = str(message or "").replace("'", "").replace('"', "")[:200]
    ps_script = (
        "Add-Type -AssemblyName System.Windows.Forms; "
        "$n = New-Object System.Windows.Forms.NotifyIcon; "
        "$n.Icon = [System.Drawing.SystemIcons]::Information; "
        "$n.Visible = $true; "
        f"$n.ShowBalloonTip(4000, '{t_safe}', '{m_safe}', [System.Windows.Forms.ToolTipIcon]::Info); "
        "Start-Sleep -Seconds 4; $n.Dispose()"
    )
    try:
        subprocess.Popen(
            ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps_script],
            creationflags=0x08000000,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except Exception:
        pass


def get_autostart_enabled() -> bool:
    if os.name != "nt":
        return False
    try:
        res = subprocess.run(
            ["schtasks", "/Query", "/TN", "PathfinderRelayAutostart"],
            capture_output=True,
            timeout=3.0,
            creationflags=0x08000000,
        )
        return res.returncode == 0
    except Exception:
        return False


def set_autostart_enabled(enabled: bool) -> Tuple[bool, str]:
    if os.name != "nt":
        return False, "Windows only"
    try:
        if enabled:
            if getattr(sys, "frozen", False):
                tr_cmd = f'"{sys.executable}"'
            else:
                tr_cmd = f'"{sys.executable}" "{os.path.abspath(__file__)}" --open-ui'
            res = subprocess.run(
                [
                    "schtasks",
                    "/Create",
                    "/TN",
                    "PathfinderRelayAutostart",
                    "/TR",
                    tr_cmd,
                    "/SC",
                    "ONLOGON",
                    "/RL",
                    "HIGHEST",
                    "/F",
                ],
                capture_output=True,
                text=True, encoding="utf-8", errors="ignore",
                timeout=5.0,
                creationflags=0x08000000,
            )
            return res.returncode == 0, (res.stdout or res.stderr or "").strip()
        else:
            res = subprocess.run(
                ["schtasks", "/Delete", "/TN", "PathfinderRelayAutostart", "/F"],
                capture_output=True,
                text=True, encoding="utf-8", errors="ignore",
                timeout=5.0,
                creationflags=0x08000000,
            )
            return True, (res.stdout or res.stderr or "Removed").strip()
    except Exception as exc:
        return False, str(exc)


def toggle_console_window(hide: Optional[bool] = None) -> bool:
    if os.name != "nt":
        return False
    try:
        hwnd = ctypes.windll.kernel32.GetConsoleWindow()
        if not hwnd:
            return False
        user32 = ctypes.windll.user32
        is_vis = bool(user32.IsWindowVisible(hwnd))
        if hide is None:
            hide = is_vis
        user32.ShowWindow(hwnd, 0 if hide else 5)
        return not hide
    except Exception:
        return False


def _render_obs_overlay_html(expected_token: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><style>
body {{ margin:0; padding:8px; background:transparent; font-family:'Segoe UI',monospace; overflow:hidden; }}
.box {{ display:inline-flex; align-items:center; gap:10px; background:rgba(10,12,18,0.82); border:1px solid rgba(74,222,128,0.45); border-radius:8px; padding:8px 14px; color:#fff; box-shadow:0 4px 16px rgba(0,0,0,0.45); }}
.dot {{ width:9px; height:9px; border-radius:50%; background:#4ade80; box-shadow:0 0 8px #4ade80; }}
.title {{ font-weight:900; font-size:12px; letter-spacing:0.06em; color:#9ca3af; }}
.ping {{ font-weight:900; font-size:18px; color:#4ade80; }}
.meta {{ font-size:11px; color:#cbd5e1; }}
</style></head><body>
<div class="box"><span id="dot" class="dot"></span><div><div class="title">PATHFINDER v{APP_VERSION}</div><div class="meta" id="meta">Connecting...</div></div><div class="ping" id="ping">--ms</div></div>
<script>
const TOK = "{expected_token}";
const QS = new URLSearchParams(location.search);
const TH = QS.get("theme") || "dark";
const ACC = TH === "orange" ? "#ff6b2b" : (TH === "cyan" ? "#22d3ee" : (TH === "sakura" ? "#f472b6" : "#4ade80"));
if (QS.get("compact") === "1") {{ document.querySelector(".box").style.padding = "5px 10px"; }}
document.querySelector(".box").style.borderColor = ACC;
async function tick() {{
  try {{
    const r = await fetch("/status", {{ headers: {{ "Authorization": "Bearer " + TOK }} }});
    const d = (await r.json()).status || {{}};
    const vp = d.vvo_probe || {{}};
    const p = vp.compare_ping_ms != null ? vp.compare_ping_ms : vp.ping_ms;
    const pEl = document.getElementById("ping");
    pEl.textContent = p != null ? p + "ms" : "--ms";
    pEl.style.color = p != null && p < 48 ? "#4ade80" : (p != null && p <= 115 ? "#facc15" : "#f87171");
    const dot = document.getElementById("dot");
    dot.style.background = d.global_enabled ? "#4ade80" : "#facc15";
    const ac = (d.ac_status || {{}}).detected ? "AC OK" : "WAIT AC";
    document.getElementById("meta").textContent = (d.global_enabled ? (d.ban_mode || "drop").toUpperCase() : "0ms OFF") + (d.strict_whitelist ? " • STRICT" : "") + " • " + ac;
  }} catch (e) {{}}
}}
tick(); setInterval(tick, 1500);
</script></body></html>"""


def _render_api_docs_html() -> str:
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><title>PATHFINDER Local API Docs</title><style>
body {{ background:#0d0f14; color:#e5e7eb; font-family:monospace; padding:24px; max-width:860px; margin:0 auto; line-height:1.6; }}
h1 {{ color:#4ade80; }} code {{ background:#181c26; padding:2px 6px; border-radius:4px; color:#93c5fd; }}
.ep {{ background:#13161f; border:1px solid #252a38; border-radius:6px; padding:10px 14px; margin-bottom:10px; }}
.m {{ font-weight:900; color:#facc15; margin-right:8px; }}
</style></head><body>
<h1>PATHFINDER v{APP_VERSION} — Local REST API</h1>
<p>All protected routes require header <code>Authorization: Bearer &lt;auth_token&gt;</code> (from <code>config.json</code>).</p>
<div class="ep"><span class="m">GET</span><code>/status</code> — Full live status, peers, AC wave status, VVO/NSK probe, PPS, port stats.</div>
<div class="ep"><span class="m">GET</span><code>/obs</code> — Transparent OBS Browser Source Overlay (no auth header needed, token embedded).</div>
<div class="ep"><span class="m">GET</span><code>/export/csv</code> — Download live telemetry peers as CSV.</div>
<div class="ep"><span class="m">GET</span><code>/config/export</code> — Download sanitized config.json backup.</div>
<div class="ep"><span class="m">POST</span><code>/toggle</code> — Update <code>global_enabled</code>, <code>ban_mode</code>, <code>strict_whitelist</code>, <code>dry_run</code>, <code>extra_delay_ms</code>, <code>jitter_ms</code>, <code>loss_pct</code>.</div>
<div class="ep"><span class="m">POST</span><code>/panic</code> — Instant 0ms reset + flush (optional <code>auto_resume_min</code>).</div>
<div class="ep"><span class="m">POST</span><code>/rules</code> — Modify <code>bypass_cities</code> / <code>delayed_cities</code> / <code>delayed_countries</code>.</div>
<div class="ep"><span class="m">POST</span><code>/profiles</code> — Manage VDK/NSK custom profiles (<code>save</code> / <code>apply</code> / <code>delete</code>).</div>
<div class="ep"><span class="m">POST</span><code>/trace-vvo</code> — Trigger GeoIP tracert (<code>both</code>, <code>nsk</code>, <code>custom</code> + <code>custom_ip</code>).</div>
<div class="ep"><span class="m">POST</span><code>/benchmark-vvo</code> — Run 15-packet CQS Stress Benchmark on VVO Main/Alt + NSK.</div>
<div class="ep"><span class="m">POST</span><code>/network-doctor</code> — Run 7-point Network Doctor self-check.</div>
<div class="ep"><span class="m">POST</span><code>/diag/dns</code> | <code>/diag/mtu</code> | <code>/diag/bufferbloat</code> | <code>/diag/ping-race</code> — Network diagnostics.</div>
<div class="ep"><span class="m">POST</span><code>/hotkeys</code> — Configure optional WinAPI global hotkeys.</div>
<div class="ep"><span class="m">POST</span><code>/autostart</code> — Toggle Windows Task Scheduler autostart.</div>
<div class="ep"><span class="m">POST</span><code>/console-toggle</code> — Hide/show the Windows console window (tray mode).</div>
</body></html>"""


def _detect_active_vpns(socket_mapper: ProcessSocketMapper) -> List[str]:
    """Detect active gaming accelerators / VPNs via running process names."""
    found: List[str] = []
    checks = [
        ("ExitLag", ("exitlag.exe", "exitlagservice.exe")),
        ("GearUP", ("gearup.exe", "gearupbooster.exe", "uubooster.exe")),
        ("Cloudflare WARP", ("warp-svc.exe", "cloudflare warp.exe")),
        ("WireGuard", ("wireguard.exe",)),
        ("Mullvad / OpenVPN", ("mullvad-daemon.exe", "openvpn.exe")),
    ]
    for label, procs in checks:
        if any(socket_mapper.is_process_running(p) for p in procs):
            found.append(label)
    return found


def _get_lan_ipv4() -> str:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("1.1.1.1", 80))
        ip = s.getsockname()[0]
        s.close()
        return str(ip)
    except Exception:
        return "127.0.0.1"


def _compute_safety_proof() -> Dict[str, Any]:
    """Compute SHA-256 hashes of core files and verify WinDivert64.sys Authenticode signature."""
    import hashlib

    files_out: List[Dict[str, Any]] = []
    targets = [
        ("relay_server.py", os.path.join(SCRIPT_DIR, "relay_server.py")),
        ("ui.html", os.path.join(SCRIPT_DIR, "ui.html")),
        ("config.json", os.path.join(SCRIPT_DIR, "config.json")),
    ]
    wd_path = ""
    if pydivert is not None:
        try:
            cand = os.path.join(os.path.dirname(pydivert.__file__), "windivert_dll", "WinDivert64.sys")
            if os.path.isfile(cand):
                wd_path = cand
                targets.append(("WinDivert64.sys", cand))
        except Exception:
            pass
    for name, fpath in targets:
        if os.path.isfile(fpath):
            h = hashlib.sha256()
            with open(fpath, "rb") as fh:
                for chunk in iter(lambda: fh.read(65536), b""):
                    h.update(chunk)
            files_out.append(
                {
                    "name": name,
                    "size_kb": round(os.path.getsize(fpath) / 1024.0, 1),
                    "sha256": h.hexdigest(),
                }
            )
    wd_sig = "Not found"
    if wd_path:
        try:
            res = subprocess.run(
                [
                    "powershell",
                    "-NoProfile",
                    "-Command",
                    f"(Get-AuthenticodeSignature '{wd_path}').Status.ToString() + ' | ' + (Get-AuthenticodeSignature '{wd_path}').SignerCertificate.Subject",
                ],
                capture_output=True,
                text=True, encoding="utf-8", errors="ignore",
                timeout=4.0,
                creationflags=0x08000000,
            )
            wd_sig = (res.stdout or "").strip() or "Unknown"
        except Exception:
            wd_sig = "Check failed"
    sac_state = "unknown"
    try:
        res = subprocess.run(
            [
                "powershell",
                "-NoProfile",
                "-Command",
                "(Get-ItemProperty 'HKLM:\\SYSTEM\\CurrentControlSet\\Control\\CI\\Policy' -ErrorAction SilentlyContinue).VerifiedAndReputablePolicyState",
            ],
            capture_output=True,
            text=True, encoding="utf-8", errors="ignore",
            timeout=3.0,
            creationflags=0x08000000,
        )
        raw_v = (res.stdout or "").strip()
        sac_state = {"0": "OFF", "1": "ON", "2": "Evaluation"}.get(raw_v, raw_v or "N/A")
    except Exception:
        pass
    return {
        "version": APP_VERSION,
        "checked_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "windivert_signature": wd_sig,
        "smart_app_control": sac_state,
        "files": files_out,
    }


def _run_udp_burst_test(target_ip: str = "5.101.218.35", port: int = 27015, count: int = 50) -> Dict[str, Any]:
    """Send a rapid 50-packet UDP burst to measure micro-loss and jitter."""
    count = max(10, min(100, int(count)))
    rtts: List[float] = []
    lost = 0
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(0.35)
    sess = os.urandom(8)
    try:
        for i in range(1, count + 1):
            ts_b = int(time.monotonic() * 1_000_000).to_bytes(8, "big")
            pkt = bytes([0xF0, 0x01, 0x01, 0x20, 0, 0, 0, 0]) + sess + i.to_bytes(8, "big") + ts_b
            t0 = time.perf_counter()
            try:
                s.sendto(pkt, (target_ip, port))
                data, _ = s.recvfrom(512)
                if data:
                    rtts.append(round((time.perf_counter() - t0) * 1000.0, 2))
                else:
                    lost += 1
            except socket.timeout:
                lost += 1
            except OSError:
                lost += 1
            time.sleep(0.015)
    finally:
        try:
            s.close()
        except Exception:
            pass
    loss_pct = round((lost / count) * 100.0, 1)
    avg_ms = round(sum(rtts) / len(rtts), 2) if rtts else None
    min_ms = min(rtts) if rtts else None
    max_ms = max(rtts) if rtts else None
    jitter = (
        round(sum(abs(rtts[i] - rtts[i - 1]) for i in range(1, len(rtts))) / max(1, len(rtts) - 1), 2)
        if len(rtts) > 1
        else 0.0
    )
    return {
        "ok": True,
        "target_ip": target_ip,
        "port": port,
        "sent": count,
        "received": len(rtts),
        "lost": lost,
        "loss_pct": loss_pct,
        "min_ms": min_ms,
        "avg_ms": avg_ms,
        "max_ms": max_ms,
        "jitter_ms": jitter,
    }


def _run_mtu_discover(target_ip: str = "5.101.218.35") -> Dict[str, Any]:
    """Binary-search optimal Path MTU (payload 1200..1472 -> MTU 1228..1500) via ping -f -l."""
    lo, hi = 1200, 1472
    best = 1200
    steps: List[Dict[str, Any]] = []
    while lo <= hi:
        mid = (lo + hi) // 2
        try:
            res = subprocess.run(
                ["ping", "-n", "1", "-w", "900", "-f", "-l", str(mid), target_ip],
                capture_output=True,
                text=True, encoding="utf-8", errors="ignore",
                timeout=2.0,
                creationflags=0x08000000,
            )
            out_l = (res.stdout or "").lower()
            ok = (res.returncode == 0) and ("fragment" not in out_l) and ("100%" not in out_l)
        except Exception:
            ok = False
        steps.append({"payload": mid, "mtu": mid + 28, "ok": ok})
        if ok:
            best = mid
            lo = mid + 1
        else:
            hi = mid - 1
    return {
        "ok": True,
        "target_ip": target_ip,
        "best_payload": best,
        "optimal_mtu": best + 28,
        "steps": steps,
    }


def _recommend_exitlag_node(vvo_snap: Dict[str, Any]) -> Dict[str, str]:
    """Recommend best ExitLag node based on current Vladivostok ping & trace."""
    ping_ms = vvo_snap.get("ping_ms")
    alt_ms = vvo_snap.get("compare_ping_ms")
    if ping_ms is None:
        return {"node": "RU Khabarovsk 01", "reason": "VVO ping unavailable — try RU Khabarovsk 01 or RU Vladivostok 01"}
    if ping_ms <= 45:
        return {"node": "Direct ISP (No ExitLag needed)", "reason": f"Direct route is already fast ({ping_ms}ms)"}
    if ping_ms >= 140:
        return {"node": "RU Khabarovsk 01 (CS2 only)", "reason": f"Detour detected ({ping_ms}ms) — apply ExitLag ONLY to cs2.exe, NEVER to FACEIT AC!"}
    if alt_ms is not None and alt_ms < ping_ms - 15:
        return {"node": "RU Vladivostok 01", "reason": f"Alt node is faster ({alt_ms}ms vs {ping_ms}ms) — try RU Vladivostok 01"}
    return {"node": "RU Khabarovsk 01 / JP Tokyo 02", "reason": f"Moderate ping ({ping_ms}ms) — test Khabarovsk 01 vs Tokyo 02"}


def _render_obs_radar_html(auth_token: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>PATHFINDER OBS Mini-Radar</title>
<style>
  html,body{{margin:0;padding:0;background:transparent;overflow:hidden;font-family:monospace;}}
  .wrap{{width:260px;height:260px;position:relative;border-radius:50%;background:radial-gradient(circle,rgba(12,18,28,0.86) 0%,rgba(8,10,16,0.92) 100%);border:1.5px solid rgba(34,211,238,0.45);box-shadow:0 0 18px rgba(0,0,0,0.6);}}
  canvas{{width:260px;height:260px;display:block;border-radius:50%;}}
  .hud{{position:absolute;bottom:10px;left:0;right:0;text-align:center;font-size:10px;color:#e2e8f0;text-shadow:0 1px 4px #000;pointer-events:none;}}
</style></head><body>
<div class="wrap"><canvas id="c" width="260" height="260"></canvas><div class="hud" id="h">PATHFINDER RADAR</div></div>
<script>
const TOKEN={json.dumps(auth_token)};
const cv=document.getElementById("c"),ctx=cv.getContext("2d"),hud=document.getElementById("h");
let peers=[],angle=0,vvoMs="--",strict=false;
async function poll(){{
  try{{
    const r=await fetch("/status",{{headers:{{Authorization:"Bearer "+TOKEN}}}});
    const d=await r.json(); const s=d.status||{{}};
    peers=s.telemetry_peers||[];
    const lr=s.local_udp_redirect||{{}};
    vvoMs=(lr.enabled && lr.last_rtt_ms!=null)?(lr.last_rtt_ms+"ms"):((s.vvo_probe&&s.vvo_probe.ping_ms!=null)?(s.vvo_probe.ping_ms+"ms"):"--");
    strict=!!s.strict_whitelist;
    const ban=peers.filter(p=>p.verdict==="drop"||p.verdict==="delay").length;
    const ok=peers.filter(p=>p.verdict==="pass").length;
    hud.textContent=`VVO ${{vvoMs}} | BAN:${{ban}} OK:${{ok}}`;
  }}catch(e){{}}
}}
function draw(){{
  ctx.clearRect(0,0,260,260);
  const cx=130,cy=130;
  ctx.strokeStyle="rgba(34,211,238,0.18)"; ctx.lineWidth=1;
  [40,80,118].forEach(r=>{{ctx.beginPath();ctx.arc(cx,cy,r,0,Math.PI*2);ctx.stroke();}});
  ctx.beginPath();ctx.moveTo(cx,12);ctx.lineTo(cx,248);ctx.moveTo(12,cy);ctx.lineTo(248,cy);ctx.stroke();
  angle=(angle+0.04)%(Math.PI*2);
  ctx.beginPath();ctx.moveTo(cx,cy);ctx.arc(cx,cy,120,angle-0.45,angle);ctx.closePath();
  ctx.fillStyle="rgba(34,211,238,0.16)";ctx.fill();
  peers.forEach((p,i)=>{{
    const a=((i*137.5)%360)*Math.PI/180;
    const dist=(p.verdict==="pass")?42:82+((i*17)%30);
    const x=cx+Math.cos(a)*dist, y=cy+Math.sin(a)*dist;
    ctx.beginPath();ctx.arc(x,y,p.verdict==="pass"?4.5:3,0,Math.PI*2);
    ctx.fillStyle=(p.verdict==="pass")?"#22c55e":"#ef4444";ctx.fill();
  }});
  ctx.beginPath();ctx.arc(cx,cy,4,0,Math.PI*2);ctx.fillStyle="#38bdf8";ctx.fill();
  requestAnimationFrame(draw);
}}
poll(); setInterval(poll,2500); draw();
</script></body></html>"""


def make_control_handler(
    engine: PolicyEngine,
    interceptor: WinDivertInterceptor,
    visual_ping: VisualPingDisplay,
    process_filter: ProcessFilter,
    updater: UpdateChecker,
    vvo_probe: VladivostokProbe,
    auto_safe: AutoSafeWatcher,
    hotkeys: GlobalHotkeyManager,
    local_redirector: LocalUdpRedirector,
    expected_token: str,
) -> type[BaseHTTPRequestHandler]:
    lan_state: Dict[str, Any] = {"server": None, "enabled": False, "ip": ""}

    class ControlHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:
            # Suppress noisy default HTTP access logs so live IP logs stay readable.
            return

        def _send_json(self, code: int, body: Dict[str, Any]) -> None:
            raw = json.dumps(body, indent=2).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def _check_auth(self) -> bool:
            auth = self.headers.get("Authorization", "")
            token = auth[7:].strip() if auth.lower().startswith("bearer ") else ""
            if not expected_token or not hmac.compare_digest(token, expected_token):
                self._send_json(401, {"error": "Invalid token"})
                return False
            return True

        def _read_json(self) -> Dict[str, Any]:
            length = int(self.headers.get("Content-Length", "0"))
            if length > 1024 * 1024:
                raise ValueError("Request body too large")
            if length == 0:
                return {}
            raw = self.rfile.read(length)
            return json.loads(raw.decode("utf-8"))

        def _full_status(self, snap: Dict[str, Any]) -> Dict[str, Any]:
            merged = dict(snap)
            merged.update(interceptor.stats())
            merged["update"] = updater.snapshot()
            vp_snap = vvo_probe.snapshot()
            merged["vvo_probe"] = vp_snap
            merged["auto_safe"] = auto_safe.snapshot()
            merged["hotkeys"] = hotkeys.snapshot()
            lr_snap = local_redirector.snapshot()
            lr_snap["real_vvo_ping_ms"] = vp_snap.get("ping_ms")
            merged["local_udp_redirect"] = lr_snap
            merged["autostart_enabled"] = get_autostart_enabled()
            merged["active_vpns"] = _detect_active_vpns(interceptor.socket_mapper)
            merged["exitlag_rec"] = _recommend_exitlag_node(vp_snap)
            merged["uptime_sec"] = int(time.monotonic() - interceptor._session_start_ts)
            merged["config_undo_count"] = len(engine._config_history)
            merged["webhook"] = dict(engine.config.get("webhook", {}))
            return merged

        def do_GET(self) -> None:
            path = self.path.split("?")[0]
            if path == "/pathfinder-upper.png":
                img_path = os.path.join(SCRIPT_DIR, "pathfinder-upper.png")
                if not os.path.isfile(img_path):
                    self._send_json(404, {"error": "pathfinder-upper.png not found"})
                    return
                with open(img_path, "rb") as fh:
                    raw = fh.read()
                self.send_response(200)
                self.send_header("Content-Type", "image/png")
                self.send_header("Content-Length", str(len(raw)))
                self.send_header("Cache-Control", "public, max-age=3600")
                self.end_headers()
                self.wfile.write(raw)
                return

            if path == "/stare.jpg":
                img_path = os.path.join(SCRIPT_DIR, "assets", "stare.jpg")
                if not os.path.isfile(img_path):
                    img_path = os.path.join(SCRIPT_DIR, "stare.jpg")
                if not os.path.isfile(img_path):
                    self._send_json(404, {"error": "stare.jpg not found"})
                    return
                with open(img_path, "rb") as fh:
                    raw = fh.read()
                self.send_response(200)
                self.send_header("Content-Type", "image/jpeg")
                self.send_header("Content-Length", str(len(raw)))
                self.send_header("Cache-Control", "public, max-age=3600")
                self.end_headers()
                self.wfile.write(raw)
                return

            if path in ("/", "/index.html", "/ui"):
                ui_path = os.path.join(SCRIPT_DIR, "ui.html")
                if not os.path.isfile(ui_path):
                    self._send_json(404, {"error": "ui.html not found"})
                    return
                with open(ui_path, "r", encoding="utf-8") as fh:
                    html = fh.read().replace("__RELAY_AUTH_TOKEN__", expected_token)
                raw = html.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
                return

            if path == "/obs":
                raw = _render_obs_overlay_html(expected_token).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
                return

            if path == "/obs-radar":
                raw = _render_obs_radar_html(expected_token).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
                return

            if path == "/api-docs":
                raw = _render_api_docs_html().encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
                return

            if not self._check_auth():
                return
            if path == "/status":
                self._send_json(
                    200,
                    {"ok": True, "status": self._full_status(engine.status_snapshot())},
                )
            elif path == "/config/export":
                self._send_json(200, engine.export_backup())
            elif path == "/safety-proof":
                self._send_json(200, {"ok": True, "proof": _compute_safety_proof()})
            elif path == "/lan-qr":
                lan_ip = _get_lan_ipv4()
                c_port = int(engine.config.get("control", {}).get("port", 9090))
                listen_h = str(engine.config.get("control", {}).get("listen_host", "127.0.0.1"))
                lan_active = (listen_h == "0.0.0.0") or bool(lan_state.get("enabled"))
                self._send_json(
                    200,
                    {
                        "ok": True,
                        "lan_ip": lan_ip,
                        "port": c_port,
                        "url": f"http://{lan_ip}:{c_port}/",
                        "lan_active": lan_active,
                    },
                )
            elif path == "/sockets":
                with interceptor.socket_mapper._lock:
                    udp_socks = [
                        {"proto": "UDP", "local_port": lp, "pid": pid, "process": pname}
                        for lp, (pid, pname) in interceptor.socket_mapper._udp_map.items()
                        if pname in ("faceitservice.exe", "faceitclient.exe", "cs2.exe")
                    ]
                self._send_json(200, {"ok": True, "sockets": udp_socks[:40]})
            elif path == "/export/csv":
                peers = interceptor.stats().get("telemetry_peers", [])
                lines = ["ip,location,proto,port,verdict,action,measured_rtt_ms,hits,last_seen_ago_sec"]
                for p in peers:
                    loc = str(p.get("location", "")).replace(",", " ")
                    act = str(p.get("action", "")).replace(",", " ")
                    lines.append(
                        f"{p.get('ip','')},{loc},{p.get('proto','')},{p.get('port',0)},"
                        f"{p.get('verdict','')},{act},{p.get('measured_rtt_ms','')},"
                        f"{p.get('hits',1)},{p.get('last_seen_ago_sec',0)}"
                    )
                raw = ("\n".join(lines) + "\n").encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/csv; charset=utf-8")
                self.send_header("Content-Disposition", "attachment; filename=pathfinder-telemetry.csv")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
            else:
                self._send_json(404, {"error": f"Unknown route: GET {path}"})

        def do_POST(self) -> None:
            if not self._check_auth():
                return
            path = self.path.split("?")[0]
            try:
                payload = self._read_json()
                if path in ("/panic", "/reset"):
                    snap = engine.panic_reset(auto_resume_min=int(payload.get("auto_resume_min", 0) or 0))
                    self._send_json(
                        200,
                        {
                            "ok": True,
                            "action": "panic_reset",
                            "status": self._full_status(snap),
                        },
                    )
                elif path == "/toggle":
                    snap = engine.apply_toggle(payload)
                    self._send_json(
                        200, {"ok": True, "status": self._full_status(snap)}
                    )
                elif path == "/rules":
                    snap = engine.update_rules(payload)
                    self._send_json(
                        200, {"ok": True, "status": self._full_status(snap)}
                    )
                elif path == "/visual-ping":
                    visual_ping.update(payload)
                    self._send_json(
                        200,
                        {"ok": True, "status": self._full_status(engine.status_snapshot())},
                    )
                elif path == "/process-filter":
                    process_filter.update(payload)
                    interceptor.delay_queue.flush_all()
                    self._send_json(
                        200,
                        {"ok": True, "status": self._full_status(engine.status_snapshot())},
                    )
                elif path == "/check-update":
                    updater.trigger_check()
                    self._send_json(
                        200,
                        {"ok": True, "status": self._full_status(engine.status_snapshot())},
                    )
                elif path == "/discovered/clear":
                    snap = engine.clear_discovered()
                    self._send_json(
                        200,
                        {"ok": True, "status": self._full_status(snap)},
                    )
                elif path == "/probe-vvo":
                    vvo_probe.trigger_now()
                    self._send_json(
                        200,
                        {"ok": True, "status": self._full_status(engine.status_snapshot())},
                    )
                elif path == "/trace-vvo":
                    which = str(payload.get("target", "both")).strip().lower()
                    custom_ip = str(payload.get("custom_ip", "")).strip()
                    vvo_probe.trigger_trace(which=which, custom_ip=custom_ip)
                    self._send_json(
                        200,
                        {"ok": True, "status": self._full_status(engine.status_snapshot())},
                    )
                elif path == "/benchmark-vvo":
                    vvo_probe.trigger_benchmark()
                    self._send_json(
                        200,
                        {"ok": True, "status": self._full_status(engine.status_snapshot())},
                    )
                elif path == "/diag/dns":
                    self._send_json(200, {"ok": True, "results": vvo_probe.run_dns_race()})
                elif path == "/diag/mtu":
                    self._send_json(200, {"ok": True, "result": vvo_probe.run_mtu_check()})
                elif path == "/diag/bufferbloat":
                    self._send_json(200, {"ok": True, "result": vvo_probe.run_bufferbloat_test()})
                elif path == "/diag/ping-race":
                    self._send_json(200, {"ok": True, "results": vvo_probe.run_ping_race()})
                elif path == "/diag/flush-dns":
                    res = subprocess.run(
                        ["ipconfig", "/flushdns"],
                        capture_output=True,
                        text=True, encoding="utf-8", errors="ignore",
                        timeout=4.0,
                        creationflags=0x08000000,
                    )
                    self._send_json(200, {"ok": res.returncode == 0, "output": (res.stdout or "").strip()[:300]})
                elif path == "/diag/route-table":
                    res = subprocess.run(
                        ["route", "print", "0.0.0.0"],
                        capture_output=True,
                        text=True, encoding="utf-8", errors="ignore",
                        timeout=4.0,
                        creationflags=0x08000000,
                    )
                    lines = [ln.strip() for ln in (res.stdout or "").splitlines() if "0.0.0.0" in ln][:8]
                    self._send_json(200, {"ok": True, "routes": lines})
                elif path == "/auto-safe":
                    auto_safe.update(payload)
                    self._send_json(
                        200,
                        {"ok": True, "status": self._full_status(engine.status_snapshot())},
                    )
                elif path == "/hotkeys":
                    hotkeys.update(payload)
                    self._send_json(
                        200,
                        {"ok": True, "status": self._full_status(engine.status_snapshot())},
                    )
                elif path == "/local-redirect":
                    local_redirector.update(payload)
                    self._send_json(
                        200,
                        {"ok": True, "status": self._full_status(engine.status_snapshot())},
                    )
                elif path == "/local-redirect/test":
                    res = local_redirector.self_test()
                    self._send_json(200, res)
                elif path == "/city-delay":
                    snap = engine.update_city_delay(
                        str(payload.get("city", "")),
                        int(payload.get("delay_ms", 0) or 0),
                    )
                    self._send_json(200, {"ok": True, "status": self._full_status(snap)})
                elif path == "/whitelist/learn":
                    peers = interceptor.stats().get("telemetry_peers", [])
                    green_ips = [p["ip"] for p in peers if p.get("verdict") == "pass" and p.get("ip")]
                    res = engine.learn_whitelist(green_ips)
                    self._send_json(
                        200,
                        {"ok": True, "added": res["added"], "status": self._full_status(res["status"])},
                    )
                elif path == "/config/undo":
                    snap = engine.undo_config()
                    self._send_json(200, {"ok": True, "status": self._full_status(snap)})
                elif path == "/windivert/restart":
                    ok = interceptor.restart_handle()
                    self._send_json(
                        200,
                        {"ok": ok, "status": self._full_status(engine.status_snapshot())},
                    )
                elif path == "/webhook":
                    wcfg = engine.update_webhook(payload)
                    self._send_json(
                        200,
                        {"ok": True, "webhook": wcfg, "status": self._full_status(engine.status_snapshot())},
                    )
                elif path == "/webhook/test":
                    res = engine.send_webhook(
                        "PATHFINDER Alert Test",
                        f"Webhook connected! Version v{APP_VERSION} — Vladivostok ready.",
                        force=True,
                    )
                    self._send_json(200, res)
                elif path == "/diag/udp-burst":
                    t_ip = str(payload.get("ip") or vvo_probe.target_ip or "5.101.218.35").strip()
                    res = _run_udp_burst_test(t_ip, port=27015, count=int(payload.get("count", 50) or 50))
                    self._send_json(200, res)
                elif path == "/diag/mtu-discover":
                    t_ip = str(payload.get("ip") or vvo_probe.target_ip or "5.101.218.35").strip()
                    res = _run_mtu_discover(t_ip)
                    self._send_json(200, res)
                elif path == "/lan-mode":
                    want = bool(payload.get("enabled", False))
                    lan_ip = _get_lan_ipv4()
                    c_port = int(engine.config.get("control", {}).get("port", 9090))
                    err = ""
                    if want:
                        if lan_state.get("server") is None and str(engine.config.get("control", {}).get("listen_host", "127.0.0.1")) != "0.0.0.0":
                            try:
                                srv = ThreadingHTTPServer((lan_ip, c_port), ControlHandler)
                                threading.Thread(target=srv.serve_forever, name="lan-http", daemon=True).start()
                                lan_state["server"] = srv
                                lan_state["enabled"] = True
                                lan_state["ip"] = lan_ip
                            except OSError as exc:
                                err = str(exc)
                        else:
                            lan_state["enabled"] = True
                    else:
                        srv = lan_state.get("server")
                        lan_state["server"] = None
                        lan_state["enabled"] = False
                        if srv is not None:
                            def _stop_lan(_s: Any = srv) -> None:
                                try:
                                    _s.shutdown()
                                    _s.server_close()
                                except Exception:
                                    pass
                            threading.Thread(target=_stop_lan, daemon=True).start()
                    self._send_json(
                        200,
                        {
                            "ok": not err,
                            "error": err,
                            "lan_active": bool(lan_state.get("enabled")),
                            "url": f"http://{lan_ip}:{c_port}/",
                        },
                    )
                elif path == "/network-doctor":
                    dns_stats = vvo_probe._run_ping_stats("1.1.1.1", count=2)
                    dns_ms = dns_stats.get("ping_ms")
                    st_full = self._full_status(engine.status_snapshot())
                    ac_proc = interceptor.socket_mapper.is_process_running("faceitservice.exe")
                    ac_wave = bool(st_full.get("ac_status", {}).get("detected"))
                    vp_snap = st_full.get("vvo_probe", {})
                    vvo_ms = vp_snap.get("ping_ms")
                    vvo_tier = vp_snap.get("tier", "checking")
                    el_run = bool(st_full.get("exitlag_running"))
                    mmdb_ok = bool(interceptor.resolver.mmdb_loaded)
                    wd_ok = interceptor._handle is not None
                    adm_ok = is_windows_admin()

                    checks = [
                        {
                            "id": "admin",
                            "status": "ok" if adm_ok else "fail",
                            "label": "Administrator & WinDivert",
                            "detail": "Driver active" if (adm_ok and wd_ok) else "Run as Administrator",
                        },
                        {
                            "id": "mmdb",
                            "status": "ok" if mmdb_ok else "warn",
                            "label": "Offline GeoIP DB",
                            "detail": f"READY ({interceptor.resolver.mmdb_build_date})" if mmdb_ok else "HTTP fallback only (click Update DB)",
                        },
                        {
                            "id": "dns",
                            "status": "ok" if (dns_ms is not None and dns_ms < 80) else ("warn" if dns_ms is not None else "fail"),
                            "label": "Internet / DNS (1.1.1.1)",
                            "detail": f"{dns_ms}ms (UDP 53 protected)" if dns_ms is not None else "No ICMP reply",
                        },
                        {
                            "id": "ac",
                            "status": "ok" if (ac_proc and ac_wave) else ("warn" if ac_proc else "fail"),
                            "label": "FACEIT Anti-Cheat",
                            "detail": (
                                "Running & UDP 27015 waves detected"
                                if (ac_proc and ac_wave)
                                else ("Running, waiting for ping wave (restart AC once)" if ac_proc else "Not running — start FACEIT AC")
                            ),
                        },
                        {
                            "id": "vvo",
                            "status": "ok" if vvo_tier == "direct" else ("warn" if vvo_tier in ("normal", "checking") else "fail"),
                            "label": "Vladivostok Route",
                            "detail": (
                                f"{vvo_ms}ms (Direct subsea)"
                                if vvo_tier == "direct"
                                else (
                                    f"{vvo_ms}ms (ExitLag ON — check RU Khabarovsk route!)"
                                    if (el_run and vvo_tier == "detour")
                                    else (f"{vvo_ms}ms ({vvo_tier})" if vvo_ms is not None else "Checking...")
                                )
                            ),
                        },
                        {
                            "id": "filter",
                            "status": "ok" if engine.global_enabled else "warn",
                            "label": "Filter Engine",
                            "detail": (
                                f"{'DRY-RUN ' if engine.dry_run else ''}ACTIVE ({engine.ban_mode.upper()}, Strict={'ON' if engine.strict_whitelist else 'OFF'})"
                                if engine.global_enabled
                                else "PAUSED (0ms — all servers pass)"
                            ),
                        },
                    ]
                    # IPv6 Leak Check (#6)
                    has_global_v6 = False
                    try:
                        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET6):
                            ip6 = ipaddress.IPv6Address(info[4][0].split("%")[0])
                            if ip6.is_global:
                                has_global_v6 = True
                                break
                    except Exception:
                        pass
                    checks.append(
                        {
                            "id": "ipv6",
                            "status": "warn" if has_global_v6 else "ok",
                            "label": "IPv6 Leak Guard",
                            "detail": (
                                "Global IPv6 active (disable IPv6 on NIC if EU servers leak)"
                                if has_global_v6
                                else "No global IPv6 leak detected"
                            ),
                        }
                    )
                    # Wi-Fi vs Ethernet check (#75)
                    wifi_on = False
                    try:
                        w_res = subprocess.run(
                            ["netsh", "wlan", "show", "interfaces"],
                            capture_output=True,
                            text=True, encoding="utf-8", errors="ignore",
                            timeout=2.5,
                            creationflags=0x08000000,
                        )
                        if "connected" in (w_res.stdout or "").lower():
                            wifi_on = True
                    except Exception:
                        pass
                    checks.append(
                        {
                            "id": "wifi",
                            "status": "warn" if wifi_on else "ok",
                            "label": "Network Adapter",
                            "detail": (
                                "Wi-Fi connected (Ethernet cable recommended for lower jitter)"
                                if wifi_on
                                else "Ethernet / Wired adapter"
                            ),
                        }
                    )
                    # Smart App Control + WinDivert Signature + Timer check (#28, #33)
                    proof = _compute_safety_proof()
                    sac = proof.get("smart_app_control", "N/A")
                    wd_sig = proof.get("windivert_signature", "Unknown")
                    checks.append(
                        {
                            "id": "sac",
                            "status": "warn" if sac == "ON" else "ok",
                            "label": "Smart App Control & WinDivert Sig",
                            "detail": f"SAC: {sac} | WinDivert64.sys: {wd_sig[:60]}",
                        }
                    )
                    vpns = _detect_active_vpns(interceptor.socket_mapper)
                    checks.append(
                        {
                            "id": "vpn",
                            "status": "ok",
                            "label": "Active VPN / GPN",
                            "detail": (", ".join(vpns) if vpns else "None detected (Direct ISP)"),
                        }
                    )
                    fails = sum(1 for c in checks if c["status"] == "fail")
                    warns = sum(1 for c in checks if c["status"] == "warn")
                    grade = "S" if (fails == 0 and warns == 0) else ("A" if fails == 0 else ("B" if fails == 1 else "C"))
                    self._send_json(
                        200,
                        {
                            "ok": True,
                            "doctor": {
                                "grade": grade,
                                "checked_at": time.strftime("%H:%M:%S"),
                                "checks": checks,
                            },
                        },
                    )
                elif path == "/geoip/clear-cache":
                    cleared = interceptor.resolver.clear_cache()
                    self._send_json(
                        200,
                        {
                            "ok": True,
                            "cleared": cleared,
                            "status": self._full_status(engine.status_snapshot()),
                        },
                    )
                elif path == "/profiles":
                    snap = engine.manage_profiles(payload)
                    self._send_json(200, {"ok": True, "status": self._full_status(snap)})
                elif path == "/config/import":
                    snap = engine.import_backup(payload)
                    self._send_json(200, {"ok": True, "status": self._full_status(snap)})
                elif path == "/autostart":
                    ok_as, msg_as = set_autostart_enabled(bool(payload.get("enabled", False)))
                    self._send_json(
                        200,
                        {"ok": ok_as, "message": msg_as, "status": self._full_status(engine.status_snapshot())},
                    )
                elif path == "/console-toggle":
                    vis = toggle_console_window(payload.get("hide"))
                    self._send_json(200, {"ok": True, "console_visible": vis})
                elif path == "/notify":
                    send_windows_toast(
                        str(payload.get("title", "PATHFINDER")),
                        str(payload.get("message", "")),
                    )
                    self._send_json(200, {"ok": True})
                elif path == "/auth/regenerate":
                    new_tok = secrets.token_hex(16)
                    with engine._lock:
                        engine.config.setdefault("control", {})["auth_token"] = new_tok
                        engine.save_to_disk()
                    self._send_json(200, {"ok": True, "new_token_saved": True})
                elif path == "/self-update":
                    res = updater.apply_update()
                    self._send_json(200, res)
                elif path == "/updater":
                    auto_apply = bool(payload.get("auto_apply", False))
                    updater.set_auto_apply(auto_apply)
                    ucfg = engine.config.setdefault("updater", {})
                    ucfg["auto_apply"] = auto_apply
                    if payload.get("save", True):
                        engine.save_to_disk()
                    self._send_json(
                        200,
                        {
                            "ok": True,
                            "updater": updater.snapshot(),
                            "status": self._full_status(engine.status_snapshot()),
                        },
                    )
                elif path == "/update-geoip":
                    started = interceptor.resolver.update_mmdb_async()
                    self._send_json(
                        200,
                        {
                            "ok": True,
                            "started": started,
                            "status": self._full_status(engine.status_snapshot()),
                        },
                    )
                elif path == "/config":
                    if "visual_ping" in payload and isinstance(payload["visual_ping"], dict):
                        visual_ping.replace_from_dict(payload["visual_ping"], save=False)
                    if "process_filter" in payload and isinstance(payload["process_filter"], dict):
                        process_filter.replace_from_dict(payload["process_filter"], save=False)
                    snap = engine.replace_policy(payload)
                    self._send_json(
                        200, {"ok": True, "status": self._full_status(snap)}
                    )
                else:
                    self._send_json(404, {"error": f"Unknown route: POST {path}"})
            except (ValueError, json.JSONDecodeError) as exc:
                self._send_json(400, {"error": str(exc)})

    return ControlHandler


def run_server(
    config_path: str,
    open_ui: bool = False,
    safe_mode: bool = False,
) -> None:
    with open(config_path, "r", encoding="utf-8") as fh:
        config = json.load(fh)
    if safe_mode:
        config.setdefault("delay", {})["global_enabled"] = False

    ctrl_cfg = config.get("control", {})
    ctrl_host = str(ctrl_cfg.get("listen_host", "127.0.0.1"))
    ctrl_port = int(ctrl_cfg.get("port", 9090))
    auth_token = str(ctrl_cfg.get("auth_token", ""))

    if ctrl_host != "127.0.0.1" and auth_token == "CHANGE_ME_TO_A_STRONG_RANDOM_TOKEN":
        log.warning("Default control auth_token is in use on non-localhost binding! Change it in %s.", config_path)

    engine = PolicyEngine(config, config_path)
    visual_ping = VisualPingDisplay(engine.config, engine.save_to_disk)
    process_filter = ProcessFilter(engine.config, engine.save_to_disk)
    updater = UpdateChecker(config.get("updater", {}))
    resolver = GeoIPResolver(config.get("geoip", {}))
    vvo_probe = VladivostokProbe(config.get("vvo_probe", {}), resolver)
    local_redirector = LocalUdpRedirector(engine.config, engine.save_to_disk)
    interceptor = WinDivertInterceptor(
        config, engine, resolver, visual_ping, process_filter, local_redirector
    )
    auto_safe = AutoSafeWatcher(
        engine.config, engine, interceptor.socket_mapper, engine.save_to_disk
    )
    hotkeys = GlobalHotkeyManager(engine.config, engine, engine.save_to_disk)

    def _graceful_update_shutdown() -> None:
        try:
            hotkeys.stop()
        except Exception:
            pass
        try:
            local_redirector.stop()
        except Exception:
            pass
        try:
            interceptor.stop()
        except Exception:
            pass

    updater.set_shutdown_callback(_graceful_update_shutdown)
    updater.trigger_check()

    handler_cls = make_control_handler(
        engine,
        interceptor,
        visual_ping,
        process_filter,
        updater,
        vvo_probe,
        auto_safe,
        hotkeys,
        local_redirector,
        auth_token,
    )
    try:
        http_server = ThreadingHTTPServer((ctrl_host, ctrl_port), handler_cls)
    except OSError as exc:
        raise RuntimeError(
            f"Control port {ctrl_host}:{ctrl_port} is already in use ({exc}). "
            "Close any running relay_server.py or PathfinderRelay.exe first."
        ) from exc
    http_thread = threading.Thread(
        target=http_server.serve_forever, name="control-http", daemon=True
    )
    http_thread.start()

    stop_event = threading.Event()

    def _handle_sig(_signum: int, _frame: Any) -> None:
        stop_event.set()

    signal.signal(signal.SIGINT, _handle_sig)
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, _handle_sig)

    try:
        interceptor.start()
        ui_url = f"http://{ctrl_host}:{ctrl_port}/"
        if open_ui:
            try:
                webbrowser.open(ui_url)
            except Exception:
                pass

        mmdb_line = (
            f"{Ansi.GREEN}READY{Ansi.RESET} ({resolver.mmdb_node_count:,} nodes | built {resolver.mmdb_build_date})"
            if resolver.mmdb_loaded
            else f"{Ansi.YELLOW}HTTP FALLBACK{Ansi.RESET} (GeoLite2-City.mmdb not found)"
        )
        pf_snap = process_filter.snapshot()
        proc_line = (
            ", ".join(pf_snap["target_processes"])
            if pf_snap["enabled"] and pf_snap["target_processes"]
            else "ALL PROCESSES"
        )
        bypass_line = ", ".join(config.get("bypass_cities", [])) or "none"
        if not engine.global_enabled:
            delay_line = f"{Ansi.GREEN}0 ms (OFF){Ansi.RESET}"
        elif engine.ban_mode == "drop":
            delay_line = f"{Ansi.BOLD}{Ansi.RED}DROP {engine.drop_loss_pct}% loss{Ansi.RESET} (UDP 53 & bypass protected)"
        else:
            delay_line = f"{Ansi.RED}+{engine.extra_delay_ms} ms{Ansi.RESET} ({engine.delay_direction})"

        print(
            f"\n{Ansi.DIM}{'=' * 68}{Ansi.RESET}\n"
            f"  {Ansi.BOLD}{Ansi.WHITE}PATHFINDER{Ansi.RESET}  {Ansi.DIM}|{Ansi.RESET}  "
            f"{Ansi.CYAN}WinDivert GeoIP Relay v{APP_VERSION}{Ansi.RESET}\n"
            f"{Ansi.DIM}{'=' * 68}{Ansi.RESET}\n"
            f"  {Ansi.BOLD}Web UI     :{Ansi.RESET} {Ansi.CYAN}{ui_url}{Ansi.RESET}\n"
            f"  {Ansi.BOLD}GeoIP DB   :{Ansi.RESET} {mmdb_line}\n"
            f"  {Ansi.BOLD}Delay      :{Ansi.RESET} {delay_line}  {Ansi.DIM}|{Ansi.RESET}  "
            f"{Ansi.GREEN}Priority 0ms: {bypass_line}{Ansi.RESET}\n"
            f"  {Ansi.BOLD}Processes  :{Ansi.RESET} {proc_line} {Ansi.DIM}(browsers stay 0ms){Ansi.RESET}\n"
            f"{Ansi.DIM}{'-' * 68}{Ansi.RESET}\n"
            f"  {Ansi.CYAN}What this does:{Ansi.RESET}\n"
            f"    Adds network delay ONLY to selected FACEIT server regions using\n"
            f"    destination IP GeoIP lookup. No memory reading, no DLL injection,\n"
            f"    and no packet content modification. Other apps stay at 0ms.\n"
            f"{Ansi.DIM}{'-' * 68}{Ansi.RESET}\n"
            f"  {Ansi.YELLOW}Quick Guide:{Ansi.RESET}\n"
            f"    1. Keep this window open while queuing.\n"
            f"    2. Ban or allow servers in the Web UI ({ui_url}).\n"
            f"    3. Restart FACEIT AC once and wait for the probe wave + ~1 min (SYNC: READY).\n"
            f"    4. {Ansi.GREEN}Optional: cs2.exe is automatically bypassed at 0ms (closing in-match is NOT required).{Ansi.RESET}\n"
            f"    5. {Ansi.BOLD}{Ansi.YELLOW}IMPORTANT: Do NOT enable ExitLag/GearUP on FACEIT AC — apply it ONLY to CS2 (cs2.exe)!{Ansi.RESET}\n"
            f"{Ansi.DIM}{'=' * 68}{Ansi.RESET}\n"
            f"{Ansi.DIM}TIME     IP              PROTO PORT  PROCESS            LOCATION                   ACTION{Ansi.RESET}",
            flush=True,
        )

        while not stop_event.is_set():
            stop_event.wait(timeout=0.25)
    except KeyboardInterrupt:
        pass
    finally:
        hotkeys.stop()
        local_redirector.stop()
        auto_safe.stop()
        vvo_probe.stop()
        interceptor.stop()
        http_server.shutdown()
        http_server.server_close()
        log.info("Shutdown complete.")


def main() -> None:
    enable_windows_ansi()
    parser = argparse.ArgumentParser(
        description="Transparent Windows WinDivert GeoIP delay interceptor"
    )
    parser.add_argument(
        "-c",
        "--config",
        default="config.json",
        help="Path to config.json (default: config.json)",
    )
    parser.add_argument(
        "--update-geoip",
        action="store_true",
        help="Download/update GeoLite2-City.mmdb from free mirrors and exit",
    )
    parser.add_argument(
        "--open-ui",
        action="store_true",
        help="Open the local Web UI dashboard in your browser on startup",
    )
    parser.add_argument(
        "--safe",
        action="store_true",
        help="Start in safe mode with global_enabled=False (0ms)",
    )
    args = parser.parse_args()
    cfg_path = resolve_local_path(args.config)

    if args.update_geoip:
        geo_cfg: Dict[str, Any] = {}
        if os.path.isfile(cfg_path):
            with open(cfg_path, "r", encoding="utf-8") as fh:
                geo_cfg = json.load(fh).get("geoip", {})
        dest_mmdb = resolve_local_path(str(geo_cfg.get("mmdb_path", "GeoLite2-City.mmdb")))
        urls = list(geo_cfg.get("mmdb_download_urls", DEFAULT_MMDB_URLS))
        ok = download_mmdb(dest_mmdb, urls)
        sys.exit(0 if ok else 1)

    open_ui = bool(args.open_ui) or bool(getattr(sys, "frozen", False))
    try:
        run_server(
            cfg_path,
            open_ui=open_ui,
            safe_mode=bool(args.safe),
        )
    except (PermissionError, RuntimeError) as exc:
        log.error("%s", exc)
        if getattr(sys, "frozen", False):
            input("\nPress Enter to exit...")
        sys.exit(1)
    except Exception:
        log.error("Unhandled crash:\n%s", traceback.format_exc())
        if getattr(sys, "frozen", False):
            input("\nPress Enter to exit...")
        sys.exit(1)


if __name__ == "__main__":
    main()
