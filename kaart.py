"""Tekent de vierkante afbeelding (1080 × 1080) bij een post."""
import base64
from html import escape
from pathlib import Path

HIER = Path(__file__).parent
KLEUR = {"verwarmen": "#F05221", "light cooling": "#1270B3", "deep cooling": "#0B5E95"}


def maak_kaart(browser, doel, kop, naam, functie, beeld):
    font = base64.b64encode((HIER / "fonts/figtree-latin-wght-normal.woff2").read_bytes()).decode()
    img = f'<img src="{beeld}">' if beeld else ""
    html = f"""<!doctype html><meta charset="utf-8"><style>
@font-face{{font-family:Figtree;src:url(data:font/woff2;base64,{font}) format("woff2");font-weight:300 900}}
*{{box-sizing:border-box;margin:0}}
body{{width:1080px;height:1080px;font-family:Figtree,sans-serif;background:{KLEUR.get(functie, "#1270B3")};color:#fff;
display:flex;flex-direction:column}}
h1{{font-size:92px;line-height:1.02;font-weight:800;letter-spacing:-2px;padding:72px 72px 0;height:440px;text-wrap:balance}}
.foto{{flex:1;background:#fff;display:flex;align-items:center;justify-content:center;padding:32px}}
.foto img{{width:660px;height:420px;object-fit:contain}}
.voet{{height:124px;background:#0A0A0A;display:flex;align-items:center;justify-content:space-between;gap:32px;
padding:0 72px;font-size:36px;font-weight:600}}
.voet span{{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
</style><h1>{escape(kop)}</h1><div class="foto">{img}</div>
<div class="voet"><span>Jaga {escape(naam)}</span><b>kotallo.be</b></div>"""
    page = browser.new_page(viewport={"width": 1080, "height": 1080})
    page.set_content(html)
    page.evaluate("document.fonts.ready")
    page.evaluate("Promise.all([...document.images].map(i => i.decode()))")
    page.screenshot(path=str(doel), type="jpeg", quality=92)
    page.close()
