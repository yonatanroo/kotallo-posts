"""Gebruik:
  python main.py kanalen          toont of Buffer goed gekoppeld is
  python main.py maak [--nu]      neemt de volgende post, vult de prijs in en tekent de afbeelding
  python main.py plaats           zet de klaargezette post in Buffer
  python main.py resterend        toont hoeveel posts nog niet gebruikt zijn
"""
import json
import os
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

HIER = Path(__file__).parent
MAP = Path(os.environ.get("AUTOPOST_MAP", HIER))
WACHT, LOG = MAP / "wachtrij.json", MAP / "logboek.json"


def lees(pad, anders):
    return json.loads(pad.read_text("utf-8")) if pad.exists() else anders


def bewaar(pad, data):
    pad.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", "utf-8")


def op_volgorde(posts, log):
    """Nog niet gebruikte posts eerst, daarna de post die het langst geleden is."""
    laatst = {r["post"]: i for i, r in enumerate(log)}
    return sorted(posts, key=lambda p: laatst.get(p["id"], -1))


def resterend(posts, log):
    gebruikt = {r["post"] for r in log}
    return sum(p["id"] not in gebruikt for p in posts)


def maak(cfg, nu=False):
    from playwright.sync_api import sync_playwright
    from bouw import bouw
    from kaart import maak_kaart
    from shop import beeld_als_data, lees_catalogus, lees_product, link_werkt

    vandaag = datetime.now(ZoneInfo(cfg["tijdzone"]))
    datum = vandaag.strftime("%Y-%m-%d")
    log = lees(LOG, [])
    if not nu and any(r["datum"] == datum for r in log):
        print("Vandaag is er al een post gemaakt.")
        WACHT.unlink(missing_ok=True)
        return
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.environ.get("CHROME_PAD") or None)
        page = browser.new_page(locale="nl-BE")
        catalogus = lees_catalogus(page, cfg["site"], int(os.environ.get("MIN_PRODUCTEN", 50)))
        for post in op_volgorde(lees(HIER / "posts.json", []), log):
            link = f"{cfg['site']}/{post.get('link', post['pagina'])}"
            try:
                product = lees_product(page, cfg["site"], post["pagina"], catalogus)
                if not link_werkt(page, link):
                    raise RuntimeError(f"link werkt niet: {link}")
                teksten, fouten = bouw(post, product, link, cfg["kanalen"])
                if fouten:
                    raise RuntimeError("; ".join(fouten))
                break
            except RuntimeError as e:
                print(f"{post['id']} overgeslagen: {e}")
        else:
            raise RuntimeError("geen enkele post is bruikbaar")
        if post.get("prijs") and not product["prijs_ok"]:
            print(f"Zonder prijs: catalogus {product['prijs']}, productpagina {product['paginaprijs']}")
        naam = f"{vandaag:%Y%m%d-%H%M%S}-{post['id']}.jpg"
        (MAP / "kaarten").mkdir(exist_ok=True)
        maak_kaart(browser, MAP / "kaarten" / naam, post["kop"], product["naam"], product["functie"],
                   beeld_als_data(page, product["beeld"]))
        browser.close()
    bewaar(WACHT, {"datum": datum, "post": post["id"], "kaart": naam, "geplaatst": {}, "teksten": teksten})
    print(json.dumps(teksten, ensure_ascii=False, indent=2))


def wacht_op_beeld(url):
    for _ in range(20):
        try:
            with urllib.request.urlopen(url, timeout=20) as r:
                if r.status == 200:
                    return
        except OSError:
            pass
        time.sleep(float(os.environ.get("WACHT_SEC", 6)))
    raise RuntimeError(f"afbeelding niet bereikbaar: {url}. Staat de repository op openbaar?")


def plaats(cfg):
    import buffer_api
    w = lees(WACHT, None)
    if not w:
        print("Niets klaargezet.")
        return
    url = f"{os.environ['BEELD_BASIS'].rstrip('/')}/{w['kaart']}"
    wacht_op_beeld(url)
    ids = buffer_api.kanalen(cfg["kanalen"])
    uur, minuut = map(int, cfg["publicatie_uur"].split(":"))
    nu = datetime.now(ZoneInfo(cfg["tijdzone"]))
    moment = nu.replace(hour=uur, minute=minuut, second=0, microsecond=0)
    wanneer = moment.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z") if (moment - nu).total_seconds() > 300 else None
    fouten = []
    for k in cfg["kanalen"]:
        if k in w["geplaatst"]:
            continue
        try:
            w["geplaatst"][k] = buffer_api.plaats(k, ids[k], w["teksten"][k], url, wanneer, cfg["modus"] != "live")
            print(f"{k}: in Buffer gezet ({cfg['modus']})")
        except Exception as e:
            fouten.append(f"{k}: {e}")
        bewaar(WACHT, w)
    if w["geplaatst"]:
        log = [r for r in lees(LOG, []) if r["kaart"] != w["kaart"]]
        bewaar(LOG, log + [{**w, "modus": cfg["modus"]}])
    if fouten:
        raise RuntimeError("; ".join(fouten))
    WACHT.unlink()


def main():
    cfg = lees(HIER / "config.json", {})
    opdracht = sys.argv[1] if len(sys.argv) > 1 else ""
    if opdracht == "kanalen":
        import buffer_api
        print("Gekoppeld:", ", ".join(buffer_api.kanalen(cfg["kanalen"])))
        return
    if opdracht == "resterend":
        print(resterend(lees(HIER / "posts.json", []), lees(LOG, [])))
        return
    if cfg["modus"] not in ("concept", "live"):
        print(f"Autopost staat uit (modus: {cfg['modus']}).")
        return
    if opdracht == "maak":
        maak(cfg, "--nu" in sys.argv)
    elif opdracht == "plaats":
        plaats(cfg)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
