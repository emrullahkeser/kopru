# PROGRESS — Orkestratör Durum Kaydı

> Bu dosyaya yalnızca orkestratör yazar. Her iş paketinden sonra güncellenip commit'lenir.
> Biçim: Faz / Biten / Süren / Sıradaki / Engeller / Notlar.

## Faz
**UYGULAMA** (20.12.2026'dan beri; kullanıcı geçiş denetimi raporunu onayladı).

## Son güncelleme
20.12.2026 (9. tur): Geçiş denetimi çalıştı; 8 plan açığı ve küçük çelişkiler kapatıldı (ADR-045). Kullanıcı onayıyla faz UYGULAMA oldu. Node.js 26.15.1 ve betik izni hazır. Paketler tek personaya bölündü.
20.12.2026 (8. tur, ek): Yeni oturum için kısa komut tanımlandı: "başla" / "devam" faza göre yorumlanır (`CLAUDE.md` 0.3, `docs/11` 3).
20.12.2026 (8. tur): **Kapsam değişti (ADR-032).** KÖPRÜ artık rehber görüşmelerini rızayla ve yerelde analiz eden, üç eksenli kart üreten karar destek altyapısı (roller: rehber, öğrenci, veli). Kullanıcı iki adımlı mimari tarifini verdi; birleşik mimari onaylandı: Python/FastAPI + Next.js monorepo, SQLite, Docker/Redis yok (ADR-036); ses tonundan duygu sinyali koşullarla (ADR-033); kaynak uyumsuzluğu, yalan etiketi yok (ADR-035); kalibrasyonla kişisel referans (ADR-042); acil durum kuralı (ADR-038); şifreli kasa ve ses saklama (ADR-039); öğrenci üstlenme ve görünürlük (ADR-040); ölçekler yaşa göre (ADR-041); tahmin değil destek (ADR-043); doğrulama laboratuvarı (ADR-044). Eski kapsam `docs/arsiv/`'e taşındı. Yeni M1-M20. K84-K100 eklendi.
19.12.2026 (7. tur): SPSS lisansı gerekmiyor: Python ana analiz + R'de ücretsiz `Rrepest`/`intsvy`/`survey` çapraz kontrolü + OECD'nin yayımladığı Türkiye değerinin yeniden üretilmesi (ADR-029). Yanıt kalitesi katmanı (M25, ADR-030) ve zorbalığın çok kaynaklı doğrulanması (M26, ADR-031) eklendi. Kullanıcı veri giriş alanı açıldı: `docs/kullanici-verileri/` (ilk dosya: OECD PISA 2022 Türkiye oranları). K77-K83 eklendi (82 kaynak); jüri soruları 39; kesme listesi 19 adım.
19.12.2026 (6. tur): Başlık sadeleşti: "okuldan kopmaya başlayan öğrenciyi erken fark eden; öğretmeni, aileyi ve rehberi aynı destek planında buluşturan, insan denetimli YZ sistemi"; kalite alt sorunların ölçülebilir sonucuyla gösterilir (ADR-026). Okul güvenliği ve erken destek (M23, ADR-027): şiddet tahmini ve gizli izleme yerine endişe bildirimi, insan ekibin tehdit değerlendirmesi, zorbalık ölçümü, bütün velilere güvenli saklama bilgisi. Gerçek veriyle doğrulama (M24, ADR-028): PISA 2022 Türkiye ve UCI analizleri, güven aralıkları. Kesintisiz çalışma protokolü (`docs/11`). K64-K76 eklendi (75 kaynak); jüri soruları 37; kesme listesi 17 adım. Kullanıcı ölçek katmanını (ADR-024) gerçekçi olması koşuluyla onayladı.
19.12.2026 (5. tur): Kimlik Tema 3 merkezli yapıldı: okul, aile ve öğretmen arasındaki kopukluğu kapatan, adaleti ölçen ekosistem; okul terki kuzey yıldızı metrik (ADR-022). Eklenenler: müdahale adaleti (M18), ailenin sesi (M19), yapısal sinyal (M20, ADR-023), geçerli ölçek katmanı ve üçgenleme (M21, ADR-024; kullanıcının önerdiği zekâ testi gerekçeleriyle reddedildi, yerine Türkçe uyarlamalı aidiyet/bağlılık ölçekleri), YZ ve veri güvenliği paketi (M22, ADR-025). K57-K63 eklendi; kesme listesi 16 adım; jüri soruları 34; demo yeniden yazıldı.
19.12.2026 (4. tur): Kullanıcı düzeltmeleri: İngilizce doğrulanmış dil, arayüz yalnızca Türkçe (ADR-017); gerçek alan uzman desteği zorunlu; gerçek alan testi ayrı aşama; GitHub'a push yok. Altı maddelik eleştiri plana işlendi: rol bazlı bilgi izolasyonu, kapasite odaklı triyaj, check-in güven sözleşmesi (ADR-018); eşik kaydırıcısı kaldırıldı, yanlılık kaynağı teşhisi (ADR-019); CSV/XLSX içe aktarma ve özürlü/özürsüz devamsızlık (ADR-020, M16); veli şifresiz girişi (ADR-021, M17). K54-K56 eklendi. Jüri soruları 29. Ardından özetler eşitlendi: `00` (tek paragraf, tasarım ilkeleri tablosu, açık kararlar, gerçek alana bırakılanlar), `02` 6. bölüm ikinci genişletme, `04` mimari diyagram ve teknoloji tablosu, `06` Risk 3, `07`, `10` A listesi, `REQUIREMENTS.md` ortam değişkenleri; özetlerin her turda güncellenmesi `CLAUDE.md` ve `docs/10` C bölümüne kural olarak yazıldı.
19.12.2026 (3. tur): Dil desteği açık uçlu yapıldı (ADR-014); yerel model indirme ertelendi (ADR-015); KVKK yurt dışına aktarım yaklaşımı (ADR-016); kırmızı bayrak için ekip içi kısa denetim kararı (ADR-012 güncellemesi); git deposu kuruldu, devir kuralları `CLAUDE.md` 0. bölüm 4. maddeye yazıldı.
Önceki tur (2. tur): Avenor teyidi, LLM zinciri (ADR-010), ağ güvenliği (ADR-011), kırmızı bayrak (ADR-012), M11-M15 (ADR-013), `docs/10`.

## Biten
- [x] İlk araştırma (`docs/01`), eski kapsamın planlaması (`docs/arsiv/`)
- [x] Yeni kapsamın planı: `docs/00`, `03`-`08`, `10`, `11`, `REQUIREMENTS.md`, `CLAUDE.md`, ADR-032 - ADR-044, personalar, `.env.example`, `requirements*.txt`
- [x] Geçiş denetimi (`docs/10` B) ve ADR-045 düzeltmeleri
- [x] **P0a Sanal ortam ve PyTorch** (20.12.2026): Python 3.13.14, torch/torchaudio 2.11.0+cu128, torchcodec 1.0.0, ctranslate2 4.9.4, `av` 18.1.1 (19.x faster-whisper 1.2.1 ile uyumsuz). GPU hesabı CPU ile eşleşiyor, `pip check` temiz. `scripts/kurulum.ps1` (`-YapayZeka`, `-EnvAtla`) çalışıyor; `-YapayZeka` ile tek seferde sıfırdan kurulum ve gerçek web/seed dalları henüz sınanmadı. `guvenlik-etik` incelemesi P0b ile birlikte yapılacak.
- [x] **P2a Menü ve metinler** (20.12.2026): `apps/web/lib/menu.ts`, `docs/ux/` (5 dosya). İnceleme: `docs/inceleme/2026-12-20-P2a.md` (kritik 1, yüksek 9); metin bulguları düzeltildi, yeniden incelemede kritik kapandı ve paket kabul edildi. N1-N3 metinleri eklendi. P4a: ses tonu izni yalnızca kişinin kendi ses iznine bakar; ses izninin artık geçerli olmadığı, kimin çektiği belirtilmeden atanmış rehbere bildirilir. P7a: denetimi tamamlanmayan görüşme sayısının tanımı `docs/ux/metinler.md` içinde (N4). Okul kapalıyken acil uyarı metnini (`acil.ulasilamiyor`) gerçek alandan önce psikolojik danışman gözden geçirmeli.
- [x] **P1a API iskeleti** (20.12.2026): config, SQLite (WAL), 26 tablo, AES-GCM alan şifreleme, hash zincirli denetim, işçi iskeleti, seed. Başlatma: `apps/api` içinde `python -m app.main`. Elle sınandı; kalıcı testler yazılıyor.

## Süren
**HIZLI DEMO PLANI (ADR-048) — yeni oturum doğrudan bunu uygular, en çok ~1 saat.** Başka paket açma; token tasarrufu için az ajan, büyük paket, kısa rapor.

Durum (20.12.2026 sonu): P0a, P0b, P1a, P1b, P2a, P2b-1, P3 bitti; 563 test geçiyor. P3 incelemesi kapandı (K1, O10). Ollama modeli indirmesi önceki oturumda başlatıldı; `ollama list` ile bak, yoksa veli taslağı şablonla gider (demo için yeterli).

**H1 [backend] (~25 dk, H2 ile PARALEL)** `apps/api` içinde, `DEMO_MODE=true` varsayımıyla:
1. Y1: giriş sınırı muafiyeti yalnızca cihaz çerezinin kendi hesabına (`sub`) tanınır.
2. `POST /rehber/gorusmeler` (multipart: `ogrenci_id`, `ses`) → rıza denetimi → mock hat EŞZAMANLI çalışır (işçi yok): `app/ai` mock'ları → acil kural motoru (`services/acil/`, sözlük v1'i okur; LLM yok) → basit kart. Yanıt: `{gorusme_id}`.
3. `GET /rehber/gorusmeler/{id}` → `{durum, bolumler:[{baslangic,bitis,konusmaci,metin_maskeli,stt_guven}], acil:[{kural_kodu,kategori,bolum_sira,not}], kart:{eksen1:[...],eksen2:{...},eksen3:{aksiyon,gerekce}}}`. Maskeleme: mock NER adlarını `[AKRAN_1]` gibi etiketle değiştir.
4. `GET /rehber/acil` (açık uyarılar), `POST /rehber/acil/{id}/goruldu`.
5. `POST /rehber/veli-talepleri` (`ogrenci_id`, `destek_turu`) → Jinja2 şablon taslağı, `onay_bekliyor`; acil vakada 409. `POST /rehber/veli-talepleri/{id}/onayla` (metin düzenlenebilir). `GET /veli/mesajlar` yalnızca `onaylandi`.
6. Her yeni uç için en az bir test; `pytest` yeşil.

**H2 [frontend] (~25 dk, H1 ile PARALEL)** `apps/web`, yukarıdaki sözleşmeye göre (tipleri elle yaz; `packages/shared` üretimi sonra):
1. Giriş ekranı (`/giris` → `POST /api/auth/giris`), rol yönlendirmesi; rol yerleşimleri sunucuda rolü denetlesin (O4).
2. Rehber: Öğrenciler (liste, üstlen/bırak, kilitli satır), Görüşme yükle (dosya + öğrenci seç), Görüşme detayı (bölümler, acil kırmızı şerit + 112 / ALO 183 + "bu vakada yapay zekâ metin üretmez", üç eksenli kart), Bugün (açık acil uyarılar), Veli onay (taslak düzenle + onayla).
3. Veli: Mesajlar (yalnızca onaylı).
4. Y2: rehber yerleşiminde kalıcı "Demo modu: sonuçlar sentetik" şeridi.
5. `npm run tip-denetimi`, `lint`, `build` temiz.

**H3 [qa-test] (~10 dk, H1+H2 bitince)** `apps/api/tests` + elle duman: seed → rehber girişi → `eval_lab/senaryolar` acil ve olağan senaryosunun mock sesiyle yükle → kart ve acil uyarı → veli talebi → onay → veli girişi → mesaj. Acil vakada LLM/şablon taslağının 409 verdiğini doğrula. Sonra guvenlik-etik yalnızca `CLAUDE.md` 4. bölüm 3, 4, 5, 6, 9, 17. kuralları kontrol eder (kod okuma, 5 dk).

**Bitince:** `PROGRESS.md` güncelle, commit (push yok). Demo komutu: `apps/api` içinde `python -m app.seed` sonra `python -m app.main`; `apps/web` içinde `npm run dev`.

**Bekleyen kullanıcı kararları (hackathon sonrası):** Y3/O2 şifreleme kapsamı, O1 HMAC denetim zinciri, O5 birden çok veli, N1/N2 sözlük (P5b öncesi). Ayrıntı: `docs/inceleme/2026-12-20-P0a-P1-P2b1-P3.md`. Backend'e bekleyen küçük işler: `requirements-ai.txt` sabitleme (`eval_lab/p0/RAPOR.md` 7), `.env.example` model adları (ADR-047), `VERI_SAKLAMA_SONU`.

## Sıradaki (hackathon sonrası; ADR-048 ile ertelendi)
1. **P2b-2 [frontend]** Giriş ve öğrenci listesi ekranları, `packages/shared` tip üretimi (M1-M3).
2. **P4a [backend]** Rıza, türe göre silme, DEK yönetimi (M4, M10). **P4b [backend]** Görüşme yükleme, şifreli disk, iş tablosu, işçi, saklama görevi, yazılı not, yeniden deneme (M6).
3. **P5a [ai-ml]** Gerçek VAD, konuşmacı ayırma, STT, NER adaptörleri (M7, M8). **P5b [backend]** Acil kural motoru, maskeleme, kasa, `dokum_kural_maske` işi (M9, M10).
4. **P6 [ai-ml]** Sinyaller, referans çizgisi, `rubric_v1`, kaynak uyumsuzluğu, kart (M5, M11, M12).
5. **P7a [backend]** Acil kuyruğu, vaka ve SLA, trend uçları, görüşme istekleri (M9, M13, M14, M17). **P7b [frontend]** Kart, acil, vaka ve trend ekranları (M12-M14).
6. **P8a [backend]** Veli onay akışı, LLM zinciri, özet taslağı, ölçek modülü (M15, M16, M18). **P8b [frontend]** Veli ve öğrenci portalı, onay kutusu, ölçek ekranları (M15-M18).
7. **P9a [ai-ml]** `eval_lab`: veri hazırlama, beş ölçüm, akustik katkı, rapor (M19). **P9b [frontend]** Kalite raporu ve sistem durumu ekranları (M19, M20).
8. **P10a [qa-test]** Uçtan uca Playwright, internet kesme ve demo modu testi. **P10b [guvenlik-etik]** Genel inceleme. **P10c [demo-pitch]** Prova ve yedek video.

Her uygulama paketinden sonra `qa-test` ve `guvenlik-etik` döngüsü çalışır (`CLAUDE.md` 2).

## Engeller ve açık sorular
Ayrıntılı liste: `docs/10` A bölümü. Özet:
- **GPU uyumu doğrulanmadı** (RTX 5070 Ti, CUDA 12.8; P0).
- **Hugging Face erişim onayları:** pyannote ve Bilge-embedding-1B (A2.1).
- **Veri seti ve model lisansları** (A2.3, A2.4; `docs/kullanici-verileri/veri-lisanslari.md`).
- **ÇEDDÖ** açık adı (A2.6; `docs/kullanici-verileri/olcekler.md`); ortaokul ölçeği (analist).
- **Sentetik görüşme kayıtları ve acil durum test seti** ekip tarafından hazırlanacak (A3).
- **Claude Console erişimi** (A2.2); yoksa veli taslağı yerel/şablon.
- **Claude Code izinleri** kullanıcı tarafından ayarlanacak (A1.8).
- **GitHub uzak deposu:** bağlanmayacak; push yok (kullanıcı kararı, 19.12.2026).
- **P2a'nın bulduğu yedi kullanıcı kararı:** kullanıcı önerilerin hepsini kabul etti (20.12.2026) → ADR-046. İlgili paketler (P4a, P4b, P5b, P7a, P8a) başlarken ADR-046'yı okur. P4a: `VERI_SAKLAMA_SONU` değişkeni `.env.example` ve `REQUIREMENTS.md`'ye eklenecek. P1b: açık acil vakada bırakma 409 olmalı (kodda `ACIL_VAKA_ACIK` hatası var, testle doğrulanacak).
- **P2a'nın bulduğu teknik açıklar (ilgili paketin özetine eklenir):** ADR-039 süre dolunca akustik veriyi de silerken `docs/04` yalnızca sesi siliyor (P4a); `duraksama_oncesi_sn` akustik rıza yoksa boş kalmalı (P4b); rıza uçları saklama günü ve acil süresini, öğrenci detayı rıza durumunu döndürmeli (P4a); vaka gerekçesi gibi serbest alanlar maskelenmeli (P5b, P7a); kalibrasyon ayrı kayıt mı görüşmenin bölümü mü ve `notr_acilis` ucu (P4b); eksik uçlar: öğrencinin isteğinin durumu, velinin çocuk listesi, atanmış rehberin adı, tekrar doldurma daveti (P7a, P8a); `gorusme_tercihi`, `yanit_kodu` değerleri ve "aile" konusunun `destek_turu` karşılığı (P8a); 60 dakikalık oturumda uzun form kaybı (P1b, P8b). İncelemeden eklenenler: yazıya çevirme hata verirse acil denetimin yapılmadığı ekranda ve Bugün sayfasında görünmeli (P4b, P5b, P7b); yedek rehberin acil vakada yapabilecekleri tanımsız (P7a). Rıza ekranı yalnızca kişinin kendi kararını göstermeli; ses izni çekilince sona eren ses tonu izni karşı tarafa kimin çektiğini sızdırmamalı (P4a). Onaylanmamış özet taslağı `docs/04` 3.4 silme tablosunda yok (P4a). `kaynak` alanı yedek ve diğer rehberlerin uyarı şemasında olmamalı (P7a). Planda yapay zekâ taslağı olmadan veli mesajı yazma yolu yok (P8a). Bildirim yükümlülüğünün hukuki dayanağını analist doğrulamalı.
- **P1a'nın bulduğu açık noktalar:** denetim zinciri anahtarsız SHA-256, dosyaya yazabilen biri baştan hesaplayabilir (HMAC önerisi, güvenlik incelemesinde karara bağlanacak); `alt_puanlar_json`, kart eksenleri ve gerekçeler şifresiz (P5b, P6, P8a'dan önce karar); geri bildirim notu acil kuralın girişleri arasında değil (P7a); "ses henüz yüklenmedi" görüşme durumu yok (P4b); RDÖ alt boyut eşlemesi yer tutucu; `create_all` var olan tabloyu güncellemez, şema değişince geliştirme veritabanı silinip seed yeniden çalıştırılır; `scripts/baslat.ps1` P2b'den sonra yazılacak.

## Notlar
- **Yapay zekâ kodu için teknik kurallar (P0a ölçümü):** (1) ctranslate2/faster-whisper GPU'da kullanılmadan önce aynı süreçte `import torch` yapılır, yoksa `cublas64_12.dll` bulunamaz. (2) Sesler `av` veya `soundfile` ile bellekte çözülür; torchcodec dosya açamıyor (paylaşımlı FFmpeg DLL'i yok), bu yüzden pyannote ve torchaudio'ya dosya yolu verilmez. (3) Seed `apps/api` klasöründen `python -m app.seed` ile çalışır; `.env` ve `DATABASE_URL` depo köküne göre çözülmelidir.
- "Avenox" = Avenor (kullanıcı teyidi, 19.12.2026).
- Hackathon kuralları önceden geliştirmeyi kısıtlamıyor (kullanıcı teyidi, 19.12.2026). Kullanıcı kodlamayı sıfırdan açılan bir Claude Code oturumuyla yapacak ve oturumun yarıda kesilmemesini önemsiyor (`docs/11`).
- Kullanıcı önceliği: yenilikçilik, çözülen sorunun gerçekliği ve arkasındaki mühendislik; sunumda gerçek sayısal veri ve istatistiksel analiz.
- Demo dizüstü: RTX 5070 Ti Laptop GPU (12 GB VRAM), 32 GB RAM, Windows 11, Python 3.13.
- Kullanıcı kararları (20.12.2026): akustik duygu analizi ürünün içinde, AB kuralı bağlayıcı sayılmadı (girişim bakışı); 1. aşama kayıt sonrası, gerçek zamanlı 2. aşama; ses belli bir süre (varsayılan 7 gün) şifreli tutulur; bütün yaş grupları; evde kullanım modu yok; sınıf öğretmeni rolü yok; rehberler öğrenciyi listeden üstlenir, başkasınınki kilitli ve rehberi gizli; görüşme metni bilgisayardan çıkmaz (performans yeterse yerel). Yeni kodlama başka bir Claude hesabında açılacak (`docs/11` 2).
- Kullanıcı tercihleri: araştırma detaylı, acelesiz ve kaynaklı olmalı, uydurma kaynak yok; plan belgeleri her değişiklikte güncel ve tutarlı tutulmalı; kodlamaya geçişte önce eksik denetimi yapılıp kullanıcı uyarılmalı; internet kesintisine karşı tedbir ve güvenlik önemli.
- Kırmızı bayrak ve KVKK: hackathonda dış uzman yok, ekip içi kısa denetim; gerçek alan uygulamasında hukukçu ve psikolojik danışman desteği zorunlu (kullanıcı kararı). Gerçek alan testi ayrı bir aşama.
- Arayüz dili Türkçe. Çok dilli veli mesajı 2. aşama.
