import json, re, html, time, urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

B = "https://www.thehindu.com/"
FEEDS = {"India": "news/national/", "Tamil Nadu": "news/national/tamil-nadu/",
         "World": "news/international/", "Money": "business/",
         "Technology": "sci-tech/technology/", "Sport": "sport/"}

def clean(s):
    s = html.unescape(re.sub(r"<[^>]+>", " ", s or ""))
    return " ".join(s.split())

now, seen, sections = time.time(), set(), []
for name, path in FEEDS.items():
    items = []
    try:
        req = urllib.request.Request(B + path + "feeder/default.rss", headers={"User-Agent": "Mozilla/5.0"})
        root = ET.fromstring(urllib.request.urlopen(req, timeout=30).read())
        for it in root.iter("item"):
            title = clean(it.findtext("title"))
            try:
                t = parsedate_to_datetime(it.findtext("pubDate").strip()).timestamp()
            except Exception:
                continue  # no date, so we can't prove it is fresh
            if title and title not in seen and -3600 < now - t < 86400:
                seen.add(title)
                items.append({"title": title, "text": clean(it.findtext("description"))[:400], "time": t})
    except Exception as e:
        print("Failed:", name, e)
    if items:
        items.sort(key=lambda x: -x["time"])
        sections.append({"name": name, "items": items[:25]})

if not sections:
    raise SystemExit("No fresh news found; keeping the old page")
json.dump({"made": now, "sections": sections}, open("news.json", "w"))
print({s["name"]: len(s["items"]) for s in sections})
