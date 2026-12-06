# Yokuş Yolu — Oyun Tasarım Belgesi (GDD)

**Version:** 1.0 · **Updated:** 2026-12-06 · [Features](#feature-index) · [Decisions](#decisions) · [Change log](#change-log)

Tek sayfa: oyun bütün olarak. Kurallar önce evrendedir (emreanduv/emreanduv-tamga-yolu `evren/`), bu belge oyuna özgü olanı tutar. Sayılar koddadır; burada yalnız özet.

## Summary
Direksiyonda Keloğlan: Kapadokya'dan Altay'a 10 sahnede 11 efsane araçla yokuş tırman, havada dengeni koru, devrilmeden bölüm görevini bitir. Serbest Sürüş ilk sekme.

| | |
|---|---|
| Genre and camera | Fizik tabanlı tepe tırmanma yarışı |
| Audience | Her yaş, gündelik oyuncu; Türkçe + İngilizce |
| Platforms and input | iOS, Android, (Steam, Quest uygun olanlarda) · Gaz/fren dokunmatik; klavye; oyun kolu |
| Session | Bölüm 1–2 dk; 1923 bölüm |
| Engine | Web + Capacitor; ayrıca `unity/` ve `unreal/` iskeleti (G115) |
| Scope | Yayında / yayına hazırlanıyor; 1,99 $ (ücretsiz indirme + oyun içinde Tam Sürüm) |
| References | Fizikli tepe tırmanma oyunları |

## Pillars
1. **Fizik dürüst.** Devrilme oyuncunun hatası, motorun değil.
2. **Her bölüm bir görev.** Mesafe, akçe, takla, uçuş, bidonsuz.
3. **Gerçek manzara.** Türkiye ve Türk yurtları sahneleri.

## Core loop
```
gaz/fren → tırman, takla → akçe → araç geliştir → sonraki bölüm
```

## Feature index

| Feature | Status | Scope | Summary | Docs |
|---|---|---|---|---|
| Serbest Sürüş | implemented | MVP | İlk sekme (G82) | — |
| 11 araç | implemented | MVP | Geliştirmeli | — |
| 10 sahne | implemented | MVP | Kapadokya → Altay | — |
| Dil sorusu ve rehber | implemented | MVP | İlk açılışta dil; ilk karşılaşmada ipucu kartı; Nasıl Oynanır (Standart 1-2, 9) | — |
| Puan, paylaş, bize yaz, verilerimi sil | implemented | MVP | Test geri bildirim standardı (Standart 3-6) | — |
| Ses koruyucu, ekran uyanık, kayıt eşitleme, bildirim | implemented | MVP | Ortak çekirdek dosyalar (G75, G84, G90, G109) | — |
| Oyun hissi (his.js) | idea | later | Yumuşak sarsıntı, vuruş duraklaması (G117) | — |

## Decisions

| ID | Date | Decision | Alternatives considered | Why | Affects |
|---|---|---|---|---|---|
| D-001 | 2026-12-06 | Fiyat: ücretsiz indirme + ilk bölüm sonunda oyun içinde tek seferlik Tam Sürüm 1,99 $ | Peşin ücret; reklam | Önce dene, sonra al; reklamsız kalır (Emre, 17 ve 30 Kas 2026) | Tam Sürüm, mağaza |
| D-002 | 2026-12-06 | Mr. Anduv! evreninde yaşar: Türk / Türk-İslam kaynağı, ortak karakterler, 1923 ve imza | Bağımsız tema | Her ürün ötekinin kapısı (EVREN.md) | İçerik, metin, çizim |
| D-003 | 2026-12-06 | Önce evren ve kurallarımız, sonra yardımcılar (ChatGPT, Gemini, gamedev tarifleri) | — | HUKUK.md 15. madde | Bütün işler |

## Open questions
- **Risks:** Test geri bildirimi gelince bu belgede ilgili satır güncellenir.

## Change log
**1.0 (2026-12-06):** ilk tek sayfalık belge, mağaza metni ve koddan (gamedev game-docs, G118).
