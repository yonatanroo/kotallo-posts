# Kotallo autopost

Zet elke maandag, woensdag en vrijdag een post over Jaga via Buffer op Instagram, Facebook en LinkedIn. De 39 teksten zijn vooraf geschreven en staan in `posts.json`, goed voor 13 weken. Er is geen betaalde API nodig.

## Eenmalig instellen

1. **Buffer:** maak een gratis account en koppel de Instagram-, Facebook- en LinkedIn-pagina van Kotallo. Instagram moet een zakelijk account zijn. Maak daarna een API-sleutel aan.
2. **GitHub:** maak een nieuwe **openbare** repository en zet de inhoud van deze map erin, ook de verborgen map `.github`. Openbaar is nodig omdat Buffer de afbeeldingen moet kunnen ophalen.
3. **Sleutel:** ga naar Settings > Secrets and variables > Actions en maak het secret `BUFFER_API_KEY`. Zet de sleutel nergens anders.
4. **Test:** open Actions, kies "Autopost" en klik op "Run workflow". Daarna staan er drie concepten in Buffer.

## Afbeeldingen

De foto's komen van jaga.com en worden één keer opgehaald. Alle afbeeldingen staan daarna in de map `kaarten`, met `overzicht.jpg` als overzicht. Wil je er een andere? Pas foto of titel aan in `posts.json` en verwijder het oude bestand uit `kaarten`; bij de volgende run wordt het opnieuw gemaakt.

## Van proef naar automatisch

`config.json` start in de modus `concept`: niets gaat online. Zet `modus` op `live` om automatisch te posten, of op `uit` om te stoppen. Posts die al ingepland staan, verwijder je in Buffer.

## Wat er gecontroleerd wordt

- De prijs komt van de live catalogus en moet overeenkomen met de productpagina. Anders gaat de post zonder prijs online.
- Koelclaims, links, lengte en verboden woorden (korting, premie, besparing, ...) worden nagekeken.
- Bestaat een product of link niet meer, dan neemt het script de volgende post.
- Bij een fout stuurt GitHub een mail, als mails voor mislukte Actions aanstaan.
- Als er nog 6 posts over zijn, maakt het script een melding (issue) in de repository. Zonder nieuwe reeks beginnen de posts opnieuw bij de oudste.

## Aanpassen

- Teksten: `posts.json`. Dagen: de regel `cron` in `.github/workflows/post.yml` (UTC). Uur en kanalen: `config.json`.
- Tests: `python -m unittest discover tests`
