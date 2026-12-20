# 05 — MVP, Canlı Demo ve Kesme Listesi (geçerli sürüm, ADR-032 sonrası)

> Eski özellik listesi (eski M1-M26) `docs/arsiv/05-mvp-ve-canli-demo.md` içindedir ve geçerli değildir.
> Teknik ayrıntı: `docs/04`. Gereksinim eşlemesi: `REQUIREMENTS.md`.

## 1. MVP özellikleri ve kabul ölçütleri
| No | Özellik | Rol | Kabul ölçütü |
|---|---|---|---|
| M1 | Monorepo iskeleti ve tek komutla kurulum | hepsi | `scripts/kurulum.ps1` temiz bir Windows makinede hatasız biter; `scripts/baslat.ps1` API, işçi ve web'i başlatır; `-Demo` ile GPU ve internet olmadan çalışır |
| M2 | Kimlik doğrulama ve RBAC | hepsi | Kullanıcı adı + parola (Argon2id), JWT httpOnly çerez; üç rol; nesne düzeyinde sahiplik testleri geçer; kimlik numarası alanı yok |
| M3 | Öğrenci listesi ve üstlenme | rehber | Liste `benim / bos / kilitli`; aynı anda iki üstlenme denemesinde biri 409; kilitli öğrencide rehber adı ve veri yok; bırakma çalışır |
| M4 | Rıza | öğrenci, veli | Üç rıza türü; 18 yaş altında veli rızası; rıza yoksa ses yükleme 403; geri çekme rıza türüne göre silme işini başlatır (`04` 3.4 tablosu), diğer türlerin verisine dokunmaz ve hizmeti azaltmaz; işçi her işin başında rızayı yeniden denetler |
| M5 | Kalibrasyon ve kişisel referans çizgisi | rehber | Kalibrasyon kaydı işaretlenir; `KALIBRASYON_MIN_SANIYE` altında "yetersiz"; "istisnaydı" geri bildirimli görüşme referansa girmez |
| M6 | Görüşme yükleme ve iş kuyruğu | rehber | Dosya doğrulama; AES-GCM ile şifreli disk; idempotent iş tablosu; adım ilerlemesi ekranda; ham metin `is` tablosunda, logda ve diskte yok (test); hata durumunda yeniden dene; kayıtsız görüşme için yazılı not; `SES_SAKLAMA_GUN` sonunda ses silinir |
| M7 | Ön işleme ve konuşmacı ayırma | rehber | Silero VAD bölümleri ve duraksama süreleri; konuşmacı etiketleri (gerçek veya yedek yöntem); rehber düzeltebilir; "bilinmiyor" bölümleri akustik analize girmez |
| M8 | Yazıya çevirme | rehber | Zaman damgalı Türkçe döküm ve bölüm güveni; eşik altı "manuel doğrulama önerilir"; rehber dökümü düzeltebilir |
| M9 | Acil durum kuralı | rehber | Ayrı test setinde metin üzerinden kaçırma yok; olumsuzluk/mecaz testleri; uyarı 1 sn içinde; öğrencinin kapanmamış acil vakası varken bütün LLM uç noktaları 409 ve LLM'e istek gitmediği testle kanıtlı; SLA aşımında yedek rehber yalnızca uyarıyı görür; rehbersiz öğrencinin uyarısı anında bütün etkin rehberlere düşer; döküm düzeltilince kural yeniden çalışır |
| M10 | Maskeleme ve şifreli kasa | rehber | Sentetik metinlerde ad/yer duyarlılığı ölçülür; analiz katmanı yalnızca maskeli metni görür; gerekçesiz kasa açma 422; denetim zinciri doğrulaması geçer; ses, akustik ve kasa ayrı DEK'lerle şifreli; rıza geri çekilince ilgili DEK silinir |
| M11 | Sinyaller | rehber | Akustik sapma yalnızca öğrenci bölümlerinde ve kalibrasyon hazırsa; duraksama değişimi; metin konuları; `AKUSTIK_ANALIZ=kapali` iken hat çalışmaya devam eder |
| M12 | Üç eksenli kart ve kaynak uyumsuzluğu | rehber | Eksenler ayrı; tek skor yok; "yüksek sinyal" iki farklı bağımsızlık grubu ister (ses grubu tek sayılır); uyumsuzluk notu sabit metinle ve yalnızca rehberde; zaman damgalı kanıt |
| M13 | Vaka durum makinesi ve SLA | rehber | Altı durum; gerekçeli geçiş kaydı; süre aşımı rozeti ve acilde yedek rehbere bildirim; rehber geri bildirimi (Gerekli/Gereksiz/İstisna) |
| M14 | Trend görünümü | rehber | Görüşme bazında akustik ve duraksama sapmaları ile konular zaman içinde; kalibrasyon yetersiz noktalar işaretli |
| M15 | Ölçek modülü ve yanıt kalitesi | rehber, öğrenci | Yaşa göre ölçek listesi; form olarak uygulama; madde süreleri; kalite durumu; öğrenci ölçeği nötr ekran adıyla görür; RDÖ intihar eğilimi alt boyutunda acil yolu; izinsiz ölçekte yer tutucu madde |
| M16 | Veli onay akışı | rehber, veli | Talep `onay_bekliyor`; taslak Claude → yerel → şablon, girdi yalnızca yapılandırılmış alan; yasaklı kelime denetimi; rehber onayı olmadan veli portalında görünmez; veli hazır yanıtla döner |
| M17 | Öğrenci portalı | öğrenci | Görüşme tarihleri, onaylı özet, hedefler, görüşme isteği; istek rehber ekranında görünür, rehbersiz öğrencinin isteği bütün rehberlere notsuz düşer; yanıt şemalarında sinyal/öncelik/vaka alanı yok (test) |
| M18 | Görüşme özeti taslağı | rehber | Yerel LLM → şablon; rehber düzenler ve onaylar; acil vakada çalışmaz; `uretici` kaydı |
| M19 | Doğrulama laboratuvarı ve kalite raporu | rehber | Beş ölçüm + akustik katkı karşılaştırması güven aralığıyla; her sayıda veri kaynağı ve "sentetik/oyuncu verisi" etiketi; v1→v2 yeniden puanlama yalnızca sentetik veride |
| M20 | Sistem durumu ve demo modu | rehber | Adaptör modları, GPU, model sürümleri, LLM katmanı ve kuyruk görünür; demo modu bütün akışı mock ile tamamlar |

**MVP dışı (2. aşama):** gerçek zamanlı akış (`docs/04` 3.12), çok dilli veli mesajı, yönetici (kullanıcı yönetimi) rolü, devam/not verisinin toplu içe aktarılması (MVP'de isteğe bağlı elle giriş veya seed).

## 2. Canlı demo akışı (yaklaşık 5 dakika)
| Süre | Adım | Gösterilen |
|---|---|---|
| 0:00-0:30 | Problem | Türkiye'de okul terki ve suça sürüklenen çocuk verisi [K84]; okulu tamamlamanın suçu azalttığı kanıtı [K85]; "rehberin zamanı yetmiyor, en sessiz çocuk gözden kaçıyor" |
| 0:30-1:00 | Rehber girişi | Öğrenci listesi; kilitli öğrenci (başka rehberin, adı gizli); öğrenciyi üstlenme |
| 1:00-2:00 | Görüşme yükleme | Ekip üyelerinin okuduğu sentetik görüşme; adım ilerlemesi (VAD, konuşmacı, döküm, kural, maskeleme, sinyal, kart) |
| 2:00-3:00 | Kart | Alt sinyaller, güven kapısı, "manuel doğrulama önerilir", kaynak uyumsuzluğu notunun dili, zaman damgalı kanıt ve bölümü dinleme |
| 3:00-3:30 | Acil durum | Acil senaryo yüklenir: model beklenmeden kırmızı uyarı, destek hatları, "bu vakada yapay zekâ metin üretmez" |
| 3:30-4:00 | Kasa | Maskeli döküm; gerekçe yazarak tek token açma; denetim kaydı ve zincir doğrulaması |
| 4:00-4:30 | Veli ve öğrenci | Veli talebi taslağı → rehber düzenler ve onaylar → telefonda veli portalı; öğrenci portalında yalnızca özet ve hedefler |
| 4:30-5:00 | Kalite raporu | Beş ölçüm ve akustik katkı, güven aralıklarıyla; "sentetik/oyuncu verisi" etiketi; bilinen sınırlar |

Yedek: aynı akışın ekran kaydı videosu ve `-Demo` modu (GPU veya internet sorunu olursa).

## 3. 24 saatlik plan (önceden geliştirme serbest; `docs/11` 6. bölümdeki sıra hackathondan önce yapılır)
| Saat | İş | Kontrol |
|---|---|---|
| 0-2 | Ortamın ve önceden hazırlanan paketlerin doğrulanması; demo veri ve kayıtların yüklenmesi | `baslat.ps1 -Demo` uçtan uca |
| 2-8 | Eksik kalan işlem hattı adımları, kart ekranı, acil durum akışı | **Kontrol noktası 1 (saat 8):** yükleme → kart → acil akışı gerçek adaptörlerle çalışıyor mu? Değilse kesme listesi |
| 8-16 | Veli onay akışı, öğrenci portalı, trend, ölçek, kalite raporu ekranı | **Kontrol noktası 2 (saat 16):** demo akışının bütün adımları; saat 16'dan sonra yeni özellik yok |
| 16-20 | Uçtan uca testler, güvenlik incelemesi, performans ölçümü, kalite raporunun son koşusu | |
| 20-24 | Cilalama, prova (en az 3), yedek video, jüri soruları provası | |

## 4. Kesme listesi (sırayla uygulanır)
1. Trend grafiği → tablo.
2. v1/v2 karşılaştırma ekranı → yalnızca kalite raporunda sayı.
3. Ölçek modülü → tek ölçek; kalite göstergelerinden yalnızca yönerge maddesi ve hız.
4. pyannote → rehber örneği ile eşleme → iki küme + seçim → mock.
5. Bilge-embedding → daha küçük gömme modeli → anahtar kelime sözlüğü.
6. Türkçe NER → düzenli ifade + ad listesi.
7. Görüşme özeti taslağı (M18) → şablon (bölüm listesi).
8. Veli taslağında Claude/yerel → şablon.
9. Öncelikli (acil olmayan) vakada SLA takibi → yalnızca süre aşımı rozeti. Acil uyarının yükseltilmesi kesilmez.
10. Devam/not alt sinyali → çıkarılır.
11. Kasa ekranı → API + basit pencere.
12. Gerçek adaptörlerin tamamı → demo modu (mock) ve önceden işlenmiş kayıtlar.

**Asla kesilmez:** acil durum kuralı, uyarının yedek rehbere veya rehbersiz öğrencide bütün rehberlere düşmesi ve o öğrencide LLM'in kapalı olması; veli mesajında insan onayı; maskeleme (en azından düzenli ifade + ad listesi); öğrenci ve veli şemalarında sinyal alanının olmaması; rıza denetimi; ses silme görevi; "yalan" etiketinin olmaması; kaynak uyumsuzluğunun yalnızca rehberde kalması; kalite raporunda veri kaynağı etiketleri; demo modu.
