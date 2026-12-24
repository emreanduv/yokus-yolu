#!/usr/bin/env bash
# Yayın öncesi kontrol: mağazaya giden her derleme bundan geçer. Bir şey eksikse derleme DURUR.
set -u
hata=0
dal="${GITHUB_REF_NAME:-$(git rev-parse --abbrev-ref HEAD)}"
if [ "$dal" != "main" ]; then echo "::error::Mağaza derlemesi yalnız main dalından alınır (bu dal: $dal)"; hata=1; fi
kontrol() { if ! grep -q -- "$2" "$1"; then echo "::error::Eksik: $3 ($1 içinde '$2' yok)"; hata=1; else echo "✓ $3"; fi; }
kontrol www/index.html 'Bir Mr. Anduv! yapımıdır.' 'Ana ekranda imza'
kontrol www/index.html 'id="lang"' 'Açılışta dil sorusu'
kontrol www/index.html 'id="bHelp"' 'Nasıl Oynanır (ana menü)'
kontrol www/index.html 'id="pHelp"' 'Nasıl Oynanır (mola)'
kontrol www/index.html 'id="bShare"' 'Arkadaşına öner'
kontrol www/index.html 'id="setRate"' 'Puan ver (Ayarlar)'
kontrol www/index.html 'id="setFeed"' 'Bize yaz (Ayarlar)'
kontrol www/index.html 'id="setErase"' 'Verilerimi sil (Ayarlar)'
kontrol www/index.html 'function coachTick' 'Rehber (ipucu kartları)'
kontrol www/index.html 'InAppReview' 'Uygulama içi puan'
kontrol www/index.html 'navigator.wakeLock' 'Ekran uyanık (web)'
kontrol www/index.html 'PANOLAR' 'Mr. Anduv! ortak pano seti'
kontrol www/index.html "'KeyD'" 'Klavye WASD'
kontrol www/index.html 'const BOLUM_N=1923' '1923 bölüm'
kontrol www/index.html 'id="bFull"' 'Tam Sürüm (ana menü)'
kontrol www/index.html 'id="setRestore"' 'Satın alımları geri yükle (Ayarlar)'
kontrol www/index.html 'const freeLimit=' 'Ücretsiz bölüm sınırı (38 kuralı)'
kontrol package.json '@capgo/native-purchases' 'Satın alma eklentisi'
kontrol package.json '@capacitor-community/in-app-review' 'In-App Review eklentisi'
kontrol package.json '@capacitor/share' 'Paylaş eklentisi'
kontrol ios/App/App/AppDelegate.swift 'isIdleTimerDisabled = true' 'Ekran uyanık (iOS)'
kontrol android/app/src/main/java/com/anduv/yokusyolu/MainActivity.java 'FLAG_KEEP_SCREEN_ON' 'Ekran uyanık (Android)'
if [ -n "${CI:-}" ] && ! grep -q "@" www/iletisim.js; then echo "::warning::Görüş adresi boş: repo Settings → Variables → FEEDBACK_MAIL ekleyin (Bize yaz adressiz açılır)"; fi
if [ -n "${SURUM:-}" ] && [ -f store/SON-SURUM ]; then
  son=$(cat store/SON-SURUM)
  if [ "$(printf '%s\n%s\n' "$son" "$SURUM" | sort -V | head -1)" != "$son" ]; then echo "::error::Sürüm geri gidiyor: $SURUM < $son"; hata=1; else echo "✓ Sürüm $SURUM ≥ $son"; fi
fi
if python3 araclar/turkce-yazi-kontrol.py www; then :; else hata=1; fi
# Ses koruyucu (CLAUDE.md "Ses koruyucu"): arka plandan dönünce ses geri gelsin
if grep -q "muzik/mranduv-fm.js" www/index.html && [ -f www/muzik/liste.json ] && [ -f www/muzik/parca/acilis.m4a ]; then echo "✓ Mr. Anduv! FM (açılış teması + radyo)"; else echo "::error::Mr. Anduv! FM eksik (G92)"; HATA=1; hata=1; fi
if grep -q 'ses-kurtarici.js' www/index.html && grep -q 'W.sesKurtar = later' www/ses-kurtarici.js && grep -q 'SesKoruyucu.shared.baslat' ios/App/App/AppDelegate.swift && grep -q 'window.sesKurtar' android/app/src/main/java/com/anduv/yokusyolu/MainActivity.java; then echo "✓ ses koruyucu (JS + iOS + Android)"; else echo "::error::Ses koruyucu eksik (ses-kurtarici.js, AppDelegate SesKoruyucu, MainActivity onResume)"; HATA=1; hata=1; fi
# G150 (Emre, 19 Ara 2026): Ayarlar'da Müzik / Ses efektleri / Konuşmalar aç-kapa (ortak ses-ayar.js; Spotify dinleyen müziği kapatır)
if grep -q 'ses-ayar.js' www/index.html && grep -q 'window.SesAyar' www/ses-ayar.js 2>/dev/null; then echo "✓ ses ayarları: Müzik / Ses efektleri aç-kapa (G150)"; else echo "::error::Ses ayarları eksik (G150: ses-ayar.js yüklenmiyor; Ayarlar'da Müzik / Ses efektleri aç-kapa olmalı)"; HATA=1; hata=1; fi
# G152 (Emre, 21 Ara 2026): Ayarlar'da Grafik: Otomatik / Düşük / Orta / Yüksek (ortak grafik-ayar.js)
_GK="$(git rev-parse --show-toplevel 2>/dev/null || echo .)"; if grep -rqs "grafik-ayar.js" --include=*.html --exclude-dir=node_modules "$_GK" && grep -rqs "window.GrafikAyar" --include=grafik-ayar.js --exclude-dir=node_modules "$_GK"; then echo "✓ grafik ayarı: Otomatik / Düşük / Orta / Yüksek (G152)"; else echo "::error::Grafik ayarı eksik (G152: grafik-ayar.js yüklenmiyor)"; exit 1; fi
# ses koruyucu sonu
# Tanımsız isim (10 Aralık 2026; Malazgirt dersi: 8 Aralık'ta silinen bir tanım 696 bölümü açılmaz yapmıştı, node --check görmez)
if bash araclar/tanimsiz-denetimi.sh www; then echo "✓ tanımsız isim yok"; else echo "::error::Tanımsız isim var (araclar/tanimsiz-denetimi.sh)"; HATA=1; hata=1; fi
# Marka denetimi (HUKUK 6, G162; Emre, 24 Aralık 2026): başka oyun/marka adı ve "X hissi" yok. Bulgu ya da araç hatası derlemeyi durdurur.
_MD=$(mktemp 2>/dev/null || echo marka-denetimi.txt); if python3 "$(dirname "$0")/marka-denetimi.py" --liste "$(dirname "$0")/YASAK-ADLAR.txt" . >"$_MD" 2>&1; then echo "✓ marka denetimi (G162)"; else tail -25 "$_MD"; echo "::error::Başka oyun/marka adı var ya da denetim çalışmadı (araclar/marka-denetimi.py)"; exit 1; fi
[ $hata -eq 0 ] && echo "Yayın kontrolü geçti." || { echo "Yayın kontrolü BAŞARISIZ — derleme durduruldu."; exit 1; }
