"""Varsler Bing, Yandex, Seznam m.fl. via IndexNow om nye og endrede sider etter publisering.

Sender sidene i nettstedskartet som er endret de siste dagene (lastmod), eller alle med --all.
Nøkkelfila ligger i site/<nøkkel>.txt. IndexNow deler varslene mellom søkemotorene som er med.
"""
import datetime as dt, json, pathlib, re, sys, urllib.request

SITE = pathlib.Path(__file__).resolve().parent.parent / "site"
HOST = "kryp.as"
KEY = "ce0d429aa31cde1122f7aa1a021c5876"
DAYS = 2


def main():
    xml = (SITE / "sitemap.xml").read_text(encoding="utf-8")
    pairs = re.findall(r"<loc>([^<]+)</loc>\s*<lastmod>([^<]+)</lastmod>", xml)
    cut = (dt.date.today() - dt.timedelta(days=DAYS)).isoformat()
    urls = [u for u, d in pairs if "--all" in sys.argv or d[:10] >= cut]
    if not urls:
        print("indexnow: ingen endrede sider"); return
    body = json.dumps({"host": HOST, "key": KEY, "keyLocation": f"https://{HOST}/{KEY}.txt", "urlList": urls[:10000]}).encode()
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body, headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            print(f"indexnow: {len(urls)} sider sendt, svar {r.status}")
    except Exception as e:  # skal aldri stoppe publiseringen
        print("indexnow: feilet:", e)


if __name__ == "__main__":
    main()
