"""Test Kerstbingo volledig in een headless browser met een nep-PeerJS (zelfde aanpak als test_krabbel.py).
Gebruik:  python tests/test_kerstbingo.py www [--chrome /pad/naar/chrome] [--shots map]"""
import sys, os, re, time, threading, http.server, functools, socketserver, argparse
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser(); ap.add_argument("root"); ap.add_argument("--chrome"); ap.add_argument("--shots")
A = ap.parse_args()
src = open(os.path.join(os.path.dirname(__file__), "test_krabbel.py"), encoding="utf-8").read()
FAKE_PEER = re.search(r'FAKE_PEER = r"""(.*?)"""', src, re.S).group(1)

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=A.root))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{srv.server_address[1]}/kerstbingo/index.html"
errors = []
def check(c, m):
    print(("OK   " if c else "FAIL ") + m)
    if not c: errors.append(m)
body = lambda p: p.inner_text("body")
cells = lambda p: [c.inner_text().strip() for c in p.locator(".board .cell").all()]
marked = lambda p: sorted(c.inner_text().strip() for c in p.locator(".board .cell.on:not(.free)").all())
def feed_events(p):
    return sorted(t.split(": ", 1)[1] for t in p.locator(".feed .msg .tx").all_inner_texts())
def claim_from_list(p, text):
    p.click("text=Toon alle gebeurtenissen")
    p.locator(".list button", has_text=text).first.click()
    p.click("text=Ja, gebeurd!")
def dismiss(p):
    if p.locator(".bingo").count(): p.locator(".bingo button").click()

with sync_playwright() as pw:
    kw = {"args": ["--no-sandbox"]}
    if A.chrome: kw["executable_path"] = A.chrome
    elif os.path.exists("/usr/bin/google-chrome"): kw["executable_path"] = "/usr/bin/google-chrome"
    b = pw.chromium.launch(**kw)
    ctx = b.new_context(viewport={"width": 400, "height": 860}, service_workers="block", device_scale_factor=2 if A.shots else 1)
    ctx.route("**/peerjs.min.js", lambda r: r.fulfill(body=FAKE_PEER, content_type="application/javascript"))
    names = ["Anna", "Bram", "Cleo"]
    pages = []
    for n in names:
        p = ctx.new_page(); p.on("pageerror", lambda e, n=n: errors.append(f"{n} JS-fout: {e}")); p.goto(URL); pages.append(p)
    host, bram, cleo = pages
    check("Hoe werkt het?" in body(host) and host.locator(".me .av svg").count() == 1, "startscherm met avatar en uitleg")
    if A.shots: host.fill("input[placeholder='Je naam']", "Anna"); host.screenshot(path=f"{A.shots}/1-start.png")
    host.fill("input[placeholder='Je naam']", "Anna"); host.click("text=Nieuw spel starten")
    host.wait_for_selector(".code"); code = host.inner_text(".code").strip()
    for p, n in ((bram, "Bram"), (cleo, "Cleo")):
        p.fill("input[placeholder='Je naam']", n); p.fill("input[placeholder='Kamercode (4 letters)']", code.lower()); p.click("text=Meedoen")
    host.wait_for_function("document.body.innerText.includes('Spelers (3)')", timeout=6000)
    check(True, f"3 spelers in kamer {code}")
    bram.fill("#cust", "Tante Ria komt te laat"); bram.click("text=Toevoegen")
    cleo.fill("#cust", "kut"); cleo.click("text=Toevoegen")
    host.wait_for_function("document.body.innerText.includes('Tante Ria komt te laat')", timeout=3000)
    check("Dat mag er niet in" in body(cleo) and "kut" not in body(host), "eigen gebeurtenis toegevoegd, scheldwoord geweigerd")
    if A.shots: host.screenshot(path=f"{A.shots}/2-lobby.png")
    host.click("text=Start de bingo")
    for p in pages: p.wait_for_function("document.querySelectorAll('.board .cell').length===16", timeout=5000)
    cards = {n: cells(p) for n, p in zip(names, pages)}
    check(all(len(set(c)) == 16 for c in cards.values()), "iedereen heeft een 4×4-kaart met 16 verschillende gebeurtenissen")
    check(len({tuple(c) for c in cards.values()}) == 3, "elke speler heeft een andere kaart")
    # Bram streept iets van zijn kaart af
    e1 = cards["Bram"][5]
    bram.locator(".board .cell").nth(5).click()
    check("Is dit gebeurd?" in body(bram) and e1 in bram.inner_text(".sheet"), "vakje aantikken vraagt om bevestiging")
    bram.click("text=Ja, gebeurd!")
    for p in pages: p.wait_for_function(f"document.querySelector('.feed').innerText.includes({e1!r})", timeout=3000)
    ok = all(marked(p) == sorted(x for x in cells(p) if x == e1) for p in pages)
    check(ok, "afgestreept bij iedereen die het op de kaart heeft, en verder nergens")
    # Cleo streept iets af dat niet op haar kaart staat
    e2 = next(x for x in cards["Bram"] if x not in cards["Cleo"] and x != e1)
    claim_from_list(cleo, e2)
    bram.wait_for_function(f"document.querySelector('.feed').innerText.includes({e2!r})", timeout=3000)
    check(e2 in marked(bram) and e2 not in cells(cleo), "iets van de lijst afstrepen helpt anderen")
    # Dubbel afstrepen kan niet
    host.click("text=Toon alle gebeurtenissen")
    check(host.locator(".list button", has_text=e1).count() == 0, "al afgestreepte gebeurtenis staat niet meer in de lijst")
    host.click("text=Sluiten")
    # Host maakt Brams eerste claim ongedaan
    host.locator(".feed .msg", has_text=e1).locator("text=Ongedaan").click()
    bram.wait_for_function(f"!document.querySelector('.feed').innerText.includes({e1!r})", timeout=3000)
    check(e1 not in marked(bram) and feed_events(cleo) == [e2], "host kan iets ongedaan maken, bij iedereen")
    check(cleo.locator(".feed .msg", has_text=e2).locator("text=Ongedaan").count() == 1 and
          bram.locator(".feed .msg", has_text=e2).locator("text=Ongedaan").count() == 0, "alleen host en wie het afstreepte kunnen ongedaan maken")
    # Bingo voor Bram: de host streept zijn hele bovenste rij af
    row = cards["Bram"][0:4]
    for x in row:
        if x in feed_events(host): continue
        claim_from_list(host, x); time.sleep(0.15); dismiss(host)
    bram.wait_for_selector(".bingo", timeout=4000)
    check("Jij hebt een volle rij" in bram.inner_text(".bingo"), "Bram krijgt BINGO! in beeld")
    cleo.wait_for_selector(".bingo", timeout=3000)
    check("Bram heeft een volle rij" in cleo.inner_text(".bingo"), "de rest ziet dat Bram bingo heeft")
    if A.shots: bram.screenshot(path=f"{A.shots}/4-bingo.png")
    for p in pages: dismiss(p)
    check("BINGO #1" in body(host) and bram.locator(".board .cell.line").count() == 4, "stand toont BINGO #1 en de rij licht op")
    if A.shots:
        bram.evaluate("window.scrollTo(0,0)"); bram.screenshot(path=f"{A.shots}/3-kaart.png")
    # Iemand doet halverwege mee
    dirk = ctx.new_page(); dirk.on("pageerror", lambda e: errors.append(f"Dirk JS-fout: {e}")); dirk.goto(URL)
    dirk.fill("input[placeholder='Je naam']", "Dirk"); dirk.fill("input[placeholder='Kamercode (4 letters)']", code); dirk.click("text=Meedoen")
    dirk.wait_for_function("document.querySelectorAll('.board .cell').length===16", timeout=6000)
    time.sleep(0.5)
    check(dirk.locator(".bingo").count() == 0 and "BINGO #1" in body(dirk), "laatkomer krijgt een kaart en geen oude bingo-melding")
    # Ronde afsluiten en nieuwe ronde met 5x5
    host.click("text=Ronde afsluiten")
    for p in pages: p.wait_for_function("document.body.innerText.includes('Uitslag ronde 1')", timeout=4000)
    check(cleo.locator(".res").first.inner_text().startswith("1") and "Bram" in cleo.locator(".res").first.inner_text() and "Winnaar" in body(cleo), "uitslag met Bram als winnaar")
    if A.shots: cleo.screenshot(path=f"{A.shots}/5-uitslag.png")
    host.click("text=Nieuwe ronde")
    host.wait_for_function("document.body.innerText.includes('Nieuwe ronde starten')", timeout=3000)
    host.click("text=5 × 5 (lang)"); host.click("text=Alleen gezellig"); host.click("text=Nieuwe ronde starten")
    for p in pages + [dirk]: p.wait_for_function("document.querySelectorAll('.board .cell').length===25", timeout=5000)
    check(all(p.locator(".board .cell.free").count() == 1 and p.locator(".board .cell").nth(12).inner_text().startswith("Vrij") for p in pages),
          "nieuwe ronde: 5×5 met vrij middenvak")
    check(all(len(feed_events(p)) == 0 for p in pages) and "Ronde 2" in body(bram), "nieuwe ronde begint leeg")
    if A.shots: bram.screenshot(path=f"{A.shots}/6-kaart-5x5.png")
    pittig = ['"Wanneer ga jij eens trouwen?"', 'Iemand begint over politiek', '"Komen er nog kleinkinderen?"']
    check(not any(x in cells(p) for p in pages for x in pittig), "'Alleen gezellig' houdt pittige vragen buiten de kaarten")
    b.close()
srv.shutdown()
print("\nRESULTAAT:", "ALLES GOED" if not errors else f"{len(errors)} problemen")
for e in errors: print(" -", e)
sys.exit(1 if errors else 0)
