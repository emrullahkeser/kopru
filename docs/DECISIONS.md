# DECISIONS — Mimari Karar Kayıtları (ADR)

> Biçim: Bağlam → Karar → Alternatifler → Sonuçlar. Bir kararı değiştirmek için eskisini silme; yeni bir ADR ekle ve eskisini "yerini aldı: ADR-x" olarak işaretle.

## ADR-001: Konu seçimi, KÖPRÜ
- **Bağlam:** İki temada 12 alan var. Puanlamada özgünlük, hakimiyet, sorgulama ve büyüme öne çıkıyor; süre 24 saat.
- **Karar:** Okul Terkini Önleme ve Ailenin Eğitime Katılımı çekirdekte, üç alan entegre (`docs/02`).
- **Alternatifler:** Sokratik öğretmen (345), öğrenme güçlüğü taraması (325), mentor (330), MESEM (350), dijital okuryazarlık (285). KÖPRÜ'nün puanı 425/500.
- **Sonuçlar:** Etiketleme riski var. Bunu adalet paneli, insan onayı ve skorun veli/öğrenciden gizlenmesiyle yönetiyoruz.

## ADR-002: Risk modeli lojistik regresyon, LLM değil
- **Bağlam:** Çocuk hakkında verilen bir karar söz konusu. Öğretmen "neden?" diye sormalı ve cevap alabilmeli.
- **Karar:** L2 düzenlemeli ve kalibre edilmiş lojistik regresyon; açıklama "katsayı × değer"den.
- **Alternatifler:** Gradient boosting + SHAP (daha yüksek AUC olasılığı ama açıklama yaklaşık); LLM ile skor (tekrarlanabilir değil, denetlenemez).
- **Sonuçlar:** Doğrulukta küçük bir kayıp olabilir. UCI #697 üzerinde LR/GBM karşılaştırmasıyla ölçülecek.

## ADR-003: LLM yalnızca dil işi yapar ve insan onayından geçer
- **Bağlam:** Bastani ve arkadaşlarının (2025) bulgusu korkuluksuz YZ'nin zararını gösteriyor. EEF denemesi taslak + insan modelinin zaman kazandırdığını gösteriyor.
- **Karar:** LLM plan taslağı, veli mesajı ve çeviri üretir. Yayın öncesinde rehber onayı zorunlu.
- **Sonuçlar:** Rehberin onay kuyruğu oluşur. Tek tıkla onay ve şablonla hızlı yol bunu hafifletir.

## ADR-004: LLM sağlayıcısı Claude API, model `claude-opus-5-5`
- **Bağlam:** Türkçe ve Arapça metin kalitesi, şemaya uygun çıktı ve demo güvenilirliği gerekiyor.
- **Karar:** Python `anthropic` SDK'sı, structured outputs, streaming, prompt caching, `stop_reason` kontrolü ve şablon fallback'i.
- **Alternatifler:** Toplu işler için `claude-haiku-5-5` (ekip kararına bırakıldı); kamu müşterileri için yerel açık model (gelecek faz, LLM geçidi soyutlandı).
- **Sonuçlar:** Veri yurt dışına çıkıyor; takma adlı özet ile azaltılıyor. Mesaj başına yaklaşık 0,012 $.

## ADR-005: Next.js + FastAPI, OpenAPI'den tipli istemci
- **Bağlam:** Rol bazlı layout gerekiyor ve ML ekosistemi Python'da.
- **Karar:** Next.js App Router route grupları + FastAPI; `openapi-typescript` ile tipli istemci.
- **Alternatifler:** Tek dilde Next.js API routes (ML zayıf); Vite SPA (rol layout'ları elle kurulur).
- **Sonuçlar:** İki dil var; sözleşme kayması derleme zamanında yakalanıyor.

## ADR-006: Veritabanı PostgreSQL, fallback SQLite
- **Karar:** SQLModel; MVP'de `create_all`; Docker yoksa SQLite.
- **Sonuçlar:** Göç (migration) geçmişi yok; hackathon sonrasında Alembic eklenecek.

## ADR-007: Sentetik veri ve UCI #697 doğrulaması
- **Bağlam:** KVKK ve reşit olmayanların verisi. Gerçek veri kullanılamaz.
- **Karar:** Parametrik ve belgelenmiş sentetik üreteç; gruplar arasında bilinçli dengesizlik. Hattın doğrulaması UCI #697 üzerinde yapılır.
- **Sonuçlar:** Doğruluk iddiası yok. Sunumda açıkça "hat ve iş akışı gösterimi" diye çerçeveleniyor.

## ADR-008: Ajan orkestrasyonu, Avenor esinli Claude Code alt ajanları
- **Bağlam:** "Avenox mimarisi" belirsiz. Ekip makine değiştirebilir.
- **Karar:** Yazma kısıtlı bir orkestratör (jockey) ve sahiplik alanlı uygulayıcı personalar; faz döngüsü uygula → test → incele → düzelt; durum `PROGRESS.md` dosyasında.
- **Sonuçlar:** ~~Avenox dokümanı gelince uyarlanacak.~~ **Güncelleme (19.12.2026):** Kullanıcı "Avenox"un Avenor için yazım hatası olduğunu teyit etti; karar kesinleşti.

## ADR-009: Dil desteği üç düzeyli; kolay okunur Türkçe varsayılan
- **Durum:** Dil listesi kısmı ADR-014 ile değişti (yerini aldı: ADR-014). Geri çeviri ve düzey yaklaşımı geçerli.
- **Bağlam:** İlk taslakta yalnızca Türkçe ve Arapça vardı. Kullanıcı "neden yalnızca Arapça?" diye sordu. Asıl kısıt kod değil doğrulama: rehber okuyamadığı dildeki metni onaylıyor.
- **Karar:** Doğrulanmış (kolay okunur Türkçe, Arapça), deneysel (Farsça/Dari, Kurmancî, İngilizce) ve yapılandırmayla eklenebilir diller. Türkçe dışındaki her mesajda aynı yanıtta Türkçe geri çeviri. Şablon fallback'i yalnızca doğrulanmış dillerde; deneysel dilde fallback Türkçe.
- **Alternatifler:** Yalnızca TR + AR (eşitlik iddiası dar kalır); her dili doğrulanmış saymak (dürüst değil, riskli).
- **Sonuçlar:** Geri çeviri kusursuz bir güvence değil; sunumda söyleniyor. Deneysel diller kesme listesinde 2. sırada (`docs/05`).

## ADR-010: Her şey tek dizüstünde; LLM zinciri Claude → yerel model → önbellek → şablon
- **Bağlam:** Hackathon ağı güvenilmez. Ekibin dizüstünde RTX 5070 Ti Laptop (12 GB VRAM) ve 32 GB RAM var. Kullanıcı internet kesilirse tedbirli olunmasını istedi.
- **Karar:** Uygulama Docker Compose ile dizüstünde; Ollama dizüstünde doğrudan (GPU). Claude API birincil, yerel açık model (Qwen3-14B veya Gemma 3 12B; 10 vakalık setle ölçülerek seçilecek) ikinci katman. Devre kesici: Claude 2 kez art arda başarısızsa 5 dakika atlanır. Her katmanın çıktısı aynı doğrulayıcıdan ve insan onayından geçer. Sunumda "yerel sunucu, aynı konteynerler" denir; bulut izlenimi verilmez.
- **Alternatifler:** Bulut barındırma (soğuk başlangıç ve ağ riski); yalnızca yerel model (Türkçe/Arapça kalitesi düşük); yalnızca şablon yedeği (internet kesilince "YZ" kısmı tamamen kaybolur).
- **Sonuçlar:** ~9 GB model dosyası hackathon öncesinde indirilmeli (`docs/10`). GPU belleği demoda başka işlerle paylaşılıyor. Kamu için "veri okulda kalır" yapılandırması hazır hale geliyor.

## ADR-011: Ağ güvenliği; LAN'a tek kapı
- **Bağlam:** Veli ekranı gerçek telefonda gösterilecek; bunun için dizüstü ağa açılmalı. Ollama'nın API'sinde kimlik doğrulaması yok.
- **Karar:** Yalnızca Next.js (:3000) LAN'a açık; API istekleri Next.js üzerinden FastAPI'ye (127.0.0.1:8000) yönlendirilir. PostgreSQL ve Ollama yalnızca 127.0.0.1. Telefon ekibin kendi hotspot'una bağlanır. Güvenlik duvarında tek gelen kural. Ollama ≥ 0.17.1. Ayrı, harcama limitli ve sonradan iptal edilecek API anahtarı. BitLocker.
- **Alternatifler:** Bütün servisleri 0.0.0.0'a açmak (basit ama tehlikeli); telefonu kullanmamak (demo etkisi düşer).
- **Sonuçlar:** Next.js'te `/api` yeniden yazma kuralı gerekiyor. Docker içinden host'taki Ollama'ya erişim önceden test edilmeli; olmazsa backend dizüstünde doğrudan çalışır.

## ADR-012: Kırmızı bayrak protokolü; o vakada YZ kapalı
- **Bağlam:** Check-in'de kendine zarar, istismar veya şiddet işareti çıkabilir. Böyle bir durumda veliye otomatik mesaj çocuğu riske atabilir; LLM'in bu metni işlemesi de uygun değil.
- **Karar:** Kural tabanlı, geniş tutulmuş bir ifade listesi. Eşleşmede vaka `acil` ve `llm_kapali` olarak açılır; plan/mesaj uç noktaları 409 döner; metin hiçbir LLM katmanına gitmez; rehbere koruma süreci kontrol listesi, öğrenciye 112 ve ALO 183 bilgisi gösterilir. Kesme listesine girmez.
- **Alternatifler:** LLM ile sınıflandırma (deterministik değil, veri LLM'e gider); hiç ele almamak (etik açık).
- **Sonuçlar:** Yanlış alarm olacak; bu bilinçli tercih. **Güncelleme (19.12.2026, kullanıcı kararı):** Hackathon aşamasında dış uzman yok; ifade listesi ve kontrol listesi ekip içi kısa bir denetimle (guvenlik-etik) Türk hukuku ve KVKK'ya uygunluk açısından gözden geçiriliyor. **Gerçek alan uygulamasında hukukçu ve psikolojik danışman desteği zorunlu; bundan vazgeçilmiyor.**

## ADR-013: Özgün ekler MVP'ye alındı (M11-M15)
- **Bağlam:** Kullanıcı özgün değerlerin genişletilmesini istedi.
- **Karar:** Okul dışı kaynak haritası (M11), öğrencinin sesi (M12), kör nokta uyarısı (M13), kırmızı bayrak (M14), yerel model katmanı (M15) MVP'ye; "ne işe yaradı?" takibi ve sesli mesaj esnek ek.
- **Sonuçlar:** 24 saatlik yük arttı; kesme listesi yeniden sıralandı, saat 16 dondurma kuralı aynen geçerli.

## ADR-014: Dil desteği açık uçlu (ADR-009'un dil listesinin yerini aldı)
- **Bağlam:** Kullanıcı, Türkiye'de pek çok farklı dili konuşan yabancı yaşadığını ve dilin üç-beş taneyle sınırlanmaması gerektiğini belirtti. İkamet izinli yabancıların en kalabalık uyrukları arasında Türkmenistan, Özbekistan, Rusya, Azerbaycan, Fas, İran, Afganistan ve Ukrayna var.
- **Karar:** Veli dilini ISO 639 listesinden serbestçe seçer. Doğrulanmış diller (MVP: Türkçe, Arapça; ADR-017 ile İngilizce eklendi) bütün katmanlarda çalışır. Diğer her dil deneysel: yalnızca Claude üretir, Türkçe geri çeviri ve "deneysel" etiketi zorunlu; Claude yoksa kolay okunur Türkçeye dönülür ve rehber uyarılır. Yerel model deneysel dillerde kullanılmaz. Okul dil kapatabilir. Arayüz dili: ADR-017 (yalnızca Türkçe).
- **Alternatifler:** Sabit 3-5 dil (Türkiye'deki dil çeşitliliğini dışarıda bırakır); her dili doğrulanmış saymak (dürüst değil).
- **Sonuçlar:** Az kaynaklı dillerde kalite riski; etiket ve geri çeviriyle yönetiliyor. Gelecek faz: topluluk doğrulamasıyla dilleri doğrulanmış düzeye taşımak.

## ADR-015: Yerel model dosyaları şimdilik indirilmiyor
- **Bağlam:** Kullanıcı model dosyalarının (~9 GB) şimdilik indirilmemesini, gerekirse konuşulmasını istedi (19.12.2026).
- **Karar:** M15 (yerel model katmanı) mimaride ve planda kalıyor; indirme ve ölçüm ertelendi. İndirilmezse zincir `claude,onbellek,sablon` olarak çalışır ve M15 kesme listesindeki sırasıyla düşer.
- **Sonuçlar:** "İnternet kesilince yerel model" demo anı bu karara bağlı. Kodlamaya geçiş denetiminde (`docs/10` B) orkestratör bu maddeyi yeniden sorar.

## ADR-016: KVKK yurt dışına aktarım yaklaşımı
- **Bağlam:** Takma adlı veri hâlâ kişisel veri; Claude API'ye gönderim gerçek kullanımda yurt dışına aktarım. KVKK md. 9, 7499 sayılı Kanunla 1 Haziran 2024'ten itibaren değişti.
- **Karar:** Hackathonda yalnızca sentetik veri. Gerçek kullanımda ya standart sözleşme + 5 iş günü içinde bildirim, ya da yalnızca yerel katman. Kamu için varsayılan öneri yalnızca yerel katman.
- **Sonuçlar:** Sunumda "veri yurt dışına çıkıyor mu?" sorusunun cevabı net. Hukukçu görüşü gerçek kullanımdan önce alınacak.

## ADR-017: İngilizce doğrulanmış dil; arayüz Türkçe (ADR-014'ü tamamlar)
- **Bağlam:** Kullanıcı İngilizcenin eklenmesini ve arayüzün Türkçe kalmasını, dilin yalnızca bir seçenek olmasını istedi.
- **Karar:** Doğrulanmış diller: Türkçe, Arapça, İngilizce (İngilizceyi ekip kendisi kontrol edebiliyor). Bütün menü ve düğmeler Türkçe. Dil seçimi yalnızca veli mesajının dilini belirler; mesaj kartı ve hazır yanıt düğmeleri mesajın parçası sayılıp velinin dilinde gelir.
- **Sonuçlar:** Arayüz çevirisi (i18n) MVP'de yok; mesaj kartı dışında Türkçe okuyamayan veli için ikonlu, az metinli tek ekran tasarımı gerekiyor (urun-ux).

## ADR-018: Rol bazlı bilgi izolasyonu, kapasite odaklı triyaj ve check-in güven sözleşmesi
- **Bağlam (19.12.2026, kullanıcının getirdiği eleştiri):** (1) Öğrenci check-in'inin veliye iletileceğinden korkarsa dürüst cevap vermez. (2) 400 öğrencili okulda sıralı bir alarm listesi rehberi boğar; sistem bırakılır. (3) Öğretmenin öğrenciyi "riskli" diye görmesi beklentisini düşürebilir [K56].
- **Karar:**
  - Sınıf öğretmeni skor, seviye, kademe ve check-in görmez; somut gözlem ve şablon öneri görür. Sayısal olasılık hiçbir rolde gösterilmez. Rol başına ayrı yanıt şeması (`docs/04` 4.1).
  - Triyaj kademeleri: acil (kota dışı), rehber vakası (haftalık kapasite, varsayılan 8, okul ayarlar), öğretmen takibi (2 hafta iyileşme yoksa yükselir), bekleyen (görünür), izleme. Sıralamada grup bilgisi yok. Rehber gerekçeyle kademe değiştirir (`docs/04` 7.1).
  - Check-in gönüllü; başında dürüst görünürlük sınırı (hayati tehlike istisnası açıkça); "önce yalnızca rehber" seçeneği; check-in verisi veli mesajı istemine hiç girmez (`docs/04` 4.2).
- **Değerlendirilen ve reddedilen:** Öğretmene skoru "yalnızca bilgi" olarak göstermek (etiket etkisi sürer); kota yerine yalnızca sıralı liste (yük sınırlanmaz); "rehber velinize asla haber vermez" sözü (verilemez; kırmızı bayrak ve koruma yükümlülüğüyle çelişir).
- **Sonuçlar:** M3, M4, M8 yeniden tanımlandı. Kota dışında kalan yüksek düzeyli öğrenci bekleyebilir; bu "bekleyen" listesi ve kapasite açığı raporuyla görünür tutuluyor.

## ADR-019: Adalet panelinde eşik kaydırıcısı yerine yanlılık kaynağı teşhisi
- **Bağlam:** İlk taslakta yöneticiye eşik kaydırıcısı verilmişti. Fazla alarm görülen bir grup için eşiği yükseltmek o gruptaki riskli öğrencileri kaçırır (YNO artar); gruba özel eşik grup bilgisini karar anında kullanır ve eşitlik mevzuatıyla çelişir [K55].
- **Karar:** Yöneticinin değiştirebileceği eşik yok. Panel grup bazında YPO, YNO, ABROCA ve **farkı en çok açıklayan özelliği** gösterir; öneri sunar (özelliği yeniden tanımlama, yeniden eğitim, eğitimde yeniden ağırlıklandırma); etkin model (v1) ile aday modeli (v2) yan yana koyar. "Ne olur?" simülasyonu salt okunur. Sentetik veride göç geçmişli öğrencilerde Türkçe notu üzerinden bilinçli ve belgelenmiş bir yanlılık mekanizması kurulur.
- **Sonuçlar:** M9 yeniden tanımlandı; demo 3:05-4:05 "eşiği kaydırmadık, kaynağı düzelttik" anlatısına geçti. Kesme listesindeki "eşik kaydırıcısı" maddesi kaldırıldı. Demodaki oranlar gerçek okullar için iddia değildir.

## ADR-020: CSV/XLSX toplu içe aktarma MVP'de; özürlü ve özürsüz devamsızlık ayrı
- **Bağlam:** Öğretmenden ek veri girişi beklenirse sistem kullanılmaz. e-Okul'un kamuya açık bir API'si bulunamadı ve dışa aktarma biçimi doğrulanamadı. Özürlü devamsızlığı (hastalık, rapor) terk riski saymak damgalayıcı; sebebi sağlık verisi.
- **Karar:** Yönetici CSV/XLSX yükler; KÖPRÜ şablonu + sütun eşleme; önizleme, hatalı satır raporu, kimlik numarası sütunu reddi, geri alma; güvenlik önlemleri `docs/04` 10.3. Özürsüz devamsızlık terk modelinin ana sinyali; özürlü devamsızlık modele girmez, rehbere "telafi ihtiyacı" olarak gider; sebep alınmaz. Yönetmelik sınırları ayar [K54].
- **Sonuçlar:** M16 eklendi; `python-multipart` ve `openpyxl` bağımlılıkları eklendi. Demoda "e-Okul dosyası" iddiası kurulmaz.

## ADR-021: Veliye şifresiz giriş: tek kullanımlık bağlantı + 6 haneli kod
- **Bağlam:** Veliden kayıt olup şifre oluşturması beklenirse kanal işlemez. Önerilen "çocuğun doğum yılı" ikinci faktör olarak tahmin edilebilir (9. sınıfta birkaç olasılık).
- **Karar:** Rehber tek kullanımlık bağlantı (demoda QR) ve ayrı kanaldan verilen 6 haneli kod üretir. Jeton 32 bayt, yalnızca SHA-256 özeti saklanır, 72 saat, tek kullanım; 5 yanlış denemede kilit; oran sınırı; URL'de kişisel veri yok; her mesajda oltalama uyarısı. Giriş sonrası velinin dilinde tek kart; "sesli dinle" esnek ek.
- **Sonuçlar:** M17 eklendi. Gerçek kullanımda bağlantı SMS ile gider (gelecek faz). M17 kesilebilir ama yarım uygulanamaz.

## ADR-022: Kimlik Tema 3 merkezli; müdahale adaleti ve ailenin sesi
- **Bağlam (19.12.2026, 5. tur, kullanıcı kararı):** Anlatım "okul terkini önleme aracı" gibi duruyordu; ekip Tema 3'e yoğunlaşmak ve özgün değer katmak istedi.
- **Karar:** Ürünün kimliği: okul, aile ve öğretmen arasındaki kopukluğu kapatan, adaleti ölçen bir eğitim ekosistemi. Okul terki kuzey yıldızı metrik ve kanıt zemini. Eklenenler: **müdahale adaleti** (huni gruba göre, en büyük kayıp adımı, ulaşma süresi; `04` 9.2, M18) ve **ailenin sesi** (velinin dilinde engel ve görüşme tercihi, akşam/telefon görüşme saatleri; `04` 4.4, M19).
- **Değerlendirilen ve reddedilen:** Dijital Okuryazarlık alanını kapsam iddiasına eklemek (araştırmada Türkiye'deki ölçüsü belirsiz bulundu; zorlama görünür).
- **Sonuçlar:** Demo ve sunum anlatısı "kopukluk" üzerine kuruldu. Veli engelleri kişisel veri: yalnızca rehber görür, yönetici en az 5 kişilik toplu sayıları görür. Velinin serbest notu LLM'e otomatik gitmez, kırmızı bayrak denetiminden geçer.

## ADR-023: Yapısal sinyal: binom testi + Benjamini-Hochberg
- **Bağlam:** Sistem kaynaklı sorunlar (servis, ders, gün) bireysel risk gibi görünür ve çocuğu haksız yere işaretler.
- **Karar:** Operasyonel gruplamalarda (sınıf, ders, servis güzergâhı, gün) kötüleşen öğrenci oranı okul taban oranıyla tek yönlü binom testiyle karşılaştırılır; çoklu test için Benjamini-Hochberg (yanlış keşif oranı %10); en az 5 kişilik grup, en az 4 etkilenen. Hassas grup değişkenleri burada kullanılmaz. Bireysel risk düzeyi değişmez, bağlam notu eklenir (`04` 9.3, M20).
- **Değerlendirilen ve reddedilen:** Kümeleme (k-means vb.): sonuçları açıklamak ve yanlış alarmı denetlemek zor. Düzeltmesiz p-değeri: onlarca grupta yanlış alarm kaçınılmaz.
- **Sonuçlar:** Günlük devamsızlık kaydı (`devamsizlik_kaydi`) ve isteğe bağlı servis güzergâhı veri modeline girdi; içe aktarma şablonu buna göre genişledi. `scipy` ve `statsmodels` bağımlılığı.

## ADR-024: Zekâ testi yerine geçerli ölçek katmanı ve üçgenleme
- **Bağlam:** Kullanıcı, kararı yalnızca YZ ve insanın ikilisine bırakmamak için zekâ testi gibi bilimsel ölçümlerin sisteme eklenip referans aralıkları oluşturulmasını önerdi. Amaç (bağımsız, bilimsel bir dayanak) doğru; araç seçimi değerlendirildi.
- **Karar:** Zekâ testi ve klinik tarama araçları **kullanılmaz**. Yerine Türkçe uyarlaması yapılmış, geçerlik ve güvenirliği yayımlanmış **okula aidiyet** [K57][K58] ve **okula bağlılık** [K61] ölçekleri dönemde bir, gönüllü olarak uygulanır. Puanlama kural tabanlıdır; referans aralığı yayımlanmış norm veya okul dağılımıdır (hangisi olduğu yazılır). Ölçek modele girdi değildir; rehber ekranında model, ölçek ve öğretmen gözlemi yan yana durur ve uyum durumu gösterilir (`04` 4.5, M21).
- **Zekâ testinin reddedilme gerekçeleri:**
  1. Eyleme dönük değil: değişmeyen bir özelliği ölçer; okul terkini belirleyen değiştirilebilir etkenler (devam, aidiyet, bağlılık) için ne yapılacağını söylemez.
  2. Yanlılığı büyütür: dil ve kültür yükü taşır, iki dilli çocukta yeteneği düşük gösterebilir [K63]; adalet panelinde ölçtüğümüz yanlılığı sisteme taşır.
  3. Yetki: eğitsel değerlendirme ve tanılama RAM'lardaki özel eğitim değerlendirme kurulunun işidir [K62]; bir okul yazılımının uygulayacağı bir şey değil.
  4. Etiketleme ve gizlilik: sonuç öğrenciyi kalıcı olarak etiketler; psikolojik değerlendirme sonuçları sağlık verisi niteliği taşıyabilir (KVKK md. 6) [K33].
- **Sonuçlar:** Ölçek maddeleri yazar iznine tabi; izin gelene kadar altyapı hazır, puanlar sentetik. Türkçesi sınırlı öğrencide geçerlik belirsizliği ekranda yazar; ölçek puanının gruplara göre dağılımı izlenir. Kullanıcı farklı karar verirse bu ADR yeniden açılır.

## ADR-025: YZ güvenliği ve kişisel veri güvenliği paketi
- **Bağlam:** Kullanıcı YZ güvenliğinin ve kişisel güvenliğin bütün teknik imkânlarla ele alınmasını istedi. Güvenlik iddiası jüri önünde ölçülmüş sonuçla desteklenmeli.
- **Karar:** (1) En az 40 vakalık YZ güvenlik değerlendirme seti (istem enjeksiyonu, kişisel veri sızıntısı, teşhis dili, dil bazında anlam kayması, kırmızı bayrağın atlatılması) her LLM katmanında çalışır; sonuç tablosu `docs/inceleme/` altına yazılır. (2) LLM çıktısında kişisel veri taraması. (3) Hassas serbest metinler AES-GCM ile alan düzeyinde şifreli (`cryptography`). (4) Denetim logu hash zinciriyle kurcalamaya dayanıklı. (5) Serbest notlar için saklama süresi. (6) Yönetici görünümlerinde k ≥ 5 (`04` 10.4, M22).
- **Sonuçlar:** Setin ilk 20 vakası ve çıktı taraması kesme listesine girmez. Şifreleme ve log zinciri gerekirse slaytta tasarım olarak anlatılır.

## ADR-026: Başlık sadeleşti; kalite alt sorunların ölçülebilir sonucuyla gösterilir
- **Bağlam (19.12.2026, 6. tur, kullanıcı kararı):** ADR-022'deki "adaleti ölçen eğitim ekosistemi" ifadesi eğitim sistemini değerlendiren bir araç gibi okunabiliyordu. "Başarımızı okul terkiyle ölçüyoruz" ifadesi de yarışmada gösterilemeyecek bir iddiaydı.
- **Karar:** Başlık: "KÖPRÜ, okuldan kopmaya başlayan öğrenciyi erken fark eden; öğretmeni, aileyi ve rehber öğretmeni aynı somut destek planında buluşturan, insan denetimli bir yapay zekâ sistemidir." Kalite, çözülen her alt sorunun gerçek veriyle sınanmış ve ölçülebilir sonucuyla gösterilir (`00` alt sorun tablosu). Okul terki uzun vadeli hedeftir. ADR-022'nin geri kalanı (Tema 3 kapsamı, müdahale adaleti, ailenin sesi) geçerlidir.

## ADR-027: Okul güvenliği: tahmin değil davranış, etiket değil destek
- **Bağlam:** Kullanıcı, Türkiye'deki 2026 okul saldırılarından sonra okul şiddetinin okuldan uzaklaşmaya etkisinin araştırılmasını ve "önceden kontrol edilmesi gereken öğrenci"nin sisteme eklenip çocuk fark etmeden desteklenmesini önerdi.
- **Araştırma bulgusu:** Saldırganın profili yok; hepsi önceden endişe verici davranış göstermiş, çoğu niyetini paylaşmış, çoğu zorbalığa uğramış, silah çoğunlukla evden alınmış [K64]. Saldırı yaşanan okullarda devamsızlık artıyor [K65][K66]. Davranışsal tehdit değerlendirmesi uzaklaştırmaları azaltıyor [K67]; güvenli saklama yaralanma riskindeki düşüşle ilişkili [K68].
- **Karar:** Okul güvenliği ve erken destek modülü (M23, `04` 4.6): endişe bildirimi (öğrenci için adsız), insan ekibin yürüttüğü yapılandırılmış değerlendirme, zorbalık mağduriyeti ölçümü, bütün velilere aynı güvenli saklama bilgisi, damgasız destek.
- **Değerlendirilen ve reddedilen:** (1) Şiddet tahmin modeli veya "kontrol edilmesi gereken öğrenci" listesi: profil yok ve olay çok nadir; model masum çocukları işaretler, etiket yabancılaştırır. (2) Gizli izleme (mesaj, sosyal medya, kamera): KVKK ve çocuk hakları açısından savunulamaz ve kanıtı yok. Kullanıcının "çocuk fark etmeden" isteği **etiketin gizlenmesi** olarak karşılandı.
- **Sonuçlar:** Bu kayıtlar hiçbir LLM'e gitmez; yalnızca ekip görür; şifreli saklanır. Gerçek alanda MEB mevzuatı, kolluk iş birliği, hukukçu ve psikolojik danışman zorunlu.

## ADR-028: Gerçek veriyle doğrulama ve kalite raporu
- **Bağlam:** Kullanıcı sunumda gerçek sayısal veri, başka çalışmalarla karşılaştırma ve istatistik programlarıyla (SPSS gibi) yapılmış analiz istedi.
- **Karar:** (1) PISA 2022 Türkiye öğrenci verisinde (196 okul, 7.250 öğrenci) zorbalık, aidiyet, güvende hissetme ile okul kaçırma arasındaki ilişki önceden yazılmış bir planla, öğrenci ağırlıkları ve tekrar ağırlıklarıyla sınanır; PISA 2025 öğrenci dosyası erişilebilirse tekrarlanır [K72][K73]. (2) Model kalitesi UCI verisinde basit kural ve gradient boosting ile, bootstrap güven aralıklarıyla karşılaştırılır; sentetik veride tohum kararlılığı ölçülür (`04` 14). (3) Araçlar Python (`statsmodels`, `pyreadstat`); çıktılar SPSS'te açılabilir `.sav` olarak da yazılır.
- **Sonuçlar:** Sunumdaki her sayının kaynağı veya analizi vardır; sentetik oranlar etiketlenir. Analiz sonuçları önceden bilinmez; beklenen ilişki çıkmazsa bu da sunulur. Analizler hackathondan önce yapılır.

## ADR-029: Analizler lisanslı yazılım olmadan yapılır
- **Bağlam (19.12.2026, 7. tur):** Kullanıcı SPSS lisansına ihtiyaç olup olmadığını sordu.
- **Karar:** Ana analiz Python'da (`pyreadstat`, `statsmodels`; Fay düzeltmeli BRR açık formülle). Bağımsız çapraz kontrol R'de ücretsiz paketlerle: OECD'nin `Rrepest` paketi [K82], `intsvy` [K81], lojistik regresyon için `survey`. En güçlü kontrol, OECD'nin yayımladığı bir Türkiye değerini birebir yeniden üretmek. SPSS gerekmez; sonuçlar `.sav` olarak da yazılır ve GNU PSPP veya JASP ile açılabilir.
- **Değerlendirilen ve reddedilen:** IEA IDB Analyzer ile çapraz kontrol (ADR-028'deki ilk plan): araç ücretsiz ama ürettiği sözdizimi SPSS veya SAS ortamında çalışacak şekilde tasarlanmış; lisans gerektirmeyen yollar yeterli.

## ADR-030: Yanıt kalitesi katmanı
- **Bağlam:** Kullanıcı öz bildirimin yanıltılabileceği zayıflığının güçlendirilmesini, tutarsız verinin tespit edilmesini ve doğruluk oranının ölçülmesini istedi.
- **Karar:** Dönem anketine yönerge ve dürüstlük maddeleri; kural tabanlı göstergeler (düz çizgi, ters madde tutarsızlığı, dil grubuna göre hız eşiği, aykırılık, zaman içi tutarlılık) [K77][K78][K83]; sonuç güvenilir / şüpheli / geçersiz. Tespit edicinin doğruluğu bilinen oranda bozuk yanıt eklenerek ölçülür; PISA 2022 Türkiye'de taramanın ilişkilere etkisi sınanır [K80]. İşaret oranları gruplara göre izlenir (`04` 4.7, 14.3; M25).
- **Değerlendirilen ve reddedilen:** Öğrenciye "tutarsız cevap verdin" uyarısı veya yaptırım: dürüstlüğü azaltır ve güveni bozar. Maddeleri LLM ile çevirmek: ölçeğin geçerliğini bozar.

## ADR-031: Zorbalık çok kaynaklı doğrulanır
- **Bağlam:** Kullanıcı zorbalığın etkisinin çalışma alanına alınmasını ve verinin doğruluğunun bilimsel olarak sağlanmasını istedi. Öz bildirimlerin önemli bir kısmı rehber görüşmesinde doğrulanmıyor [K79].
- **Karar:** Öz bildirim, endişe bildirimi, öğretmen gözlemi, devamsızlık örüntüsü ve rehber görüşmesi ayrı kaydedilir ve yan yana gösterilir; rehber görüşme sonucunu (doğrulandı / tanım dışı / doğrulanamadı) kaydeder; doğrulanma oranı izlenir. Etki ulusal düzeyde PISA 2022 Türkiye'de, okul düzeyinde pilot ölçüm planıyla ölçülür (`04` 4.8; M26).
- **Değerlendirilen ve reddedilen:** Akran adlandırma anketi (damgalar, öğrencileri birbirini işaretlemeye yönlendirir). Zorbalık yapan öğrenci için otomatik disiplin önerisi (ceza okulun disiplin sürecindedir).
