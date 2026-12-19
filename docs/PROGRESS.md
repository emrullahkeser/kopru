# PROGRESS — Orkestratör Durum Kaydı

> Bu dosyaya yalnızca orkestratör yazar. Her iş paketinden sonra güncellenip commit'lenir.
> Biçim: Faz / Biten / Süren / Sıradaki / Engeller / Notlar.

## Faz
**PLANLAMA.** Kod yazılmadı. Kodlamaya geçiş, kullanıcı "kodlamaya başla" (veya kısaca "başla") dediğinde `docs/10` B bölümündeki denetimle ve kullanıcının onayıyla başlar.

## Son güncelleme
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

## Süren
- (yok; planlama kullanıcıdan gelecek geri bildirime açık)

## Sıradaki (kodlama fazı başladığında, sırayla)
0. **[orkestratör]** `docs/10` B denetimi → rapor → kullanıcı onayı → faz UYGULAMA.
1. **P0 [backend + ai-ml] Ortam ve GPU duman testi:** `scripts/kurulum.ps1` taslağı; PyTorch CUDA 12.8; faster-whisper GPU; Silero VAD; emotion2vec+ (FunASR) yükleme; pyannote erişimi; Bilge-embedding revizyon sabitleme ve model kartının okunması; Türkçe NER ve konuşmacı gömme adayı seçimi; Ollama modeli. Her model için VRAM ve dakika başına süre ölçümü → bu dosyaya; çalışan kombinasyonla `requirements-ai.txt` sabitlenir. Sorun çıkarsa B planı (`docs/06` T1-T2) ve gerekiyorsa ADR.
2. **P1 [backend]** `apps/api` iskeleti: config, db (SQLite WAL), modeller, Argon2id + JWT, RBAC, seed, öğrenci listesi ve üstlenme (M1-M3).
3. **P2 [frontend]** `apps/web` iskeleti: Next.js, shadcn, rol route grupları, `middleware.ts`, `/api` yeniden yazma, giriş ve öğrenci listesi; `packages/shared` tip üretimi. **[urun-ux]** `lib/menu.ts`, rıza metinleri, kalibrasyon soruları, uyumsuzluk ve güven metinleri (M1-M3, M4 metinleri).
4. **P3 [ai-ml]** Adaptör arayüzleri ve mock'lar; sentetik senaryo metinleri (5 profil); acil durum sözlüğü v1 ve mecaz sözlüğü (M7-M9 hazırlık).
5. **P4 [backend]** Rıza, görüşme yükleme, şifreli disk, iş tablosu, işçi süreci, saklama görevi (M4, M6).
6. **P5 [backend + ai-ml]** İşlem hattı: VAD, konuşmacı ayırma, STT, acil kural motoru, maskeleme ve kasa (M7-M10).
7. **P6 [ai-ml]** Sinyaller, referans çizgisi, `rubric_v1`, kaynak uyumsuzluğu, kart (M5, M11, M12).
8. **P7 [backend + frontend]** Kart ekranı, acil kuyruğu, vaka ve SLA, trend (M12-M14).
9. **P8 [backend + frontend]** Veli onay akışı ve LLM zinciri, öğrenci portalı, özet taslağı, ölçek modülü (M15-M18).
10. **P9 [ai-ml + frontend]** `eval_lab`: veri hazırlama, beş ölçüm, akustik katkı, rapor; kalite raporu ve sistem durumu ekranları (M19, M20).
11. **P10 [qa-test + guvenlik-etik + demo-pitch]** Uçtan uca Playwright; acil vakada LLM'e istek gitmediği testi; öğrenci/veli şema testleri; internet kesme ve demo modu testi; güvenlik incelemesi; prova ve yedek video.

## Engeller ve açık sorular
Ayrıntılı liste: `docs/10` A bölümü. Özet:
- **Node.js bu makinede yok** (engelleyici, A1.2).
- **GPU uyumu doğrulanmadı** (RTX 5070 Ti, CUDA 12.8; P0).
- **Hugging Face erişim onayları:** pyannote ve Bilge-embedding-1B (A2.1).
- **Veri seti ve model lisansları** (A2.3, A2.4; `docs/kullanici-verileri/veri-lisanslari.md`).
- **ÇEDDÖ** açık adı (A2.6; `docs/kullanici-verileri/olcekler.md`); ortaokul ölçeği (analist).
- **Sentetik görüşme kayıtları ve acil durum test seti** ekip tarafından hazırlanacak (A3).
- **Claude Console erişimi** (A2.2); yoksa veli taslağı yerel/şablon.
- **Claude Code izinleri ve PowerShell betik izni** kullanıcı tarafından ayarlanacak (A1.7, A1.8).
- **GitHub uzak deposu:** bağlanmayacak; push yok (kullanıcı kararı, 19.12.2026).

## Notlar
- "Avenox" = Avenor (kullanıcı teyidi, 19.12.2026).
- Hackathon kuralları önceden geliştirmeyi kısıtlamıyor (kullanıcı teyidi, 19.12.2026). Kullanıcı kodlamayı sıfırdan açılan bir Claude Code oturumuyla yapacak ve oturumun yarıda kesilmemesini önemsiyor (`docs/11`).
- Kullanıcı önceliği: yenilikçilik, çözülen sorunun gerçekliği ve arkasındaki mühendislik; sunumda gerçek sayısal veri ve istatistiksel analiz.
- Demo dizüstü: RTX 5070 Ti Laptop GPU (12 GB VRAM), 32 GB RAM, Windows 11, Python 3.13.
- Kullanıcı kararları (20.12.2026): akustik duygu analizi ürünün içinde, AB kuralı bağlayıcı sayılmadı (girişim bakışı); 1. aşama kayıt sonrası, gerçek zamanlı 2. aşama; ses belli bir süre (varsayılan 7 gün) şifreli tutulur; bütün yaş grupları; evde kullanım modu yok; sınıf öğretmeni rolü yok; rehberler öğrenciyi listeden üstlenir, başkasınınki kilitli ve rehberi gizli; görüşme metni bilgisayardan çıkmaz (performans yeterse yerel). Yeni kodlama başka bir Claude hesabında açılacak (`docs/11` 2).
- Kullanıcı tercihleri: araştırma detaylı, acelesiz ve kaynaklı olmalı, uydurma kaynak yok; plan belgeleri her değişiklikte güncel ve tutarlı tutulmalı; kodlamaya geçişte önce eksik denetimi yapılıp kullanıcı uyarılmalı; internet kesintisine karşı tedbir ve güvenlik önemli.
- Kırmızı bayrak ve KVKK: hackathonda dış uzman yok, ekip içi kısa denetim; gerçek alan uygulamasında hukukçu ve psikolojik danışman desteği zorunlu (kullanıcı kararı). Gerçek alan testi ayrı bir aşama.
- Arayüz dili Türkçe. Çok dilli veli mesajı 2. aşama.
