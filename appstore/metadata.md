# App Store Connect: alles om in te vullen

Kopieer dit naar App Store Connect (Mijn apps > Krabbel). De webversie staat op https://martijnroel294-cmd.github.io/Krabbel/

## App-informatie
- **Naam** (max. 30): `Krabbel: teken en raad`
  - Is de naam bezet? Alternatieven: `Krabbel – tekenspel`, `Krabbel Party`
- **Subtitel** (max. 30): `Tekenspel voor vrienden`
- **Primaire categorie:** Games, subcategorieën **Woord** en **Casual**
- **Taal:** Nederlands
- **Bundle-ID:** `nl.krabbel.app` (moet gelijk zijn aan `capacitor.config.json`)
- **Copyright:** `2026 [jouw naam of bedrijf]`

## Productpagina
**Promotietekst** (max. 170):
```
Teken, raad en lach je kapot. Speel samen op je eigen telefoons met een kamercode, of geef één telefoon door. Met extra pakketten Pittig en 18+.
```

**Beschrijving:**
```
Krabbel is het teken- en raadspel voor een avond met vrienden.

Om de beurt krijgt iemand een geheim woord en tekent het op zijn telefoon. De rest ziet de tekening live verschijnen en raadt zo snel mogelijk. Hoe sneller je raadt, hoe meer punten. En wie goed tekent, scoort ook.

MAAK JE EIGEN AVATAR
Stel je speler samen uit kapsels, ogen, monden, brillen, hoeden en kleuren. Je avatar zie je terug in de lobby, bij elke gok en op het podium.

SAMEN OF OP ÉÉN TELEFOON
• Iedereen op de eigen telefoon: één persoon start een spel en deelt de kamercode, de rest doet mee. Geen account nodig.
• Op één telefoon: geef de telefoon door aan wie tekent, de rest roept hun gok. Werkt zonder internet.

ZOVEEL WOORDEN ALS JE WILT
• Normaal: ruim 400 woorden, gratis.
• Pittig: gênante momenten, feestjes, werk en ruzies.
• 18+: flirten, daten en ondeugende momenten. Alleen voor volwassenen.
• Voeg je eigen woorden toe voor inside jokes.
Eén aankoop is genoeg: de host kiest het pakket, de hele groep speelt mee.

KIES JE SPEL
• 1, 2 of 3 beurten per speler
• 45, 60 of 90 seconden per beurt
• Aan het eind een winnaar en titels als Picasso, Kladschilder en Gedachtenlezer

VEILIG SPELEN
Blokkeer of meld vervelende spelers, en de host kan spelers verwijderen. Krabbel heeft geen accounts, geen advertenties en bewaart je tekeningen niet.
```

**Trefwoorden** (max. 100 tekens, 97 gebruikt):
```
tekenen,raden,partygame,vrienden,spelletje,groepsspel,feestspel,woorden,tekenspel,avatar,kamercode
```
Gebruik geen merknamen van andere spellen in trefwoorden of beschrijving; dat verbiedt Apple.

- **Support-URL:** `https://martijnroel294-cmd.github.io/Krabbel/support.html`
- **Privacybeleid-URL:** `https://martijnroel294-cmd.github.io/Krabbel/privacy.html`
- **Marketing-URL:** leeg laten of `https://martijnroel294-cmd.github.io/Krabbel/`

## Screenshots
In `appstore/screenshots/` staan 5 screenshots van 1320 × 2868 (het formaat voor 6,9-inch iPhones). Upload ze in deze volgorde. Kleinere iPhone-formaten maakt App Store Connect zelf.

Lever de app alleen voor iPhone in (geen iPad, zie CLAUDE.md), anders zijn ook iPad-screenshots verplicht.

## In-app-aankopen (Functies > In-app-aankopen)
Maak twee **niet-verbruikbare** aankopen. Voeg ze toe aan de eerste versie die je indient.

| Referentienaam | Product-ID | Weergavenaam | Beschrijving | Prijs (voorstel) |
|---|---|---|---|---|
| Pakket Pittig | `nl.krabbel.app.pakket.pittig` | Pakket Pittig | 326 woorden over gênante momenten, feestjes en werk. | € 1,99 |
| Pakket 18+ | `nl.krabbel.app.pakket.18plus` | Pakket 18+ | 310 ondeugende woorden over flirten en daten. | € 2,99 |

Voor elke aankoop vraagt Apple een review-screenshot: gebruik `2-lobby.png`.
Product-ID's moeten exact gelijk zijn aan `www/config.js`.

## Leeftijdsclassificatie
Vul de vragenlijst eerlijk in, inclusief de inhoud van de betaalde pakketten:
- Suggestieve thema's: ja, af en toe/mild (18+-pakket)
- Verwijzingen naar alcohol: ja, af en toe/mild (Pittig: shotjes, kater)
- Door gebruikers gemaakte inhoud en contact tussen gebruikers: ja (tekeningen, gokken en namen zijn zichtbaar voor andere spelers in dezelfde kamer)
- Geweld, gokken met geld, medische info: nee

Reken op een classificatie rond 16+ of 18+. Dat past bij het 18+-pakket.

## App-privacy (privacylabel)
Voorstel: **Geen gegevens verzameld.** Krabbel stuurt namen, tekeningen en gokken alleen live naar andere spelers en bewaart niets op een server; de verbindingsdienst verwerkt het IP-adres alleen om de verbinding op te zetten. Controleer dit zelf aan de hand van Apple's definities voordat je het invult.

## Exportbeperkingen
De app gebruikt alleen standaardversleuteling (HTTPS en de ingebouwde versleuteling van WebRTC). In `Info.plist` staat daarom `ITSAppUsesNonExemptEncryption = NO`. Controleer dit bij het indienen.

## Notities voor de reviewer (App Review-informatie)
Geen demo-account nodig: de app heeft geen login.
```
Krabbel is a drawing and guessing party game (Dutch language).

HOW TO TEST WITH ONE DEVICE
On the start screen, tap "Speel op deze telefoon" (play on this phone). Add 2-3 player names with "Speler toevoegen", tap "Start het spel", then "Ik ben [name], laat het woord zien" to see the secret word, draw it, and tap the name of whoever guessed it ("Wie raadde het?").

HOW TO TEST ONLINE (2+ devices)
Device A: enter a name, tap "Nieuw spel starten" and read the 4-letter room code. Device B: enter a name and the code, tap "Meedoen". Device A starts the game. The drawer sees the word; the other player sees the drawing live and types guesses.

USER-GENERATED CONTENT
Players can block ("Blokkeer") and report ("Meld") other players from the player list and during a turn ("Blokkeer tekenaar" / "Meld tekenaar"). The host can remove players ("Verwijder"). Names, custom words and guesses are filtered for offensive words. Reports are sent by email and handled within 24 hours.

IN-APP PURCHASES
The "Normaal" word pack is free. "Pittig" and "18+" are non-consumable packs, unlocked in the lobby under "Woordpakketten" (host only). "Aankopen herstellen" restores purchases.

No account, no ads, no tracking.
```
