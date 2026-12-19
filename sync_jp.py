#!/usr/bin/env python3
# 日本IP多源合并: zip.cm + sanzang + 天诚 + ymyuuu + CM日本域名解析
# 输出: alive-jp.txt(纯IP) / alive-jp-ip-port.txt(IP:443#JP)
import re, json, os, pathlib, urllib.request, urllib.parse

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")

ips = set()
# 1) CM zip 全量表, 筛日本443
try:
    t = get("https://zip.cm.edu.kg/all.txt")
    ips |= set(re.findall(r"^(\d+\.\d+\.\d+\.\d+):443#JP", t, re.M))
    print("zip.cm:", len(ips))
except Exception as e: print("zip.cm fail", e)
# 2) sanzang best-cf-ip 日本443
try:
    t = get("https://raw.githubusercontent.com/sanzang-tango/best-cf-ip/main/best-cf-ipv4.txt")
    s = set(re.findall(r"^(\d+\.\d+\.\d+\.\d+):443#JP", t, re.M)); ips |= s; print("sanzang:", len(s))
except Exception as e: print("sanzang fail", e)
# 3) 天诚日本版443 (排除CF官方162.159段)
try:
    t = get("https://bestcf.tools12345.com/tiancheng/jp.txt")
    s = {ip for ip in re.findall(r"^(\d+\.\d+\.\d+\.\d+):443#", t, re.M) if not ip.startswith("162.159.")}
    ips |= s; print("tiancheng:", len(s))
except Exception as e: print("tiancheng fail", e)
# 4) ymyuuu BestProxy 日本
try:
    t = get("https://raw.githubusercontent.com/ymyuuu/IPDB/main/BestProxy/bestproxy&country.txt")
    s = set(re.findall(r"^(\d+\.\d+\.\d+\.\d+)#JP", t, re.M)); ips |= s; print("ymyuuu:", len(s))
except Exception as e: print("ymyuuu fail", e)
# 5) CM日本反代域名A记录
try:
    d = json.loads(get("https://dns.google/resolve?name=ProxyIP.JP.CMLiussss.net&type=A"))
    s = {a["data"] for a in d.get("Answer", []) if a["type"] == 1}; ips |= s; print("cm dns:", len(s))
except Exception as e: print("cm dns fail", e)

ips = sorted(ips, key=lambda x: tuple(map(int, x.split("."))))
print("total jp:", len(ips))
if len(ips) < 10:
    raise SystemExit("日本IP太少, 不覆盖旧文件")

old = set()
old_file = pathlib.Path("alive-jp.txt")
if old_file.exists():
    old = {l.strip() for l in old_file.read_text().splitlines() if l.strip()}
new = [ip for ip in ips if ip not in old]

old_file.write_text("\n".join(ips) + "\n")
pathlib.Path("alive-jp-ip-port.txt").write_text("\n".join(f"{ip}:443#JP" for ip in ips) + "\n")

token, chat = os.environ.get("TG_BOT_TOKEN"), os.environ.get("TG_CHAT_ID")
if token and chat:
    msg = f"🇯🇵 日本IP池已更新\n总数: {len(ips)} 个\n新增: {len(new)} 个"
    if new: msg += "\n" + "\n".join(new[:20])
    data = urllib.parse.urlencode({"chat_id": chat, "text": msg}).encode()
    try:
        urllib.request.urlopen(f"https://api.telegram.org/bot{token}/sendMessage", data=data, timeout=20)
        print("tg sent")
    except Exception as e: print("tg fail", e)
