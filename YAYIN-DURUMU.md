# Yokuş Yolu — Yayın durumu (19 Kasım 2026)

Kimlik: `com.anduv.yokusyolu` (iOS + Android) · SKU `yokus-yolu` · 1,99 $ (ücretsiz indirme + oyun içinde Tam Sürüm) (`com.anduv.yokusyolu.tamsurum`, ilk 38 bölüm açık) · Yalnız yatay
Gizlilik: https://emreanduv.github.io/yokus-yolu/gizlilik.html · Mağaza metinleri: `store/magaza-metinleri.md`, `store/appstore-metadata/`
Görseller: `store/screenshots/{tr,en}/{iphone69,ipad13,play}` (`python3 araclar/magaza-gorselleri.py`), `store/play-icon-512.png`, `store/play-feature-1024x500.png`

## Durum
- [x] Oyun 1.0.0 (6 sahne, 5 araç, garaj, 1923 m hedefi, rehber, yardım, puan, paylaş, görüş, verilerimi sil, ekran uyanık)
- [x] Capacitor iOS + Android projesi, simge ve açılış ekranı
- [x] İş akışları: `ios.yml` (TestFlight), `android.yml` (AAB), `appstore-surum.yml` (metin+görsel), `asc-bundle-id.yml`
- [x] Gizlilik sayfası yayında
- [x] Repo açıldı (emreanduv/yokus-yolu). iOS derleme tetiği: store/TETIK-IOS dosyasını değiştirip main'e gönder. Android derlemesi yalnız elle başlatılır
- [ ] Emre: repo sırları/değişkeni (ASC_KEY_P8, ANDROID_KEYSTORE_B64, ANDROID_KEYSTORE_PASSWORD, FEEDBACK_MAIL)
- [x] App Store Connect kaydı (id 6836515355), TestFlight 1.0.0 (1) beta onaylı, test grubu kuruldu
- [x] App Store 1.0.0: metin + ekran görüntüleri TR/EN, kategori Yarış, yaş 4+, fiyat 1,99 $, bölgeler (Çin hariç), inceleme bilgileri, derleme seçili (`store/TETIK-APPSTORE` → appstore-hazir.yml)
- [x] 1.0.0 (2): 1923 bölüm, 10 sahne, Tam Sürüm, FM2010 menü, Malaklı/Van kedisi; TestFlight'ta (beta inceleme gönderildi); App Store sürümüne derleme 2 seçili; uygulama fiyatı ücretsiz; Tam Sürüm IAP oluşturuldu (yerelleştirme, 1,99 $, bölgeler, inceleme görseli)
- [ ] Emre: TestFlight'ta 1.0.0 (2)'yi dene
- [x] 20 Kas 2026 08:30: App Privacy "Data Not Collected" yayınlandı; iOS 1.0.0 (3) + Tam Sürüm birlikte App Review'a gönderildi (bekleniyor)
- [x] 21 Kas 2026: **1.0.0 App Store'da yayında** (store/SON-SURUM = 1.0.0).
- [x] 21 Kas 2026 12:4x: 1.0.1 (6) (Taros 12, Serbest Sürüş ilk sekme, takla rampaları, menü yerini korur) Emre onayıyla App Review'a gönderildi (appstore-gonder.yml)
- [x] 21 Kas 2026 ~22:45: **1.0.1 App Store'da yayında** (acil inceleme). 
- [x] 21 Kas 2026 23:18: 1.0.2 (8) Emre onayıyla App Review'a gönderildi — beş yeni araç (Marat 124, Egga, Bücek 75, Kersan Jast, Anadal STK-16); çerçeve evren kitabı 4e. 1.0.1 onaylanınca App Store'a gönderilecek.
- Derleme tetikleri: `store/TETIK-IOS` (iOS derle), `store/DERLEME` (beklenen derleme no; TestFlight'a aç), `store/TETIK-APPSTORE` (metin, görsel, fiyat, IAP, derleme seçimi)
- [x] Play Console: uygulama açıldı (com.anduv.yokusyolu, "Yokuş Yolu: Hill Climb Cars"), uygulama içeriği beyanları, IARC (PEGI 3 / ESRB Everyone), mağaza girişi TR+EN, Tam Sürüm ürünü (com.anduv.yokusyolu.tamsurum, 1,99 $, etkin), dahili test "Mr. Anduv! Testçiler", kapalı test Alpha: testers-community@googlegroups.com, 178 ülke, sürüm 2 (1.0.4) (12 Ara 2026)
- [x] Play kapalı test incelemeye gönderildi (12 Ara 2026, Emre onayıyla)
- [x] Google onayı (12 Ara 2026); 13 Ara: 12+ testçi kayıtlı. Üretim başvurusu ≈ 26-28 Ara
- [x] Testers Community: 1 Starter kredisi bağlandı (12 Ara 2026, 15 testçi, 16 gün; kalan kredi 4) → 12+ testçi, 14 gün → üretim başvurusu
- [ ] Not: Android derlemesi CI'da imzasız (ANDROID_KEYSTORE_B64 sırrı yok); yerelde imzalanıp builds dalına konuyor
- [x] 27 Ara 2026 10:13: Google Play üretim erişimi başvurusu gönderildi (cevaplar store/play-uretim-erisimi.md); Google cevabı e-postayla, ~7 gün
- [ ] Onay gelince: üretim kanalına güncel sürüm (1.0.13) + vitrin URUNLER Play paket adı
- [ ] Steam (Electron) ve Meta Horizon (WebXR/Quest) paketleri

## Android yükleme anahtarı — KAYBETME
`yokusyolu-upload.jks`, alias `upload` (23 Aralık 2026'da yenilenen anahtar), şifre `SIFRE-OKU.txt` (git dışında; Google Drive "Yokuş Yolu — Yedekler" klasörüne de koy)
SHA-256: BE:DD:26:F6:B6:25:24:32:F2:28:31:CF:15:0B:50:2A:E3:A4:23:58:D0:E3:08:2A:D3:34:BB:5E:4E:12:9D:FC
