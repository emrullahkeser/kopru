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

---
# Kapsam değişikliği (20.12.2026, 8. tur)
> **ADR-032'den itibaren ürün kapsamı değişti.** Aşağıdaki tablo eski kararların durumunu gösterir. "Arşiv" olan kararlar geçerli değildir; gerekçeleri ileri aşama için saklanır (`docs/arsiv/`).

| ADR | Durum |
|---|---|
| 001, 026 | Yerini ADR-032 aldı (ürün tanımı) |
| 002 | Ruhu geçerli: risk kararını LLM vermez. Lojistik regresyon modeli arşivde |
| 003 | Geçerli (LLM yalnızca dil işi yapar, insan onayından geçer) |
| 004 | Geçerli; kullanım alanı ADR-037 ile daraldı |
| 005, 006 | Yerini ADR-036 aldı (Next.js + FastAPI korunur; Docker yok, SQLite varsayılan) |
| 007 | Arşiv (UCI/devamsızlık modeli yok) |
| 008 | Geçerli (persona orkestrasyonu) |
| 009, 014, 017 | Arayüz Türkçe kuralı geçerli. Çok dilli veli mesajı ileri aşama (kesme listesinde) |
| 010 | Geçerli; zincir ADR-037 ile kısaldı |
| 011 | Geçerli (LAN'a tek kapı; Ollama ve veritabanı 127.0.0.1) |
| 012 | Yerini ADR-038'deki acil durum kuralı aldı; ilke aynı (o vakada LLM yok) |
| 013, 018, 020, 022, 023, 029, 031 | Arşiv |
| 015 | Yerini ADR-036 aldı (yerel modeller artık gerekli; `docs/10` A1) |
| 016 | Geçerli (KVKK yurt dışına aktarım) |
| 019 | Ruhu geçerli: kullanıcının değiştirebileceği eşik yok; eşikler sürümlü kriter setinde (ADR-034) |
| 021 | Yerini ADR-036 aldı (veli de kullanıcı adı ve parola ile girer) |
| 024 | Ölçek ilkesi geçerli ve ADR-041 ile genişledi; "duygu tanıma yok" kısmının yerini ADR-033 aldı. Zekâ testi ve klinik tanı aracı yasağı geçerli |
| 025 | Kısmen geçerli: alan şifreleme ve denetim zinciri ADR-039'a taşındı |
| 027 | Ruhu geçerli: tahmin değil destek (ADR-043) |
| 028 | Geçerli: sunumdaki her sayı gerçek ölçümden (ADR-044) |
| 030 | Geçerli: "yalan" etiketi yok, yanıt kalitesi ağırlığı düşürür; ADR-035 ile ses için genişledi |

## ADR-032: Yeni ürün tanımı ve kapsam
- **Bağlam:** Kullanıcı hackathonda Alt Tema 2'nin "Okul Terkini Önleme" ve "Duygusal ve Sosyal Destek" başlıkları ile Alt Tema 3'ün "Öğretmeni Güçlendirme" başlığını kapsayan bir ürün istedi. İki adımlık bir mimari tarifi verdi ve birleşik mimariyi onayladı (20.12.2026).
- **Karar:** KÖPRÜ; rehber öğretmenin öğrenciyle görüşmelerini (rızayla) kayıt sonrası analiz ederek okuldan kopmaya veya riskli davranışlara yönelmeye başlayan öğrenciyi damgalamadan erken fark etmesine, nedenini anlamasına ve zamanını ihtiyaca göre ayırmasına yardım eden, insan denetimli bir karar destek altyapısıdır. Roller: rehber öğretmen, öğrenci, veli. Bütün yaş grupları (ortaokul, lise, üniversite); ölçekler yaşa göre seçilir. Kullanım ortamı rehberlik odası. Okul terki ve suça sürüklenme ortak köklerden (aidiyet kaybı, zorbalık, güvenilir yetişkin yokluğu) beslendiği için tek destek süreciyle ele alınır.
- **Eski kapsam:** Sınıf öğretmeni ve yönetici ekranları, devamsızlık risk modeli, adalet paneli, yapısal sinyal, okul güvenliği modülü, toplu içe aktarma ve PISA analizi arşive alındı (`docs/arsiv/`). M-numaraları yeniden başladı (M1-M20); eski numaralar aynı şeyi göstermez.

## ADR-033: Ses tonundan duygu sinyali (ADR-024'ün duygu tanıma yasağının yerini alır)
- **Bağlam:** Kullanıcı açık kaynak modellerle akustik duygu analizinin ürüne girmesini istedi ve girişim (startup) bakış açısını seçti.
- **Karar:** emotion2vec+ ile duygu olasılıkları ve prozodi (duraksama, konuşma hızı, perde, enerji) çıkarılır. Koşullar: (1) öğrencinin ve 18 yaş altındaysa velinin ayrı "akustik analiz" rızası; (2) yalnızca öğrencinin konuştuğu bölümler (konuşmacı ayırma sonrası); (3) mutlak değer değil, öğrencinin kendi referans çizgisinden sapma (ADR-035); (4) her sinyal güven değeriyle; düşük güvende alarm yok, "manuel doğrulama önerilir"; (5) ses tonu tek başına öncelikli aksiyon başlatamaz, en az bir bağımsız sinyalle birlikte değerlendirilir; (6) tanı değildir, ekranda duygu adı yerine "kendi olağan örüntüsünden belirgin sapma" dili kullanılır; (7) öğrenci ve veli hiçbir akustik sonucu görmez.
- **Doğrulama:** Doğrulama laboratuvarında "ses tonu sonuca bir şey katıyor mu?" karşılaştırması zorunlu (ADR-044). Modellerin doğrulandığı veriler oyuncu sesidir; gerçek çocuk konuşmasındaki doğruluk bilinmiyor ve sunumda böyle söylenir.
- **Bilinen risk:** AB Yapay Zekâ Yasası eğitim kurumlarında biyometrik veriden duygu çıkarımını yasaklıyor [K89]. Türkiye'de bu yasak yok. AB pazarı için akustik modülü kapalı bir sürüm gerekir; bu yüzden akustik modül bir yapılandırma bayrağıyla (`AKUSTIK_ANALIZ=acik|kapali`) tamamen kapatılabilir ve ürün onsuz da çalışır.
- **Değerlendirilen:** Akustik analizin tamamen dışarıda kalması (önceki karar). Kullanıcı ürün değeri gerekçesiyle reddetti.

## ADR-034: Üç eksenli çıktı; tek skor yok; sürümlü kriter seti
- **Karar:** Çıktı kartı üç eksenlidir. Eksen 1: alt sinyaller ayrı ayrı (metin konuları ve acil olmayan endişe ifadeleri, akustik sapma, duraksama değişimi, ölçek sonuçları, isteğe bağlı devam/not trendi, kaynak uyumsuzluğu). Eksen 2: güven ve yanlılık kontrolü (STT güveni, kalibrasyon durumu, ağız/hız kaynaklı düşük güven, mecaz sözlüğü). Eksen 3: kapılı aksiyon (yüksek sinyal + yüksek güven → öncelikli destek görüşmesi önerisi; yüksek sinyal + düşük güven → alarm yok, "yetersiz veri, takibe al"). "Yüksek sinyal" en az iki bağımsız alt sinyalin eşiği aşması demektir. Eşikler kodda sürümlü kriter setindedir (`rubric_v1`); kullanıcı arayüzden eşik değiştiremez, değişiklik yeni sürüm demektir (ADR-019 ruhu).

## ADR-035: "Yalan" yerine kaynak uyumsuzluğu
- **Karar:** Öğrencinin söyledikleri ile ses örüntüsü ayrı yönü gösteriyorsa ve iki sinyalin güveni de yüksekse ve fark kişinin kendi referans çizgisine göre ölçülmüşse rehbere şu not gösterilir: "Söyledikleri ile ses örüntüsü farklı yönde. Bunun birçok nedeni olabilir (yorgunluk, utangaçlık, ikinci dil). Görüşmede açık uçlu sormak isteyebilirsiniz." Not öğrenci profiline etiket olarak yazılmaz, tek başına önceliği değiştirmez, öğrenci ve veli görmez. Uyumsuzluk oranı gruplara göre doğrulama laboratuvarında izlenir.
- **Değerlendirilen ve reddedilen:** "Beyan-veri uyumsuzluğu" adıyla güvenilirlik puanı (yalan dedektörü mantığı; ADR-030).

## ADR-036: Teknoloji yığını ve çalıştırma
- **Bağlam:** Kullanıcının tarifinde Node.js/Express önerilmişti; yapay zekâ bileşenlerinin tamamı Python ile çalıştığı için birleşik mimaride Python backend onaylandı.
- **Karar:** Monorepo: `apps/web` (Next.js App Router, TypeScript, Tailwind, shadcn/ui, Recharts), `apps/api` (FastAPI, Python 3.12+, SQLModel, Pydantic), `packages/shared` (FastAPI'nin OpenAPI şemasından üretilen TypeScript tipleri), `eval_lab/`. Veritabanı SQLite (WAL) varsayılan, PostgreSQL isteğe bağlı (pgvector yok). Docker, Redis, MinIO yok. Arka plan işleri veritabanındaki `is` tablosu ile, ayrı bir işçi süreci (`python -m app.worker`) tarafından idempotent işlenir. Her yapay zekâ bileşeni bir adaptör arayüzünün arkasındadır ve bir mock karşılığı vardır; demo modu GPU ve internet olmadan çalışır. Kimlik: kullanıcı adı + parola (Argon2id), JWT httpOnly çerezde, RBAC; kimlik numarası yok. Kurulum ve başlatma Windows'ta tek komut (`scripts/kurulum.ps1`, `scripts/baslat.ps1`); seed her rol için demo kullanıcıları oluşturur.

## ADR-037: Veri yerelliği: ses ve görüşme metni bilgisayardan çıkmaz
- **Karar:** Ses, döküm ve görüşmeye ait her metin işlemi yerelde yapılır (faster-whisper, emotion2vec+, gömme modeli, Ollama). Claude API yalnızca veli mesajı taslağı için çağrılır ve ona döküm değil, maskeli yapılandırılmış alanlar gider (durum kodu, önerilen adım türü, takma ad). LLM zinciri: `claude,yerel,sablon` (veli taslağı); görüşme metni işleri: `yerel,sablon`. Yerel performans yetmezse ilgili iş şablon/kural yoluna düşer; görüşme metni yine dışarı çıkmaz.
- **Gerekçe:** KVKK md. 9 yurt dışına aktarım yükü (ADR-016) ve "verin bilgisayarından çıkmaz" girişim argümanı.

## ADR-038: Acil durum kuralı (ADR-012'nin yerini alır)
- **Karar:** Kendine zarar, istismar veya ağır şiddet ifadesi yazıya çevirme biter bitmez kural tabanlı denetimle aranır (olumsuzluk ve bağlam kontrolü, mecaz sözlüğü). Eşleşmede model sonucu ve referans çizgisi beklenmez; rehbere anında kritik uyarı düşer, vaka "acil" açılır, ekranda resmî destek hatları (112, ALO 183) gösterilir. O vakada hiçbir LLM katmanı çalışmaz ve veliye otomatik hiçbir şey gitmez. Kural yazılı girişlerde (ölçek, öğrenci mesajı) de çalışır. Bu kural kesme listesine girmez. Kural başarısı ayrı ekip üyesinin yazdığı test setiyle ölçülür (ADR-044).

## ADR-039: Ses saklama, maskeleme ve şifreli kasa
- **Karar:** Ses diskte AES-GCM ile şifreli tutulur, `SES_SAKLAMA_GUN` (varsayılan 7) sonunda silinir; demo için 0 = analizden hemen sonra. Analiz katmanı yalnızca maskeli metni görür (`[AKRAN_1]`, `[MEKAN_1]`, `[OKUL]`). Gerçek değerler kasada öğrenci başına veri anahtarı (DEK) ile şifrelenir; DEK ana anahtarla (KEK, `.env`) sarılır. Acil açma (break-glass) yalnızca atanmış rehber tarafından, gerekçe yazılarak tek tek token için yapılır ve değiştirilemez, hash zincirli denetim kaydına yazılır. Rıza geri çekilince veya süre dolunca öğrencinin DEK'i ve ses/akustik verileri silinir (crypto-shredding). Akustik vektörler de kişisel veri sayılır ve aynı silmeye tabidir.

## ADR-040: Öğrenci atama ve görünürlük
- **Karar:** Rehber okulun öğrenci listesini görür ve öğrenciyi seçerek üstlenir (atomik; aynı anda iki rehber üstlenemez). Başka rehbere atanmış öğrenci "kilitli" görünür; atanmış rehberin adı gizlidir ve kilitli öğrencinin hiçbir verisi açılmaz. Rehber öğrenciyi bırakabilir. Öğrenci kendi portalında görüşme tarihlerini, rehberin onayladığı özeti ve hedefleri görür; duygu sinyali, trend, uyumsuzluk notu, öncelik ve vaka durumunu görmez. Veli yalnızca rehberin onayladığı mesajları görür ve hazır yanıtlarla geri bildirim verir. Sınıf öğretmeni ve yönetici rolü MVP'de yok; kullanıcılar seed ile oluşur (girişim sürümünde yalnızca kullanıcı yönetimi yapan, öğrenci verisine erişemeyen bir yönetici rolü planlanır).

## ADR-041: Ölçekler yaşa göre, form olarak
- **Karar:** Ölçekler bir kayıt tablosunda yaş aralığı, madde sayısı, alt boyutlar, kaynak ve kullanım izni durumuyla tutulur. Ölçek yalnızca form olarak uygulanır; konuşma metninden ölçek puanı çıkarılmaz. İlk kayıt: Riskli Davranışlar Ölçeği (lise formu 36 madde, üniversite formu 60 madde) [K94][K95]; intihar eğilimi alt boyutundaki yanıtlar acil durum kuralına ve uzmana yönlendirilir. ÇEDDÖ doğrulanamadı; açık adı ve kaynağı kullanıcıdan gelene kadar plana girmez (`docs/kullanici-verileri/olcekler.md`). Ortaokul için uygun ölçek araştırılacak (analist). Yanıt kalitesi göstergeleri (yönerge maddesi, düz çizgi, hız) ADR-030'a göre çalışır. Klinik tanı aracı ve zekâ testi kullanılmaz.

## ADR-042: Analiz zamanı: önce kayıt sonrası
- **Karar:** 1. aşama: rehber kaydı yükler, işçi kaydı işler (kayıt sonrası analiz). 2. aşama: cümle/duraksama tabanlı parçalarla gerçek zamanlı akış (`(gorusme_id, parca_no)` idempotent anahtarı) deneme olarak; MVP'nin parçası değildir. Kişisel referans çizgisi ilk görüşmedeki 30-60 saniyelik nötr soru kaydıyla (kalibrasyon) kurulur ve her görüşmenin nötr açılış bölümüyle güncellenir; toplam süre `KALIBRASYON_MIN_SANIYE` altındaysa "kalibrasyon yetersiz" durumu gösterilir ve akustik sapma hesaplanmaz.

## ADR-043: Tahmin değil destek; ulusal istatistik modele girmez
- **Karar:** Suç veya şiddet tahmini, profil skoru ve gizli kayıt yoktur. Sistem bir çocuğun "suç potansiyelini" değil, onu sürükleyebilecek somut durumları (zorbalık, ihmal veya şiddet belirtisi, kötü çevre, madde, okulu kaçırma) rehbere görünür kılar. TÜİK suça sürüklenen çocuk verisi [K84] ve okul-suç bağı kanıtı [K85] yalnızca problem tanımında ve sunumda kullanılır; modele ön olasılık olarak girmez (ekolojik yanılgı ve gruba göre profilleme).
- **Değerlendirilen ve reddedilen:** Ulusal istatistiği bireysel ön olasılık yapmak; benzer tahmin sistemlerinin sonuçları [K86][K87].

## ADR-044: Doğrulama laboratuvarı ve dürüst ölçüm
- **Karar:** `eval_lab/` beş ölçüm üretir: (1) acil durum kuralı yakalama oranı ve yanlış alarm oranı, kuralı yazmayan bir ekip üyesinin yazdığı ayrı test setinde, hem metin hem ses (STT dahil) üzerinden; (2) güven kapısı ve kişisel referans çizgisi öncesi ve sonrası gereksiz alarm oranı; (3) gruplar arası yanlış alarm farkı (CREMA-D'deki yaş, cinsiyet, etnik köken grupları; hız ve perde dayanıklılığı); ağız etiketli veri olmadığı açıkça yazılır; (4) maskeleme duyarlılığı ve kesinliği; (5) dakika başına işleme süresi, adım bazında p95 ve v1→v2 yeniden puanlama süresi. Ek: akustik katkı karşılaştırması (emotion2vec+'nın TurEV-DB'de gürültü/yankı ile ve olmadan doğruluğu ve kalibrasyonu; kişisel normalizasyonun gruplar arası yanlış alarm farkına etkisi). v1/v2 yeniden puanlama yalnızca sentetik ve doğrulama verisinde çalışır; gerçek kullanıcının geçmiş görüşmeleri rızası dışında yeni kriterle puanlanmaz. Veri seti lisansları kullanımdan önce doğrulanır (TurEV-DB kaydı CC BY-NC-ND [K91]); ticari olmayan lisanslı veri yalnızca iç değerlendirmede kullanılır ve türevi dağıtılmaz.

## ADR-045: Geçiş denetimi düzeltmeleri
- **Bağlam:** Kodlamaya geçiş denetimi (`docs/10` B, 20.12.2026) planda kod yazılmadan kapatılması gereken 8 açık buldu. Kullanıcı önerilen düzeltmeleri onayladı.
- **Karar:**
  1. **Acil uyarı her zaman birine ulaşır** (ADR-038 ve ADR-040'ı tamamlar): atanmış rehber yoksa uyarı anında, yedek rehber yoksa süre aşımında bütün etkin rehberlere düşer. Bu rehberler yalnızca uyarıyı görür.
  2. **Kural düzeltmede de çalışır:** Döküm düzeltilince sıra acil kural → maskeleme → kart. Düzeltme var olan uyarıyı silmez.
  3. **Ham metin yalnızca bellekte:** Yazıya çevirme, acil kural ve maskeleme tek iştir (`dokum_kural_maske`). Uyarı maskelemeden önce ayrı işlemle kaydedilir.
  4. **LLM yasağının kapsamı öğrencidir:** Kapanmamış acil vaka varken öğrencinin bütün LLM uç noktaları 409 döner.
  5. **Ses ve akustik veri de öğrenci anahtarıyla şifreli** (ADR-039'u tamamlar): öğrenci başına `kasa`, `ses` ve `akustik` için üç ayrı DEK.
  6. **Rıza geri çekme türe göre siler** (`docs/04` 3.4 tablosu). Duraksama ölçümü `akustik_analiz` rızasına bağlıdır. İşçi her işin başında rızayı yeniden denetler.
  7. **Eksik uç noktalar eklendi** (`docs/04` 5): görüşme istekleri, rehber notu, yeniden deneme, rehber ses örneği, konuşmacı seçimi, okul verisi. Her uç noktanın M-numarası tabloda yazar.
  8. **Acil yükseltme kesilemez** (`docs/05` 4).
  9. **Küçük düzeltmeler:** öğrenci ölçeği nötr ekran adıyla görür; plan belgelerinin sahibi orkestratör; iş paketleri tek personaya bölünür; Python 3.13; kütüphane telemetrisi kapatılır ve P0'da doğrulanır.
- **Değerlendirilen ve reddedilen:** Öğrenci başına tek DEK (yalnızca akustik rıza çekildiğinde crypto-shredding yapılamaz). Ham metni işler arasında şifreli dosyayla taşımak (ham metnin diske hiç yazılmaması daha basit ve denetlenebilir; bedeli, yeniden denemede yazıya çevirmenin tekrarlanması).
- **Sonuçlar:** Rehbersiz öğrencinin acil uyarısında adı bütün rehberlere görünür; bu, yedek rehbere yükseltme gibi, ADR-040 görünürlük kuralının bilinçli bir istisnasıdır. Acil uyarı ve vaka kayıtlarının rıza geri çekildikten sonraki saklama süresi gerçek alanda hukukçuya sorulacak.

## ADR-046: P2a'nın açtığı yedi kullanıcı kararı
**Tarih:** 20.12.2026 · **Durum:** Kabul (kullanıcı yedi önerinin hepsini onayladı)

| # | Karar | Etkilediği paket |
|---|---|---|
| a | Döküm, kart, akustik değer ve form yanıtları ders yılı sonunda silinir; süre `VERI_SAKLAMA_SONU` ile ayarlanabilir. Ses için `SES_SAKLAMA_GUN` ayrıca geçerlidir. | P4a, P4b |
| b | Atanmış rehberi olmayan öğrencinin acil uyarısı biri üstlenene kadar bütün etkin rehberlerde açık kalır (yalnızca uyarı; ADR-045 ile uyumlu). | P7a |
| c | Öğrencinin kapanmamış acil vakası varken rehber öğrenciyi bırakamaz (`POST .../birak` 409). | P1b, P7a |
| d | 18 yaşını doldurmuş öğrencinin velisine mesaj yalnızca öğrencinin izniyle gider; izin yoksa veli talebi açılamaz. | P4a, P8a |
| e | Acil kural rehber olarak etiketlenen bölümlerde de çalışır. Konuşmacı etiketi kesin değilse veya eşleşme rehber bölümündeyse uyarıya "konuşmacıyı kontrol edin" notu eklenir; uyarı düşürülmez. | P5b |
| f | Açık acil vaka varken ses rızası geri çekilirse işleme hemen durur; silme (crypto-shredding) vaka kapanınca yapılır ve bu bekleme denetim kaydına yazılır. Gerçek alanda hukukçuya sorulacak. | P4a |
| g | Veli talebi kendiliğinden açılmaz; talebi her zaman rehber açar. Kart yalnızca "aile desteği düşünülebilir" önerisi gösterir. | P8a |

**Gerekçe:** Kaçırmak yanlış alarmdan pahalıdır (b, e); acil süreçte veri ve sorumluluk kopmamalıdır (c, f); reşit öğrencinin özerkliği (d); veliye giden her şeyin bir insan kararıyla başlaması (g, kural 3).

## ADR-047: P0b ölçümüne göre MVP modelleri; ek indirme yok
**Tarih:** 20.12.2026 · **Durum:** Kabul (kullanıcı: "şimdilik bu şekilde dene, ekstra indirme yapmayalım")

**Bağlam:** P0b (`eval_lab/p0/RAPOR.md`) seçilen modellerin birlikte en çok 3,8 GB VRAM kullandığını ve 5 dk kaydın 22-60 sn'de işlendiğini ölçtü. pyannote'un hazır konuşmacı ayırma hattı (HF anahtarı ister) ve Bilge-embedding-1B (erişim onayı ve `trust_remote_code` ister) ölçülmedi.

**Karar:**
1. **Konuşmacı ayırma:** MVP'de WeSpeaker resnet34 konuşmacı gömmesiyle `docs/04` 3.2'deki 2. yöntem (rehber ses örneğiyle eşleme) birincil, 3. yöntem (iki küme + rehberin "bu benim" seçimi) yedek. pyannote hazır hattı MVP dışı; WeSpeaker ağırlığı `weights_only=True` + `safe_globals` ile okunur.
2. **Konu sınıflandırma gömmesi:** Ek indirme yapılmadığı için MVP'de ölçülen `paraphrase-multilingual-MiniLM-L12-v2` birincil. Bilge-embedding-1B yalnızca erişim onayı, uzak kodun okunması ve ölçümden sonra karşılaştırılır (gerekirse yeni ADR).
3. **Diğer seçimler:** STT faster-whisper large-v3 (`int8_float16`), duygu emotion2vec+ large, NER `saribasmetehan/bert-base-turkish-uncased-ner` (hitap sözcükleri listesiyle yanlış alarmlar elenir). Ertelenen modeller indirilmez.
4. **Çevrimdışı zorunluluğu:** FunASR `disable_update=True`, `PYANNOTE_METRICS_ENABLED=false`, `HF_HUB_OFFLINE=1`; adaptörler modelleri yalnızca `MODEL_DIZINI`'nden yükler.

**Sonuç:** `HF_TOKEN` MVP için gerekmez. `.env.example` model adları ve `requirements-ai.txt` sürümleri backend tarafından buna göre güncellenir.

## ADR-048: Zaman ve token sınırı nedeniyle hızlı demo planı
**Tarih:** 20.12.2026 · **Durum:** Kabul (kullanıcı: "zamanımız kalmadı, maks 1 saat çalıştırabiliriz")

**Karar:** Kalan iş tek bir uçtan uca demo akışına indirildi, mock/demo modunda: giriş → öğrenci listesi → görüşme yükle (mock hat, işçisiz eşzamanlı) → acil kural motoru (sözlük v1) → basit kart (`rubric_v1`) → veli talebi (şablon) → rehber onayı → veli mesajı. `docs/05` kesme listesinin 1-12. adımları uygulanmış sayılır; "asla kesilmez" listesi geçerli.
- Paket başına tam `qa-test` + `guvenlik-etik` döngüsü yerine: uygulama sonunda tek duman testi ve tek kısa güvenlik kontrol listesi (H3).
- MVP dışı (hackathon sonrası): gerçek adaptörler (P5a), şifreli kasa ekranı, ölçek modülü, trend, eval_lab raporu ekranı, SLA yükseltme, öğrenci portalının özet dışı kısmı.
- İnceleme bulgularından yalnızca Y1 (giriş sınırı) ve Y2'nin demo şeridi bu turda; Y3, O1, O2, O5, N1, N2 bilinen risk olarak `PROGRESS.md`'de bekler ve sunumda "bilinen sınırlar"da söylenir.

## ADR-049: Bilge-embedding-1B varsayılan gömme modeli; gerçek adaptörler bağlandı
**Tarih:** 20.12.2026 · **Durum:** Kabul (kullanıcı modeli indirip demo için bağlanmasını istedi)

**Bağlam:** ADR-047, Bilge'yi erişim onayı, uzak kodun okunması ve ölçüm koşuluna bağlamıştı. Kullanıcı modeli `data/modeller/Bilge-embedding-1B.tar` olarak verdi.

**Karar:**
1. `modeling_llama_bidirect.py` baştan sona okundu: standart Llama katmanları ve çift yönlü maske; ağ, dosya, süreç veya `eval` çağrısı yok. Kod yalnızca SHA-256 özeti `483ac5fc…1220` ise çalışır (`apps/api/app/ai/gercek.py`); bu denetim `GOMME_REVIZYON` yerine geçer. Ağırlık dosyası safetensors, özeti `897be564…f27f`.
2. Ölçüm (uydurma 24 konu cümlesi, 6 nötr cümle): Bilge 21/24, MiniLM 16/24 doğru konu. Konu eşiği Bilge için 0,70, MiniLM için 0,50; eşik aynı küçük küme üzerinde seçildi, doğruluk kanıtı değildir. MiniLM yedek: `GOMME_MODEL=sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`.
3. VAD, konuşmacı ayırma, STT, duygu ve NER adaptörleri ADR-047 modelleriyle bağlandı. Rehber ses örneği ekranı gelene kadar kayıtta ilk konuşan rehber sayılır.
4. Görüşme istek içinde, birer birer işlenir (ADR-048); ses ve ham döküm diske yazılmaz.

**Sonuç:** Yerel TTS ile üretilen iki sesli 161 saniyelik kayıt 15-16 saniyede işlendi, en çok 3,8 GB GPU belleği kullanıldı. Bu ölçüm yalnızca hattın çalıştığını gösterir; insan sesi ve gerçek çocuk konuşmasında sınanmadı (ADR-044).

## ADR-050: Ses tonu uyarısı rehberin ana ekranına düşer
**Tarih:** 20.12.2026 · **Durum:** Kabul (kullanıcı duygu analizinin öğretmeni uyarmasını istedi)

**Karar:**
1. Ses tonu sinyali belirgin ve güveni yeterliyse (`rubric_v1` eşikleri) Bugün ekranında ve görüşme sayfasının başında uyarı çıkar; rehber "Gördüm" diyene kadar listede kalır. Güven düşükse uyarı oluşmaz (ADR-033, 4. koşul).
2. Uyarı acil uyarıdan ayrı listelenir, öneriyi ve önceliği değiştirmez, veliye hiçbir şey göndermez. Duygu adı yazılmaz; "kendi olağan örüntüsünden belirgin sapma" denir.
3. Yalnızca atanmış rehber görür; öğrenci ve veli uçlara erişemez.

**Sonuç:** `kart.ses_uyari_gorulme` sütunu eklendi. Eski bir veritabanı yeniden kurulmalıdır; `scripts/baslat.ps1` bunu her açılışta yapar.
