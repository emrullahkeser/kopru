# 00 — Yönetici Özeti: KÖPRÜ

## Tek cümle
**KÖPRÜ**, okul terki riski taşıyan öğrenciyi açıklanabilir bir modelle görünür kılar. Ardından rehber öğretmenin onayladığı bir müdahale planına ve velinin kendi dilinde aldığı "tek somut adım" mesajına dönüştürür. Bütün bunları yaparken modelin hangi gruplarda yanıldığını yöneticiye açıkça gösterir.

## Neden bu sorun?
- Türkiye erken okul terkinde **Avrupa'da 1.** sırada: 18-24 yaşta %17,9, AB ortalaması %9,1 [K1][K2]. 14-17 yaşta okullaşma %87,09 [K3].
- MEB tespit tarafına yatırım yapıyor: Erken Uyarı Sistemi 9. sınıfta 15 ilde 75 okulda pilot [K4].
- Kanıtlar **tespitin tek başına yetmediğini** gösteriyor: erken uyarı sistemi benimseyen bölgelerde ilk yıl yalnızca kronik devamsızlık 3,9 puan azaldı, diğer sonuçlarda etki yok [K13].
- En ucuz ve en kanıtlı kaldıraç veli. Veliye düzenli bilgi mesajı ders başarısızlığını %27 azalttı, devamı %12 artırdı [K10][K11].

## Neden bu çözüm? (karar matrisi özeti)
Altı aday yedi ölçütle puanlandı. KÖPRÜ 425/500 ile birinci, en yakın aday MESEM defteri 350. Test edilen beş ağırlık senaryosunun hepsinde KÖPRÜ önde kaldı (`02`).

**Kapsam:**
- **Çekirdek:** Okul Terkini Önleme (Tema 2), Ailenin Eğitime Katılımı (Tema 3).
- **Entegre:** Öğretmeni Güçlendiren YZ, Adil YZ, Duygusal ve Sosyal Destek.

## Belgelerin haritası
| Belge | İçerik |
|---|---|
| [01-arastirma-raporu.md](01-arastirma-raporu.md) | 12 alanın kanıta dayalı analizi |
| [02-fikir-havuzu-ve-secim.md](02-fikir-havuzu-ve-secim.md) | 6 fikir, karar matrisi, duyarlılık analizi, seçim gerekçesi |
| [03-rakip-ve-ozgunluk.md](03-rakip-ve-ozgunluk.md) | MEB EUS, MEBİ, e-Okul, Panorama ve diğerleri; özgünlük iddiası |
| [04-muhendislik-mimarisi.md](04-muhendislik-mimarisi.md) | Mimari, veri akışı, rol menüleri, API, model, LLM katmanı, adalet, KVKK, ölçek, teknoloji yığını |
| [05-mvp-ve-canli-demo.md](05-mvp-ve-canli-demo.md) | M1-M17 çekirdek özellikler, 24 saatlik plan, kesme listesi, 5 dakikalık demo |
| [06-riskler-ve-b-plani.md](06-riskler-ve-b-plani.md) | En kritik 3 risk ve fallback stratejileri |
| [07-startup-ve-buyume.md](07-startup-ve-buyume.md) | Segmentler, iş modeli, pazar yöntemi, büyüme gerekçeleri |
| [08-sorgulama-ve-juri-hazirligi.md](08-sorgulama-ve-juri-hazirligi.md) | Artı/eksi tablosu, somut durum örnekleri, kanıtların sınırları, 29 jüri sorusu |
| [09-ajan-orkestrasyonu.md](09-ajan-orkestrasyonu.md) | Personalar, akış, devir protokolü (Avenor esinli) |
| [10-hazirlik-ve-gecis-kontrolu.md](10-hazirlik-ve-gecis-kontrolu.md) | Hackathon öncesi yapılacaklar ve kodlamaya geçiş denetimi |
| [kaynakca.md](kaynakca.md) | 52 kaynak ve her birinin doğrulama durumu |
| [DECISIONS.md](DECISIONS.md), [PROGRESS.md](PROGRESS.md) | Karar kayıtları ve orkestratör durumu |
| [../REQUIREMENTS.md](../REQUIREMENTS.md), [../CLAUDE.md](../CLAUDE.md) | Gereksinimler, kurulum, orkestratör kuralları |

---

## Uyum kontrol listesi

### Kesin kurallar
- [x] **1. Kapsam zorunluluğu:** Çekirdekte iki alan doğrudan var (Okul Terkini Önleme, Ailenin Eğitime Katılımı), üç alan entegre. Özgün katman: kapalı müdahale döngüsü ve görünür adalet (`02` 5. bölüm, `03` 2. bölüm).
- [x] **2. Gerçekçilik:** Somut kullanıcılar (öğretmen, rehber, veli, öğrenci, müdür), günlük hayattaki karşılığı (velinin telefonuna gelen mesaj, rehberin vaka listesi) ve 24 saatlik MVP planı (`05`).
- [x] **3. Delil ve kaynakça:** 55 numaralı kaynak (K1-K56, K31 bilinçli olarak çıkarıldı), her birinde doğrulama durumu. Akademik künyeler DOI veya başlık üzerinden Crossref/OpenAlex ile doğrulandı. Doğrulanamayan rakamlar etiketlendi; düzeltilen iddialar listelendi (`kaynakca.md`).
- [x] **4. Mühendislik derinliği:** Veri akışı, mimari, teknoloji gerekçeleri ve ödünleşimler, darboğazlar, ölçeklenebilirlik, güvenlik ve KVKK (`04`, `06`).

### Seçilen konu için mühendislik bölümü (5. madde)
- [x] Sistem mimarisi ve uçtan uca veri akışı (`04` 2-3. bölümler, mermaid diyagramları)
- [x] Teknoloji yığını ve "neden" (`04` 12. bölüm, `DECISIONS.md`)
- [x] Hackathon MVP kapsamı ve gelecek fazlar (`05` 1-2. bölümler)
- [x] En kritik 3 teknik risk ve B planı (`06`)

### Tema bağımsız şartlar
- [x] **Rollere göre farklı arayüz:** 5 rol, rol başına farklı sol menü (`04` 4. bölüm)
- [x] **Farklı roller aynı platformda:** öğretmen → rehber → veli → yönetici iş akışı birbirine bağlı (`04` 3. bölüm)
- [x] **Canlı demo:** 5 dakikalık senaryo, demo modu ve yedek video (`05` 5. bölüm)
- [x] **AI slop yok:** Her iddia sayı ve kaynakla destekleniyor. Varsayımlar etiketli. Abartılı dil yasağı demo-pitch personasında yazılı.
- [x] **Web tabanlı:** Next.js tarayıcı uygulaması, kurulum gerektirmiyor
- [x] **Responsive:** 375 / 768 / 1280 piksel kırılımları, mobil öncelikli veli ve öğrenci ekranları, WCAG AA (`04` 4. bölüm)

### Çalışma kıstasları
- [x] **Requirements ve devir:** `REQUIREMENTS.md` (kurulum ve gereksinimler), `requirements.txt` (sabit sürümler; `pip --dry-run` ile çözümleme test edildi), `.env.example`, `PROGRESS.md`
- [x] **Avenor mimarisi:** "Avenox" yazımının Avenor olduğu kullanıcı tarafından teyit edildi (19.12.2026). Yazma kısıtlı orkestratör + sahiplik alanlı personalar + uygula → test → incele döngüsü kuruldu (`09`).
- [x] **Ajan personaları:** orkestratör, analist, ürün-ux, frontend, backend, ai-ml, qa-test, güvenlik-etik, demo-pitch (`.claude/agents/`)

## Açık kararlar (ekip)
1. ~~Avenox dokümanı~~ → Avenor olarak teyit edildi.
2. Claude API erişimi ve bütçesi; toplu işler için `claude-haiku-5-5` kullanılıp kullanılmayacağı.
3. Arapça mesajlar için anadili konuşan bir gözden geçiren.
4. Kişi-persona eşleşmesi (`05` 3. bölüm önerisi).
