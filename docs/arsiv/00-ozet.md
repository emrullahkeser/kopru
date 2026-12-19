# 00 — Yönetici Özeti: KÖPRÜ

## Tek cümle
**KÖPRÜ, okuldan kopmaya başlayan öğrenciyi erken fark eden; öğretmeni, aileyi ve rehber öğretmeni aynı somut destek planında buluşturan, insan denetimli bir yapay zekâ sistemidir.**

**Kalitemizi nasıl gösteriyoruz:** Tek bir uzun vadeli sayıyla değil; çözdüğümüz her alt sorunun gerçek veriyle sınanmış ve ölçülebilir bir sonucuyla (aşağıdaki tablo). Okul terkini azaltmak uzun vadeli hedef; ama bir yarışmada "terki azalttık" diyemeyiz, ancak her alt sorunun gerçekten çözülebilir olduğunu sayıyla gösterebiliriz (ADR-026).

Nasıl: **KÖPRÜ**, okul terki riski taşıyan öğrenciyi açıklanabilir bir modelle görünür kılar. Ardından rehber öğretmenin onayladığı bir müdahale planına ve velinin kendi dilinde aldığı "tek somut adım" mesajına dönüştürür. Bütün bunları yaparken modelin hangi gruplarda yanıldığını ve bunun hangi özellikten kaynaklandığını yöneticiye açıkça gösterir.

**Nasıl çalışır (tek paragraf):** Okul elindeki veriyi CSV/Excel olarak bir kez yükler; öğretmenden ek veri girişi beklenmez. Model öğrencileri kademelendirir ve iş yükü rehberin haftalık kapasitesine göre kesilir. Sınıf öğretmeni skor görmez; "son 3 haftada 5 gün özürsüz devamsızlık, ders çıkışında 2 dakika konuşun" gibi bir gözlem ve eylem görür. Rehber YZ'nin taslağını düzenleyip onaylar. Veli şifresiz, tek kullanımlık bir bağlantıyla kendi dilinde tek bir kart açar. Öğrenci gönüllü check-in'de kimin neyi göreceğini bilir ve isterse önce yalnızca rehberle konuşur. Veli de okula engelini (mesai saati, ulaşım, dil) ve görüşme tercihini söyler. Rehber kararını model, geçerli bir ölçek ve öğretmen gözlemiyle üç kaynaktan verir. Yönetici hem modelin kime haksızlık ettiğini hem de desteğin her gruba eşit ulaşıp ulaşmadığını görür; sorun bireyde değil sistemdeyse (aynı servis güzergâhı, aynı ders) bunu da görür.

## Neden bu sorun?
- Türkiye erken okul terkinde **Avrupa'da 1.** sırada: 18-24 yaşta %17,9, AB ortalaması %9,1 [K1][K2]. 14-17 yaşta okullaşma %87,09 [K3].
- MEB tespit tarafına yatırım yapıyor: Erken Uyarı Sistemi 9. sınıfta 15 ilde 75 okulda pilot [K4].
- Kanıtlar **tespitin tek başına yetmediğini** gösteriyor: erken uyarı sistemi benimseyen bölgelerde ilk yıl yalnızca kronik devamsızlık 3,9 puan azaldı, diğer sonuçlarda etki yok [K13].
- En ucuz ve en kanıtlı kaldıraç veli. Veliye düzenli bilgi mesajı ders başarısızlığını %27 azalttı, devamı %12 artırdı [K10][K11].

## Çözdüğümüz alt sorunlar ve kalite ölçütü
| Alt sorun | Kanıt | KÖPRÜ ne yapıyor | Gerçek alanda ölçüt | Hackathonda gösterilen gerçek sayı |
|---|---|---|---|---|
| Tespit var, müdahale yok | Erken uyarı tek başına sınırlı etki [K13] | Plan + veliye tek somut adım + takip | İlk temasa kadar geçen gün, plan tamamlama oranı | Model kalite raporu, güven aralıklarıyla (UCI) |
| Veli ulaşılamıyor veya gelemiyor | Veli mesajının etkisi [K10][K11]; engeller aileden değil koşullardan [K59] | Velinin dilinde çift yönlü kanal, akşam/telefon görüşmesi | Mesaj açılma ve görüşmeye gelme oranı, gruba göre | Ölçüm planı (pilot gerekir) |
| Model veya destek bazı gruplara haksız | Eğitimde YZ yanlılığı [K19] | Model adaleti + müdahale adaleti | YPO/YNO farkı, ulaşma süresi farkı | Grup farkları bootstrap güven aralığıyla |
| Aidiyet kaybı ve zorbalık okuldan uzaklaştırıyor | Meta-analiz [K69]; PISA 2022 Türkiye [K70][K71] | Geçerli ölçek, üçgenleme, mağduriyet ölçümü, çok kaynaklı zorbalık doğrulaması | Görüşme sonrası devam değişimi | **PISA 2022 Türkiye analizi** (7.250 öğrenci; odds oranı ve %95 GA) |
| Okul şiddeti; silah çoğunlukla evden | Saldırı sonrası kronik devamsızlık artıyor [K65][K66]; profil yok, %76 silah evden [K64] | Endişe bildirimi, insan ekibin yürüttüğü tehdit değerlendirmesi, bütün velilere güvenli saklama bilgisi | Bildirimden ilk görüşmeye süre, kapanan değerlendirme oranı | Gizli Servis ve literatür sayıları (kaynaklı) |
| Öz bildirim yanıltabilir | Öz bildirimlerin yalnızca %56'sı rehber görüşmesiyle doğrulandı [K79]; tarama ilişkileri değiştiriyor [K80] | Yanıt kalitesi katmanı, rehber doğrulaması | Doğrulanma oranı, şüpheli yanıt oranı (gruplara göre) | Tespit edicinin duyarlılık/özgüllüğü; PISA Türkiye'de tarama öncesi ve sonrası fark |
| Rehberin zamanı yetmiyor | — | Kapasiteye göre triyaj, skorsuz öğretmen önerisi | Kapasite açığı, vaka başına süre | Demo içinde kapasite kartı |

## Neden bu çözüm? (karar matrisi özeti)
Altı aday yedi ölçütle puanlandı. KÖPRÜ 425/500 ile birinci, en yakın aday MESEM defteri 350. Test edilen beş ağırlık senaryosunun hepsinde KÖPRÜ önde kaldı (`02`).

**Kapsam (Tema 3 merkezli, ADR-022):**
- **Kimlik: Alt Tema 3, Adil ve Güçlü Eğitim Ekosistemi.** Ailenin Eğitime Katılımı (çift yönlü veli kanalı), Adil YZ (model adaleti + müdahale adaleti), Öğretmeni Güçlendiren YZ (triyaj, skorsuz öneri, yapısal sinyal).
- **Sorun ve uzun vadeli hedef: Alt Tema 2.** Okul Terkini Önleme; Duygusal ve Sosyal Destek (check-in, dönem anketi, kırmızı bayrak, okul güvenliği ve zorbalık).
- Dijital Okuryazarlık kapsam iddiasına alınmadı; yalnızca "düşük dijital okuryazarlığa göre tasarım" ilkesi var.

## Temel tasarım ilkeleri (güncel)
| İlke | Ne demek | Kayıt |
|---|---|---|
| İnsan karar verir | YZ yalnızca taslak yazar; onaysız hiçbir şey veliye gitmez | `04` 8, ADR-003 |
| Skor LLM'den gelmez | Yorumlanabilir lojistik regresyon; açıklama "katsayı × değer" | `04` 7 |
| Kim neyi görür? | Sayısal olasılık hiçbir ekranda yok. Öğretmen skor ve check-in görmez; veli ve öğrenci skor görmez; check-in'i yalnızca rehber görür | `04` 4.1, ADR-018 |
| Rehberin kapasitesine göre çalışır | Haftalık kota (varsayılan 8); orta düzey vakalar öğretmene öneri olarak gider; kapasite açığı raporlanır | `04` 7.1, ADR-018 |
| Güven olmadan sinyal olmaz | Check-in gönüllü, görünürlük sınırı dürüstçe yazılı, "önce yalnızca rehber" seçeneği, check-in veli mesajına girmez | `04` 4.2, ADR-018 |
| Adalet ölçülür, kaynağına inilir | YPO, YNO, ABROCA + yanlılık kaynağı teşhisi; eşik kaydırılmaz, gruba özel eşik yok | `04` 9.1, ADR-019 |
| Destek de adil olmalı | Huni gruba göre: destek kime, ne kadar hızlı ulaşıyor; en büyük kayıp adımı ve o gruptaki aile engeli | `04` 9.2, ADR-022 |
| Aile alıcı değil ortak | Veli engelini ve görüşme tercihini kendi dilinde söyler; okul akşam/telefon saati açabilir | `04` 4.4, ADR-022 |
| Bireyi suçlama, sistemi gör | Birlikte kötüleşen gruplar (servis, ders, gün) istatistiksel olarak bulunur, çoklu test düzeltmesiyle | `04` 9.3, ADR-023 |
| Üç kaynaklı karar | Model + geçerli ölçek + öğretmen gözlemi; zekâ testi ve klinik araç yok | `04` 4.5, ADR-024 |
| Tahmin değil davranış, etiket değil destek | Şiddet tahmin modeli yok; endişe bildirimi ve insan ekibin değerlendirmesi; öğrenciye yalnızca olağan rehberlik görüşmesi görünür | `04` 4.6, ADR-027 |
| Veri doğruluğu da ölçülür | Öğrencinin yanıtına kalite durumu (yönerge maddesi, düz çizgi, hız, tutarlılık); tespit edicinin doğruluk oranı raporlanır; "yalan" etiketi ve yaptırım yok | `04` 4.7, ADR-030 |
| Zorbalık çok kaynaktan doğrulanır | Öz bildirim, endişe bildirimi, öğretmen gözlemi, devamsızlık örüntüsü ve rehber görüşmesi yan yana | `04` 4.8, ADR-031 |
| Her sayı gerçek veriden | PISA 2022 Türkiye ve UCI ile analiz, güven aralıkları, kararlılık testleri | `04` 14, ADR-028 |
| Güvenlik ölçülür | 40+ vakalık YZ güvenlik değerlendirme seti, çıktıda kişisel veri taraması, alan şifreleme, hash zincirli log | `04` 10.4, ADR-025 |
| Önce güvenlik | Kırmızı bayrakta bütün YZ katmanları kapalı; veliye otomatik hiçbir şey gitmez | `04` 8.4, ADR-012 |
| İnternetsiz de çalışır | Claude → yerel model → önbellek → şablon; her çıktı aynı doğrulayıcıdan geçer | `04` 8.1, ADR-010 |
| Herkesin diliyle | Arayüz Türkçe; veli mesajı herhangi bir dilde (Türkçe, Arapça, İngilizce doğrulanmış; diğerleri deneysel, Türkçe geri çeviriyle) | `04` 8.3, ADR-014, ADR-017 |
| Veri girişi yükü yok, gereksiz veri yok | CSV/XLSX içe aktarma; kimlik numarası ve devamsızlık sebebi alınmaz | `04` 10.3, ADR-020 |
| Velinin önünde engel yok | Şifresiz tek kullanımlık bağlantı + 6 haneli kod | `04` 4.3, ADR-021 |

## Belgelerin haritası
| Belge | İçerik |
|---|---|
| [01-arastirma-raporu.md](01-arastirma-raporu.md) | 12 alanın kanıta dayalı analizi |
| [02-fikir-havuzu-ve-secim.md](02-fikir-havuzu-ve-secim.md) | 6 fikir, karar matrisi, duyarlılık analizi, seçim gerekçesi |
| [03-rakip-ve-ozgunluk.md](03-rakip-ve-ozgunluk.md) | MEB EUS, MEBİ, e-Okul, Panorama ve diğerleri; özgünlük iddiası |
| [04-muhendislik-mimarisi.md](04-muhendislik-mimarisi.md) | Mimari, veri akışı, rol menüleri, API, model, LLM katmanı, adalet, KVKK, ölçek, teknoloji yığını |
| [05-mvp-ve-canli-demo.md](05-mvp-ve-canli-demo.md) | M1-M26 çekirdek özellikler, 24 saatlik plan, kesme listesi, 5 dakikalık demo |
| [06-riskler-ve-b-plani.md](06-riskler-ve-b-plani.md) | En kritik 3 risk, fallback stratejileri ve diğer riskler tablosu |
| [07-startup-ve-buyume.md](07-startup-ve-buyume.md) | Segmentler, iş modeli, pazar yöntemi, büyüme gerekçeleri |
| [08-sorgulama-ve-juri-hazirligi.md](08-sorgulama-ve-juri-hazirligi.md) | Artı/eksi tablosu, somut durum örnekleri, kanıtların sınırları, 39 jüri sorusu |
| [09-ajan-orkestrasyonu.md](09-ajan-orkestrasyonu.md) | Personalar, akış, devir protokolü (Avenor esinli) |
| [10-hazirlik-ve-gecis-kontrolu.md](10-hazirlik-ve-gecis-kontrolu.md) | Hackathon öncesi yapılacaklar ve kodlamaya geçiş denetimi |
| [11-kesintisiz-calisma.md](11-kesintisiz-calisma.md) | Sıfırdan açılan Claude Code oturumu için başlangıç komutları, paket kuralları, kesinti önlemleri, hackathon öncesi geliştirme sırası |
| [kullanici-verileri/](kullanici-verileri/README.md) | Kullanıcının elle aktardığı bilgiler (ör. OECD sayfası) için giriş alanı; Claude doğrulayıp kaynakçaya işler |
| [kaynakca.md](kaynakca.md) | 82 kaynak ve her birinin doğrulama durumu |
| [DECISIONS.md](DECISIONS.md), [PROGRESS.md](PROGRESS.md) | Karar kayıtları ve orkestratör durumu |
| [../REQUIREMENTS.md](../REQUIREMENTS.md), [../CLAUDE.md](../CLAUDE.md) | Gereksinimler, kurulum, orkestratör kuralları |

---

## Uyum kontrol listesi

### Kesin kurallar
- [x] **1. Kapsam zorunluluğu:** Kimlik Alt Tema 3 (Ailenin Eğitime Katılımı, Adil YZ, Öğretmeni Güçlendiren YZ); sorun ve uzun vadeli hedef Alt Tema 2 (Okul Terkini Önleme, Duygusal ve Sosyal Destek). Toplam beş alan. Özgün katman: kapalı müdahale döngüsü, yanlılığın kaynağını gösteren adalet paneli, rehber kapasitesine göre triyaj ve rol bazlı bilgi izolasyonu (`02` 5-6. bölümler, `03` 2. bölüm: on sekiz katman).
- [x] **2. Gerçekçilik:** Somut kullanıcılar (öğretmen, rehber, veli, öğrenci, müdür), günlük hayattaki karşılığı (velinin telefonuna gelen mesaj, rehberin vaka listesi) ve 24 saatlik MVP planı (`05`).
- [x] **3. Delil ve kaynakça:** 82 numaralı kaynak (K1-K83, K31 bilinçli olarak çıkarıldı), her birinde doğrulama durumu. Akademik künyeler DOI veya başlık üzerinden Crossref/OpenAlex ile doğrulandı. Doğrulanamayan rakamlar etiketlendi; düzeltilen iddialar listelendi (`kaynakca.md`).
- [x] **4. Mühendislik derinliği:** Veri akışı, mimari, teknoloji gerekçeleri ve ödünleşimler, darboğazlar, ölçeklenebilirlik, güvenlik ve KVKK (`04`, `06`).

### Seçilen konu için mühendislik bölümü (5. madde)
- [x] Sistem mimarisi ve uçtan uca veri akışı (`04` 2-3. bölümler, mermaid diyagramları)
- [x] Teknoloji yığını ve "neden" (`04` 12. bölüm, `DECISIONS.md`)
- [x] Hackathon MVP kapsamı ve gelecek fazlar (`05` 1-2. bölümler)
- [x] En kritik 3 teknik risk ve B planı (`06`)

### Tema bağımsız şartlar
- [x] **Rollere göre farklı arayüz:** 5 rol, rol başına farklı sol menü (`04` 4. bölüm)
- [x] **Farklı roller aynı platformda:** yönetici (içe aktarma) → öğretmen (gözlem) → rehber (triyaj, plan, onay) → veli (yanıt) → yönetici (adalet, kapasite) iş akışı birbirine bağlı; her rol farklı bilgi görür (`04` 3. bölüm ve 4.1)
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
3. Arapça mesajlar için anadili konuşan bir gözden geçiren (Türkçe ve İngilizceyi ekip kontrol ediyor).
4. Kişi-persona eşleşmesi (`05` 3. bölüm önerisi).
5. Rehber haftalık kapasitesinin varsayılanı (öneri: 8; okul ayarlayabiliyor).
6. Ölçek yazarlarından kullanım izni (aidiyet, okula bağlılık, zorbalık ölçekleri) veya PISA maddelerinin kullanım koşulu. İzin gelene kadar altyapı hazır, puanlar sentetik.
7. PISA 2022 Türkiye analizinin hackathondan önce kimin tarafından yapılacağı (`04` 14.1; tahmini 1-2 gün).

**Gerçek alan aşamasına bırakılanlar (hackathonu engellemez):** hukukçu ve psikolojik danışman desteği (zorunlu), KVKK md. 9 aktarım yolu (ADR-016), devamsızlık sınırlarının güncel yönetmelikten doğrulanması [K54], gerçek e-Okul dışa aktarma biçiminin görülmesi, veli bağlantısının SMS ile gönderimi, okul güvenliği modülünün MEB mevzuatı ve kolluk iş birliğiyle uyarlanması.
