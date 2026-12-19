# 05 — Hackathon MVP Kapsamı ve Canlı Demo Senaryosu

> **Kısıtlar:** 24 saat, 3-4 kişi ve Claude Code ajanları. Kural basit: **demo akışında görünmeyen hiçbir şey MVP'ye girmiyor.** Tek istisna güvenlik kuralları (M14 kırmızı bayrak): demoda gösterilmese de testle kanıtlanmak zorunda.

## 1. Kesinlikle çalışacak çekirdek (olmazsa olmaz)
| # | Özellik | Rol | Kabul ölçütü |
|---|---|---|---|
| M1 | Giriş ve rol değiştirici (tohumlanmış 5 kullanıcı) | hepsi | Her rol farklı sol menü ve farklı ana sayfa görüyor |
| M2 | Sentetik veri ve eğitilmiş model | sistem | `python ai/egit.py` çalışınca model ve model kartı üretiliyor; 1 okul, 4 sınıf, yaklaşık 120 öğrenci |
| M3 | Risk Radarı | öğretmen | Sınıf listesi, seviye rozetleri, her öğrenci için ilk 3 faktör ve okunabilir açıklaması |
| M4 | Rehbere yönlendirme ve vaka listesi | öğretmen → rehber | Yönlendirilen öğrenci rehberin listesinde görünüyor |
| M5 | Müdahale planı taslağı (LLM + şablon fallback) | rehber | 10 saniyenin altında, şemaya uygun plan; düzenlenip onaylanabiliyor |
| M6 | Veli mesajı taslağı ve onay: velinin seçtiği dilde (doğrulanmış: kolay okunur Türkçe, Arapça; deneysel: diğer diller) | rehber | Onaylanmadan veliye görünmüyor; teşhis dili yasağı uygulanıyor; Türkçe dışındaki her mesajda rehber Türkçe geri çeviriyi yan yana görüyor |
| M7 | Veli paneli (mobil) ve yanıt | veli | 375 piksel genişlikte kusursuz; tek dokunuşla yanıt verilebiliyor |
| M8 | Öğrenci haftalık check-in'i (ruh hali, aidiyet, yardım tercihi, isteğe bağlı not) | öğrenci | Gönderim risk özelliklerine yansıyor (yeniden skorla) |
| M9 | Adalet paneli ve müdahale hunisi | yönetici | Grup bazında duyarlılık/YPO, ABROCA ve eşik kaydırıcısı |
| M10 | Demo modu anahtarı ve sistem durumu | yönetici | LLM kapalıyken sistem şablonlarla çalışıyor; etkin katman ekranda görünüyor |
| M11 | Okul dışı kaynak haritası | rehber → veli | Katalogda en az 5 okul dışı kaynak (etüt merkezi, burs, servis, kırtasiye, aile danışma); ekonomik faktörlü vakada plan bunlardan birini önerebiliyor |
| M12 | Öğrencinin sesi | öğrenci → rehber | Check-in'deki "bana en çok ne yardımcı olur?" cevabı plan ekranında görünüyor ve LLM'e girdi oluyor |
| M13 | Kör nokta uyarısı | yönetici, rehber | Adalet panelinde kaçırılanlar grup bazında; 3 haftadır check-in doldurmayanlar "Sessiz Öğrenciler" listesinde |
| M14 | Kırmızı bayrak protokolü (**kesilmez**) | öğrenci → rehber | Tanımlı ifadeyle gönderilen check-in acil vaka açıyor; o vakada plan/mesaj üretimi kapalı (409); hiçbir LLM'e istek gitmiyor (testle kanıtlanıyor) |
| M15 | Yerel model katmanı (Ollama) | sistem | Wi-Fi kapalıyken plan taslağı yerel modelden 20 saniyenin altında geliyor ve "Yerel model" rozetiyle gösteriliyor |

## 2. "Gelecek fazlar" olarak sunulacaklar (yapılmayacak, slaytta yer alacak)
- e-Okul/EUS'tan CSV ve sonra API ile veri alma
- SMS / WhatsApp Business ile gerçek mesaj gönderimi
- Müdahale etkisinin nedensel ölçümü (okul içi A/B testi)
- Mentor eşleştirme (D fikri) ve MESEM modülü (E fikri)
- Rehberin görüşme notundan otomatik özet
- İl bazında veri izolasyonu ve okul sunucusunda tam kurulum (yerel model katmanı MVP'de zaten var)
- Sesli veli mesajı (cihaz destekliyorsa tarayıcının metin okuma özelliğiyle; MVP'de vakit kalırsa)
- Müdahalenin "ne işe yaradı?" takibi: 3 hafta sonra önce/sonra karşılaştırması (korelasyon olarak, nedensellik iddiası olmadan; MVP'de vakit kalırsa)
- Deneysel dillerin anadili konuşanlarca doğrulanıp "doğrulanmış" düzeye çıkarılması
- Okul SSO / e-Devlet ile kimlik doğrulama

## 3. 24 saatlik yol haritası (4 kişi)
Kişiler: **P1** Frontend, **P2** Backend, **P3** AI/ML + veri, **P4** Ürün/UX + QA + Sunum. Ajan eşleşmeleri 09 numaralı belgede.

| Saat | P1 Frontend | P2 Backend | P3 AI/ML | P4 Ürün/QA/Sunum |
|---|---|---|---|---|
| 0-1 | Repo kurulumu, Next.js + shadcn iskeleti | FastAPI iskeleti, DB modelleri | Sentetik üreteç parametreleri | Demo senaryosu ve rol menüleri kesinleşiyor |
| 1-4 | Rol layout'ları ve menü tablosu (M1) | Auth/JWT, tohum verisi, RBAC (M1) | `sentetik.py` + `egit.py` + açıklama (M2) | Tel kafes (wireframe) ve metinler, veli mesajı yazım rehberi |
| 4-8 | Risk Radarı ve vaka listesi (M3, M4) | Risk/vaka uç noktaları, OpenAPI istemcisi, kırmızı bayrak kuralı (M14) | Adalet metrikleri + kör nokta (M9, M13 arka uç) | Erişilebilirlik kontrolü, kırmızı bayrak ekran metinleri, ilk uçtan uca deneme |
| **8** | **Kontrol noktası 1:** öğretmen → rehber akışı uçtan uca çalışıyor mu? Çalışmıyorsa kesme listesine geçilir | | | |
| 8-13 | Plan/mesaj ekranları, geri çeviri görünümü (M5, M6) | LLM geçidi: zincir, devre kesici, doğrulayıcı; Claude + şablon sağlayıcıları | İstemler, okul dışı katalog (M11), yardım tercihi girdisi (M12), 10 vakalık değerlendirme seti | Yasaklı kelime listesi, kolay okunur Türkçe kontrolü, Arapça kontrolü (anadili konuşan biri bulunursa) |
| 13-16 | Veli mobil, öğrenci check-in, acil vaka ekranı (M7, M8, M14) | Mesaj onay/yanıt, check-in, **yerel model sağlayıcısı (M15)**, internet kesme testi | Yeniden skorlama, model kartı, yerel modelle 10 vakalık setin tekrarı | Playwright ile demo akışı testi, telefon-hotspot bağlantı testi |
| **16** | **Kontrol noktası 2:** bütün akış uçtan uca çalışıyor mu? Yeni özellik dondurulur | | | |
| 16-20 | Yönetici adalet paneli, kör nokta, huni, sistem durumu (M9, M10, M13) | Demo modu (M10), güvenlik duvarı ve kapı kontrolü (`04` 10.2) | UCI ile LR ve GBM karşılaştırması (sunum için sayı) | Slaytlar ve jüri soru-cevap provası |
| 20-23 | Cilalama, responsive kontrolü (375 / 768 / 1280 px) | Yerel modeli belleğe alma (`keep_alive`), log kontrolü, `pip-audit` / `npm audit` | Önbelleğe alınmış demo yanıtları | **İki tam demo provası**, süre tutma |
| 23-24 | Dondurma | Dondurma | Dondurma | Yedek video kaydı ve sunum |

## 4. Kesme listesi (saat 8 veya 16 kontrolünde geride kalınırsa, sırayla)
**Hiçbir koşulda kesilmeyenler:** kırmızı bayrak protokolü (M14), insan onayı, yasaklı kelime denetimi, skorun veli/öğrenciden gizlenmesi. Bunlar güvenlik kuralı, özellik değil.

1. Esnek ekler (zaten MVP dışı): sesli mesaj, "ne işe yaradı?" takibi.
2. Deneysel diller → veli dil seçimi yalnızca Türkçe ve Arapça ile sınırlanır (mimari açık uçlu kalır, yalnızca seçim kutusu daralır).
3. Öğrenci paneli → yalnızca check-in formu kalır, "hedeflerim" sayfası çıkarılır.
4. Eşik kaydırıcısı → adalet panelinde sabit eşikle statik grafik gösterilir.
5. Müdahale hunisi → tek bir sayı kartına iner. Kör nokta → yalnızca "sessiz öğrenciler" listesi kalır.
6. Yerel model katmanı (M15) → zincir Claude → önbellek → şablon olarak kalır.
7. Arapça → yalnızca Türkçe kalır, Arapça "gelecek faz" olur.
8. Gerçek LLM → yalnızca önbellek ve şablon kullanılır (demo yine çalışır).

## 5. Canlı demo senaryosu (5 dakika)
**Persona:** Deniz, 9. sınıf öğrencisi. Sentetik veride son 3 haftada 6 gün devamsızlık var, matematikte iki düşük yazılı var, check-in'deki aidiyet puanı 2/5'e düşmüş.

| Süre | Ekran / rol | Ne gösteriliyor | Jüriye verilen mesaj |
|---|---|---|---|
| 0:00-0:30 | Slayt | "Türkiye erken okul terkinde Avrupa'da 1. (%17,9). MEB tespit sistemi kuruyor. Ya tespitten sonra?" [K2][K4][K13] | Sorun kanıtlı, boşluk net |
| 0:30-1:15 | **Öğretmen** (masaüstü) | Risk Radarı'nda Deniz "öncelikli". Açıklama: "Devamsızlık son 3 haftada arttı (+), matematikte iki düşük not (+), aidiyet düştü (+)." Rehbere yönlendir butonu | Kara kutu yok; öğretmen "neden"i görüyor |
| 1:15-2:15 | **Rehber** (masaüstü) | Vaka açılıyor → "Plan taslağı üret" → akışla gelen plan: "1) Rehber görüşmesi (bu hafta) 2) Matematik DYK 3) Akran mentoru" → rehber bir maddeyi düzenleyip onaylıyor | YZ taslak yazıyor, kararı insan veriyor [K16] |
| 2:15-2:50 | **Rehber** | Veli mesajı taslağı: kolay okunur Türkçe ve Arapça sekmeleri; Arapçanın yanında Türkçe geri çevirisi; plan okul dışı bir kaynak (belediye etüt merkezi) da öneriyor; teşhis dili yok, skor yok, son cümle somut adım. Onayla | Kanıtlı kaldıraç: veli kanalı [K10][K11]; rehber okuyamadığı metni körü körüne onaylamıyor |
| 2:50-3:20 | **Veli** (telefon görünümü) | Mesaj geliyor → "Perşembe görüşmeye geleceğim" butonu | Responsive; velinin dili ve sade içerik |
| 3:20-4:10 | **Yönetici** | Adalet paneli: göç geçmişi olan grupta yanlış pozitif oranı daha yüksek → eşik kaydırılıyor → fark değişiyor. Müdahale hunisi | Modelin sınırlarını saklamıyoruz, ölçüyoruz [K19][K20] |
| 4:10-4:35 | **İnternet kesiliyor** | Dizüstünün Wi-Fi'ı kapatılıyor → plan yeniden üretiliyor, rozet "Yerel model" → (gerekirse) demo modu ile şablon | Dayanıklılık + "veri okuldan çıkmadan da çalışır" |
| 4:35-5:00 | Slayt | İş modeli, EUS'u tamamlayan katman, gelecek fazlar | Startup potansiyeli |

**Demo kuralları:**
- Sunumda rol değiştirici kullanılacak; şifre yazılmayacak.
- Demo öncesinde yedek video kaydı hazır olacak.
- Veli ekranı gerçek bir telefonda, ekibin kendi hotspot'u üzerinden dizüstünün yerel adresine QR kodla bağlanarak açılacak. Bağlantı sorununda tarayıcının mobil görünümü kullanılır.
- Anlatım: "Demo bu dizüstündeki yerel sunucuda, üretimde kullanılacak aynı konteynerlerle çalışıyor." Bulutta çalışıyormuş izlenimi verilmez.
- Kırmızı bayrak protokolü canlı demoda **gösterilmez** (hassas konu, süre); slaytta ve jüri sorusunda anlatılır, testle kanıtlandığı söylenir.
