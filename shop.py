"""Leest producten en prijzen van kotallo.be, precies zoals een bezoeker ze ziet."""
import base64
import re


def euro(tekst):
    m = re.search(r"€\s*([\d.]+(?:,\d{2})?)", tekst.replace("\u00a0", " "))
    return float(m.group(1).replace(".", "").replace(",", ".")) if m else None


def lees_catalogus(page, site, minimum=50):
    page.goto(f"{site}/catalogus.html", wait_until="domcontentloaded")
    page.wait_for_function("n => [...document.querySelectorAll('a[href*=\"jaga-\"]')]"
                           ".filter(a => /uitv\\./.test(a.innerText)).length >= n", arg=minimum, timeout=45000)
    kaarten = page.evaluate("""() => [...document.querySelectorAll('a[href*="jaga-"]')]
        .filter(a => /uitv\\./.test(a.innerText))
        .map(a => ({pagina: a.getAttribute('href').split('/').pop(), tekst: a.innerText,
                    naam: a.querySelector('h3,h2,b')?.innerText || '',
                    beeld: a.querySelector('img')?.src || null}))""")
    return {k["pagina"]: {**k, "prijs": euro(k["tekst"]), "functie": k["tekst"].strip().split("\n")[0].strip().lower()}
            for k in kaarten}


def lees_product(page, site, pagina, catalogus):
    """Geeft het product. Zonder prijs als catalogus en productpagina elkaar tegenspreken."""
    if pagina not in catalogus:
        raise RuntimeError(f"{pagina} staat niet meer in de catalogus.")
    p = dict(catalogus[pagina])
    r = page.request.get(f"{site}/{pagina}")
    if not r.ok:
        raise RuntimeError(f"{site}/{pagina} geeft fout {r.status}")
    html = r.text()
    m = re.search(r'<meta[^>]+name="description"[^>]+content="([^"]*)"', html)
    omschrijving = m.group(1) if m else ""
    paginaprijs = euro(omschrijving) if "incl. btw" in omschrijving else None
    p["prijs_ok"] = bool(p["prijs"] and paginaprijs and abs(p["prijs"] - paginaprijs) <= 1)
    p["paginaprijs"] = paginaprijs
    titel = re.search(r"<title>Jaga ([^–|<]+)", html)
    p["naam"] = p["naam"].strip() or (titel.group(1).strip() if titel else pagina)
    return p


def beeld_als_data(page, url):
    if not url:
        return None
    r = page.request.get(url)
    if not r.ok:
        return None
    soort = r.headers.get("content-type", "image/webp").split(";")[0]
    return f"data:{soort};base64,{base64.b64encode(r.body()).decode()}"


def link_werkt(page, url):
    return page.request.get(url).ok
