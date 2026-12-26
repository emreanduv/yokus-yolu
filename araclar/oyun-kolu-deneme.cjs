// Oyun kolu denemesi: oyun yalnız (taklit) kolla açılıştan yarışa kadar oynanır; fare ve klavye kullanılmaz.
// Kullanım: node araclar/oyun-kolu-deneme.cjs [görüntü klasörü]
const { chromium } = require('playwright'), path = require('path'), fs = require('fs');
const cikti = process.argv[2]; let hata = 0; const h = (ok, m) => { console.log((ok ? 'tamam  ' : 'HATA   ') + m); if (!ok) hata++; };
const D = { a: 0, b: 1, x: 2, y: 3, lb: 4, rb: 5, lt: 6, rt: 7, geri: 8, start: 9, yuk: 12, asa: 13, sol: 14, sag: 15 };
(async () => {
  const b = await chromium.launch(), s = await b.newPage({ viewport: { width: 1280, height: 720 } }), sh = []; s.on('pageerror', (e) => sh.push(e.message));
  await s.addInitScript(() => { const g = { connected: true, id: 'deneme', index: 0, mapping: 'standard', axes: [0, 0, 0, 0], buttons: Array.from({ length: 17 }, () => ({ pressed: false, value: 0 })) }; window.__kol = g; navigator.getGamepads = () => [g]; });
  await s.goto('file://' + path.join(__dirname, '..', 'www', 'index.html')); await s.waitForTimeout(1200);
  const tut = (t, v) => s.evaluate(([i, v]) => { __kol.buttons[i] = { pressed: !!v, value: v }; }, [D[t], v]);
  const bas = async (t, ms = 140) => { await tut(t, 1); await s.waitForTimeout(ms); await tut(t, 0); await s.waitForTimeout(170); };
  const odak = () => s.evaluate(() => { const o = document.querySelector('.kol-odak'); return o ? o.id || o.textContent.trim().slice(0, 20) : null; });
  const foto = (n) => cikti && s.screenshot({ path: path.join(cikti, n + '.png') });
  if (cikti) fs.mkdirSync(cikti, { recursive: true });
  const st = () => s.evaluate(() => state), ac = () => s.evaluate(() => (document.querySelector('.scr.on') || {}).id || null), sekme = () => s.evaluate(() => tab);
  const kadar = async (id, ...t) => { for (let i = 0; i < 16 && await odak() !== id; i++) await bas(t[i % t.length]); return await odak() === id; };
  await bas('a'); h(await ac() === 'menu', 'dil A ile seçildi'); h(await odak() === 'goBtn', 'menüde odak Devam: ' + await odak()); await foto('menu');
  for (const [id, t] of [['tStage', 'stage'], ['tCar', 'car'], ['tGar', 'garage'], ['tBol', 'bolum']]) { for (let i = 0; i < 12 && !/^t(Stage|Car|Gar|Bol)$/.test(await odak() || ''); i++) await bas('yuk'); const x = await s.evaluate((i) => document.getElementById(i).getBoundingClientRect().x - document.querySelector('.kol-odak').getBoundingClientRect().x, id), v = await kadar(id, x < 0 ? 'sol' : 'sag'); if (v) await bas('a'); await foto('sekme-' + t); h(v && await sekme() === t, `sekme ${t}: ` + await odak()); }
  for (let i = 0; i < 12 && !/^t(Stage|Car|Gar|Bol)$/.test(await odak() || ''); i++) await bas('yuk'); await kadar('tStage', 'sag', 'sol'); await bas('a'); await bas('asa'); const k0 = await odak(); await bas('a'); h(!!k0 && await odak() === k0, `sahne kartı seçildi, odak yerinde: ${k0} → ${await odak()}`);
  h(await kadar('bHelp', 'asa', 'sol'), 'yön haçıyla yardım: ' + await odak()); await bas('a'); h(await ac() === 'help', 'yardım açıldı'); await foto('yardim');
  const u = await s.evaluate(() => document.getElementById('hBody').scrollTop); await bas('asa', 900); const v = await s.evaluate(() => document.getElementById('hBody').scrollTop); h(v > u + 60, `yardım metni kolla kayıyor: ${u} → ${v}`); await bas('b'); h(await ac() === 'menu', 'B ile geri: ' + await ac());
  await kadar('bSet', 'sol'); await bas('a'); h(await ac() === 'setp', 'ayarlar açıldı'); await foto('ayar'); await bas('b'); h(await ac() === 'menu', 'B ile geri');
  h(await kadar('goBtn', 'sag'), 'Yola çık: ' + await odak()); await bas('a', 300); h(await st() === 'play', 'yarış başladı: ' + await st());
  await tut('rt', 1); await s.waitForTimeout(2500); await tut('rt', 0); const m = await s.evaluate(() => game.dist); h(m > 5, 'RT gaz: ' + Math.round(m) + ' m'); await foto('yaris');
  await tut('lt', 1); await s.waitForTimeout(150); h(await s.evaluate(() => input.brake) === 1, 'LT fren'); await tut('lt', 0);
  await bas('start'); h(await st() === 'paused' && await odak() === 'pRes', 'Start mola: ' + await odak()); await foto('mola'); await bas('b'); h(await st() === 'play', 'B ile devam');
  await bas('start'); h(await kadar('pMenu', 'sag', 'asa'), 'Menü düğmesi: ' + await odak()); await bas('a'); h(await ac() === 'menu' && await st() === 'menu', 'menüye dönüldü');
  h(!sh.length, 'sayfa hatası yok ' + sh.slice(0, 3).join(' | ')); await b.close(); console.log('oyun-kolu-deneme hata=' + hata); process.exit(hata ? 1 : 0);
})().catch((e) => { console.log('HATA   ' + e.message); process.exit(1); });
