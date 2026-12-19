#!/usr/bin/env python3
"""Sync HK IPs from sanzang + KafeMars into alive-hk.txt (IP:port#HK, dedup, sorted)."""
import re, sys, urllib.request

SOURCES = [
    # sanzang: mixed regions, keep only #HK lines
    ("https://raw.githubusercontent.com/sanzang-tango/best-cf-ip/refs/heads/main/best-cf-ipv4.txt", True),
    # KafeMars: HK-only file, keep all lines
    ("https://raw.githubusercontent.com/KafeMars/best-ips-domains/main/CF-BestIPs-HK", False),
]
LINE = re.compile(r"^(\d{1,3}(?:\.\d{1,3}){3}):(\d{1,5})(?:#(.*))?$")
# Cloudflare official anycast IPs mixed into KafeMars list: cannot act as
# third-party reverse proxies (Error 1034), keep them out of the HK pool.
EXCLUDE_IPS = {"162.159.197.1", "162.159.198.1"}

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "hk-sync"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")

entries = set()
for url, hk_only in SOURCES:
    try:
        text = fetch(url)
    except Exception as e:
        print(f"WARN fetch failed {url}: {e}", file=sys.stderr)
        continue
    n = 0
    for raw in text.splitlines():
        m = LINE.match(raw.strip())
        if not m:
            continue
        ip, port, remark = m.group(1), int(m.group(2)), (m.group(3) or "")
        if hk_only and not remark.strip().upper().startswith("HK"):
            continue
        if ip in EXCLUDE_IPS:
            continue
        entries.add((tuple(int(x) for x in ip.split(".")), ip, port))
        n += 1
    print(f"{url}: kept {n}")

if not entries:
    print("ERROR: no HK entries from any source, keep old file", file=sys.stderr)
    sys.exit(1)

lines = [f"{ip}:{port}#HK" for _, ip, port in sorted(entries)]
with open("alive-hk.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
print(f"alive-hk.txt: {len(lines)} entries")
