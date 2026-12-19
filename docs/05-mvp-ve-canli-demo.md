# 05 — Hackathon MVP Kapsamı ve Canlı Demo Senaryosu

> **Kısıtlar:** 24 saat, 3-4 kişi ve Claude Code ajanları. Kural basit: **demo akışında görünmeyen hiçbir şey MVP'ye girmiyor.** Tek istisna güvenlik ve gizlilik kuralları (M14 kırmızı bayrak, rol bazlı bilgi izolasyonu): demoda gösterilmese de testle kanıtlanmak zorunda.
>
> **Kapsam notu (19.12.2026):** Ekip 24 saatin bu kapsamı taşıyabileceğini değerlendirdi ve kalite, güvenlik ve yapıdan ödün vermeden iş yükünü artırmayı seçti. M16 ve M17 eklendi; M3, M4, M8, M9 yeniden tanımlandı (ADR-018 - ADR-021). İkinci genişletmede ürünün kimliği Tema 3'e (adil ve güçlü eğitim ekosistemi) taşındı; M18-M22 eklendi (ADR-022 - ADR-025). Üçüncü genişletmede başlık sadeleşti, okul güvenliği (M23) ve gerçek veriyle doğrulama (M24) eklendi (ADR-026 - ADR-028); ardından yanıt kalitesi (M25) ve zorbalığın çok kaynaklı doğrulanması (M26) eklendi (ADR-029 - ADR-031). Kesme listesi buna göre yeniden sıralandı.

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
| M18 | Müdahale adaleti | yönetici | Huni gruba göre (göç geçmişi, veli dili, sosyoekonomik, cinsiyet) kırılıyor; her adımın dönüşüm oranı, en büyük kayıp adımı ve ilk temasa kadar geçen süre görünüyor; kayıp adımında o grubun en sık bildirdiği aile engeli yazıyor; 5 kişiden küçük grup gösterilmiyor |
| M19 | Ailenin sesi | veli → rehber | Veli kendi dilinde engel (çoklu seçim) ve görüşme tercihi (zaman, biçim, tercüman) bildiriyor; rehber uyan görüşme saatini öneriyor, veli onaylıyor; engel kodları plan istemine ve okul dışı kaynak eşlemesine giriyor; velinin notu kırmızı bayrak denetiminden geçiyor ve LLM'e otomatik gitmiyor |
| M20 | Yapısal sinyal | yönetici, öğretmen, rehber | Sentetik veride kurulan örüntü (bir servis güzergâhında pazartesi devamsızlığı) bulunuyor; Benjamini-Hochberg düzeltmesi uygulanıyor; örüntü kurulmamış veride yanlış sinyal oranı testle ölçülüyor; etkilenen öğrencinin risk düzeyi değişmiyor, yalnızca bağlam notu ekleniyor |
| M21 | Geçerli ölçek katmanı ve üçgenleme | öğrenci → rehber | Ölçek puanlama motoru ve referans aralığı (yayımlanmış norm veya okul dağılımı, hangisi olduğu ekranda); rehber ekranında model, ölçek ve öğretmen gözlemi yan yana ve uyum durumu; ölçek modele girdi değil; zekâ testi veya klinik araç yok |
| M22 | YZ güvenliği ve veri güvenliği paketi | sistem | En az 40 vakalık YZ güvenlik değerlendirme seti Claude ve yerel modelde çalışıyor, sonuç tablosu üretiliyor; LLM çıktısında kişisel veri taraması; hassas serbest metinler şifreli; denetim logu hash zinciriyle doğrulanabiliyor |
| M23 | Okul güvenliği ve erken destek | öğrenci, öğretmen, veli → rehber + müdür | Endişe bildirimi (öğrenci için adsız seçenekli) kural tabanlı aciliyet denetiminden geçiyor; tehdit ve silah kategorileri acil vaka açıyor; ekip kontrol listesi kaydı tutuluyor; bu vakalarda LLM uç noktaları 409 dönüyor; öğrenci, veli ve sınıf öğretmeni yanıtlarında "tehdit/risk" alanı yok; bütün velilere aynı güvenli saklama kartı gönderilebiliyor |
| M25 | Yanıt kalitesi katmanı | öğrenci → rehber | Dönem anketinde yönerge ve dürüstlük maddeleri, düz çizgi, ters madde tutarsızlığı, dil grubuna göre hız eşiği; sonuç güvenilir / şüpheli / geçersiz; şüpheli veri üçgenlemede ağırlık kaybediyor; kalite durumu öğrenci, veli ve öğretmene görünmüyor; enjeksiyon testinde geçerli yanıtlarda yanlış alarm ≤ %5 ve duyarlılık güven aralığıyla raporlanmış; işaret oranı gruplara göre adalet panelinde |
| M26 | Zorbalık: çok kaynaklı doğrulama | rehber, yönetici | Öz bildirim, endişe bildirimi, öğretmen gözlemi, devamsızlık örüntüsü ve rehber görüşmesi yan yana; görüşme sonucu (doğrulandı / tanım dışı / doğrulanamadı) kaydediliyor; doğrulanma oranı izleniyor; yönetici yalnızca yer/zaman bazlı toplu sıcak noktaları görüyor (k ≥ 5); akran adlandırma yok |
| M24 | Gerçek veriyle doğrulama ve kalite raporu | yönetici, sunum | PISA 2022 Türkiye analizi önceden yazılmış plana göre yapılmış, ağırlıklı ve tekrar ağırlıklı standart hatalarla odds oranı ve %95 güven aralığı raporlanmış; UCI'de LR, gradient boosting ve basit kural karşılaştırması bootstrap güven aralıklarıyla; sentetik veride 20 tohum kararlılığı; sonuçlar "Kalite Raporu" ekranında ve slaytta. **Hackathondan önce yapılır** |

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
| 0-1 | Repo kurulumu, Next.js + shadcn iskeleti | FastAPI iskeleti, DB modelleri | Sentetik üreteç parametreleri (bütün mekanizmalar: yanlılık, yapısal örüntü, aile engelleri) | Demo senaryosu ve rol menüleri kesinleşiyor |
| 1-4 | Rol layout'ları ve menü tablosu (M1) | Auth/JWT, tohum verisi, RBAC, rol bazlı yanıt şemaları, alan şifreleme ve log zinciri (M1, M22) | `sentetik.py` (günlük devamsızlık, servis güzergâhı, ölçek puanları, aile engelleri, 200 öğrencilik CSV) + `egit.py` v1 + açıklama (M2) | Tel kafes, check-in ve dönem anketi gizlilik metni, öğretmen öneri ve gözlem şablonları, veli engel seçenekleri, veli mesajı yazım rehberi |
| 4-8 | İçe aktarma ekranı, öğretmen destek önerileri, rehber triyaj ve vaka listesi (M16, M3, M4) | CSV/XLSX içe aktarma (M16), triyaj servisi (M4), kırmızı bayrak kuralı (M14), OpenAPI istemcisi | Adalet metrikleri + yanlılık teşhisi + kör nokta + yapısal sinyal (M9, M13, M20 arka uç) | YZ güvenlik değerlendirme setinin ilk 20 vakası (M22), erişilebilirlik kontrolü, ilk uçtan uca deneme |
| **8** | **Kontrol noktası 1:** içe aktarma → triyaj → öğretmen/rehber akışı uçtan uca çalışıyor mu? Çalışmıyorsa kesme listesine geçilir | | | |
| 8-13 | Plan/mesaj ekranları, geri çeviri görünümü, üçgenleme kartı (M5, M6, M21) | LLM geçidi: zincir, devre kesici, doğrulayıcı, çıktı tarafı kişisel veri taraması; Claude + şablon sağlayıcıları; ölçek puanlama servisi (M21) | İstemler, okul dışı katalog (M11), yardım tercihi ve aile engeli girdisi (M12, M19), 10 vakalık değerlendirme seti | Yasaklı kelime listesi, kolay okunur Türkçe, İngilizce ve (bulunursa gözden geçirenle) Arapça kontrolü; güvenlik setinin kalan 20 vakası |
| 13-16 | Veli mesaj kartı + bağlantı/kod girişi + "Bize Söyleyin", öğrenci check-in ve dönem anketi (yönerge maddesi ve madde süresiyle), endişe bildirimi formları, acil vaka ekranı (M7, M17, M19, M8, M14, M23, M25) | Mesaj onay/yanıt, veli bağlantısı (M17), aile servisi ve görüşmeler (M19), endişe bildirimi ve kalite göstergeleri (M23, M25), **yerel model sağlayıcısı (M15)**, internet kesme testi | Yeniden skorlama, model kartı, yerel modelle 10 vakalık set ve güvenlik setinin tekrarı | Playwright ile demo akışı testi, telefon-hotspot ve QR testi |
| **16** | **Kontrol noktası 2:** bütün akış uçtan uca çalışıyor mu? Yeni özellik dondurulur | | | |
| 16-20 | Yönetici adalet paneli (model adaleti, müdahale adaleti, v1/v2), yapısal sinyaller, kör nokta, kapasite ve huni, kalite raporu, sistem durumu (M9, M18, M20, M10, M13, M24); rehber zorbalık görünümü (M26) | Demo modu (M10), müdahale adaleti uç noktası (M18), güvenlik duvarı ve kapı kontrolü (`04` 10.2), yükleme ve bağlantı güvenliği kontrolü (`04` 10.3) | Model v2 + UCI ile LR ve GBM karşılaştırması; güvenlik değerlendirme raporu | Slaytlar ve jüri soru-cevap provası |
| 20-23 | Cilalama, responsive kontrolü (375 / 768 / 1280 px) | Yerel modeli belleğe alma (`keep_alive`), log zinciri doğrulaması, `pip-audit` / `npm audit` | Önbelleğe alınmış demo yanıtları | **İki tam demo provası**, süre tutma |
| 23-24 | Dondurma | Dondurma | Dondurma | Yedek video kaydı ve sunum |

**Yük notu:** Hackathon kuralları önceden geliştirmeyi kısıtlamıyor (kullanıcı teyidi). Bu yüzden gerçek veri analizleri (M24), sentetik üreteç ve model (M2), güvenlik değerlendirme vakaları (M22), iskelet (M1) ve metinler hackathondan önce yapılır; sıra ve kurallar `11-kesintisiz-calisma.md` 6. bölümde. Bu saat planı hackathon içindeki entegrasyon ve cilalama için çerçevedir; önceden yapılan her iş ilgili satırı hafifletir.

## 4. Kesme listesi (saat 8 veya 16 kontrolünde geride kalınırsa, sırayla)
**Hiçbir koşulda kesilmeyenler:** kırmızı bayrak protokolü (M14; velinin notuna uygulanması dahil), insan onayı, yasaklı kelime denetimi, skorun veli/öğrenciden gizlenmesi, **rol bazlı bilgi izolasyonu** (öğretmen skor, check-in ve ölçek görmez), **check-in verisinin veli mesajına girmemesi**, **YZ güvenlik değerlendirme setinin en az 20 vakası**, **LLM çıktısında kişisel veri taraması**, **endişe bildirimlerinin LLM'e gitmemesi** ve **"tehdit/risk" etiketinin öğrenci, veli ve sınıf öğretmeninden gizlenmesi** ve **yanıt kalitesi işaretinin hiçbir yaptırıma yol açmaması**. Bunlar güvenlik kuralı, özellik değil. Veli bağlantısı (M17) kesilebilir ama yarım uygulanamaz: ya bütün güvenlik önlemleriyle vardır ya hiç yoktur.

1. Esnek ekler (zaten MVP dışı): "sesli dinle" düğmesi, "ne işe yaradı?" takibi.
2. Deneysel diller → veli dil seçimi yalnızca doğrulanmış dillerle (Türkçe, Arapça, İngilizce) sınırlanır (mimari açık uçlu kalır, yalnızca seçim kutusu daralır).
3. Öğrenci paneli → "hedeflerim" sayfası çıkarılır.
4. "Ne olur?" simülasyonu → çıkarılır.
5. Kör nokta → yalnızca "sessiz öğrenciler" listesi kalır. Kapasite grafiği → tek sayı kartı.
6. Sütun eşleme ekranı → yalnızca KÖPRÜ şablonu kabul edilir; önizleme, satır doğrulama, kimlik numarası reddi ve geri alma kalır.
7. Yanıt kalitesi → yalnızca yönerge maddesi, düz çizgi ve hız göstergesi kalır; aykırılık indeksi ve zaman içi tutarlılık çıkarılır.
8. Dönem anketi ekranı → çıkarılır; ölçek puanları sentetik veriden gelir, üçgenleme kartı rehber ekranında kalır.
9. Yapısal sinyal → tek gruplama (servis güzergâhı) ve tek gösterge (özürsüz devamsızlık); öğretmen görünümü çıkarılır.
10. Model v2 karşılaştırması → panelde teşhis metni ve öneri kalır; v2 sonuçları slaytta gösterilir.
11. Zorbalık sıcak nokta görünümü → çıkarılır; rehberin çok kaynaklı görünümü ve doğrulama kaydı kalır.
12. Ailenin sesi → görüşme saati önerme/onaylama çıkarılır; engel ve görüşme tercihi bildirimi kalır.
13. Tehdit değerlendirme kontrol listesi ekranı → endişe bildirimi, acil yönlendirme ve 112/155 hatırlatması kalır; kontrol listesi slaytta anlatılır.
14. Alan şifreleme ve log zinciri → slaytta tasarım olarak anlatılır (güvenlik değerlendirme seti ve kişisel veri taraması kalır).
15. Veli bağlantısı (M17) → demoda veli de rol değiştiriciyle girer; bağlantı akışı slaytta anlatılır.
16. Müdahale adaleti → tek grup boyutu (veli dili) için huni ve kayıp adımı.
17. Yerel model katmanı (M15) → zincir Claude → önbellek → şablon olarak kalır.
18. Arapça ve İngilizce → yalnızca Türkçe kalır, diğerleri "gelecek faz" olur.
19. Gerçek LLM → yalnızca önbellek ve şablon kullanılır (demo yine çalışır).

## 5. Canlı demo senaryosu (5 dakika)
**Persona:** Deniz, 9. sınıf öğrencisi. Sentetik veride son 3 haftada 5 gün özürsüz devamsızlık var (önceki ay 0), matematikte iki düşük yazılı var, check-in'deki aidiyet puanı 2/5'e düşmüş, yardım tercihi "matematikte birinin bana göstermesi". Ailesi Arapça mesaj almayı seçmiş; annesi vardiyalı çalışıyor.

**Anlatının omurgası (Tema 3):** Sorun yalnızca öğrencinin okuldan kopması değil; okul, aile ve öğretmen arasındaki kopukluk. Okul terki bu kopukluğun en görünür sonucu.

| Süre | Ekran / rol | Ne gösteriliyor | Jüriye verilen mesaj |
|---|---|---|---|
| 0:00-0:20 | Slayt | "Türkiye erken okul terkinde Avrupa'da 1. (%17,9). Tespit var; okul, aile ve öğretmen arasındaki köprü yok." [K2][K4][K13] | Sorun kanıtlı, boşluk net |
| 0:20-0:45 | **Yönetici** (masaüstü) | Okulun dışa aktardığı dosya (sentetik) sürükleniyor → "200 öğrenci, 2 hatalı satır" → onay → skorlama, triyaj ve yapısal tarama çalışıyor → **yapısal sinyal:** "Servis güzergâhı 3: 6 öğrencinin pazartesi devamsızlığı birlikte arttı" | Veri girişi yükü yok; sorun bazen çocukta değil sistemde |
| 0:45-1:05 | **Öğretmen** | Destek kartı: skor yok. "Deniz: son 3 haftada 5 gün özürsüz devamsızlık. Öneri: ders çıkışında 2 dakikalık sohbet." → gözlem seçip "Rehbere danış" | Öğretmene etiket değil eylem [K56] |
| 1:05-1:55 | **Rehber** | Triyaj: "Bu hafta 8 vaka (kapasiteniz 8)". Deniz'de **üçgenleme:** model "yüksek", aidiyet ölçeği okul dağılımının alt %10'u, öğretmen gözlemi "derse katılım düştü" → "Üç kaynak uyumlu" → plan taslağı → düzenle, onayla | Karar YZ ile insanın ikilisine kalmıyor; geçerli bir ölçek üçüncü bağımsız kaynak [K57][K61] |
| 1:55-2:20 | **Rehber** | Arapça veli mesajı ve Türkçe geri çevirisi; okul dışı kaynak; onay → QR ve kod | Rehber okuyamadığı metni körü körüne onaylamıyor |
| 2:20-2:55 | **Veli** (gerçek telefon) | QR → kod → Arapça kart → "Bize söyleyin": **mesai saatleri** → görüşme tercihi: **hafta içi akşam, telefon** → rehber ekranında akşam saati önerisi düşüyor | Veli alıcı değil ortak; okul velinin neden gelemediğini ilk kez öğreniyor [K59] |
| 2:55-3:55 | **Yönetici** | Adalet paneli, iki sekme. **Model adaleti** (20 sn): fazla alarmın kaynağı Türkçe notu → v2. **Müdahale adaleti** (40 sn): "Arapça mesaj alan ailelerde mesaj açılıyor, ama görüşmeye gelme oranı belirgin biçimde düşük. Bu gruptaki en sık engel: mesai saatleri. Öneri: akşam ve telefon görüşme saatleri." | Adaleti yalnızca modelde değil, desteğin kime ulaştığında da ölçüyoruz |
| 3:55-4:25 | **İnternet kesiliyor** | Wi-Fi kapalı → plan yeniden üretiliyor, rozet "Yerel model" | Dayanıklılık + "veri okuldan çıkmadan da çalışır" |
| 4:25-5:00 | Slayt | **Sayılarla KÖPRÜ:** PISA 2022 Türkiye analizinin sonucu (odds oranı ve %95 güven aralığı, ne çıktıysa), model kalite raporu, okul güvenliği yaklaşımı ("tahmin değil davranış" [K64]), YZ güvenlik değerlendirme sonuçları (kaç saldırı vakası, kaçı engellendi), kırmızı bayrak, iş modeli | Güvenlik iddia değil, ölçülmüş sonuç |

**Demo kuralları:**
- Sunumda rol değiştirici kullanılacak; şifre yazılmayacak.
- Demo öncesinde yedek video kaydı hazır olacak.
- Veli ekranı gerçek bir telefonda, ekibin kendi hotspot'u üzerinden dizüstünün yerel adresine QR kodla bağlanarak açılacak. Bağlantı sorununda tarayıcının mobil görünümü kullanılır.
- Anlatım: "Demo bu dizüstündeki yerel sunucuda, üretimde kullanılacak aynı konteynerlerle çalışıyor." Bulutta çalışıyormuş izlenimi verilmez.
- Kırmızı bayrak protokolü canlı demoda **gösterilmez** (hassas konu, süre); slaytta ve jüri sorusunda anlatılır, testle kanıtlandığı söylenir.
- Adalet panelindeki (model ve müdahale adaleti) ve yapısal sinyaldeki oranlar **sentetik verinin bilinçli olarak kurulmuş mekanizmalarından** geliyor. Sunumda "gerçek okullarda göçmen öğrencilerde şu kadar fazla alarm var" gibi bir iddia kurulmaz; gösterilen şey yöntemin yanlılığı bulup kaynağına inebildiği.
- Demoda yüklenen dosya sentetik; ekranda "e-Okul dosyası" denmez, "okulun dışa aktardığı dosya" denir (e-Okul çıktı biçimi doğrulanmadı, `04` 10.3).
