"""Maakt van een geschreven post de teksten per kanaal, met de actuele prijs."""
from controle import controleer, euro_tekst

BRON = {"instagram": "kort", "facebook": "kort", "linkedin": "linkedin"}


def bouw(post, product, link, kanalen):
    """Geeft de teksten en een lijst met fouten."""
    prijs = product["prijs"] if post.get("prijs") and product["prijs_ok"] else None
    functie = "" if post.get("algemeen") else product["functie"]
    teksten, fouten = {}, []
    for k in kanalen:
        delen = [post[BRON[k]]]
        if prijs:
            delen.append(f"Vanaf € {euro_tekst(prijs)} incl. btw, levering in België inbegrepen.")
        delen += ["Meer info op kotallo.be", post["tags"]] if k == "instagram" else [link]
        teksten[k] = "\n\n".join(delen)
        fouten += [f"{k}: {f}" for f in controleer(k, teksten[k], [post[BRON[k]]], prijs, link, functie)]
    if not 5 <= len(post["kop"]) <= 45:
        fouten.append("kop heeft een foute lengte")
    return teksten, fouten
