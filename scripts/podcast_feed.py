"""RSS-feed for podkasten Kryp & kunnskap (site/podkast.xml), slik at den kan legges inn i Spotify, Apple Podcasts m.fl.
Kalles fra page.py. Hver episode trenger «# date: ÅÅÅÅ-MM-DD» øverst i podcast/<nr>-<navn>.txt (publiseringsdato i feeden).
Mangler datoen, brukes datoen mp3-filen sist ble endret i git, ellers dagens dato.
Omslagsbildet er site/assets/podcast/cover.jpg (3000 x 3000, krav fra Apple: 1400–3000 px, kvadratisk)."""
import datetime as dt, html as H, pathlib, subprocess
from email.utils import format_datetime

SITE = pathlib.Path(__file__).resolve().parent.parent / "site"
URL = "https://kryp.as"
TITLE = "Kryp & kunnskap"
DESC = ("En podkast om skadedyr i hus, hage og hytte fra Kryp.as. To programledere tar ett skadedyr per episode, "
        "med konkrete råd fra fagartiklene. Stemmene er laget med kunstig intelligens (Gemini), og manus er skrevet fra artiklene på Kryp.as.")
OWNER = ("Skadedyrbutikken AS", "post@skadedyrbutikken.no")

# MPEG-1 Layer III, kbit/s etter bitrate-indeks
BITRATES = [0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320]


def duration(p):
    """Varighet i sekunder for en mp3 med konstant bitrate (Gemini-lyden er CBR). None hvis den ikke kan leses."""
    b = p.read_bytes()
    i = 0
    if b[:3] == b"ID3":
        s = b[6:10]; i = 10 + ((s[0] & 127) << 21 | (s[1] & 127) << 14 | (s[2] & 127) << 7 | (s[3] & 127))
    while i < len(b) - 4 and not (b[i] == 0xFF and b[i + 1] & 0xE0 == 0xE0): i += 1
    if i >= len(b) - 4 or (b[i + 1] >> 3) & 3 != 3 or (b[i + 1] >> 1) & 3 != 1: return None
    kbps = BITRATES[b[i + 2] >> 4] if (b[i + 2] >> 4) < len(BITRATES) else 0
    return round((len(b) - i) * 8 / (kbps * 1000)) if kbps else None


def pubdate(ep, mp3):
    d = ep.get("date")
    if not d:
        try: d = subprocess.run(["git", "log", "-1", "--format=%cs", "--", str(mp3)], capture_output=True, text=True, cwd=SITE).stdout.strip()
        except Exception: d = ""
    day = dt.date.fromisoformat(d) if d else dt.date.today()
    return format_datetime(dt.datetime(day.year, day.month, day.day, 6, 0, tzinfo=dt.timezone.utc))


def build(episodes, titles):
    items = []
    for e in reversed([e for e in episodes if e["audio"]]):
        mp3 = SITE / "assets/podcast" / (e["slug"] + ".mp3")
        link = f"{URL}/podkast.html#ep-{e['n']}"
        arts = "".join(f'<li><a href="{URL}/artikler/{s}.html">{H.escape(titles[s])}</a></li>' for s in e["articles"] if s in titles)
        notes = f"<p>{H.escape(e['desc'])}</p>" + (f"<p>Les mer på Kryp.as:</p><ul>{arts}</ul>" if arts else "") + f'<p><a href="{link}">Les hele samtalen</a></p>'
        dur = duration(mp3)
        items.append(f"""<item>
<title>{H.escape(e['title'])}</title>
<description><![CDATA[{notes}]]></description>
<link>{link}</link>
<guid isPermaLink="false">kryp-as-podkast-{e['slug']}</guid>
<pubDate>{pubdate(e, mp3)}</pubDate>
<enclosure url="{URL}/assets/podcast/{e['slug']}.mp3" length="{mp3.stat().st_size}" type="audio/mpeg"/>
<itunes:episode>{e['n']}</itunes:episode>
<itunes:episodeType>full</itunes:episodeType>
<itunes:explicit>false</itunes:explicit>{f"{chr(10)}<itunes:duration>{dur}</itunes:duration>" if dur else ""}
</item>""")
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:podcast="https://podcastindex.org/namespace/1.0">
<channel>
<title>{H.escape(TITLE)}</title>
<link>{URL}/podkast.html</link>
<atom:link href="{URL}/podkast.xml" rel="self" type="application/rss+xml"/>
<language>no</language>
<description>{H.escape(DESC)}</description>
<copyright>© {dt.date.today().year} {OWNER[0]}</copyright>
<itunes:author>Kryp.as</itunes:author>
<itunes:owner><itunes:name>{OWNER[0]}</itunes:name><itunes:email>{OWNER[1]}</itunes:email></itunes:owner>
<itunes:image href="{URL}/assets/podcast/cover.jpg"/>
<image><url>{URL}/assets/podcast/cover.jpg</url><title>{H.escape(TITLE)}</title><link>{URL}/podkast.html</link></image>
<itunes:category text="Leisure"><itunes:category text="Home &amp; Garden"/></itunes:category>
<itunes:explicit>false</itunes:explicit>
<itunes:type>episodic</itunes:type>
<podcast:locked>no</podcast:locked>
{chr(10).join(items)}
</channel>
</rss>
"""
    (SITE / "podkast.xml").write_text(xml, encoding="utf-8")
    return len(items)
