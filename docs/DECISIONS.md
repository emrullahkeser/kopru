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
- **Sonuçlar:** Yanlış alarm olacak; bu bilinçli tercih. **Güncelleme (19.12.2026, kullanıcı kararı):** Zaman dar olduğu için dış uzman görüşü MVP'de alınmıyor; ifade listesi ve kontrol listesi ekip içi kısa bir denetimle (guvenlik-etik) Türk hukuku ve KVKK'ya uygunluk açısından gözden geçiriliyor. Hukukçu ve psikolojik danışman görüşü gerçek kullanımdan önce alınacak.

## ADR-013: Özgün ekler MVP'ye alındı (M11-M15)
- **Bağlam:** Kullanıcı özgün değerlerin genişletilmesini istedi.
- **Karar:** Okul dışı kaynak haritası (M11), öğrencinin sesi (M12), kör nokta uyarısı (M13), kırmızı bayrak (M14), yerel model katmanı (M15) MVP'ye; "ne işe yaradı?" takibi ve sesli mesaj esnek ek.
- **Sonuçlar:** 24 saatlik yük arttı; kesme listesi yeniden sıralandı, saat 16 dondurma kuralı aynen geçerli.

## ADR-014: Dil desteği açık uçlu (ADR-009'un dil listesinin yerini aldı)
- **Bağlam:** Kullanıcı, Türkiye'de pek çok farklı dili konuşan yabancı yaşadığını ve dilin üç-beş taneyle sınırlanmaması gerektiğini belirtti. İkamet izinli yabancıların en kalabalık uyrukları arasında Türkmenistan, Özbekistan, Rusya, Azerbaycan, Fas, İran, Afganistan ve Ukrayna var.
- **Karar:** Veli dilini ISO 639 listesinden serbestçe seçer. Doğrulanmış diller (MVP: Türkçe, Arapça) bütün katmanlarda çalışır. Diğer her dil deneysel: yalnızca Claude üretir, Türkçe geri çeviri ve "deneysel" etiketi zorunlu; Claude yoksa kolay okunur Türkçeye dönülür ve rehber uyarılır. Yerel model deneysel dillerde kullanılmaz. Okul dil kapatabilir. Arayüz metinleri MVP'de Türkçe ve Arapça.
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
