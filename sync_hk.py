#!/usr/bin/env python3
"""每天从 NiREvil/vless ProxyIP-Daily.md 香港章节提取纯IP。
输出: alive-hk.txt(纯IP) / alive-hk-ip-port.txt(IP:443#HK)
通知: 复用仓库已有的 TG_BOT_TOKEN / TG_CHAT_ID secrets。
"""
import re, os, ipaddress, urllib.request, urllib.parse, pathlib

URL = "https://raw.githubusercontent.com/NiREvil/vless/main/sub/ProxyIP-Daily.md"

req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
text = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")

m = re.search(r"Hong Kong \(\d+ proxies\)(.*?)\n## ", text, re.S)
if not m:
    raise SystemExit("没找到香港章节，源格式可能变了，不覆盖旧文件")

ips = sorted(set(re.findall(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", m.group(1))),
             key=lambda x: int(ipaddress.ip_address(x)))
if len(ips) < 10:
    raise SystemExit(f"只提取到{len(ips)}个IP，异常，不覆盖旧文件")

old_file = pathlib.Path("alive-hk.txt")
old = set(old_file.read_text().split()) if old_file.exists() else set()
new = [ip for ip in ips if ip not in old]

old_file.write_text("\n".join(ips) + "\n")
pathlib.Path("alive-hk-ip-port.txt").write_text(
    "\n".join(f"{ip}:443#HK" for ip in ips) + "\n")

msg = f"🇭🇰 NiREvil Daily 香港ProxyIP已更新：共{len(ips)}个，新增{len(new)}个"
if new:
    msg += "\n新增IP:\n" + "\n".join(new[:50])
print(msg)

token, chat = os.getenv("TG_BOT_TOKEN"), os.getenv("TG_CHAT_ID")
if token and chat:
    data = urllib.parse.urlencode({"chat_id": chat, "text": msg}).encode()
    urllib.request.urlopen(
        f"https://api.telegram.org/bot{token}/sendMessage", data=data, timeout=20)
