# Krabbel: opdracht voor Claude Code (op een Mac)

Krabbel is een teken- en raadspel. Het spel zelf staat in `www/` (HTML/JS, al getest). Jouw taak is er een iPhone-app van maken met **Capacitor**, hem testen en uploaden naar App Store Connect. Daarnaast komt de webversie op GitHub Pages; daar staan ook de privacy- en supportpagina die Apple vraagt.

Werk zelfstandig. Stop alleen en vraag de gebruiker iets bij de punten onder **Wat de gebruiker zelf moet doen**: dat zijn stappen met zijn eigen inlog, geld of handtekening.

## Wat er al is
- `www/index.html`: het hele spel. Online spelen met kamercode (peer-to-peer via PeerJS), spelen op één telefoon, melden/blokkeren/verwijderen, filter op scheldwoorden, trillen, code delen, tekening bewaren, in-app-aankopen.
- `www/avatar.js`: de avatarmaker (9 categorieën: huid, haar, haarkleur, ogen, mond, gezicht, hoofd, shirt, achtergrond). Een avatar is een lijst van 9 getallen; `sanitize` controleert invoer van andere spelers.
- Huisstijl: papier met stippen (`#FFF6E6`), inkt `#1D1B1A`, tomaat `#EF4B2A`, zon `#FFC531`, hemel `#3FA7F5`, munt `#22C39B`. Lettertypes in `www/fonts/`: Erica One (koppen), Outfit (tekst), Nothing You Could Do (handschrift), alle met open licentie.
- `www/kerstbingo/`: aparte webapp Kerstbingo (zelfde huisstijl, kamercode en avatars). Gebeurtenissen in `gebeurtenissen.js`. Test: `python3 tests/test_kerstbingo.py www`. Hoort niet in de iPhone-app van Krabbel; sluit de map uit bij `npx cap sync` als je dat wilt.
- `www/packs.js`: woordpakketten Normaal (gratis, 444), Pittig (326) en 18+ (310). Houd 18+ ondeugend en suggestief, nooit seksueel expliciet.
- `www/config.js`: contactadres en product-ID's. **Moet ingevuld worden.**
- `www/privacy.html`, `www/support.html`: pagina's voor de App Store-URL's.
- `assets/icon-only.png` (1024×1024, zonder transparantie), `assets/splash.png`.
- `appstore/metadata.md`: alle teksten voor App Store Connect. `appstore/screenshots/`: 5 screenshots van 1320×2868.
- `tests/test_krabbel.py`: speelt online (3 spelers) en op één telefoon een volledig spel, test blokkeren, verwijderen, het filter en de avatars, en kan screenshots maken.

De native koppelingen in `index.html` gebruiken `window.Capacitor.Plugins` (Haptics, Share, Filesystem, KeepAwake) en `window.CdvPurchase` (cordova-plugin-purchase). In de browser vallen ze terug op webfuncties, dus de webversie blijft werken.

## Wat de gebruiker zelf moet doen (vraag hierom, doe het niet zelf)
1. Lid worden van het **Apple Developer Program** (ongeveer € 99 per jaar) en in Xcode inloggen met dat Apple ID (Xcode > Settings > Accounts).
2. In App Store Connect de overeenkomst **Betaalde apps** accepteren en bank- en belastinggegevens invullen (nodig voor in-app-aankopen).
3. Het **contactadres** kiezen voor `www/config.js` (wordt getoond aan spelers en reviewers).
4. Inloggen bij GitHub (`gh auth login`) als dat nog niet is gebeurd.
5. Op het eind in App Store Connect zelf op **Indienen voor review** drukken.

## Stappen

### 1. Voorbereiden
- Controleer: `xcodebuild -version` (recente Xcode), `node -v` (18+), `pod --version` (CocoaPods; zo niet: `brew install cocoapods`), `gh --version`.
- Vraag de gebruiker om het contactadres en vul het in `www/config.js` in. Vraag of de bundle-ID `nl.krabbel.app` goed is; zo niet, pas `capacitor.config.json`, de product-ID's in `www/config.js` en `appstore/metadata.md` consequent aan.
- `npm install`. Zet daarna alle `@capacitor/*`-pakketten op dezelfde hoofdversie en leg ze vast in `package.json` (geen `latest` meer).
- `npm run vendor` (kopieert PeerJS naar `www/`).

### 2. Testen in de browser
- `pip3 install playwright && python3 -m playwright install chromium`
- `npm test` (gebruik zo nodig `--chrome` met het pad naar Chrome). Alles moet OK zijn.

### 3. Webversie online (GitHub Pages)
- Staat al live op **https://martijnroel294-cmd.github.io/Krabbel/** (repo `martijnroel294-cmd/Krabbel`).
- Hoe het werkt: de workflow `.github/workflows/pages.yml` zet bij elke push naar `main` (wijziging in `www/`) de map `www` op de branch `gh-pages`, en GitHub Pages publiceert die branch. Controleer na een push met `gh run list` dat "Webversie naar GitHub Pages" en daarna "pages build and deployment" slagen.

### 4. iPhone-project maken
- `npx cap add ios --packagemanager CocoaPods` (CocoaPods is nodig omdat cordova-plugin-purchase een Cordova-plugin is; Capacitor ondersteunt Cordova-plugins niet via Swift Package Manager). Als je Capacitor-versie de vlag niet kent, laat hem weg.
- `npm run assets` (maakt app-iconen en opstartscherm uit `assets/`).
- `npm run ios:sync`
- Pas in Xcode-projectinstellingen of rechtstreeks in de bestanden aan:
  - `ios/App/App/Info.plist`:
    - `CFBundleDisplayName` = `Krabbel`
    - `CFBundleDevelopmentRegion` = `nl`
    - `NSPhotoLibraryAddUsageDescription` = `Krabbel bewaart je tekening in Foto's als je daarom vraagt.` (nodig voor "Bewaar afbeelding" in het deelmenu, anders crasht de app)
    - `ITSAppUsesNonExemptEncryption` = `false`
    - `UIUserInterfaceStyle` = `Light` (de huisstijl is licht)
    - `UISupportedInterfaceOrientations` alleen `UIInterfaceOrientationPortrait`
    - `UIRequiresFullScreen` = `true`
  - Build settings van target App: `TARGETED_DEVICE_FAMILY = 1` (alleen iPhone, dan zijn geen iPad-screenshots nodig), deployment target minimaal iOS 15.
  - Signing & Capabilities: kies het team van de gebruiker, automatische signing, en voeg de capability **In-App Purchase** toe.
  - Versie `1.0.0`, build `1`.

### 5. Testen op iPhone
- Draai in de Simulator (`npx cap run ios`) en loop beide speelmodi door. Controleer: trillen bij goed raden, "Deel de code", "Bewaar of deel tekening", toetsenbord duwt het invoerveld niet weg, veilige randen (notch) kloppen.
- Maak in Xcode een **StoreKit Configuration File** met de twee product-ID's uit `www/config.js` (niet-verbruikbaar) en zet hem in het schema (Edit Scheme > Run > Options > StoreKit Configuration). Test kopen, herstellen en dat een gekocht pakket in de lobby selecteerbaar wordt.
- Let op cordova-plugin-purchase (v13): de code gebruikt `store.register`, `store.when().approved(t=>t.verify()).verified(r=>r.finish())`, `store.initialize([Platform.APPLE_APPSTORE])`, `store.owned`, `store.get(...).getOffer()`, `store.order` en `store.restorePurchases`. Dit is nog niet op een toestel getest. Klopt de API niet met de geïnstalleerde versie, pas dan `initStore`, `buy` en `restore` in `www/index.html` aan.
- Online spelen moet met twee echte toestellen (of Simulator plus toestel) via TestFlight getest worden, ook op mobiele data.

### 6. App Store Connect
- Maak het app-record aan (bundle-ID, naam, taal Nederlands, SKU `krabbel`) als de gebruiker dat nog niet heeft gedaan. Vul alles in uit `appstore/metadata.md`. Upload de screenshots uit `appstore/screenshots/`.
- Maak de twee in-app-aankopen aan met exact dezelfde product-ID's als in `www/config.js`.
- Kan het niet via de command line, geef de gebruiker dan een korte checklist om het in de browser te doen.

### 7. Bouwen en uploaden
- Vul `teamID` in `ExportOptions.plist` in.
- `xcodebuild -workspace ios/App/App.xcworkspace -scheme App -configuration Release -archivePath build/Krabbel.xcarchive -destination 'generic/platform=iOS' archive`
- `xcodebuild -exportArchive -archivePath build/Krabbel.xcarchive -exportOptionsPlist ExportOptions.plist -exportPath build/export -allowProvisioningUpdates`
  (Lukt uploaden niet vanaf de command line, open dan `build/Krabbel.xcarchive` in Xcode > Organizer > Distribute App.)
- Wacht tot de build in TestFlight verschijnt, laat de gebruiker hem testen op twee telefoons, en zeg dan dat hij in App Store Connect de build kan kiezen, de in-app-aankopen kan koppelen en op **Indienen voor review** kan drukken.

## Testen zonder App Store
Als de gebruiker eerst wil testen voordat de app in de App Store staat:
- **Snelst, zonder Mac of Apple-account:** zet de webversie op GitHub Pages (stap 3). Open de link op de iPhone in Safari > Deel > Zet op beginscherm. Alles werkt behalve trillen en echte aankopen (in de webversie zijn alle pakketten open).
- **Echte app op eigen iPhone, gratis:** Mac + Xcode + gratis Apple ID. Stappen 1, 4 en 5, kies bij Signing het persoonlijke team, sluit de iPhone aan en druk op Run. Op de iPhone: Instellingen > Algemeen > VPN en apparaatbeheer > ontwikkelaar vertrouwen (en Ontwikkelaarsmodus aanzetten als iOS daarom vraagt). Zo'n app werkt ongeveer 7 dagen; elke telefoon moet aan de Mac gekoppeld worden.
- **Met vrienden via TestFlight:** betaald Developer-account nodig. Stap 7 uploaden, dan in App Store Connect > TestFlight testers uitnodigen. Interne testers (teamleden) direct; voor externe testers met een openbare link keurt Apple de eerste build eerst kort goed.

## Als Apple de app afwijst
- **4.2 Minimum Functionality:** benadruk in de reply aan Apple dat het spel volledig lokaal in de app zit, een offline modus op één telefoon heeft, en native functies gebruikt (trillen, deelmenu, tekening opslaan). Voeg desnoods een extra native functie toe die echt bij het spel hoort, bijvoorbeeld een melding als je aan de beurt bent.
- **1.2 User-Generated Content:** melden, blokkeren, verwijderen en een woordfilter zitten erin; wijs de reviewer erop waar ze staan.
- **2.1 App Completeness:** verwijs naar de modus op één telefoon in de review-notities.

## Bekende beperkingen
- Online spelen loopt via de gratis openbare PeerJS-server. Op sommige netwerken lukt rechtstreeks verbinden niet. Voor productie is een eigen PeerJS-server en TURN-server (of een dienst als Firebase) stabieler; overleg dat eerst met de gebruiker.
- De host moet de app open houden. De app houdt het scherm aan tijdens een spel, maar naar de achtergrond gaan verbreekt de verbinding.
- Aankopen worden niet op een server gecontroleerd (alleen door Apple op het toestel). Voor deze prijsklasse is dat gebruikelijk.
- Android komt later: `npx cap add android`, en de aankopen via Google Play (cordova-plugin-purchase ondersteunt dat ook).
