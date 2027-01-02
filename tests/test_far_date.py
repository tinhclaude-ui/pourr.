"""Coffee chat dates more than 3 months away ask 'Are you sure?' before sending."""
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
def typedate(pg, d):
    for i in ("#cMo", "#cDa", "#cYr", "#cHr", "#cMi"): pg.fill(i, "")
    pg.click("#cMo"); pg.keyboard.type(f"{d.month:02d}{d.day:02d}{d.year}0230"); pg.select_option("#cAp", "PM")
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
        pg.fill("#sText", m); pg.click("#sForm button"); pg.wait_for_timeout(1800)
    pg.wait_for_timeout(1500)
    today = datetime.date.today()
    far = today + datetime.timedelta(days=150)
    typedate(pg, far); pg.click("#cForm button[type=submit]"); pg.wait_for_timeout(200)
    check("5 months out asks first", pg.is_visible("#cFar") and "Are you sure" in pg.inner_text("#cFar"))
    check("question names the year", str(far.year) in pg.inner_text("#cFar"))
    check("nothing sent yet", pg.is_visible("#cForm"))
    check("focus moves to 'Yes, send it'", pg.evaluate("document.activeElement.id") == "cFarYes")
    pg.click("#cFarNo"); pg.wait_for_timeout(100)
    check("'Change date' closes it and goes to month box", not pg.is_visible("#cFar") and pg.evaluate("document.activeElement.id") == "cMo")
    pg.click("#cForm button[type=submit]"); pg.wait_for_timeout(200)
    check("asks again on next send", pg.is_visible("#cFar"))
    pg.fill("#cDa", ""); pg.wait_for_timeout(50)
    check("editing the date closes the question", not pg.is_visible("#cFar"))
    near = today + datetime.timedelta(days=30)
    typedate(pg, near); pg.click("#cForm button[type=submit]"); pg.wait_for_timeout(400)
    check("1 month out sends without asking", not pg.is_visible("#cFar") and "Coffee chat requested" in pg.evaluate("document.body.innerText"))
    pg.click("text=Reschedule"); pg.wait_for_timeout(300)
    typedate(pg, far); pg.click("#cForm button[type=submit]"); pg.wait_for_timeout(200)
    check("rescheduling far out asks too", pg.is_visible("#cFar"))
    pg.click("#cFarYes"); pg.wait_for_timeout(500)
    check("'Yes, send it' sends", not pg.is_visible("#cFar") and far.strftime("%b") in pg.evaluate("document.body.innerText"))
    check("no page errors", not errs, errs)
    b.close()
print(f"{ok} passed, {bad} failed")
