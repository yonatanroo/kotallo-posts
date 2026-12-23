"""Harde controles. Een tekst die hier faalt, wordt nooit gepost."""
import re

LIMIET = {"instagram": 1800, "facebook": 1500, "linkedin": 2500}
VERBODEN = ["bespaar", "besparing", "premie", "subsidie", "goedkoopste", "beste prijs", "op voorraad", "snelle levering",
            "morgen in huis", "laatste kans", "nog maar", "op is op", "klanten zeggen", "review", "revolutionair",
            "ultieme", "garandeer", "gegarandeerd", "korting", "airco", "garantie"]
GETAL = re.compile(r"\d+(?:[.,]\d+)*")


def euro_tekst(bedrag):
    return f"{round(bedrag):,}".replace(",", ".")


def getallen(tekst):
    return {g.replace(".", "") for g in GETAL.findall(tekst)}


def controleer(kanaal, tekst, feiten, prijs, link, functie, mag=()):
    """Geeft een lijst met fouten. Leeg betekent goedgekeurd."""
    fouten = []
    laag = tekst.lower()
    if not 60 <= len(tekst) <= LIMIET[kanaal]:
        fouten.append(f"lengte {len(tekst)} tekens, toegelaten 60 tot {LIMIET[kanaal]}")
    for w in VERBODEN:
        if w in laag and w not in mag:
            fouten.append(f"verboden woord: {w}")

    links = re.findall(r"https?://[^\s)]+", tekst)
    if any(l.rstrip(".,;:!?") != link for l in links):
        fouten.append(f"andere link dan {link}")
    if kanaal != "instagram" and not links:
        fouten.append(f"link ontbreekt: {link}")

    zonder_links = re.sub(r"https?://\S+", " ", tekst)
    bedragen = re.findall(r"€\s*([\d.,]*\d)|([\d.,]*\d)\s*(?:€|euro)", zonder_links, re.I)
    bedragen = [a or b for a, b in bedragen]
    toegelaten = getallen(" ".join(feiten))
    if prijs is None:
        if bedragen:
            fouten.append("prijs vermeld terwijl er geen betrouwbare prijs is")
    else:
        toegelaten |= getallen(euro_tekst(prijs))
        for b in bedragen:
            if b.replace(".", "") != str(round(prijs)):
                fouten.append(f"prijs € {b} klopt niet, moet € {euro_tekst(prijs)} zijn")
        if bedragen and ("vanaf" not in laag or "incl. btw" not in laag):
            fouten.append("bij een prijs horen 'vanaf' en 'incl. btw'")
    onbekend = getallen(re.sub(r"H2O", "", zonder_links)) - toegelaten
    if onbekend:
        fouten.append(f"getallen die niet in de feiten staan: {', '.join(sorted(onbekend))}")
    if "%" in tekst:
        fouten.append("percentages zijn niet toegelaten")

    if functie == "verwarmen" and re.search(r"koel(?!er\b)", laag):
        fouten.append("koelclaim bij een toestel dat alleen verwarmt")
    if functie == "light cooling" and re.search(r"krachtig\w* koel|diep koel|7/12", laag):
        fouten.append("te sterke koelclaim voor light cooling")
    return fouten
