#!/usr/bin/env python3
"""Verilerimi sil denetimi: soru görünür, Vazgeç basılan düğmenin yerine gelir, acele dokunuş silmez, Tam Sürüm satın alımı hiçbir an eksik kalmaz,
silinen kayıt geri yazılmaz (ikinci sekme dahil), ayarlardayken Enter oyunu başlatmaz. Kullanım: python3 araclar/testler/silme.py   (WWW=başka klasör). Sorun varsa çıkış 1."""
import json, os, sys, threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright
WWW = os.environ.get("WWW") or os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "www")
class Sessiz(SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = ThreadingHTTPServer(("127.0.0.1", 0), partial(Sessiz, directory=WWW)); threading.Thread(target=srv.serve_forever, daemon=True).start()
ADRES = f"http://127.0.0.1:{srv.server_port}/index.html"
KAYIT = {"lang": "tr", "coins": 4321, "stages": {"kapadokya": 1}, "cars": {"devran": 1}, "upg": {}, "best": {"kapadokya": 777}, "sel": {"stage": "kapadokya", "car": "devran"}, "tips": {"gas": 1}, "done": {"1": 3}}
OKU = "() => Object.fromEntries(Object.keys(localStorage).map((k) => [k, localStorage[k]]))"
IZ = "() => { window.iz = []; for (const ad of ['setItem', 'removeItem']) { const f = Storage.prototype[ad]; Storage.prototype[ad] = function (...a) { f.apply(this, a); let t = 0; try { t = JSON.parse(localStorage.getItem('yokusyolu_v1')).full; } catch (e) {} iz.push(t === 1); }; } }"
hata = 0
def h(ok, m):
    global hata; print(("tamam  " if ok else "HATA   ") + m, flush=True); hata += not ok
def ac(ctx, dil):
    s = ctx.new_page(); s.set_default_timeout(60000); s.goto(ADRES); s.wait_for_function("window.BildirimOrtak && typeof openSettings === 'function'"); s.click(f"#lang [data-l={dil}]"); return s
def dene(b, boy, dil, tam):
    ad = f"[{boy[0]}x{boy[1]}, {dil}, {'Tam Sürüm' if tam else 'satın almamış'}] "; ctx = b.new_context(viewport={"width": boy[0], "height": boy[1]}); ctx.route(lambda u: not u.startswith("http://127.0.0.1"), lambda r: r.abort())
    s = ctx.new_page(); s.goto(ADRES.replace("index.html", "ses-ayar.js")); s.evaluate("(k) => { localStorage.setItem('yokusyolu_v1', k); localStorage.setItem('mranduv_grafik', 'dusuk'); localStorage.setItem('mranduv_ses_ayar', '{\"muzik\":false}'); localStorage.setItem('baska', 'kalsin'); }", json.dumps({**KAYIT, "full": int(tam)})); s.close()
    s = ac(ctx, dil); iki = ac(ctx, dil); s.bring_to_front(); duruyor = lambda: "4321" in s.evaluate(OKU).get("yokusyolu_v1", "")
    s.click("#bSet"); s.wait_for_timeout(300); s.keyboard.press("Enter"); s.wait_for_timeout(100); h(s.evaluate("state") == "menu", ad + "ayarlardayken Enter oyunu başlatmaz")
    if s.evaluate("state") != "menu": s.evaluate("() => { state = 'menu'; openSettings(); }")
    # düğme listenin altında, ortasında ve üstündeyken: açılan sorunun aynı noktasında silen düğme yok
    for yer in ("end", "center", "start"):
        s.evaluate("(y) => document.getElementById('setErase').scrollIntoView({ block: y })", yer); r = s.locator("#setErase").bounding_box(); x, y = r["x"] + r["width"] / 2, r["y"] + r["height"] / 2
        s.mouse.click(x, y); s.mouse.click(x, y); s.wait_for_timeout(100); h(duruyor(), ad + f"düğme {yer}: çift dokunuş silmez")
        if not duruyor(): ctx.close(); return
        alt = s.evaluate("([x, y]) => { document.getElementById('silp').classList.contains('on') || document.getElementById('setErase').click(); return document.elementFromPoint(x, y).id; }", [x, y]); h(alt != "silYes" and (yer != "end" or alt == "silNo"), ad + f"düğme {yer}: altına gelen {alt or 'boş yer'}")
        k = s.evaluate("() => { const r = document.querySelector('#silp .box').getBoundingClientRect(); return r.top >= 0 && r.bottom <= innerHeight; }"); h(k, ad + f"düğme {yer}: soru ekranda bütün"); s.keyboard.press("Escape")
    h(s.locator("#setp.on").count() == 1, ad + "Esc vazgeçirir"); s.click("#setErase"); m = s.locator("#silp").inner_text(); s.keyboard.press("Enter"); s.wait_for_timeout(100); h(s.locator("#setp.on").count() == 1 and duruyor(), ad + "Enter Vazgeç'e basar")
    h(all(k in m for k in (("stars", "undone") if dil == "en" else ("yıldız", "geri alınamaz"))) and (("Full Version" if dil == "en" else "Tam Sürüm") in m) == tam, ad + "soru neyin silindiğini ve kaldığını söyler")
    s.evaluate("() => { document.getElementById('setErase').click(); document.getElementById('silYes').click(); }"); s.wait_for_timeout(200); h(duruyor(), ad + "hemen gelen onay sayılmaz"); s.wait_for_timeout(700)
    s.evaluate(IZ); s.evaluate("() => { window.eski = 1; }"); iki.evaluate("() => { window.eski = 1; }"); s.click("#silYes"); d, iz = s.evaluate("() => { save(); setLang('tr'); return [Object.fromEntries(Object.keys(localStorage).map((k) => [k, localStorage[k]])), iz]; }")
    h(iz and (all(iz) or not tam), ad + f"satın alım her adımda duruyor ({len(iz)} adım)")
    def bos(d): return {k: v for k, v in d.items() if k != "mrAnduvFM"} == {"baska": "kalsin", **({"yokusyolu_v1": '{"full":1}'} if tam else {})}
    h(bos(d), ad + f"yalnız satın alım kaldı {json.dumps(d)[:160]}")
    for p, n in ((s, "bu sekme"), (iki, "ikinci sekme")):
        try: p.wait_for_function("() => !window.eski && typeof SAVE === 'object'", timeout=9000); o = True
        except Exception: o = False
        h(o, ad + n + " baştan açıldı")
    s.wait_for_timeout(800); h(bos(s.evaluate(OKU)), ad + "açılışta kayıt yazılmaz"); iki.evaluate("() => save()"); s.reload(); d = s.evaluate(OKU).get("yokusyolu_v1", "")
    h("4321" not in d and "777" not in d and s.evaluate("() => [SAVE.coins, SAVE.full === 1, SesAyar.muzik(), GrafikAyar.secim()]") == [0, tam, True, "oto"], ad + "eski kayıt dönmedi, satın alım ve ayarlar doğru"); ctx.close()
with sync_playwright() as p:
    y = os.environ.get("CHROMIUM", "/opt/pw-browsers/chromium"); b = p.chromium.launch(**({"executable_path": y} if os.path.isfile(y) else {}))
    for a in (((390, 844), "tr", True), ((667, 375), "en", True), ((844, 390), "tr", False), ((1280, 800), "en", False)):
        try: dene(b, *a)
        except Exception as e: h(False, f"{a}: yarıda kaldı: {str(e).splitlines()[0]}")
    b.close()
print("Silme denetimi:", f"{hata} HATA" if hata else "geçti"); sys.exit(1 if hata else 0)
