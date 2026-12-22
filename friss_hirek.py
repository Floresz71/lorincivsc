"""Lőrinci VSC hírek gyűjtése a Google Hírek és a Bing Hírek RSS-ből."""
import json, re, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

KERESES = urllib.parse.quote('"Lőrinci VSC"')
FORRASOK = [
    f"https://news.google.com/rss/search?q={KERESES}&hl=hu&gl=HU&ceid=HU:hu",
    f"https://www.bing.com/news/search?q={KERESES}&format=rss&setlang=hu",
]
MINTA = re.compile(r"lőrinci\s*(vsc|városi sport)", re.I)
HATAR = datetime.now(timezone.utc) - timedelta(days=7)

hirek, latott, sikeres = [], set(), 0
for url in FORRASOK:
    try:
        keres = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        gyoker = ET.fromstring(urllib.request.urlopen(keres, timeout=30).read())
        sikeres += 1
    except Exception as hiba:
        print("Nem sikerült:", url, hiba)
        continue
    for t in gyoker.iter("item"):
        cim = (t.findtext("title") or "").strip()
        link = (t.findtext("link") or "").strip()
        leiras = t.findtext("description") or ""
        forras = t.findtext("source") or next(
            (e.text for e in t if e.tag.endswith("}Source")), None
        ) or urllib.parse.urlparse(link).netloc
        try:
            datum = parsedate_to_datetime(t.findtext("pubDate"))
        except (TypeError, ValueError):
            continue
        cim = cim.removesuffix(f" - {forras}")
        if datum < HATAR or not MINTA.search(cim + " " + leiras) or cim.lower() in latott:
            continue
        latott.add(cim.lower())
        hirek.append({"cim": cim, "link": link, "forras": forras, "datum": datum.isoformat()})

if not sikeres:
    raise SystemExit("Egyik forrás sem elérhető, a régi fájl marad.")
hirek.sort(key=lambda h: datetime.fromisoformat(h["datum"]), reverse=True)
with open("friss_hirek.json", "w", encoding="utf-8") as f:
    json.dump(hirek, f, ensure_ascii=False, indent=1)
print(len(hirek), "hír mentve")
