"""A demo reply arriving while you type a coffee chat date doesn't wipe the date."""
from playwright.sync_api import sync_playwright
import http.server, threading, functools, os, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
ok = bad = 0
def check(name, cond, info=""):
    global ok, bad
    if cond: ok += 1; print("  PASS", name)
    else: bad += 1; print("  FAIL", name, "->", info)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1100, "height": 900}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/js/config.js", lambda r: r.fulfill(status=404, body=""))
    pg.goto(f"http://127.0.0.1:{srv.server_port}/index.html"); pg.wait_for_timeout(300)
    pg.fill("#sEmail", "demo@example.com"); pg.click("#signForm button[type=submit]"); pg.click("#useDemo"); pg.check("#tos"); pg.click("#gateForm button[type=submit]"); pg.wait_for_timeout(300); pg.click("[data-t=discover]")
    for _ in range(12):
        pg.click("#like"); pg.wait_for_timeout(150)
        if pg.is_visible("#overlay"): break
    pg.click("#ovGo"); pg.wait_for_timeout(300)
    for m in ["Hi there, thanks so much for connecting!", "What do you look for in a founder?", "Happy to share our traction numbers."]:
        pg.fill("#sText", m); pg.click("#sForm button"); pg.wait_for_timeout(2200)
    d = datetime.date.today() + datetime.timedelta(days=10)
    # send one more message, then start typing a date right away, before the reply lands
    pg.fill("#sText", "One more thing about our product roadmap."); pg.click("#sForm button")
    pg.click("#cMo"); pg.keyboard.type(f"{d.month:02d}{d.day:02d}")
    check("reply was still on its way while typing", pg.is_visible(".msg.typing"))
    pg.wait_for_timeout(2500)
    check("reply arrived", not pg.is_visible(".msg.typing"))
    check("typed month and day survived the redraw", pg.input_value("#cMo") == f"{d.month:02d}" and pg.input_value("#cDa") == f"{d.day:02d}", [pg.input_value("#cMo"), pg.input_value("#cDa")])
    check("cursor still in the date boxes", pg.evaluate("document.activeElement.id") in ("cDa", "cYr"), pg.evaluate("document.activeElement.id"))
    check("no page errors", not errs, errs)
    b.close()
print(f"{ok} passed, {bad} failed")
