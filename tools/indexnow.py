"""Melder alle sider i site/sitemap.xml til IndexNow (Bing, Yandex, Seznam m.fl.), så de henter dagens version.

Køres af GitHub Actions efter udgivelsen, når dagens arrangementer er hentet:
    python tools/indexnow.py

Nøglen er filnavnet på static/<nøgle>.txt (32 tegn). Filen skal ligge på https://detskeri.dk/<nøgle>.txt,
så søgemaskinerne kan se, at det er vores side. Slet den ikke, og tag den med, hvis siden flytter."""
import json, pathlib, re, sys, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
HOST = "detskeri.dk"


def main():
    keys = [p for p in (ROOT / "static").glob("*.txt") if re.fullmatch(r"[0-9a-f]{32}", p.stem)]
    if not keys:
        sys.exit("Ingen IndexNow-nøgle i static/")
    key = keys[0].stem
    sitemap = (ROOT / "site" / "sitemap.xml").read_text(encoding="utf-8")
    urls = re.findall(r"<loc>([^<]+)</loc>", sitemap)
    if not urls:
        sys.exit("Ingen adresser i site/sitemap.xml")
    body = json.dumps({"host": HOST, "key": key, "keyLocation": f"https://{HOST}/{key}.txt", "urlList": urls}).encode()
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body,
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            print(f"IndexNow: {len(urls)} adresser sendt, svar {r.status}")
    except urllib.error.HTTPError as e:
        sys.exit(f"IndexNow svarede {e.code}: {e.read()[:300]!r}")


if __name__ == "__main__":
    main()
