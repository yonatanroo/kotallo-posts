"""Test de hele keten met een nagebootste shop en Buffer. Start met: python -m unittest discover tests"""
import base64
import json
import os
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
TMP = Path(tempfile.mkdtemp())
os.environ.update(AUTOPOST_MAP=str(TMP), MIN_PRODUCTEN="5", BUFFER_API_KEY="test", WACHT_SEC="0")
POSTS = json.loads((ROOT / "posts.json").read_text("utf-8"))
WEBP = base64.b64decode("UklGRiIAAABXRUJQVlA4IBYAAAAwAQCdASoBAAEADsD+JaQAA3AAAAAA")
AFWIJKEND, WEG = {"jaga-tempo.html"}, set()
ONTVANGEN, WEIGER = [], set()


def functie(p):
    return "deep cooling" if "briza" in p or "clima-canal" in p else \
        "light cooling" if any(x in p for x in ("hybrid", "dbh", "beam")) else "verwarmen"


class Server(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def stuur(self, inhoud, soort="text/html; charset=utf-8", code=200):
        self.send_response(code); self.send_header("Content-Type", soort); self.end_headers()
        self.wfile.write(inhoud if isinstance(inhoud, bytes) else inhoud.encode())

    def do_GET(self):
        pad = self.path.lstrip("/")
        if pad == "catalogus.html":
            paginas = sorted({p["pagina"] for p in POSTS})
            self.stuur("<body>" + "".join(
                f'<a href="{p}"><div>{functie(p).capitalize()}</div><img src="/img/x.webp"><h3>{p[5:-5].replace("-", " ").title()}</h3>'
                f'<p>vanaf <b>€&nbsp;1.234</b></p><p>9 uitv.</p></a>' for p in paginas if p not in WEG))
        elif pad.startswith("foto/") or pad.endswith(".webp"):
            self.stuur(WEBP, "image/webp")
        elif pad.startswith("kaarten/"):
            f = TMP / pad
            self.stuur(f.read_bytes(), "image/jpeg") if f.exists() else self.stuur("", code=404)
        else:
            prijs = "1.300,00" if pad in AFWIJKEND else "1.233,69"
            self.stuur(f'<title>Jaga X</title><meta name="description" content="Vanaf € {prijs} incl. btw">')

    def do_POST(self):
        d = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if "organizations" in d["query"]:
            uit = {"account": {"organizations": [{"id": "o1", "name": "Kotallo"}]}}
        elif "channels(" in d["query"]:
            uit = {"channels": [{"id": s + "1", "name": s, "service": s, "isDisconnected": False, "isQueuePaused": False}
                                for s in ("instagram", "facebook", "linkedin")]}
        else:
            i = d["variables"]["i"]
            if i["channelId"] in WEIGER:
                uit = {"createPost": {"__typename": "InvalidInputError", "message": "nee"}}
            else:
                ONTVANGEN.append(i)
                uit = {"createPost": {"__typename": "PostActionSuccess", "post": {"id": f"p{len(ONTVANGEN)}"}}}
        self.stuur(json.dumps({"data": uit}), "application/json")


server = HTTPServer(("127.0.0.1", 0), Server)
threading.Thread(target=server.serve_forever, daemon=True).start()
SITE = f"http://127.0.0.1:{server.server_port}"
os.environ.update(BUFFER_ADRES=SITE, BEELD_BASIS=SITE + "/kaarten", FOTO_BASIS=SITE + "/foto/")

import main  # noqa: E402
main.beelden()
from controle import controleer  # noqa: E402
from bouw import bouw  # noqa: E402

CFG = {**json.loads((ROOT / "config.json").read_text("utf-8")), "site": SITE, "kanalen": ["instagram", "facebook", "linkedin"]}
LINK = "https://www.kotallo.be/x.html"
VUL = " Dit is een gewone zin zonder cijfers om de lengte te halen."


class Controles(unittest.TestCase):
    def fout(self, tekst, prijs=113, functie="verwarmen", kanaal="facebook"):
        return " ".join(controleer(kanaal, tekst + VUL + " " + LINK, ["Hoogte 8 tot 28 cm, 3.030 W"], prijs, LINK, functie))

    def test_goed(self): self.assertEqual(self.fout("Vanaf € 113 incl. btw, 3.030 W."), "")
    def test_foute_prijs(self): self.assertIn("klopt niet", self.fout("Vanaf € 99 incl. btw."))
    def test_prijs_in_woord(self): self.assertIn("klopt niet", self.fout("Vanaf 99 euro incl. btw."))
    def test_prijs_zonder_vanaf(self): self.assertIn("vanaf", self.fout("Slechts € 113."))
    def test_geen_prijs_toegelaten(self): self.assertIn("geen betrouwbare", self.fout("Vanaf € 113 incl. btw.", None))
    def test_verzonnen_getal(self): self.assertIn("5000", self.fout("Goed voor 5.000 W."))
    def test_percentage(self): self.assertIn("percentages", self.fout("Nu 8 % minder."))
    def test_koelclaim(self): self.assertIn("koelclaim", self.fout("Koelt ook in de zomer."))
    def test_sterke_koelclaim(self): self.assertIn("te sterke", self.fout("Krachtig koelen.", functie="light cooling"))
    def test_verboden(self): self.assertIn("bespaar", self.fout("Bespaar op je factuur."))
    def test_andere_link(self): self.assertIn("andere link", self.fout("Zie https://voorbeeld.be"))

    def test_alle_posts_zijn_geldig_met_en_zonder_prijs(self):
        self.assertEqual(len(POSTS), 39)
        for veld in ("id", "kop", "kort", "linkedin"):
            self.assertEqual(len({p[veld] for p in POSTS}), 39, veld)
        for p in POSTS:
            for ok in (True, False):
                prod = {"prijs": 1234.0, "prijs_ok": ok, "functie": functie(p["pagina"])}
                teksten, fouten = bouw(p, prod, LINK, CFG["kanalen"])
                self.assertEqual(fouten, [], p["id"])
                self.assertEqual("1.234" in teksten["facebook"], bool(ok and p.get("prijs")))


class Beelden(unittest.TestCase):
    def test_elke_post_heeft_een_afbeelding(self):
        from PIL import Image
        for p in POSTS:
            with Image.open(TMP / "kaarten" / f"{p['id']}.jpg") as im:
                self.assertEqual(im.size, (1080, 1350))
        self.assertTrue((TMP / "kaarten" / "overzicht.jpg").exists())


class Keten(unittest.TestCase):
    def setUp(self):
        ONTVANGEN.clear(); WEIGER.clear(); WEG.clear()
        for f in (main.WACHT, main.LOG): f.unlink(missing_ok=True)

    def test_concept(self):
        main.maak(CFG); main.plaats(CFG)
        self.assertEqual([i["channelId"] for i in ONTVANGEN], ["instagram1", "facebook1", "linkedin1"])
        self.assertTrue(all(i["saveToDraft"] for i in ONTVANGEN))
        self.assertEqual(ONTVANGEN[0]["metadata"]["instagram"]["type"], "post")
        self.assertEqual(main.lees(main.LOG, [])[0]["post"], POSTS[0]["id"])

    def test_live_is_geen_concept(self):
        main.maak(CFG); main.plaats({**CFG, "modus": "live"})
        self.assertFalse(any(i["saveToDraft"] for i in ONTVANGEN))

    def test_prijs_van_de_site_staat_in_de_post(self):
        main.bewaar(main.LOG, [{"post": POSTS[0]["id"], "datum": "2020-01-01", "kaart": "a"}])
        main.maak(CFG)
        self.assertIn("Vanaf € 1.234 incl. btw", main.lees(main.WACHT, {})["teksten"]["facebook"])

    def test_tegenstrijdige_prijs_valt_weg(self):
        main.bewaar(main.LOG, [{"post": p["id"], "datum": "2020-01-01", "kaart": p["id"]} for p in POSTS if p["id"] != "05-tempo"])
        main.maak(CFG)
        w = main.lees(main.WACHT, {})
        self.assertEqual(w["post"], "05-tempo"); self.assertNotIn("€", w["teksten"]["facebook"])

    def test_verdwenen_product_wordt_overgeslagen(self):
        WEG.add(POSTS[0]["pagina"]); main.maak(CFG)
        self.assertEqual(main.lees(main.WACHT, {})["post"], POSTS[1]["id"])

    def test_na_de_laatste_begint_de_oudste_opnieuw(self):
        log = [{"post": p["id"]} for p in POSTS]
        self.assertEqual(main.op_volgorde(POSTS, log)[0]["id"], POSTS[0]["id"])
        self.assertEqual(main.resterend(POSTS, log[:33]), 6)

    def test_geen_dubbele_post_na_deelfout(self):
        main.maak(CFG); WEIGER.add("facebook1")
        with self.assertRaises(RuntimeError): main.plaats(CFG)
        self.assertEqual(len(ONTVANGEN), 2)
        WEIGER.clear(); main.plaats(CFG)
        self.assertEqual([i["channelId"] for i in ONTVANGEN].count("instagram1"), 1)
        self.assertEqual(len(main.lees(main.LOG, [])), 1)

    def test_tweede_run_zelfde_dag_doet_niets(self):
        main.maak(CFG); main.plaats(CFG); main.maak(CFG); main.plaats(CFG)
        self.assertEqual(len(ONTVANGEN), 3)


if __name__ == "__main__":
    unittest.main()
