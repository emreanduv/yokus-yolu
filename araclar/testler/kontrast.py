#!/usr/bin/env python3
"""Okunurluk denetimi (G154): menülerde, pencerelerde ve YOLDA her yazı, gerçekte üstünde durduğu zemine göre ölçülür. Normal yazı en az 4,5:1, büyük/kalın en az 3:1.
İki ölçüm vardır. SAYFA (gövde Denge ile ortak): düğme, sekme, kart ve pencere yazıları; gradyanda renk durakları tek tek denenir, en kötüsü sayılır; altı sahne ya da resim olan
yazıda (kilitli kart, pedal, yoldaki düğmeler) ekran görüntüsünden gerçek noktalar okunur. TUVAL (gövde Topçular ile ortak): sahneye çizilen gösterge, görev çubuğu, tabela, pano,
bayrak ve akçe yazıları; yazı rengi, harfin hemen çevresindeki (en çok 3 CSS noktası) gerçek noktalarla karşılaştırılır. Gölge ancak o çevreyi gerçekten değiştiriyorsa sayılır.
- Yokuş Yolu'nun tek görünümü var (aydınlık/koyu ayrımı yok); yine de Türkçe koşu aydınlık, İngilizce koşu koyu telefon temasıyla yapılır. 390x844, 844x390, 667x375, 1280x800.
- 10 sahnenin hepsinde, 11 araçla; görev türleri, az yakıt, bitiş bayrağı, rekor bayrağı, 1923 kapısı, takla ve bölüm yazıları.
- Her ekran ve pencere kendi seçicisiyle görünür olmalı, yalnız onun yazıları sayılır; açılmazsa çıkış 1. Kapalı (disabled) düğme sayılmaz.
- Oyunun saati ve rastgelesi sabittir. Sayılmayanlar: aracın önünden geçtiği tabela, ekranın kenarından yarım görünen yazı, dönerken yan duran akçe (yüzü dönükken ölçülür), sönmekte olan yazı.
Kullanım: python3 araclar/testler/kontrast.py   (KARE=klasör ekran görüntüsü bırakır, BOY=390x844 ve DIL=tr tek düzen ölçer)"""
import base64, collections, os, sys, threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright
WWW = os.environ.get("WWW") or os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "www")
BOYLAR = [tuple(map(int, b.split("x"))) for b in os.environ.get("BOY", "390x844 844x390 667x375 1280x800").split()]
DILLER = os.environ.get("DIL", "tr en").split()
ADRES = ""
JS = r"""(kok) => {
  const lum = (c) => { const f = (v) => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }; return .2126*f(c[0]) + .7152*f(c[1]) + .0722*f(c[2]); };
  const oranla = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); };
  const renkler = (s) => [...s.matchAll(/rgba?\(([^)]+)\)/g)].map((m) => { const p = m[1].split(/[ ,\/]+/).filter(Boolean).map(Number); return [p[0], p[1], p[2], p.length > 3 ? p[3] : 1]; });
  const kar = (u, a) => [0, 1, 2].map((i) => u[i]*u[3] + a[i]*(1-u[3]));
  const karis = (u, a, o) => [0, 1, 2].map((i) => u[i]*o + a[i]*(1-o));
  const tekil = (l) => l.filter((v, i) => l.findIndex((o) => o.join() === v.join()) === i).slice(0, 48);
  const bol = (s) => { const r = []; let d = 0, b = 0; for (let i = 0; i < s.length; i++) { if (s[i] === "(") d++; else if (s[i] === ")") d--; else if (s[i] === "," && !d) { r.push(s.slice(b, i)); b = i + 1; } } r.push(s.slice(b)); return r.map((x) => x.trim()); };
  const onb = new Map();
  // Konumlu çocukları hangi kutu tutar (CSS kapsayan kutu): 2 = absolute ve fixed (transform, filter, contain…), 1 = yalnız absolute (position), 0 = hiçbiri
  const tutanMi = (cs) => ["transform", "translate", "rotate", "scale", "perspective", "filter", "backdropFilter"].some((k) => cs[k] && cs[k] !== "none") || /transform|translate|rotate|scale|perspective|filter/.test(cs.willChange) || /paint|layout|strict|content/.test(cs.contain) || cs.contentVisibility === "auto" ? 2 : cs.position !== "static" ? 1 : 0;
  function bilgi(e) {   // öğenin kendi zemin katmanları (alttan üste), saydamlığı, resimli mi
    if (onb.has(e)) return onb.get(e);
    const cs = getComputedStyle(e), kat = [], c = renkler(cs.backgroundColor)[0]; let resim = false;
    if (c && c[3] > 0) kat.push([c]);
    for (const x of bol(cs.backgroundImage).reverse()) {
      if (/gradient/.test(x)) kat.push(renkler(x));
      else if (/^url\(/.test(x) && !/^url\("data:image\/svg/.test(x)) resim = true;   // gömülü SVG yalnız ince süs örgüsü
    }
    const b = { e, kat, kirpar: /^(HTML|BODY)$/.test(e.tagName) || cs.overflowX !== "visible" || cs.overflowY !== "visible", op: +cs.opacity, sabit: cs.position === "fixed", konum: cs.position, tutan: tutanMi(cs), resim, dolu: kat.some((k) => k.every((r) => r[3] >= .99)) };
    onb.set(e, b); return b;
  }
  const gorunur = (e) => { for (let x = e; x; x = x.parentElement) { const s = getComputedStyle(x); if (s.display === "none" || +s.opacity === 0) return false; } return getComputedStyle(e).visibility !== "hidden"; };
  // Üst öğenin zemini, yazı onun kutusundan taşıyorsa (çubuğun altındaki etiket) yazının altında değildir; kaydırılan/kırpan kutudan yazı taşamaz
  const altinda = (b, r) => { const q = b.e.getBoundingClientRect(), x = (r.left + r.right) / 2, y = (r.top + r.bottom) / 2; return b.kirpar || (x >= q.left - 1 && x <= q.right + 1 && y >= q.top - 1 && y <= q.bottom + 1) ? b : { ...b, kat: [], dolu: false, resim: false }; };
  // Öğeden köke zemin katmanları. Kaydırılan kutunun dışında kalmış yazı, kutunun durduğu yerde okunur: kutudan yukarısına kutunun yeriyle bakılır
  // Konumlu (absolute, fixed) öğe, kendisini tutmayan kutudan taşar: o kutu yazıyı ne kırpar ne de altında sayılır (yalnız gerçekten üstündeyse)
  const katmanlar = (el, r) => {
    const l = []; let q = r, ara = 0, bas = 0;   // ara: kapsayan kutusu henüz geçilmemiş öğe (1 absolute, 2 fixed), bas: onun sırası
    for (let e = el; e; e = e.parentElement) {
      let b = bilgi(e); if (ara && b.tutan >= ara) { if (ara === 2) l[bas] = { ...l[bas], sabit: false }; ara = 0; }   // transform'lu kutudaki fixed ekrana değil kutuya bağlıdır
      if (ara && b.kirpar && !/^(HTML|BODY)$/.test(e.tagName)) b = { ...b, kirpar: false };
      l.push(altinda(b, q)); if (b.kirpar) q = e.getBoundingClientRect();
      if (!ara) { ara = b.konum === "absolute" ? 1 : b.konum === "fixed" ? 2 : 0; bas = l.length - 1; }
    }
    return l;
  };
  // Ekranı kaplayan pencere perdesi açıkken yalnız pencerenin içi görünür; arkadaki ekran kendi adımında ölçülür
  const perde = [...document.querySelectorAll("body *")].filter((e) => { const r = e.getBoundingClientRect(); return r.width >= innerWidth * .95 && r.height >= innerHeight * .95 && getComputedStyle(e).position === "fixed" && bilgi(e).kat.length && gorunur(e); }).pop();
  function ciftler(zincir, y) {   // [yazı, zemin] renk çiftleri: her katmanın her rengi, üst üste
    const n = zincir.length, m = zincir.findIndex((b) => b.op < 1); let s = 0, taban = [[255, 255, 255]];
    for (let i = 0; i < n && (m < 0 || i < m); i++) if (zincir[i].dolu) s = i;
    zincir.forEach((b, i) => { if (b.sabit && i > s && (m < 0 || i <= m)) { s = i; taban = [[255, 255, 255], [0, 0, 0]]; } });   // sabit katman her şeyin üstüne gelebilir
    const git = (i, p) => {
      let z = [p]; for (const k of zincir[i].kat) z = tekil(z.flatMap((a) => k.map((u) => kar(u, a))));
      let c = i === n - 1 ? z.map((b) => [kar(y, b), b]) : z.flatMap((b) => git(i + 1, b));
      if (zincir[i].op < 1) c = c.map(([t, b]) => [karis(t, p, zincir[i].op), karis(b, p, zincir[i].op)]);
      return c;
    };
    return taban.flatMap((p) => git(s, p));
  }
  const cizimler = [...document.querySelectorAll("img, canvas, video, svg")].filter((e) => !e.parentElement.closest("svg") && gorunur(e)).map((e) => [e, e.getBoundingClientRect()]).filter(([, r]) => r.width > 40 && r.height > 40);
  function cizimUstu(el, r) {   // yazının altında (kardeş) fotoğraf/tuval/çizim var ve arada dolu zemin yok mu
    if (el.closest("svg")) return true;
    for (const [c, q] of cizimler) {
      if (el.contains(c)) continue;
      const en = Math.min(r.right, q.right) - Math.max(r.left, q.left), boy = Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top);
      if (en <= 0 || boy <= 0 || en * boy < r.width * r.height * .25) continue;
      if (!katmanlar(el, r).some((b) => b.dolu && !b.e.contains(c))) return true;
    }
    return false;
  }
  const sorun = [], piksel = [], gorulen = new Set(); let olculen = 0;
  document.querySelectorAll("[data-okz]").forEach((e) => e.removeAttribute("data-okz"));
  function olc(el, t, cs, ek = "") {
    const yazi = t.replace(/\p{Emoji_Presentation}|\p{Emoji}\uFE0F|[\s\u200d]/gu, ""); if (!yazi) return;   // renkli emoji yazı rengini kullanmaz
    const r = el.getBoundingClientRect(); if (r.width < 1 || r.height < 1 || r.right + scrollX <= 0 || !gorunur(el) || (perde && !perde.contains(el)) || (kok && !el.closest(kok))) return;
    const svg = el.closest("svg"), boya = svg ? cs.fill : cs.color, y = renkler(boya)[0];
    const px = parseFloat(cs.fontSize) * (svg && el.getScreenCTM ? el.getScreenCTM().a : 1), esik = px >= 24 || (+cs.fontWeight >= 700 && px >= 18.66) ? 3 : 4.5;
    const k = { yazi: (ek + t).slice(0, 60), esik, renk: boya, sinif: el.tagName.toLowerCase() + "." + (el.getAttribute("class") || "").slice(0, 40) };
    if (!y) { sorun.push({ ...k, oran: 0, zemin: "yazı rengi çözülemedi" }); return; }
    if (y[3] === 0) return;
    olculen++;
    const zincir = katmanlar(el, r).reverse();
    if (cizimUstu(el, r) || zincir.some((b, i) => b.resim && !zincir.slice(i + 1).some((x) => x.dolu))) {
      const op = zincir.reduce((o, b) => o * b.op, 1); el.setAttribute("data-okz", piksel.length); piksel.push({ ...k, y: [y[0], y[1], y[2], y[3] * op] }); return;
    }
    let kotu = null; for (const [a, b] of ciftler(zincir, y)) { const o = oranla(a, b); if (!kotu || o < kotu[0]) kotu = [o, b]; }
    if (kotu[0] < esik) sorun.push({ ...k, oran: +kotu[0].toFixed(2), zemin: `rgb(${kotu[1].map(Math.round)})` });
  }
  const pasif = (el) => { for (let e = el; e; e = e.parentElement) if (e.disabled) return true; return false; };
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n; (n = w.nextNode());) {
    const t = n.textContent.trim(), el = n.parentElement;
    if (!t || !el || gorulen.has(el) || /^(SCRIPT|STYLE|OPTION|TITLE|TEXTAREA)$/i.test(el.tagName) || pasif(el)) continue;
    gorulen.add(el); olc(el, t, getComputedStyle(el));
  }
  for (const el of document.querySelectorAll("input, textarea, select")) {
    if (pasif(el) || /^(checkbox|radio|range|color|file|hidden|button)$/.test(el.type)) continue;
    const v = el.tagName === "SELECT" ? el.selectedOptions[0]?.textContent.trim() : el.value;
    if (v) olc(el, v, getComputedStyle(el), "[değer] ");
    if (el.placeholder) { const ps = getComputedStyle(el, "::placeholder"); olc(el, el.placeholder, { color: ps.color, fontSize: ps.fontSize, fontWeight: ps.fontWeight }, "[ipucu] "); }
  }
  for (const el of document.querySelectorAll("body *")) for (const p of ["::before", "::after"]) {
    const cs = getComputedStyle(el, p), m = /^"(.*[\p{L}\p{N}].*)"$/u.exec(cs.content); if (m) olc(el, m[1], cs, `[${p}] `);
  }
  return { olculen, sorun, piksel };
}"""
# yazı bir kez parlak mor (hangi piksellere bastığı), bir kez saydam (altında ne var) çekilir
GIZLE = "[data-okz], [data-okz] * { color: var(--okz) !important; fill: var(--okz) !important; text-shadow: none !important; transition: none !important } :root { --okz: #f0f } #toast:not([data-okz]):not(:has([data-okz])), #coach:not(:has([data-okz])) { visibility: hidden !important }"
PIKSEL = r"""async ([cekim, kutular, liste]) => {
  const lum = (c) => { const f = (v) => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }; return .2126*f(c[0]) + .7152*f(c[1]) + .0722*f(c[2]); };
  const oku = async (k) => { const im = new Image(); im.src = "data:image/png;base64," + k; await im.decode(); const c = document.createElement("canvas"); c.width = im.width; c.height = im.height; const x = c.getContext("2d", { willReadFrequently: true }); x.drawImage(im, 0, 0); return x; };
  const sonuc = [], ac = []; for (const c of cekim) ac.push(await Promise.all(c.map(oku)));
  for (let i = 0; i < liste.length; i++) {
    if (!kutular[i]) { sonuc.push(null); continue; }
    const [n, ...q] = kutular[i], [m, d] = ac[n].map((x) => x.getImageData(...q).data), y = liste[i].y, o = [], mor = (p, j) => Math.abs(p[j] - 255) + p[j+1] + Math.abs(p[j+2] - 255);
    for (let j = 0; j < d.length; j += 4) { if (mor(d, j) - mor(m, j) < 120) continue; const b = [d[j], d[j+1], d[j+2]], a = lum([0,1,2].map((k) => y[k]*y[3] + b[k]*(1-y[3]))), z = lum(b); o.push([(Math.max(a, z) + .05) / (Math.min(a, z) + .05), b]); }
    o.sort((p, q) => p[0] - q[0]); sonuc.push(o[Math.floor(o.length * .1)]);
  }
  return sonuc;
}"""
ENKOTU = r"""
  const lin = []; for (let v = 0; v < 256; v++) { const x = v / 255; lin[v] = x <= .03928 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4 }
  const lum = (d, i) => .2126 * lin[d[i]] + .7152 * lin[d[i + 1]] + .0722 * lin[d[i + 2]];
  const oran = (a, b) => (Math.max(a, b) + .05) / (Math.min(a, b) + .05);
  const yuzde = (l, p) => l[Math.min(l.length - 1, Math.floor(l.length * p))];
  // Sütun sütun (bir harf eni) en kötü karşıtlık: her sütunda yazının en açık/en koyu %10'u × çevrenin en kötü %10'u.
  function enKotu(yazi, zemin, m, w, h, r, dilim, dolu = 200) {
    let kotu = 99, say = 0; enKotu.yer = '';
    const yakin = new Uint8Array(w * h);   // harfin 2 ile r nokta ötesi, daire (1: ölçülür, 2: harfe bitişik)
    // Harfe bitişik nokta sayılmaz: tarayıcı aynı yazıyı iki tuvalde bir nokta kaydırabilir, o zaman harfin kendi yumuşak kenarı zemin sanılır.
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (m[(y * w + x) * 4 + 3] > 40) for (let j = Math.max(0, y - r); j <= Math.min(h - 1, y + r); j++) for (let i = Math.max(0, x - r); i <= Math.min(w - 1, x + r); i++) if ((i - x) ** 2 + (j - y) ** 2 <= r * r) yakin[j * w + i] = 1;
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (m[(y * w + x) * 4 + 3] > 0) for (let j = Math.max(0, y - 1); j <= Math.min(h - 1, y + 1); j++) for (let i = Math.max(0, x - 1); i <= Math.min(w - 1, x + 1); i++) yakin[j * w + i] = 2;
    for (let x0 = 0; x0 < w; x0 += dilim) {
      const y = [], z = [], zk = [];
      for (let j = 0; j < h; j++) for (let i = x0; i < Math.min(w, x0 + dilim); i++) { const k = j * w + i, a = m[k * 4 + 3]; if (a > dolu) y.push(lum(yazi, k * 4)); else if (yakin[k] === 1) { z.push(lum(zemin, k * 4)); zk.push(k) } }
      if (y.length < 4 || z.length < 6) continue; say++;
      y.sort((a, b) => a - b);
      for (const t of [yuzde(y, .1), yuzde(y, .9)]) {
        const o = yuzde(z.map(v => oran(t, v)).sort((a, b) => a - b), .1); if (o >= kotu) continue; kotu = o;
        const v = zk.filter((k, i) => oran(t, z[i]) <= o), k = v[0];
        enKotu.yer = `+${k % w},${Math.floor(k / w)} zemin rgb(${zemin[k * 4]},${zemin[k * 4 + 1]},${zemin[k * 4 + 2]}); çevrede ${v.length}/${z.length} nokta`;   // bulguyu bulmak için: yazı kutusundaki yeri
      }
    }
    return say ? kotu : null;
  }
"""
# Sayfa betiklerinden önce çalışır: sabit tohum, elle ilerleyen saat, tuval yazılarının ölçümü.
TUVAL = "(() => {" + ENKOTU + r"""
  let tohum = 1923; Math.random = () => { tohum = (tohum + 0x6D2B79F5) >>> 0; let t = tohum; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296 };
  let T = 0; const q = []; window.requestAnimationFrame = f => { q.push(f); return q.length }; window.cancelAnimationFrame = () => {}; performance.now = () => T;
  // Ara karelerde oyun ilerler ama çizilmez (yalnız hız için); son kare tam çizilir
  window.__kare = n => { const D = window.render, bos = () => {}; for (let i = 0; i < (n || 1); i++) { if (D) window.render = i < n - 1 ? bos : D; T += 16.667; for (const f of q.splice(0)) f(T) } };
  const P = CanvasRenderingContext2D.prototype, F = P.fillText; let O = null, ust = false;
  const tuval = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c.getContext('2d', { willReadFrequently: true }) };
  P.fillText = function (s, x, y, enc) {
    const c = this, git = () => enc === undefined ? F.call(c, s, x, y) : F.call(c, s, x, y, enc); if (!O || !c.canvas.isConnected || !/[\p{L}\p{N}★✓]/u.test(String(s))) return git();
    const m = c.getTransform(), o = c.measureText(s), dpr = c.canvas.width / c.canvas.clientWidth, dik = Math.hypot(m.c, m.d), yan = Math.hypot(m.a, m.b), boy = parseFloat(c.font.match(/([\d.]+)px/)[1]) * dik, px = boy / dpr, kalin = /bold/.test(c.font) || parseInt(c.font) >= 700;
    if (c.globalAlpha < .97 || yan < dik * .8) return git();   // sönen yazı; yan duran akçe
    const r = Math.max(2, Math.round(Math.min(boy * .15, 3 * dpr))), sik = enc === undefined ? 1 : Math.min(1, enc / o.width), kose = [[-o.actualBoundingBoxLeft * sik, -o.actualBoundingBoxAscent], [o.actualBoundingBoxRight * sik, -o.actualBoundingBoxAscent], [-o.actualBoundingBoxLeft * sik, o.actualBoundingBoxDescent], [o.actualBoundingBoxRight * sik, o.actualBoundingBoxDescent]].map(([a, b]) => [m.a * (x + a) + m.c * (y + b) + m.e, m.b * (x + a) + m.d * (y + b) + m.f]);
    const A = [0, 1].map(i => Math.min(...kose.map(k => k[i]))), B = [0, 1].map(i => Math.max(...kose.map(k => k[i])));
    if (A[0] < 0 || A[1] < 0 || B[0] > c.canvas.width || B[1] > c.canvas.height) return git();   // kenardan yarım görünen yazı bütün göründüğü karede ölçülür
    const X = Math.max(0, Math.floor(A[0]) - r - 1), Y = Math.max(0, Math.floor(A[1]) - r - 1), w = Math.min(c.canvas.width, Math.ceil(B[0]) + r + 1) - X, h = Math.min(c.canvas.height, Math.ceil(B[1]) + r + 1) - Y;
    // Maske aynı tuvale, aynı yere, aynı renkle çizilip okunur, altındaki resim geri konur: ayrı tuvalde aynı harf çeyrek nokta kayar, koyu ve açık harfin kenarı farklı yumuşar; o zaman kenar noktası harf sanılır
    const alt = c.getImageData(X, Y, w, h); c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(X, Y, w, h); c.restore(); git(); const maske = c.getImageData(X, Y, w, h).data; c.putImageData(alt, X, Y);
    git();
    const g = O[O.length - 1]; if (g && g.yazi === String(s) && Math.abs(g.X - X) < 5 * dpr && Math.abs(g.Y - Y) < 5 * dpr) O.pop();   // aynı yazının altına çizilen gölge kopyası yazı değildir
    O.push({ yazi: String(s), renk: c.fillStyle, px, esik: px >= 24 || (kalin && px >= 18.66) ? 3 : 4.5, ust, akce: /^\d+$/.test(s) && c.textBaseline === 'middle', X, Y, w, h, r, dilim: Math.max(8, Math.round(boy)), maske, c });
  };
  window.__olcKare = () => {   // bir kare çizilir; yazılar, üstlerine çizilen her şey bittikten sonraki gerçek noktalarla ölçülür
    const H = drawHUD; drawHUD = (...a) => { ust = true; try { return H(...a) } finally { ust = false } };
    O = []; try { __kare(1) } finally { drawHUD = H } const l = O; O = null; if (state !== 'play') return [];
    const C = game.car, d = DPR, S = S0, ax = W * .38 + (C.x - game.cam.x) * S, ay = H * .56 - (C.y - game.cam.y) * S, en = 125 * S, by = 90 * S;
    const usten = b => !b.ust && l.some(a => a.ust && a.X < b.X + b.w && b.X < a.X + a.w && a.Y < b.Y + b.h && b.Y < a.Y + a.h);   // o an üstünden bir gösterge yazısı geçen tabela: başka karede ölçülür, sayısı yazdırılır
    return l.filter(b => b.ust || b.X / d > ax + en || (b.X + b.w) / d < ax - en || b.Y / d > ay + by || (b.Y + b.h) / d < ay - by).map(b => {
      if (usten(b)) return { yazi: b.yazi, ortulu: 1 };
      const n = b.c.getImageData(b.X, b.Y, b.w, b.h).data, o = enKotu(n, n, b.maske, b.w, b.h, b.r, b.dilim) ?? enKotu(n, n, b.maske, b.w, b.h, b.r, b.dilim, 100) ?? enKotu(n, n, b.maske, b.w, b.h, b.r, b.dilim, 60);
      return { yazi: b.yazi, renk: b.renk, px: +b.px.toFixed(1), esik: b.esik, tur: b.ust ? 'gösterge' : b.akce ? 'akçe' : 'yol', oran: o === null ? 0 : +o.toFixed(2), yer: o === null ? 'yazının tek noktası bile seçilemedi' : `${b.X},${b.Y} ${enKotu.yer}` } });
  };
})();"""


class Olcum:
    def __init__(self, dil, boy):
        self.dil, self.boy, self.sorun, self.olculemeyen, self.say = dil, boy, [], [], collections.Counter()
        self.ad = f"{dil} {boy[0]}x{boy[1]}"; self.tuvalde = collections.Counter()

    def tuval(self, pg, ekran):
        """Yol sahnesine çizilen yazılar (gösterge, tabela, pano, bayrak, akçe) bir karede ölçülür."""
        if os.environ.get("KARE"): pg.screenshot(path=os.path.join(os.environ["KARE"], "".join(c if c.isalnum() else "-" for c in f"{self.ad} {ekran}") + ".png"))
        for x in pg.evaluate("__olcKare()"):
            if x.get("ortulu"): self.olculemeyen.append((ekran, x["yazi"])); continue
            self.tuvalde[x["tur"]] += 1; self.say["tuval"] += 1
            if x["oran"] < x["esik"]: self.sorun.append((ekran, dict(yazi=x["yazi"], oran=x["oran"], esik=x["esik"], renk=x["renk"], zemin=x["yer"], sinif=f"tuval {x['tur']} {x['px']}px")))

    def olc(self, pg, ekran, en_az, sart, kok=None):
        """sart: görünür olması gereken seçici (ekran/pencere gerçekten açıldı mı). kok: yalnız bu öğenin içi sayılır. en_az: en az kaç yazı."""
        f = pg.main_frame
        pg.wait_for_timeout(120)
        if not pg.locator(sart).first.is_visible():
            self.sorun.append((ekran, dict(yazi="EKRAN AÇILMADI", oran=0, esik=1, renk="", zemin=sart, sinif=""))); return
        if os.environ.get("KARE"):
            pg.screenshot(path=os.path.join(os.environ["KARE"], "".join(c if c.isalnum() else "-" for c in f"{self.ad} {ekran}") + ".png"))
        s = f.evaluate(JS, kok); sorun = s["sorun"]
        if s["piksel"]:
            stil = f.add_style_tag(content=GIZLE); renk = lambda c: f.evaluate("c => document.documentElement.style.setProperty('--okz', c)", c)
            kalan = list(range(len(s["piksel"])))
            for zorla in (False, True):   # önce aynı kaydırma konumundakiler tek çekimi paylaşır; görünmeyen ya da tutmayan (yapışkan başlığın gölgesinde kalmış olabilir) tek tek ortaya kaydırılıp yeniden ölçülür
                cekim, kutular = [], []
                for i in kalan:
                    try:
                        e = f.query_selector(f'[data-okz="{i}"]'); k = e.bounding_box()
                        if zorla or not cekim or k["x"] < 0 or k["y"] < 0 or k["x"] + k["width"] > self.boy[0] or k["y"] + k["height"] > self.boy[1]:
                            e.evaluate("e => e.scrollIntoView({ block: 'center', inline: 'center' })"); k = e.bounding_box(); cift = []
                            for c in ("#f0f", "transparent"): renk(c); cift.append(base64.b64encode(pg.screenshot(scale="css")).decode())
                            cekim.append(cift)
                        x, y = max(0, int(k["x"])), max(0, int(k["y"])); en, by = min(self.boy[0], int(k["x"] + k["width"]) + 1) - x, min(self.boy[1], int(k["y"] + k["height"]) + 1) - y
                        kutular.append([len(cekim) - 1, x, y, en, by] if en >= 1 and by >= 1 else None)
                    except Exception: kutular.append(None)   # ölçülürken yeniden çizilen öğe
                sonuc = pg.evaluate(PIKSEL, [cekim, kutular, [s["piksel"][i] for i in kalan]])
                for i, r in zip(kalan, sonuc):
                    k = s["piksel"][i]
                    if zorla and r and r[0] < k["esik"]: sorun.append({**k, "oran": round(r[0], 2), "zemin": f"görsel rgb({','.join(map(str, r[1]))})"})
                kalan = [i for i, r in zip(kalan, sonuc) if not r or (not zorla and r[0] < s["piksel"][i]["esik"])]
                if not kalan: break
            for i in kalan: self.olculemeyen.append((ekran, s["piksel"][i]["yazi"]))
            stil.evaluate("e => { e.remove(); document.documentElement.style.removeProperty('--okz') }")
        self.say[ekran] += s["olculen"]
        if s["olculen"] < en_az: sorun.append(dict(yazi="EKRAN ÖLÇÜLEMEDİ", oran=0, esik=en_az, renk="", zemin=f"{s['olculen']} yazı", sinif=""))
        for x in sorun: self.sorun.append((ekran, x))


# Mağaza sürümünün kabuğu yerine geçen taklit: satın alma, bildirim, puan (hiçbir şey dışarı gitmez)
KABUK = """window.Capacitor = { isNativePlatform: () => true, getPlatform: () => 'ios', Plugins: { InAppReview: { requestReview: async () => {} },
  NativePurchases: { getProducts: async () => ({ products: [{ priceString: '1,99 $' }] }), restorePurchases: async () => {}, getPurchases: async () => ({ purchases: [] }), purchaseProduct: async () => ({}) },
  LocalNotifications: { addListener() {}, cancel: async () => {}, schedule: async () => {}, checkPermissions: async () => ({ display: 'denied' }), requestPermissions: async () => ({ display: 'denied' }) } } };"""
# Araç yolun m. metresine konur ve oturması beklenir; ipuçları kapalıdır
GIT = "(m) => { const g = game, C = g.car, x = START_X + m * PXM, y = g.ter.y(x) + 52; Object.assign(C, { x, y, vx: 0, vy: 0, a: 0, w: 0 }); for (const w of C.wheels) Object.assign(w, { x: x + w.ax, y: y + w.ay - 6, vx: 0, vy: 0, s: 0 }); g.cam.x = x + 60; g.cam.y = y + 40; g.crashed = 0; g.fuel = Math.max(g.fuel, .5) }"


def sayfa(o, b, kabuk=False):
    ctx = b.new_context(viewport={"width": o.boy[0], "height": o.boy[1]}, device_scale_factor=1 if o.boy[0] > 1000 else 2, locale="tr-TR" if o.dil == "tr" else "en-GB", color_scheme="light" if o.dil == "tr" else "dark")
    ctx.set_default_timeout(120000); ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith((ADRES, "data:", "blob:")) else r.abort())
    ctx.add_init_script(TUVAL + (KABUK if kabuk else "")); pg = ctx.new_page()
    pg.on("pageerror", lambda e: o.sorun.append(("sayfa hatası", dict(yazi=str(e)[:200], oran=0, esik=0, renk="", zemin="", sinif=""))))
    pg.goto(ADRES + "/index.html"); pg.wait_for_function("window.BildirimOrtak && document.fonts.status === 'loaded'"); pg.add_style_tag(content="*, *::before, *::after { transition: none !important; animation: none !important }")
    js = lambda s, n=2, ms=60: (pg.evaluate("n => { " + s + "; __kare(n) }", n), pg.wait_for_timeout(ms))
    js(""); return ctx, pg, js


ILK = "document.querySelector('#lang [data-l=%s]').click(); SAVE.tips = { gas: 1, air: 1, fuel: 1, coin: 1, mission: 1, takla: 1, fm: 1 }"


def menuler(o, b, kabuk=False):
    ctx, pg, js = sayfa(o, b, kabuk); on = "mağaza sürümü " if kabuk else ""; m = lambda ad, n, sart, kok=None: o.olc(pg, on + ad, n, sart, kok)
    m("dil sorusu", 5, "#lang", "#lang"); js(ILK % o.dil, ms=200)
    sekme = lambda ad, n: [(js(f"tab = '{t}'; renderMenu()", ms=150), m(f"{ad}: {t}", n, f".tab.on[data-t={t}]", "#menu")) for t in ("stage", "bolum", "car", "garage")]
    sekme("ilk açılış", 10)
    js("SAVE.coins = 123456; for (let i = 1; i < 500; i++) SAVE.done[i] = 1 + i % 3; SAVE.best = { kapadokya: 1950, pamukkale: 640 }; SAVE.cars.tagg = SAVE.cars.toprak = 1; SAVE.devrimRozet = 1; SAVE.upg = { devran: { engine: 5, susp: 2, tires: 0, tank: 1 } }"); sekme("ilerlemiş", 14)
    js("SAVE.sel.car = 'tagg'; bolStage = 0; tab = 'garage'; renderMenu()"); m("garaj, elektrikli", 12, ".ghead", "#menu"); js("tab = 'bolum'; bolStage = 1; renderMenu()", ms=150); m("bölümler, bitmiş sahne", 40, ".bb.fin", "#menu")
    js("toast(T('stLocked'))"); m("uyarı", 1, "#toast", "#toast"); js("$('toast').style.display = 'none'; SAVE.sel.car = 'devran'")
    js("openSettings()", ms=250); m("ayarlar", 18, "#setp", "#setp"); js("$('setErase').click()", ms=100); m("silme sorusu", 1, "#silp" if pg.locator("#silp").count() else "#setErase", "#silp" if pg.locator("#silp").count() else "#setErase"); js("$('silNo') && $('silNo').click(); $('sClose').click()")
    js("openHelp('menu')", ms=100); m("nasıl oynanır", 30, "#help", "#help"); js("$('hReset').click()"); m("uyarı, yardımda", 1, "#toast", "#toast"); js("$('toast').style.display = 'none'; $('hClose').click()")
    js("openFull(39)", ms=250); m("Tam Sürüm", 5, "#fullp" if kabuk else ".wkPerde", "#fullp" if kabuk else ".wkPerde")
    if kabuk:
        js("$('fBuy').click()", ms=200); js("$('fMsg').textContent = T('buyFail')"); m("satın alma tamamlanmadı", 6, "#fMsg", "#fullp"); js("BildirimOrtak.sor()"); m("bildirim sorusu", 4, "#bilOrtak", "#bilOrtak")
    else:
        js("WebKilit.kapat(); Vitrin.ac()", ms=250); m("diğer oyunlarımız", 12, ".vtPerde", ".vtPerde"); js("Vitrin.kapat()")
    ctx.close()


def yol(o, b):
    ctx, pg, js = sayfa(o, b, True); js(ILK % o.dil, ms=200); m = lambda ad, n, sart, kok=None: o.olc(pg, ad, n, sart, kok); git = lambda x, n=45: (pg.evaluate(GIT, x), js("", n, 0))
    ust = lambda ad: [m(f"{ad}, {k}", n, k, k) for k, n in (("#hudBtns", 1), ("#brk", 1), ("#gas", 1)) + ((("#rot", 1),) if o.boy[1] > o.boy[0] else ())]
    js("SAVE.coins = 9e5; SAVE.full = 1; for (let i = 1; i < 1923; i++) SAVE.done[i] = 1 + i % 3; SAVE.best = {}")
    sahne = pg.evaluate("STAGES.map(s => s.id)"); arac = pg.evaluate("CARS.map(c => c.id)")
    for i, s in enumerate(sahne):
        js(f"SAVE.best['{s}'] = 420; SAVE.sel = {{ stage: '{s}', car: '{arac[i]}' }}; startFree(); SAVE.sel.car = 'devran'", 30)
        for x in (15, 95, 290, 412, 1916) if o.boy != (667, 375) else (95, 412): git(x); o.tuval(pg, f"yol: {s}, {x} m")
        js("game.fuel = .15; game.t = Math.PI / 20 + Math.ceil(game.t / (Math.PI / 5)) * Math.PI / 5; game.coinsRun = 12345", 1, 0); o.tuval(pg, f"yol: {s}, yakıt az")
        js("game.fuel = .9; game.pops = []; addBonus(T('flip') + ' x2', 300); pop(T('fuelUp'), '#8fe36b')", 1, 0); o.tuval(pg, f"yol: {s}, bonus yazısı"); ust(f"yol: {s}")
    js("SAVE.cars.toprak = SAVE.cars.tagg = 1; SAVE.sel = { stage: 'karadeniz', car: 'toprak' }; startFree()", 60); o.tuval(pg, "yol: Toprak"); js("SAVE.sel.car = 'tagg'; startFree()", 60); js("game.fuel = .15; game.t = Math.PI / 20 + 2 * Math.PI", 1); o.tuval(pg, "yol: Tagg, şarj az")
    js("SAVE.sel = { stage: 'pamukkale', car: 'devran' }; startFree()", 30); git(292); n0 = o.tuvalde["yol"]   # yol kenarı panoları sırayla: her panonun yazısı kendi zemininde
    for k in range(pg.evaluate("PANOLAR.length")): js(f"game.t = {7 * k + .01}; game.fuel = 1", 1, 0); o.tuval(pg, f"pano {k}")
    if o.tuvalde["yol"] - n0 < pg.evaluate("PANOLAR.length"): o.sorun.append(("yol", dict(yazi="PANOLAR ÖLÇÜLEMEDİ", oran=0, esik=1, renk="", zemin=f"{o.tuvalde['yol'] - n0} yazı", sinif="")))
    # her görev türü: başta, biterken (bitiş bayrağı, 1923 kapısı) ve bitince
    tur = pg.evaluate("(() => { const r = {}; for (let n = 1; n <= 1923; n++) { const b = bolum(n); r[b.type + (n % 2 && b.s > 5 ? '2' : '')] = n; } return Object.values(r) })()")
    for n in tur:
        js(f"startBolum({n}); game.coinsCol = 77; game.airTot = 1.5; game.maxDist = 40", 30); o.tuval(pg, f"bölüm {n}"); fm = pg.evaluate("game.finishM")
        if fm: git(fm - 8); o.tuval(pg, f"bölüm {n}, bitişe 8 m")
        js("game.won = 1; game.winT = 0; game.stars = 3; pop(T('bolWin') + '  ★★★', '#ffe27a')", 1, 0); o.tuval(pg, f"bölüm {n}, tamam")
    js("SAVE.sel = { stage: 'pamukkale', car: 'devran' }; startFree()", 30)
    for k in ("gas", "air", "coin", "fuel", "mission", "takla", "fm"): js(f"coachHide(); SAVE.tips = {{}}; coach('{k}')", 1); m("ipucu: " + k, 3, "#coach", "#coach")
    js("coachHide(); SAVE.tips = { gas: 1, air: 1, fuel: 1, coin: 1, mission: 1, takla: 1, fm: 1 }; $('hFM').hidden = false; $('fmTk').textContent = '♫︎ ' + T('fm') + ' · Anadolu'; $('fmTk').style.opacity = 1")
    for s in ("kapadokya", "pamukkale", "agri", "van"):
        for acik in (0, 1): js(f"SAVE.sel.stage = '{s}'; startFree(); $('hFM').classList.toggle('onair', !!{acik})", 30); m(f"radyo {'açık' if acik else 'kapalı'}, {s}", 1, "#hFM", "#hudBtns")
        m(f"çalan şarkı, {s}", 1, "#fmTk", "#fmTk")
    js("$('fmTk').style.opacity = 0; toast(T('m1923'))"); m("uyarı, yolda", 1, "#toast", "#toast"); js("$('toast').style.display = 'none'; $('hPause').click()"); m("mola", 6, "#pause", "#pause"); js("$('pHelp').click()"); m("moladan yardım", 30, "#help", "#help"); js("$('hClose').click(); $('pRes').click()")
    js("game.bonus = [[T('flip'), 150], [T('air') + ' 1.5 ' + T('sec'), 40]]; game.maxDist = 812; game.reason = 'rHead'; endRun()", ms=150); m("yolculuk bitti", 10, "#over", "#over")
    for n, kaz in ((100, 1), (100, 0), (192, 1), (1923, 1)): js(f"SAVE.rated = 0; SAVE.rateAsks = 0; startBolum({n}); game.won = {kaz}; game.stars = 3; game.maxDist = 300; game.reason = 'rFuel'; endRun()", ms=150); m(f"bölüm {n} {'tamam' if kaz else 'olmadı'}", 8, "#over", "#over")
    m("puan sorusu", 4, "#rateBox", "#rateBox")
    for t in ("gösterge", "yol", "akçe"):
        if o.tuvalde[t] < 20: o.sorun.append(("yol", dict(yazi=f"TUVAL ÖLÇÜLEMEDİ: {t}", oran=0, esik=20, renk="", zemin=f"{o.tuvalde[t]} yazı", sinif="")))
    ctx.close()


def olcum_sinamasi():
    """Yazı gerçekte üstünde durduğu zeminle mi ölçülüyor: kaydırılan listenin dışında kalan yazı kartında, kutudan taşan konumlu yazı arkadaki sayfada."""
    liste = "<div style='background:#f2ecd6;height:100px'><div style='overflow:auto;height:100px'><p style='margin:300px 0 0;color:%s'>deneme</p></div></div>"
    tasan = "<div style='%s'><div style='background:#f2ecd6;overflow:auto;height:100px;%s'><p style='position:%s;top:300px;left:0;margin:0;color:%s'>deneme</p></div></div>"
    koyu, krem, kutu = "#222", "#f2ecd6", "position:relative"
    ornek = [(liste % koyu, 0), (liste % krem, 1)]
    for ust, ic, konum, tutar in (("", "", "absolute", False), (kutu, "", "absolute", False), ("", kutu, "absolute", True), ("", "transform:translateX(0)", "absolute", True),
                                  ("", "transform:translateX(0)", "fixed", True)):   # tutar: kaydırılan kutu yazıyı tutuyor mu
        ornek += [(tasan % (ust, ic, konum, koyu), 0 if tutar else 1), (tasan % (ust, ic, konum, krem), 1 if tutar else 0)]
    ornek += [(tasan % ("", kutu, "fixed", renk), 1) for renk in (koyu, krem)]   # ekrana bağlı, zeminsiz yazı her şeyin üstüne gelebilir: iki renk de bulgu
    with sync_playwright() as p:
        b = tarayici(p); pg = b.new_page(viewport={"width": 390, "height": 844}); yanlis = []
        for html, beklenen in ornek:
            pg.set_content("<body style='margin:0;background:#101418'>" + html); n = len(pg.evaluate(JS, None)["sorun"])
            if n != beklenen: yanlis.append(f"{n} bulgu, beklenen {beklenen}: {html}")
        b.close()
    for y in yanlis: print("  ", y)
    return not yanlis


def tarayici(p):
    y = os.environ.get("CHROMIUM", "/opt/pw-browsers/chromium"); return p.chromium.launch(**({"executable_path": y} if os.path.isfile(y) else {}), timeout=180000)


if __name__ == "__main__":
    if not olcum_sinamasi(): print("okunurluk: ÖLÇÜM BOZUK, yazı yanlış zeminle karşılaştırılıyor"); sys.exit(1)
    class Sessiz(SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = ThreadingHTTPServer(("127.0.0.1", 0), partial(Sessiz, directory=WWW)); threading.Thread(target=srv.serve_forever, daemon=True).start()
    ADRES = f"http://127.0.0.1:{srv.server_port}"; toplam, gorulen = 0, set()
    with sync_playwright() as p:
        b = tarayici(p)
        for o in [Olcum(d, boy) for boy in BOYLAR for d in DILLER]:
            for ad, f in (("menüler", lambda: menuler(o, b)), ("mağaza", lambda: menuler(o, b, True)), ("yol", lambda: yol(o, b))):
                try: f()
                except Exception as e: o.sorun.append((ad, dict(yazi="YARIDA KALDI: " + str(e).splitlines()[0][:200], oran=0, esik=1, renk="", zemin="", sinif="")))
            toplam += len(o.sorun); print(f"== {o.ad}: {len(o.say)} ekranda {sum(o.say.values())} yazı ölçüldü (tuvalde {dict(o.tuvalde)}), {len(o.sorun)} bulgu, {len(o.olculemeyen)} yazı başka öğenin altında", flush=True)
            for e, y in sorted(set(o.olculemeyen)): print(f"   görünmeyen: {e}: {y}")
            for ekran, x in o.sorun:
                a = (x["yazi"] if not x["sinif"].startswith("tuval") else ekran.split(",")[0], x["sinif"].split(" ")[0:2][-1], x["renk"], x["oran"] or ekran)
                if a not in gorulen: gorulen.add(a); print(f"   {ekran}: {x['oran']} < {x['esik']}  {x['sinif']}  \"{x['yazi']}\"  {x['renk']} / {x['zemin']}", flush=True)
        b.close()
    print("okunurluk:", "sorun yok" if not toplam else f"{toplam} bulgu ({len(gorulen)} ayrı)")
    sys.exit(1 if toplam else 0)
