"""pourr.me/demo opens the demo (even with live mode on) and keeps /demo in the address bar.
pourr.me is faked: requests to it are answered from the repo's files."""
from playwright.sync_api import sync_playwright
import os, mimetypes
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOCK = open(os.path.join(ROOT, "tests", "mock-api.js")).read()
ok = bad = 0
def check(name, cond, info=""):
    global ok, bad
    if cond: ok += 1; print("  PASS", name)
    else: bad += 1; print("  FAIL", name, "->", info)
def serve(live):
    def h(route):
        path = route.request.url.split("pourr.me", 1)[1].split("#")[0].split("?")[0] or "/"
        if os.path.isdir(os.path.join(ROOT, path.lstrip("/"))) and not path.endswith("/"):
            path += "/"  # GitHub Pages redirects /demo to /demo/; serving the folder page directly lands in the same place
        if path.endswith("/"): path += "index.html"
        if path == "/js/config.js" and live:
            return route.fulfill(status=200, content_type="text/javascript", body='window.STINGE_CONFIG={url:"https://example.supabase.co",anonKey:"t",live:true};')
        if path == "/js/api.js" and live:
            return route.fulfill(status=200, content_type="text/javascript", body=MOCK)
        f = os.path.join(ROOT, path.lstrip("/"))
        if not os.path.isfile(f): return route.fulfill(status=404, body="not found")
        route.fulfill(status=200, content_type=mimetypes.guess_type(f)[0] or "application/octet-stream", body=open(f, "rb").read())
    return h
with sync_playwright() as p:
    b = p.chromium.launch()
    for live in (False, True):
        t = "[live on] " if live else "[live off] "
        pg = b.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("https://pourr.me/**", serve(live))
        pg.route("**/supabase.js", lambda r: r.fulfill(status=200, content_type="text/javascript", body="window.supabase={createClient(){return {}}}"))
        pg.goto("https://pourr.me/demo"); pg.wait_for_timeout(800)
        check(t + "address bar shows pourr.me/demo", pg.url == "https://pourr.me/demo", pg.url)
        check(t + "demo starts at the email step", pg.is_visible("#signForm") and "Continue" in pg.inner_text("#signForm button[type=submit]"))
        check(t + "not live mode", "live" not in pg.evaluate("document.body.className"))
        pg.fill("#sEmail", "demo@example.com"); pg.click("#signForm button[type=submit]"); pg.click("#useDemo"); pg.check("#tos"); pg.click("#gateForm button[type=submit]"); pg.wait_for_timeout(300)
        pg.click("#goDisc"); pg.wait_for_timeout(300)
        check(t + "demo works through to Discover", pg.is_visible("#deck .profile h2"))
        check(t + "no page errors", not errs, errs)
        pg.goto("https://pourr.me/demo/"); pg.wait_for_timeout(800)
        check(t + "trailing slash works too", pg.url == "https://pourr.me/demo" and pg.is_visible("#signForm"), pg.url)
        if live:
            pg.goto("https://pourr.me/"); pg.wait_for_timeout(800)
            check(t + "plain pourr.me is the real app", "live" in pg.evaluate("document.body.className") and not pg.is_visible("#useDemo"))
            pg.goto("https://pourr.me/?signedin=0"); pg.wait_for_timeout(800)
            check(t + "real sign-in page offers the demo", pg.is_visible("#tryDemo") and "DEMO-BOS" in pg.inner_text("#tryDemo"))
            pg.click("#tryDemo"); pg.wait_for_timeout(1000)
            check(t + "link opens pourr.me/demo", pg.url == "https://pourr.me/demo", pg.url)
            check(t + "DEMO-BOS already filled in", pg.input_value("#code") == "DEMO-BOS")
            check(t + "no errors", not errs, errs)
    b.close()
print(f"{ok} passed, {bad} failed")
