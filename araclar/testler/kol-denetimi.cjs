// Yokuş Yolu yalnız oyun koluyla oynanır mı: her ekranda her düğmeye gidilir, sürülür, mola verilir. node araclar/testler/kol-denetimi.cjs
const { BOY, h, tarayici, ac, gez, git, sec, bitir } = require('./kol-surucu.cjs');
(async () => {
  const b = await tarayici();
  for (const [i, boy] of BOY.entries()) for (const kabuk of [false, true]) {
    const dil = (i + kabuk) % 2 ? 'en' : 'tr', s = await ac(b, { boy, dil, kabuk, koyu: dil === 'en' }), acik = () => s.evaluate(() => (document.querySelector('.scr.on') || {}).id || ''), st = () => s.evaluate(() => state);
    await gez(s, '#lang', 'dil sorusu', { enAz: 2 }); await sec(s, `#lang [data-l=${dil}]`, 'dil seçildi'); h(await acik() === 'menu', s.ad + 'menü açıldı');
    await s.evaluate(() => { SAVE.coins = 5e5; for (let i = 1; i < 30; i++) SAVE.done[i] = 2; SAVE.cars.tagg = 1; Object.keys(TX.tr).length; SAVE.tips = { gas: 1, air: 1, fuel: 1, coin: 1, mission: 1, takla: 1, fm: 1 }; renderMenu(); });
    for (const t of ['stage', 'car', 'garage', 'bolum']) { await s.evaluate((t) => { tab = t; renderMenu(); }, t); if (t === 'bolum') await s.evaluate(() => { document.querySelectorAll('#content .bb').forEach((x, i) => { if (i > 40) x.remove(); }); }); await gez(s, '#menu', 'menü ' + t, { enAz: 8 }); await s.foto('menü ' + t); }
    await s.evaluate(() => openSettings()); await gez(s, '#setp', 'ayarlar', { enAz: 10 }); await s.foto('ayarlar');
    await sec(s, '#setErase', 'silme sorusu açıldı'); h(await acik() === 'silp' && await s.odak() === 'silNo', s.ad + 'silme sorusunda odak Vazgeç: ' + await s.odak()); await gez(s, '#silp', 'silme sorusu', { enAz: 2 }); await s.foto('silme'); await s.bas('b'); h(await acik() === 'setp' && await s.evaluate(() => SAVE.coins) === 5e5, s.ad + 'B silmeden döndü'); await s.bas('b'); h(await acik() === 'menu', s.ad + 'B ayarları kapattı');
    await s.evaluate(() => openHelp('menu')); await gez(s, '#help', 'yardım', { enAz: 2 }); await s.foto('yardım'); await s.bas('b');
    await s.evaluate(() => openFull(39)); await s.waitForTimeout(300); await gez(s, kabuk ? '#fullp' : '.wkPerde', 'Tam Sürüm', { enAz: 3 }); await s.foto('tam sürüm'); await s.bas('b'); await s.waitForTimeout(200); h(await acik() === 'menu' && !await s.evaluate(() => !!document.querySelector('.wkPerde')), s.ad + 'B Tam Sürüm ekranını kapattı');
    if (kabuk) { await s.evaluate(() => { BildirimOrtak.sor(); }); await s.waitForTimeout(300); await gez(s, '#bilOrtak', 'bildirim sorusu', { enAz: 2 }); await s.foto('bildirim'); await s.bas('b'); await s.waitForTimeout(200); h(!await s.evaluate(() => { const e = document.getElementById('bilOrtak'); return !!e && e.getClientRects().length > 0; }), s.ad + 'B bildirim sorusunu kapattı'); }
    await s.evaluate(() => { Vitrin.ac(); }); await s.waitForTimeout(300); await gez(s, '.vtPerde', 'diğer oyunlarımız', { enAz: 5 }); await s.foto('vitrin'); await s.bas('b'); await s.waitForTimeout(200); h(!await s.evaluate(() => !!document.querySelector('.vtPerde')) && await acik() === 'menu', s.ad + 'B diğer oyunları kapattı');
    // sürüş: basılı A menüden yola geçmez; gaz, fren; Start mola ve devam (basılı tutulsa da bir kez); B mola ekranını kapatır, frene basmaz
    await git(s, '#goBtn'); await s.tut('a', 1); await s.kare(12); h(await st() === 'play' && await s.evaluate(() => !input.gas), s.ad + 'Yola çık: basılı kalan A gaza basmaz'); await s.tut('rt', 1); await s.kare(3); h(await s.evaluate(() => !!input.gas), s.ad + 'RT hemen gaz verir'); await s.tut('a', 0); await s.tut('rt', 0); await s.kare(3);
    await s.cubuk(0, 1); await s.kare(40); h(await s.evaluate(() => !!input.gas && game.dist > 0), s.ad + 'sol çubuk sağa: gaz'); await s.cubuk(0, -1); await s.kare(3); h(await s.evaluate(() => !!input.brake && !input.gas), s.ad + 'sol çubuk sola: fren'); await s.cubuk(0, 0); await s.kare(3);
    await s.bas('start', 20); h(await st() === 'paused' && await s.odak() === 'pRes', s.ad + 'Start mola: ' + await st()); await gez(s, '#pause', 'mola', { enAz: 4 }); await s.foto('mola'); await s.bas('start', 20); h(await st() === 'play', s.ad + 'basılı tutulan Start bir kez devam ettirir: ' + await st());
    await s.bas('start'); await s.tut('b', 1); await s.kare(8); h(await st() === 'play' && await s.evaluate(() => !input.brake), s.ad + 'B molayı kapatır, basılı kalan B fren yapmaz'); await s.tut('b', 0); await s.kare(3); await s.bas('start');
    await s.evaluate(() => $('pHelp').click()); await s.kare(3); await s.bas('b'); h(await acik() === 'pause', s.ad + 'moladan açılan yardımda B molaya döner'); await s.bas('b');
    for (const kaz of [1, 0]) { await s.evaluate((kaz) => { SAVE.rated = 0; SAVE.rateAsks = 0; startBolum(12); game.won = kaz; game.stars = 3; game.maxDist = 300; game.reason = 'rFuel'; endRun(); }, kaz); await s.waitForTimeout(200); await gez(s, '#over', kaz ? 'bölüm bitti' : 'olmadı', { enAz: 3 }); await s.foto(kaz ? 'bitti' : 'olmadı'); }
    await s.bas('b'); h(await acik() === 'menu', s.ad + 'sonuç ekranında B menüye döner'); await s.kapat();
  }
  // kol yokken hiçbir şey değişmez
  const s = await ac(b, { kol: false }); await s.evaluate(() => { document.querySelector('#lang [data-l=tr]').click(); }); await s.kare(10); h(await s.evaluate(() => !document.querySelector('.kol-odak') && !OyunKolu.bagli()), 'kol yokken odak çerçevesi yok');
  await s.kapat(); await b.close(); bitir('kol-denetimi');
})().catch((e) => { console.log('HATA   yarıda kaldı: ' + e.message.split('\n')[0]); process.exit(1); });
