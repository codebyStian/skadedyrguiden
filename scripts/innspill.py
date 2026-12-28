"""Innspill fra fagpersonen: flytter det som venter i workeren, til GitHub-saker. Kjøres av .github/workflows/innspill.yml.

Lager én sak per innspill, med etiketten «innspill». Loggen er åpen for alle: skriv aldri nøkler til den.
Miljø: INNSPILL_KEY, GH_TOKEN og GITHUB_REPOSITORY.
"""
import base64, hashlib, hmac, json, os, re, urllib.request

WORKER = os.environ.get("WORKER_URL") or "https://skadedyrguiden-ai.stian-andreassen-835.workers.dev"


def key(role):
    """Samme utregning som keyFor i worker/src/innspill.js."""
    d = hmac.new(os.environ["INNSPILL_KEY"].strip().encode(), f"innspill|{role}".encode(), hashlib.sha256).digest()
    return base64.urlsafe_b64encode(d).decode()[:32]


def post(url, body, headers=None):
    r = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
        headers={"Content-Type": "application/json", "Accept": "application/json", "User-Agent": "Mozilla/5.0 (kryp.as innspill)", **(headers or {})})
    with urllib.request.urlopen(r, timeout=60) as resp:
        t = resp.read()
    return json.loads(t) if t else {}


def one_line(s, n):
    return re.sub(r"\s+", " ", str(s or "")).strip()[:n]


def fence(s):
    """Teksten i en kodeblokk: da varsler ikke @navn noen, og lenker, bilder og HTML blir stående som ren tekst."""
    return "````text\n" + re.sub(r"`{3,}", "'''", str(s or "").replace("\r", "")).strip() + "\n````"


def code(s, n):
    return "`" + (one_line(s, n).replace("`", "'") or "-") + "`"


def title(text):
    line = one_line(text, 400).replace("@", "")
    first = re.match(r".*?[.!?](?=\s|$)", line)
    t = first.group(0) if first else line
    return t if len(t) <= 80 else t[:79].rsplit(" ", 1)[0] + "…"


def body(i):
    m = i.get("marked") or {}
    out = ["**Ønsket endring**", fence(i["text"]), "**Markert på siden**", fence(m.get("text") or "(ingen tekst)"),
           "\n".join([f"- Side: {code(i.get('url'), 300)}", f"- Under overskriften: {code(m.get('heading'), 200)}", f"- Element: {code(m.get('path'), 400)}",
                      f"- Bilder: {', '.join(code(x, 200) for x in m.get('images') or []) or '-'}", f"- Skjerm: {code(i.get('screen'), 20)}",
                      f"- Fra: {code(i.get('from'), 40)}, {code(i.get('at'), 30)}"]),
           "_Sendt med «Meld endring» på kryp.as._"]
    return "\n\n".join(out)


def fetch():
    items = post(WORKER + "/innspill/hent", {"key": key("hent")})["items"]
    gh = {"Authorization": "Bearer " + os.environ["GH_TOKEN"], "X-GitHub-Api-Version": "2022-11-28"}
    for i in items:
        issue = post(f"https://api.github.com/repos/{os.environ['GITHUB_REPOSITORY']}/issues",
                     {"title": title(i["text"]), "body": body(i), "labels": ["innspill"]}, gh)
        post(WORKER + "/innspill/kvitter", {"key": key("hent"), "id": i["id"]})   # kvitter én og én, så en feil ikke gir doble saker
        print("Laget sak", issue["number"])
    print(len(items), "innspill hentet")


if __name__ == "__main__":
    if os.environ.get("INNSPILL_KEY"): fetch()
    else: print("INNSPILL_KEY mangler – innspill er slått av")
