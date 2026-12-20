# 00 — KÖPRÜ: Tek Sayfalık Özet (geçerli sürüm, ADR-032 sonrası)

**KÖPRÜ, rehber öğretmenin öğrenciyle görüşmelerini rızayla ve bilgisayardan çıkarmadan analiz ederek okuldan kopmaya veya riskli davranışlara yönelmeye başlayan öğrenciyi damgalamadan erken fark etmesine, nedenini anlamasına ve zamanını ihtiyaca göre ayırmasına yardım eden, insan denetimli bir karar destek altyapısıdır.**

## Problem
- Türkiye'de 2024'te 202.785 çocuk "suça sürüklenen" olarak güvenlik birimlerine geldi veya getirildi; 2025'te 196.308 (TÜİK verisi, haberlerden; bülten doğrulaması bekliyor) [K84]. Okulu tamamlamak suça karışmayı nedensel olarak azaltıyor [K85].
- Okul terki ve suça sürüklenme ortak köklerden besleniyor: aidiyet kaybı, zorbalık, güvenilir bir yetişkinin yokluğu. Bu köklere dokunan kişi rehber öğretmen, ama zamanı yetmiyor ve "iyiyim" diyen sessiz öğrenci gözden kaçıyor.
- Benzer "risk tahmin" sistemleri (çocuklar için suç riski tahmini, okul verisini polisle paylaşan programlar) damgalama ve hak ihlali nedeniyle kapatıldı [K86][K87]. İzlendiğini hisseden öğrenci kendini sansürlüyor [K88].

## Çözüm (tek akış)
1. **Rıza:** Öğrenci (ve 18 yaş altında veli) ses kaydı ve ses tonu analizi için ayrı ayrı rıza verir; gizliliğin sınırları baştan söylenir.
2. **Kalibrasyon:** İlk görüşmede 30-60 saniyelik nötr sorularla öğrencinin kendi olağan ses örüntüsü çıkarılır.
3. **Kayıt sonrası analiz:** Sessizlik ayırma, konuşmacı ayırma, Türkçe döküm, acil durum kuralı, maskeleme, ses tonu ve duraksama sapması, metin konuları.
4. **Üç eksenli kart:** Alt sinyaller ayrı ayrı, güven ve yanlılık kontrolü, kapılı aksiyon. Tek skor yok; iki bağımsız kaynak birlikte işaret vermeden "öncelikli" öneri yok.
5. **Rehber karar verir:** Vaka durumu, süre takibi, veli mesajı onayı, öğrenciye görünen özet ve hedefler.
6. **Kalite raporu:** Her iddia ölçülür; sentetik ve oyuncu verisinden gelen sayılar öyle etiketlenir.

## Tasarım ilkeleri
| İlke | Somut karşılığı | Belge |
|---|---|---|
| Analiz değil anlama | Çocuk puanlanmaz; rehbere neye bakacağı ve sinyalin güveni gösterilir | `04` 3.6, ADR-034 |
| Kendi olağanına göre | Ses tonu mutlak değil, öğrencinin referans çizgisine göre; kalibrasyon yetersizse hesaplanmaz | `04` 3.1, ADR-042 |
| Yalan dedektörü değil | Kaynak uyumsuzluğu yalnızca rehbere, olası nedenleriyle ve etiketsiz | `04` 3.7, ADR-035 |
| Acil durum önce | Kural tabanlı, anında; uyarı her zaman bir rehbere ulaşır; o öğrencide yapay zekâ metin üretmez | `04` 3.3, ADR-038, ADR-045 |
| Veri bilgisayardan çıkmaz | Ses ve döküm yerelde; Claude yalnızca maskeli yapılandırılmış alanla veli taslağı | ADR-037 |
| Şifreli kasa ve silme hakkı | Öğrenci başına anahtar, gerekçeli açma, değiştirilemez kayıt, rıza geri çekilince o türün anahtarı ve verisi silinir | `04` 3.4, ADR-039, ADR-045 |
| Tahmin değil destek | Suç tahmini, profil skoru, gizli kayıt yok; sürükleyen durumlar görünür kılınır | ADR-043 |
| Dürüst sayılar | Beş ölçüm + akustik katkı; güven aralığı ve veri kaynağı etiketi | `04` 9, ADR-044 |
| Yapay zekâ bileşenleri değiştirilebilir | Her bileşen adaptör + mock; demo modu GPU ve internet olmadan | ADR-036 |

## Hackathon kapsamı
Alt Tema 2: Okul Terkini Önleme, Duygusal ve Sosyal Destek. Alt Tema 3: Öğretmeni Güçlendirme. Roller: rehber öğretmen, öğrenci, veli. M1-M20 (`docs/05`). Teknoloji: Next.js + FastAPI monorepo, SQLite, yerel yapay zekâ (Silero VAD, faster-whisper, emotion2vec+, Türkçe gömme ve NER, Ollama), Claude yalnızca veli taslağı.

## Belge haritası
| Belge | İçerik |
|---|---|
| [04](04-muhendislik-mimarisi.md) | Mimari, işlem hattı, veri modeli, API, klasörler, doğrulama laboratuvarı |
| [05](05-mvp-ve-canli-demo.md) | M1-M20, demo akışı, saat planı, kesme listesi |
| [06](06-riskler-ve-b-plani.md) | Riskler ve B planları |
| [03](03-benzer-sistemler-ve-ozgunluk.md) | Benzer sistemler ve farkımız |
| [07](07-girisim-ve-buyume.md) | Girişim modeli |
| [08](08-juri-sorulari.md) | Jüri soruları |
| [10](10-hazirlik-ve-gecis-kontrolu.md) | İnsan hazırlıkları ve kodlamaya geçiş denetimi |
| [11](11-kesintisiz-calisma.md) | Yeni oturumu başlatma, kesintisiz çalışma |
| [DECISIONS](DECISIONS.md) | Kararlar (kapsam değişikliği tablosu + ADR-032 - ADR-045) |
| [kaynakca](kaynakca.md) | Kaynaklar ve doğrulama durumları |
| [kullanici-verileri/](kullanici-verileri/README.md) | Kullanıcının elle aktardığı bilgiler (ÇEDDÖ, OECD) |
| [01](01-arastirma-raporu.md), [09](09-ajan-orkestrasyonu.md) | İlk araştırma ve ajan orkestrasyonu |
| [arsiv/](arsiv/README.md) | Eski kapsam (geçerli değil) |

## Açık kararlar
1. ÇEDDÖ'nün açık adı ve kaynağı (kullanıcıdan bekleniyor).
2. Ortaokul için uygun, izinli bir ölçek (analist araştıracak).
3. Veri seti lisanslarının doğrulanması (TurEV-DB, CREMA-D, RAVDESS) ve emotion2vec+ lisansı.
4. ~~Model seçimi~~ P0b ile yapıldı (ADR-047); Bilge-embedding ve pyannote hazır hattı MVP sonrası karşılaştırma.
5. Ollama metin modeli seçimi (P0 ölçümü).

## Gerçek alana bırakılanlar
Gerçek öğrenciyle pilot, hukukçu ve psikolojik danışman desteği, KVKK aydınlatma ve açık rıza metinlerinin hukuki incelemesi, gerçek çocuk konuşmasında doğruluk ölçümü, ağız etiketli veriyle adalet ölçümü, AB pazarı için akustik modülü kapalı sürüm.
