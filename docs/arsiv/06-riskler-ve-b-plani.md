# 06 — Teknik Darboğazlar ve B Planı

## En kritik 3 mühendislik riski

### Risk 1 — LLM katmanının demo anında çökmesi
- **Neden olur:** Hackathon ağı yoğunlaşır, API kotası dolar, ilk yanıt 10-20 saniye sürer, çıktı şemaya uymaz ya da model isteği reddeder.
- **Etkisi:** Demonun en "YZ" görünen anı (plan ve mesaj üretimi) donar.
- **Önlem:**
  - Akış (streaming) kullanılacak; ilk kelimeler 1-2 saniyede ekranda olur.
  - Sistem istemi önbelleğe alınacak.
  - Kısa işler düşük `effort` ile çalışacak.
  - Structured outputs ile şema doğrulaması yapılacak; şema bozuksa bir kez yeniden denenecek.
  - Her yanıtta `stop_reason` kontrol edilecek.
- **B planı: dört katmanlı zincir (`04` 8.1):**
  1. **Claude API** (8 saniyelik zaman aşımı; art arda 2 hatada devre kesici 5 dakika boyunca bu katmanı atlar).
  2. **Yerel model** (Ollama, dizüstünün GPU'su; 20 saniyelik zaman aşımı). İnternet tamamen kesilse de plan ve mesaj üretimi sürer. Veri makineden çıkmaz.
  3. **Onaylı yanıt önbelleği:** Deniz senaryosu için önceden üretilmiş ve insan tarafından onaylanmış gerçek çıktılar diskte duruyor.
  4. **Şablon kütüphanesi** (faktörlere göre seçilen 12 şablon; Türkçe, Arapça, İngilizce).
  - **Demo modu anahtarı:** 1. ve 2. katman bilerek kapatılıp dayanıklılık gösterilebiliyor.
- **Bu B planının kendi riskleri:**
  - Yerel modelin Türkçe/Arapça kalitesi düşük olabilir → çıktı aynı doğrulayıcıdan ve insan onayından geçiyor; rehber "Yerel model" rozetini görüyor; model seçimi hackathon öncesinde 10 vakalık setle ölçülerek yapılıyor.
  - Yerel model GPU belleğini doldurabilir veya ilk istekte yavaş yüklenebilir → demo başlamadan model belleğe alınıyor (`keep_alive`); ekran kaydı ve tarayıcı dışında GPU kullanan uygulama kapatılıyor.
  - Model dosyası (~9 GB) hackathon ağında inmeyebilir → **hackathon öncesinde** indiriliyor (`docs/10`).
- **Sorumlu:** P2 (Backend). Saat 13'te internet kesme testi yapılacak (Wi-Fi kapatılır, akış uçtan uca denenir).

### Risk 2 — Sentetik veriyle model güvenilirliğinin sorgulanması
- **Neden olur:** Gerçek öğrenci verisi yok (KVKK, reşit olmayanlar). Jüri "modeliniz kendi ürettiğiniz veriyi tahmin ediyor" diyebilir.
- **Etkisi:** Hakimiyet ve sorgulama puanı düşer.
- **Önlem:**
  - Bunu saklamak yerine **açıkça çerçeveleyeceğiz**: "Bu bir doğruluk iddiası değil, bir hat ve iş akışı gösterimi."
  - Üretecin bütün varsayımları model kartında yazılı.
  - ABC eşikleri literatürden alındı [K14].
  - Gerçek ve kamuya açık bir veri setinde (UCI #697) aynı hat çalıştırılıp LR ile GBM karşılaştırması sayıyla gösterilecek [K21].
- **B planı:** Model eğitimi saat 4'e kadar biterse yukarıdaki plan uygulanır. Bitmezse **kural tabanlı ABC skoru** ile devam edilir (literatürdeki eşiklerle puanlama). Arayüz ve açıklamalar aynı kalır, çünkü risk servisi bir arayüz (interface) arkasında soyutlanmış durumda.
- **Sorumlu:** P3 (AI/ML).

### Risk 3 — Beş rol arayüzünün 24 saate sığmaması ve entegrasyon kayması
- **Neden olur:** Rol başına ayrı ekranlar yapılıyor. Kapsam 4., 5. ve 6. turlarda bilinçli olarak genişletildi (M16-M26; ADR-018 - ADR-031). Kod dışı işlerin ve analizlerin hackathondan önce yapılması bu riski azaltır (`11` 6. bölüm). Frontend ile backend arasında sözleşme uyumsuzluğu çıkabiliyor ("alan adı değişti, ekran kırıldı").
- **Etkisi:** Demo sabahı yarım kalmış ekranlar.
- **Önlem:**
  - Menüler tek bir **rol-menü tablosundan** üretiliyor; ortak bileşen kütüphanesi (shadcn) kullanılıyor.
  - OpenAPI'den otomatik üretilen tipli istemci var; sözleşme kayması derleme hatası olarak görünüyor.
  - Saat 8 ve 16'da kontrol noktaları var.
  - Saat 16'dan sonra yeni özellik dondurulur.
- **B planı:** 05 numaralı belgedeki kesme listesi (4. bölüm, 19 adım). Kırmızı bayrak, insan onayı, yasaklı kelime denetimi, rol bazlı bilgi izolasyonu ve check-in verisinin veli mesajına girmemesi hiçbir koşulda kesilmez. Veli bağlantısı kesilebilir ama yarım uygulanamaz. Rol değiştirici sayesinde auth sorunu demoyu durdurmaz.
- **Sorumlu:** P4 (Ürün/QA) zamanı tutar, P1 ve P2 uygular.

## Diğer riskler (daha düşük olasılık veya etki)
| Risk | Önlem / B planı |
|---|---|
| Telefonun dizüstüne bağlanamaması (ağ, güvenlik duvarı) | Ekibin kendi hotspot'u; güvenlik duvarında yalnızca 3000 kapısı için önceden test edilmiş kural; olmazsa veli ekranı tarayıcının mobil görünümünde gösterilir |
| Yerel sunucunun ağa fazla açılması (Ollama, PostgreSQL) | Yalnızca Next.js LAN'a açık; Ollama ve PostgreSQL 127.0.0.1'de; demo öncesi kapı taraması (`04` 10.2) |
| Kırmızı bayrak işaretinin kaçması veya yanlış alarm | Kasıtlı olarak geniş kural listesi (yanlış alarm tercih edilir); LLM'siz ve deterministik; sunumda "kriz tespit aracı değil, yönlendirme yardımcısı" diye çerçeveleniyor |
| Deneysel dillerde yanlış veya tuhaf çeviri (özellikle az kaynaklı dillerde) | "Deneysel" etiketi, zorunlu Türkçe geri çeviri, insan onayı; yerel model deneysel dilde kullanılmaz; Claude yoksa kolay okunur Türkçeye dönülür |
| Rehberin alarm yorgunluğu (sistemin ikinci haftada bırakılması) | Kapasite odaklı triyaj: rehber vakası okulun haftalık kapasitesini aşmıyor; orta düzey vakalar sınıf öğretmenine skorsuz öneri olarak gidiyor; bekleyen sayısı yöneticiye görünür (`04` 7.1) |
| Öğretmenin "riskli" etiketiyle öğrenciye karşı beklentisini düşürmesi | Öğretmen skor, seviye ve check-in görmüyor; yalnızca somut gözlem ve öneri (`04` 4.1); API yanıtında bu alanların olmadığı testle kanıtlanıyor |
| Öğrencinin check-in'e güvenmeyip her şeye "iyiyim" demesi | Görünürlük sınırı metni, gönüllülük, "önce yalnızca rehber" seçeneği, check-in verisinin veli mesajına hiç girmemesi (`04` 4.2) |
| Adalet sorununu eşik oynatarak "çözmek" (göçmen öğrenciyi desteksiz bırakmak) | Yöneticide eşik ayarı yok; yanlılık kaynağı teşhisi ve model sürümü önerisi; YNO de gösteriliyor (`04` 9. bölüm) |
| Hatalı veya zararlı dosya yükleme, gereksiz kişisel veri | Uzantı + içerik doğrulaması, boyut/satır sınırı, formül hesaplanmıyor, kimlik numarası sütunu reddediliyor, önizleme ve geri alma (`04` 10.3) |
| e-Okul'dan alınan dosyanın sütun biçiminin beklenenden farklı olması | KÖPRÜ şablonu + sütun eşleme ekranı; demoda "e-Okul dosyası" iddiası kurulmuyor |
| Veli bağlantısının ele geçirilmesi veya kod tahmini | Tek kullanımlık, 72 saatlik, özeti saklanan jeton + ayrı kanaldan 6 haneli kod; 5 yanlış denemede kilit; oran sınırı (`04` 10.3) |
| Devamsızlık yönetmelik sınırlarının değişmiş olması | Sınırlar kodda sabit değil, ayar; gerçek kullanımdan önce güncel Resmî Gazete metninden doğrulanacak [K54] |
| Yapısal sinyalin yanlış alarm üretmesi (çoklu test) | Benjamini-Hochberg (yanlış keşif oranı %10), en az 5 kişilik grup ve 4 etkilenen öğrenci; örüntüsüz veride yanlış sinyal oranı testle ölçülüyor (`04` 9.3) |
| Ölçek puanının etiket gibi kullanılması veya Türkçesi sınırlı öğrencide yanlış okunması | Yalnızca rehber görür; "teşhis" dili yok; dil yeterliliği notu; ölçek modele girdi değil, üçgenlemenin bir ayağı (`04` 4.5) |
| Ölçek kullanım izninin alınamaması | Altyapı ölçekten bağımsız; izin gelene kadar puanlar sentetik; gerekirse başka bir uyarlanmış ölçek |
| Velinin serbest notunda koruma gerektiren bir ifade | Kırmızı bayrak kural listesi velinin notuna da uygulanır; not LLM'e otomatik gitmez (`04` 4.4) |
| Müdahale adaleti panelinin küçük gruplarda kişiyi belli etmesi | 5 kişiden küçük grup ve adım gösterilmez |
| Adsız endişe bildiriminin kötüye kullanılması (bir öğrenciyi karalamak) | Adı geçen öğrenci için hiçbir şey otomatik değişmez; kaydı yalnızca ekip görür ve doğrular; bildirim sayısı yönetici panelinde toplu izlenir (`04` 4.6) |
| Yanıt kalitesi tespit edicisinin Türkçesi sınırlı veya yavaş okuyan öğrencileri daha çok "şüpheli" işaretlemesi | Hız eşiği dil grubuna göre ayarlanır [K83]; işaret oranı gruplara göre adalet panelinde izlenir; işaret yaptırıma yol açmaz (`04` 4.7) |
| Zorbalık doğrulama görüşmelerinin rehber kapasitesini aşması | Doğrulama görüşmeleri triyaj kapasitesine dahil (7.1); süreklileşmiş ve çok kaynaklı vakalar önce |
| Okul güvenliği modülünün "gözetim" olarak algılanması | Tahmin modeli, gizli izleme ve etiket yok; öğrenciye yalnızca olağan rehberlik görüşmesi görünür; sunumda bilerek yapılmayanlar açıkça anlatılır (ADR-027) |
| PISA analizinin beklenen ilişkiyi göstermemesi | Analiz planı önceden yazılır; sonuç ne çıkarsa o sunulur ve tasarımın etkilenen kısmı açıkça gözden geçirilir (ADR-028). Zayıf ilişki de bir bulgudur |
| PISA dosyasının büyüklüğü (yaklaşık 2 GB) ve değişken adlarının yanlış seçilmesi | Yalnızca gereken sütunlar okunur; değişken adları kodlama kitabından doğrulanmadan analiz başlamaz (`10` A2.9); R paketleriyle bağımsız çapraz kontrol ve OECD değerinin yeniden üretilmesi (ADR-029) |
| PostgreSQL kurulum sorunu | SQLModel ile tek satırlık geçişle SQLite |
| Arapça çıktının kalitesini doğrulayamamak | Rehber ekranında Türkçe geri çeviri; anadili konuşan biri bulunamazsa Arapça da "deneysel" etiketiyle gösterilir veya kesme listesine alınır |
| LLM'in teşhis veya suçlayıcı dil üretmesi | Sistem istemi kuralları, otomatik yasaklı kelime denetimi ve zorunlu insan onayı |
| İstem enjeksiyonu (öğretmen notuna gömülü talimat) | Serbest metin `<veri>` etiketi içinde gidiyor; araç yok; şema doğrulaması var |
| API anahtarının sızması | `.env` dosyası `.gitignore` içinde; `.env.example` dosyasında anahtar değeri yok; demo için sınırlı bütçeli ayrı anahtar |
| Ekipte limitlerin dolması veya makine değişikliği | `CLAUDE.md`, `PROGRESS.md` ve `REQUIREMENTS.md` ile başka makinede devam (09 numaralı belge) |
