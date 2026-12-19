# 05 — Hackathon MVP Kapsamı ve Canlı Demo Senaryosu

> **Kısıtlar:** 24 saat, 3-4 kişi ve Claude Code ajanları. Kural basit: **demo akışında görünmeyen hiçbir şey MVP'ye girmiyor.** Tek istisna güvenlik ve gizlilik kuralları (M14 kırmızı bayrak, rol bazlı bilgi izolasyonu): demoda gösterilmese de testle kanıtlanmak zorunda.
>
> **Kapsam notu (19.12.2026):** Ekip 24 saatin bu kapsamı taşıyabileceğini değerlendirdi ve kalite, güvenlik ve yapıdan ödün vermeden iş yükünü artırmayı seçti. M16 ve M17 eklendi; M3, M4, M8, M9 yeniden tanımlandı (ADR-018 - ADR-021). Kesme listesi buna göre yeniden sıralandı.

## 1. Kesinlikle çalışacak çekirdek (olmazsa olmaz)
| # | Özellik | Rol | Kabul ölçütü |
|---|---|---|---|
| M1 | Giriş ve rol değiştirici (tohumlanmış personel kullanıcıları) | personel | Her rol farklı sol menü ve farklı ana sayfa görüyor; bütün arayüz metinleri Türkçe |
| M2 | Sentetik veri ve eğitilmiş model | sistem | `python ai/egit.py` çalışınca model v1, aday model v2 ve model kartı üretiliyor; 1 okul, 8 sınıf, 200 öğrenci; özürlü ve özürsüz devamsızlık ayrı; sentetik veri içe aktarma şablonunda bir CSV olarak da yazılıyor |
| M3 | Öğretmen destek önerileri (skorsuz) | öğretmen | Kartlarda yalnızca somut gözlem ve şablon öneri var. `GET /ogretmen/destek-onerileri` yanıtında olasılık, seviye, kademe veya check-in alanı **yok** (testle kanıtlanıyor). "Yaptım" ve "Rehbere danış" çalışıyor |
| M4 | Kapasite odaklı triyaj ve vaka listesi | sistem → rehber | Acil vakalar kota dışı en üstte; rehber vakası sayısı okulun haftalık kapasitesini (varsayılan 8) aşmıyor; kalanlar öğretmen takibi veya "bekleyen" olarak görünür; rehber kademe değiştirebiliyor (gerekçe zorunlu, loglanıyor) |
| M5 | Müdahale planı taslağı (LLM + şablon fallback) | rehber | 10 saniyenin altında, şemaya uygun plan; düzenlenip onaylanabiliyor |
| M6 | Veli mesajı taslağı ve onay: velinin seçtiği dilde (doğrulanmış: kolay okunur Türkçe, Arapça, İngilizce; deneysel: diğer diller) | rehber | Onaylanmadan veliye görünmüyor; teşhis dili yasağı uygulanıyor; Türkçe dışındaki her mesajda rehber Türkçe geri çeviriyi yan yana görüyor; istemde check-in verisi yok (testle kanıtlanıyor) |
| M7 | Veli mesaj kartı (mobil) ve yanıt | veli | 375 piksel genişlikte kusursuz; mesaj ve 2-3 hazır yanıt düğmesi velinin dilinde; tek dokunuşla yanıt |
| M8 | Öğrenci haftalık check-in'i | öğrenci | Formun başında görünürlük sınırı metni; bütün sorular atlanabilir; "önce yalnızca rehberle konuşmak istiyorum" seçeneği; gönderim yeniden skorlamaya yansıyor; doldurmamak risk girdisi değil |
| M9 | Adalet paneli: yanlılık kaynağı teşhisi ve müdahale hunisi | yönetici | Grup bazında duyarlılık, YPO, YNO ve ABROCA; politika sınırını aşan grupta farkı en çok açıklayan özellik sıralı gösteriliyor; v1 ve v2 modeli yan yana; salt okunur "ne olur?" simülasyonu; **yöneticinin değiştirebileceği bir eşik yok** |
| M10 | Demo modu anahtarı ve sistem durumu | yönetici | LLM kapalıyken sistem şablonlarla çalışıyor; etkin katman ekranda görünüyor |
| M11 | Okul dışı kaynak haritası | rehber → veli | Katalogda en az 5 okul dışı kaynak (etüt merkezi, burs, servis, kırtasiye, aile danışma); ekonomik faktörlü vakada plan bunlardan birini önerebiliyor |
| M12 | Öğrencinin sesi | öğrenci → rehber | Check-in'deki "bana en çok ne yardımcı olur?" cevabı plan ekranında görünüyor ve LLM'e yapılandırılmış girdi oluyor |
| M13 | Kör nokta uyarısı | yönetici, rehber | Adalet panelinde kaçırılanlar (YNO) grup bazında; 3 haftadır check-in doldurmayanlar "Sessiz Öğrenciler" listesinde |
| M14 | Kırmızı bayrak protokolü (**kesilmez**) | öğrenci → rehber | Tanımlı ifadeyle gönderilen check-in acil vaka açıyor; o vakada plan/mesaj üretimi kapalı (409); hiçbir LLM'e istek gitmiyor (testle kanıtlanıyor) |
| M15 | Yerel model katmanı (Ollama) | sistem | Wi-Fi kapalıyken plan taslağı yerel modelden 20 saniyenin altında geliyor ve "Yerel model" rozetiyle gösteriliyor |
| M16 | CSV/XLSX toplu içe aktarma | yönetici | 200 öğrencilik dosya tek yüklemede önizlemeye geliyor; hatalı satırlar satır numarası ve sebebiyle listeleniyor; sütun eşleme ekranı var; kimlik numarasına benzeyen sütun içeren dosya reddediliyor; onaydan sonra skorlama ve triyaj kendiliğinden çalışıyor; içe aktarma tek tıkla geri alınabiliyor |
| M17 | Veli şifresiz girişi | rehber → veli | Rehber tek kullanımlık bağlantı (QR) ve 6 haneli kod üretiyor; bağlantı ikinci kez kullanılamıyor; 72 saatte doluyor; 5 yanlış kodda kilitleniyor; URL'de kişisel veri yok (hepsi testle kanıtlanıyor) |

## 2. "Gelecek fazlar" olarak sunulacaklar (yapılmayacak, slaytta yer alacak)
- e-Okul/EUS ile doğrudan entegrasyon (kurumsal izinle). CSV/XLSX içe aktarma MVP'de var (M16)
- SMS / WhatsApp Business ile gerçek mesaj gönderimi
- Müdahale etkisinin nedensel ölçümü (okul içi A/B testi)
- Mentor eşleştirme (D fikri) ve MESEM modülü (E fikri)
- Rehberin görüşme notundan otomatik özet
- İl bazında veri izolasyonu ve okul sunucusunda tam kurulum (yerel model katmanı MVP'de zaten var)
- Veli mesaj kartında "sesli dinle" düğmesi: MVP'de esnek ek (tarayıcının metin okuma özelliği, cihazda o dilin sesi varsa). Bütün diller için kayıtlı ses veya sunucu tarafı seslendirme gelecek faz
- Veli bağlantısının SMS ile gönderimi (MVP'de rehber ekranındaki QR)
- Müdahalenin "ne işe yaradı?" takibi: 3 hafta sonra önce/sonra karşılaştırması (korelasyon olarak, nedensellik iddiası olmadan; MVP'de vakit kalırsa)
- Deneysel dillerin anadili konuşanlarca doğrulanıp "doğrulanmış" düzeye çıkarılması
- Okul SSO / e-Devlet ile kimlik doğrulama

## 3. 24 saatlik yol haritası (4 kişi)
Kişiler: **P1** Frontend, **P2** Backend, **P3** AI/ML + veri, **P4** Ürün/UX + QA + Sunum. Ajan eşleşmeleri 09 numaralı belgede.

| Saat | P1 Frontend | P2 Backend | P3 AI/ML | P4 Ürün/QA/Sunum |
|---|---|---|---|---|
| 0-1 | Repo kurulumu, Next.js + shadcn iskeleti | FastAPI iskeleti, DB modelleri | Sentetik üreteç parametreleri | Demo senaryosu ve rol menüleri kesinleşiyor |
| 1-4 | Rol layout'ları ve menü tablosu (M1) | Auth/JWT, tohum verisi, RBAC, rol bazlı yanıt şemaları (M1) | `sentetik.py` (özürlü/özürsüz, Türkçe notu mekanizması, 200 öğrencilik CSV) + `egit.py` v1 + açıklama (M2) | Tel kafes (wireframe), check-in gizlilik metni, öğretmen öneri şablonları, veli mesajı yazım rehberi |
| 4-8 | İçe aktarma ekranı, öğretmen destek önerileri, rehber triyaj ve vaka listesi (M16, M3, M4) | CSV/XLSX içe aktarma (M16), triyaj servisi (M4), kırmızı bayrak kuralı (M14), OpenAPI istemcisi | Adalet metrikleri + yanlılık teşhisi + kör nokta (M9, M13 arka uç) | Erişilebilirlik kontrolü, kırmızı bayrak ekran metinleri, ilk uçtan uca deneme |
| **8** | **Kontrol noktası 1:** içe aktarma → triyaj → öğretmen/rehber akışı uçtan uca çalışıyor mu? Çalışmıyorsa kesme listesine geçilir | | | |
| 8-13 | Plan/mesaj ekranları, geri çeviri görünümü (M5, M6) | LLM geçidi: zincir, devre kesici, doğrulayıcı; Claude + şablon sağlayıcıları | İstemler, okul dışı katalog (M11), yardım tercihi girdisi (M12), 10 vakalık değerlendirme seti | Yasaklı kelime listesi, kolay okunur Türkçe, İngilizce ve (bulunursa gözden geçirenle) Arapça kontrolü |
| 13-16 | Veli mesaj kartı + bağlantı/kod girişi, öğrenci check-in, acil vaka ekranı (M7, M17, M8, M14) | Mesaj onay/yanıt, veli bağlantısı (M17), check-in, **yerel model sağlayıcısı (M15)**, internet kesme testi | Yeniden skorlama, model kartı, yerel modelle 10 vakalık setin tekrarı | Playwright ile demo akışı testi, telefon-hotspot ve QR testi |
| **16** | **Kontrol noktası 2:** bütün akış uçtan uca çalışıyor mu? Yeni özellik dondurulur | | | |
| 16-20 | Yönetici adalet paneli (teşhis, v1/v2), kör nokta, kapasite ve huni, sistem durumu (M9, M10, M13) | Demo modu (M10), güvenlik duvarı ve kapı kontrolü (`04` 10.2), yükleme ve bağlantı güvenliği kontrolü (`04` 10.3) | Model v2 (Türkçe notu ayrı ele alınmış) + UCI ile LR ve GBM karşılaştırması | Slaytlar ve jüri soru-cevap provası |
| 20-23 | Cilalama, responsive kontrolü (375 / 768 / 1280 px) | Yerel modeli belleğe alma (`keep_alive`), log kontrolü, `pip-audit` / `npm audit` | Önbelleğe alınmış demo yanıtları | **İki tam demo provası**, süre tutma |
| 23-24 | Dondurma | Dondurma | Dondurma | Yedek video kaydı ve sunum |

## 4. Kesme listesi (saat 8 veya 16 kontrolünde geride kalınırsa, sırayla)
**Hiçbir koşulda kesilmeyenler:** kırmızı bayrak protokolü (M14), insan onayı, yasaklı kelime denetimi, skorun veli/öğrenciden gizlenmesi, **rol bazlı bilgi izolasyonu** (öğretmen skor ve check-in görmez), **check-in verisinin veli mesajına girmemesi**. Bunlar güvenlik kuralı, özellik değil. Veli bağlantısı (M17) kesilebilir ama yarım uygulanamaz: ya bütün güvenlik önlemleriyle vardır ya hiç yoktur.

1. Esnek ekler (zaten MVP dışı): "sesli dinle" düğmesi, "ne işe yaradı?" takibi.
2. Deneysel diller → veli dil seçimi yalnızca doğrulanmış dillerle (Türkçe, Arapça, İngilizce) sınırlanır (mimari açık uçlu kalır, yalnızca seçim kutusu daralır).
3. Öğrenci paneli → yalnızca check-in formu kalır, "hedeflerim" sayfası çıkarılır.
4. "Ne olur?" simülasyonu → çıkarılır; adalet panelinde teşhis ve v1/v2 karşılaştırması kalır.
5. Müdahale hunisi → tek bir sayı kartına iner. Kör nokta → yalnızca "sessiz öğrenciler" listesi kalır.
6. Sütun eşleme ekranı → yalnızca KÖPRÜ şablonu kabul edilir; önizleme, satır doğrulama, kimlik numarası reddi ve geri alma kalır.
7. Model v2 karşılaştırması → panelde teşhis metni ve öneri kalır; v2 sonuçları slaytta gösterilir.
8. Veli bağlantısı (M17) → demoda veli de rol değiştiriciyle girer; bağlantı akışı slaytta anlatılır.
9. Yerel model katmanı (M15) → zincir Claude → önbellek → şablon olarak kalır.
10. Arapça ve İngilizce → yalnızca Türkçe kalır, diğerleri "gelecek faz" olur.
11. Gerçek LLM → yalnızca önbellek ve şablon kullanılır (demo yine çalışır).

## 5. Canlı demo senaryosu (5 dakika)
**Persona:** Deniz, 9. sınıf öğrencisi. Sentetik veride son 3 haftada 5 gün özürsüz devamsızlık var (önceki ay 0), matematikte iki düşük yazılı var, check-in'deki aidiyet puanı 2/5'e düşmüş, yardım tercihi "matematikte birinin bana göstermesi". Ailesi Arapça mesaj almayı seçmiş.

| Süre | Ekran / rol | Ne gösteriliyor | Jüriye verilen mesaj |
|---|---|---|---|
| 0:00-0:20 | Slayt | "Türkiye erken okul terkinde Avrupa'da 1. (%17,9). MEB tespit sistemi kuruyor. Ya tespitten sonra?" [K2][K4][K13] | Sorun kanıtlı, boşluk net |
| 0:20-0:45 | **Yönetici** (masaüstü) | Okulun dışa aktardığı dosya (sentetik) sürükleniyor → önizleme: "200 öğrenci, 2 hatalı satır (satır 47: devamsızlık negatif)" → onay → skorlama ve triyaj kendiliğinden çalışıyor | Öğretmene ek veri girişi yükü yok; okulun zaten tuttuğu veri |
| 0:45-1:10 | **Öğretmen** | Destek önerileri: skor yok, renk yok. "Deniz: son 3 haftada 5 gün özürsüz devamsızlık (önceki ay 0). Öneri: ders çıkışında 2 dakikalık kısa bir sohbet." → "Rehbere danış" | Öğretmene etiket değil eylem veriyoruz; beklenti etkisini (Pygmalion/Golem) tasarımla önlüyoruz |
| 1:10-2:00 | **Rehber** | Haftalık triyaj: "Bu hafta 8 vaka (kapasiteniz 8), 21 öğrenci öğretmen takibinde, 3 bekleyen." Deniz açılıyor: ilk 3 faktör + öğrencinin sesi → "Plan taslağı üret" → plan: "1) Rehber görüşmesi (bu hafta) 2) Matematik DYK 3) Akran mentoru" → bir madde düzenlenip onaylanıyor | Alarm yorgunluğu yok: iş yükü rehberin kapasitesine göre kesiliyor; YZ taslak yazıyor, kararı insan veriyor [K16] |
| 2:00-2:35 | **Rehber** | Veli mesajı Arapça, yanında Türkçe geri çevirisi; okul dışı bir kaynak (belediye etüt merkezi); teşhis dili yok, skor yok, check-in bilgisi yok; son cümle somut adım. Onayla → QR kod ve 6 haneli kod | Kanıtlı kaldıraç: veli kanalı [K10][K11]; rehber okuyamadığı metni körü körüne onaylamıyor |
| 2:35-3:05 | **Veli** (gerçek telefon) | QR okutuluyor → kod giriliyor → tek ekran: Arapça mesaj ve Arapça düğmeler → "Perşembe görüşmeye geleceğim" | Şifre yok, uygulama yok, kayıt yok; velinin dilinde tek kart |
| 3:05-4:05 | **Yönetici** | Adalet paneli: "Göç geçmişli öğrencilerde yanlış alarm oranı belirgin biçimde yüksek. En büyük kaynak: Türkçe dersi notu." → v1 ve v2 yan yana: fark kapanıyor, kaçırılan öğrenci artmıyor, genel AUC'deki kayıp gösteriliyor | "Eşiği kaydırıp göçmen öğrenciyi desteksiz bırakmadık; yanlılığın kaynağını bulup düzelttik" [K19][K20] |
| 4:05-4:35 | **İnternet kesiliyor** | Dizüstünün Wi-Fi'ı kapatılıyor → plan yeniden üretiliyor, rozet "Yerel model" → (gerekirse) demo modu ile şablon | Dayanıklılık + "veri okuldan çıkmadan da çalışır" |
| 4:35-5:00 | Slayt | İş modeli, EUS'u tamamlayan katman, gelecek fazlar | Startup potansiyeli |

**Demo kuralları:**
- Sunumda rol değiştirici kullanılacak; şifre yazılmayacak.
- Demo öncesinde yedek video kaydı hazır olacak.
- Veli ekranı gerçek bir telefonda, ekibin kendi hotspot'u üzerinden dizüstünün yerel adresine QR kodla bağlanarak açılacak. Bağlantı sorununda tarayıcının mobil görünümü kullanılır.
- Anlatım: "Demo bu dizüstündeki yerel sunucuda, üretimde kullanılacak aynı konteynerlerle çalışıyor." Bulutta çalışıyormuş izlenimi verilmez.
- Kırmızı bayrak protokolü canlı demoda **gösterilmez** (hassas konu, süre); slaytta ve jüri sorusunda anlatılır, testle kanıtlandığı söylenir.
- Adalet panelindeki oranlar **sentetik verinin bilinçli olarak kurulmuş mekanizmasından** geliyor. Sunumda "gerçek okullarda göçmen öğrencilerde şu kadar fazla alarm var" gibi bir iddia kurulmaz; gösterilen şey yöntemin yanlılığı bulup kaynağına inebildiği.
- Demoda yüklenen dosya sentetik; ekranda "e-Okul dosyası" denmez, "okulun dışa aktardığı dosya" denir (e-Okul çıktı biçimi doğrulanmadı, `04` 10.3).
