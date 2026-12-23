"""Tekent de afbeelding (1080 x 1350) bij een post. De opmaak staat in kaart.js."""
import base64
from pathlib import Path

HIER = Path(__file__).parent
JAGA = "https://jaga.com/wp-content/uploads/"


def haal_foto(page, pad, basis=JAGA):
    r = page.request.get(basis + pad, timeout=60000)
    soort = r.headers.get("content-type", "").split(";")[0]
    if not r.ok or not soort.startswith("image/"):
        raise RuntimeError(f"foto niet opgehaald ({r.status}): {basis + pad}")
    return f"data:{soort};base64,{base64.b64encode(r.body()).decode()}"


def maak_kaart(browser, doel, post, basis=JAGA):
    page = browser.new_page(viewport={"width": 1080, "height": 1350})
    try:
        k = {**post["beeld"], "kop": post["kop"]}
        fotos = {k[v]: haal_foto(page, k[v], basis) for v in ("foto", "foto2") if k.get(v)}
        font = base64.b64encode((HIER / "fonts/figtree-latin-wght-normal.woff2").read_bytes()).decode()
        page.set_content('<body style="margin:0"></body>')
        page.add_script_tag(content=(HIER / "kaart.js").read_text("utf-8"))
        page.evaluate("""async ([k, fotos, font]) => {
            const s = document.createElement("style");
            s.textContent = `@font-face{font-family:Figtree;src:url(data:font/woff2;base64,${font}) format("woff2");font-weight:300 900}` + KAART_CSS;
            document.head.append(s);
            document.body.innerHTML = kaart(k, p => fotos[p]);
            await document.fonts.load("600 70px Figtree");
            await document.fonts.load("500 28px Figtree");
            await Promise.all([...document.images].map(i => i.decode()));
        }""", [k, fotos, font])
        page.screenshot(path=str(doel), type="jpeg", quality=92)
    finally:
        page.close()
