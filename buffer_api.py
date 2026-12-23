"""Kleine client voor de Buffer API (GraphQL)."""
import json
import os
import urllib.error
import urllib.request

ADRES = os.environ.get("BUFFER_ADRES", "https://api.buffer.com")
META = {"instagram": {"instagram": {"type": "post", "shouldShareToFeed": True}},
        "facebook": {"facebook": {"type": "post"}}}


def vraag(query, variabelen=None):
    req = urllib.request.Request(
        ADRES, json.dumps({"query": query, "variables": variabelen or {}}).encode(),
        {"Content-Type": "application/json", "Authorization": f"Bearer {os.environ['BUFFER_API_KEY']}",
         "User-Agent": "kotallo-autopost/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            d = json.load(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Buffer geeft fout {e.code}: {e.read().decode(errors='replace')[:500]}") from None
    if d.get("errors"):
        raise RuntimeError(f"Buffer: {d['errors']}")
    return d["data"]


def kanalen(gewenst):
    """Koppelt elke netwerknaam aan één Buffer-kanaal. Stopt als een kanaal ontbreekt of ontkoppeld is."""
    gevonden = {}
    for org in vraag("query { account { organizations { id name } } }")["account"]["organizations"]:
        q = "query($o: OrganizationId!) { channels(input: {organizationId: $o}) { id name service isDisconnected isQueuePaused } }"
        for k in vraag(q, {"o": org["id"]})["channels"]:
            if k["service"] in gewenst:
                if k["service"] in gevonden:
                    raise RuntimeError(f"Meer dan één {k['service']}-kanaal in Buffer. Laat er één staan.")
                gevonden[k["service"]] = k
    for naam in gewenst:
        if naam not in gevonden:
            raise RuntimeError(f"{naam} is niet gekoppeld in Buffer")
        if gevonden[naam]["isDisconnected"]:
            raise RuntimeError(f"{naam} is ontkoppeld in Buffer. Koppel het kanaal opnieuw.")
    return {n: k["id"] for n, k in gevonden.items()}


def plaats(kanaal, kanaal_id, tekst, beeld_url, wanneer, concept):
    invoer = {"channelId": kanaal_id, "text": tekst, "schedulingType": "automatic", "saveToDraft": concept,
              "assets": [{"image": {"url": beeld_url}}]}
    invoer.update({"mode": "customScheduled", "dueAt": wanneer} if wanneer else {"mode": "addToQueue"})
    if kanaal in META:
        invoer["metadata"] = META[kanaal]
    d = vraag("""mutation($i: CreatePostInput!) { createPost(input: $i) {
        __typename ... on PostActionSuccess { post { id } } ... on MutationError { message } } }""", {"i": invoer})["createPost"]
    if not d.get("post"):
        raise RuntimeError(f"Buffer weigert de post voor {kanaal}: {d.get('message', d)}")
    return d["post"]["id"]
