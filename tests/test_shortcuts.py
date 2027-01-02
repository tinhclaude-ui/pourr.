"""'Fill in DEMO-BOS' on the invite page and 'Discover!' on How it works."""
from playwright.sync_api import sync_playwright
import http.server, threading, functools, os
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
    b = p.chromium.launch()
    for vw in (1200, 390):
        pg = b.new_page(viewport={"width": vw, "height": 850}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/js/config.js", lambda r: r.fulfill(status=404, body=""))
        pg.goto(f"http://127.0.0.1:{srv.server_port}/index.html"); pg.wait_for_timeout(300)
        t = f"[{vw}px] "
        check(t + "email step first", pg.is_visible("#signForm"))
        pg.fill("#sEmail", "nope"); pg.click("#signForm button[type=submit]")
        check(t + "bad email caught", "valid email" in pg.inner_text("#signMsg"))
        pg.fill("#sEmail", "tinh@example.com"); pg.click("#signForm button[type=submit]"); pg.wait_for_timeout(100)
        check(t + "no code or email check in the demo: straight to invite step", pg.is_visible("#gateForm") and "Your table's ready" in pg.inner_text("#gateForm h2") and "tinh@example.com" in pg.inner_text("#joinWho"))
        check(t + "fill button shows", pg.is_visible("#useDemo"))
        pg.click("#useDemo")
        check(t + "code filled in", pg.input_value("#code") == "DEMO-BOS", pg.input_value("#code"))
        check(t + "focus moves to role choice", pg.evaluate("document.activeElement.name") == "role")
        check(t + "didn't submit on its own", not pg.is_visible("#app"))
        pg.check("#tos"); pg.click("#gateForm button[type=submit]"); pg.wait_for_timeout(300)
        check(t + "lands on How it works", pg.is_visible("#about"))
        check(t + "Discover! button shows", pg.is_visible("#goDisc") and "Discover!" in pg.inner_text("#goDisc"))
        pg.click("#goDisc"); pg.wait_for_timeout(500)
        check(t + "Discover! opens Discover", pg.is_visible("#discover") and not pg.is_visible("#about") and pg.get_attribute("[data-t=discover]", "aria-selected") == "true")
        check(t + "a profile is showing", pg.is_visible("#deck .profile h2"))
        check(t + "scrolled to top", pg.evaluate("scrollY") < 5, pg.evaluate("scrollY"))
        pg.click("#moreBtn"); pg.click("[data-go=settings]"); pg.wait_for_timeout(150)
        check(t + "Settings shows the email they typed", pg.input_value("#aEmail") == "tinh@example.com")
        pg.click("[data-t=discover]")
        check(t + "no page errors", not errs, errs)
    b.close()
print(f"{ok} passed, {bad} failed")
