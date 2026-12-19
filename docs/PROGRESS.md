# PROGRESS — Orkestratör Durum Kaydı

> Bu dosyaya yalnızca orkestratör yazar. Her iş paketinden sonra güncellenip commit'lenir.
> Biçim: Faz / Biten / Süren / Sıradaki / Engeller / Notlar.

## Faz
**PLANLAMA.** Kod yazılmadı. Kodlamaya geçiş, kullanıcı "kodlamaya başla" dediğinde `docs/10` B bölümündeki denetimle ve kullanıcının onayıyla başlar.

## Son güncelleme
19.12.2026 (7. tur): SPSS lisansı gerekmiyor: Python ana analiz + R'de ücretsiz `Rrepest`/`intsvy`/`survey` çapraz kontrolü + OECD'nin yayımladığı Türkiye değerinin yeniden üretilmesi (ADR-029). Yanıt kalitesi katmanı (M25, ADR-030) ve zorbalığın çok kaynaklı doğrulanması (M26, ADR-031) eklendi. Kullanıcı veri giriş alanı açıldı: `docs/kullanici-verileri/` (ilk dosya: OECD PISA 2022 Türkiye oranları). K77-K83 eklendi (82 kaynak); jüri soruları 39; kesme listesi 19 adım.
19.12.2026 (6. tur): Başlık sadeleşti: "okuldan kopmaya başlayan öğrenciyi erken fark eden; öğretmeni, aileyi ve rehberi aynı destek planında buluşturan, insan denetimli YZ sistemi"; kalite alt sorunların ölçülebilir sonucuyla gösterilir (ADR-026). Okul güvenliği ve erken destek (M23, ADR-027): şiddet tahmini ve gizli izleme yerine endişe bildirimi, insan ekibin tehdit değerlendirmesi, zorbalık ölçümü, bütün velilere güvenli saklama bilgisi. Gerçek veriyle doğrulama (M24, ADR-028): PISA 2022 Türkiye ve UCI analizleri, güven aralıkları. Kesintisiz çalışma protokolü (`docs/11`). K64-K76 eklendi (75 kaynak); jüri soruları 37; kesme listesi 17 adım. Kullanıcı ölçek katmanını (ADR-024) gerçekçi olması koşuluyla onayladı.
19.12.2026 (5. tur): Kimlik Tema 3 merkezli yapıldı: okul, aile ve öğretmen arasındaki kopukluğu kapatan, adaleti ölçen ekosistem; okul terki kuzey yıldızı metrik (ADR-022). Eklenenler: müdahale adaleti (M18), ailenin sesi (M19), yapısal sinyal (M20, ADR-023), geçerli ölçek katmanı ve üçgenleme (M21, ADR-024; kullanıcının önerdiği zekâ testi gerekçeleriyle reddedildi, yerine Türkçe uyarlamalı aidiyet/bağlılık ölçekleri), YZ ve veri güvenliği paketi (M22, ADR-025). K57-K63 eklendi; kesme listesi 16 adım; jüri soruları 34; demo yeniden yazıldı.
19.12.2026 (4. tur): Kullanıcı düzeltmeleri: İngilizce doğrulanmış dil, arayüz yalnızca Türkçe (ADR-017); gerçek alan uzman desteği zorunlu; gerçek alan testi ayrı aşama; GitHub'a push yok. Altı maddelik eleştiri plana işlendi: rol bazlı bilgi izolasyonu, kapasite odaklı triyaj, check-in güven sözleşmesi (ADR-018); eşik kaydırıcısı kaldırıldı, yanlılık kaynağı teşhisi (ADR-019); CSV/XLSX içe aktarma ve özürlü/özürsüz devamsızlık (ADR-020, M16); veli şifresiz girişi (ADR-021, M17). K54-K56 eklendi. Jüri soruları 29. Ardından özetler eşitlendi: `00` (tek paragraf, tasarım ilkeleri tablosu, açık kararlar, gerçek alana bırakılanlar), `02` 6. bölüm ikinci genişletme, `04` mimari diyagram ve teknoloji tablosu, `06` Risk 3, `07`, `10` A listesi, `REQUIREMENTS.md` ortam değişkenleri; özetlerin her turda güncellenmesi `CLAUDE.md` ve `docs/10` C bölümüne kural olarak yazıldı.
19.12.2026 (3. tur): Dil desteği açık uçlu yapıldı (ADR-014); yerel model indirme ertelendi (ADR-015); KVKK yurt dışına aktarım yaklaşımı (ADR-016); kırmızı bayrak için ekip içi kısa denetim kararı (ADR-012 güncellemesi); git deposu kuruldu, devir kuralları `CLAUDE.md` 0. bölüm 4. maddeye yazıldı.
Önceki tur (2. tur): Avenor teyidi, LLM zinciri (ADR-010), ağ güvenliği (ADR-011), kırmızı bayrak (ADR-012), M11-M15 (ADR-013), `docs/10`.

## Biten
- [x] İki tema ve 12 alanın araştırılması (`docs/01`)
- [x] Karar matrisi ve seçim: KÖPRÜ (`docs/02`), seçim sonrası genişletme (`docs/02` 6. bölüm)
- [x] Rakip ve özgünlük analizi, on sekiz katmanlı özgünlük iddiası (`docs/03`)
- [x] Mühendislik mimarisi (`docs/04`), MVP ve demo (`docs/05`), riskler (`docs/06`)
- [x] Büyüme (`docs/07`), jüri hazırlığı ve somut durum örnekleri (`docs/08`), ajan orkestrasyonu (`docs/09`), kaynakça
- [x] Hazırlık ve kodlamaya geçiş denetimi (`docs/10`)
- [x] `CLAUDE.md`, `.claude/agents/` (8 persona), `REQUIREMENTS.md`, `requirements.txt`, `.env.example`

## Süren
- (yok; planlama kullanıcıdan gelecek geri bildirime açık)

## Sıradaki (kodlama fazı başladığında, sırayla)
0. **[orkestratör]** `docs/10` B bölümü: tutarlılık + ortam denetimi → rapor → kullanıcı onayı. Ardından `docs/11` 6. bölümdeki hackathon öncesi sıra uygulanır.
0a. **[ai-ml]** Gerçek veri analizleri (M24): önce analiz planı commit'i, sonra PISA 2022 Türkiye analizi ve UCI kalite raporu (`docs/04` 14). Ön koşul: `docs/10` A1.10 ve A2.9.
1. **[backend]** FastAPI iskeleti, SQLModel modelleri, `seed.py`, JWT + RBAC (M1)
2. **[frontend]** Next.js + shadcn iskeleti, rol route grupları, `middleware.ts`, `/api` yeniden yazma kuralı (M1); **[urun-ux]** `lib/menu.ts`
3. **[ai-ml]** `ai/sentetik.py` (özürlü/özürsüz, günlük devamsızlık, yanlılık, yapısal örüntü, ölçek puanları, aile engelleri, 200 öğrencilik CSV), `ai/egit.py` v1, açıklama fonksiyonu, model kartı (M2)
4. **[backend + frontend]** CSV/XLSX içe aktarma (M16), triyaj ve öğretmen destek önerileri (M4, M3), rol bazlı yanıt şemaları, kırmızı bayrak kuralı (M14 arka uç). **Kontrol noktası 1 (saat 8)**
5. **[backend + ai-ml]** LLM geçidi: zincir, devre kesici, doğrulayıcı; Claude ve şablon sağlayıcıları; istemler, okul dışı katalog, geri çeviri şeması (M5, M6, M11, M12)
6. **[frontend + backend]** Plan/mesaj ekranları, veli bağlantısı ve mesaj kartı, öğrenci check-in (gizlilik metni, "önce rehber"), acil vaka ekranı; yerel model sağlayıcısı (M5-M8, M14, M15, M17). **Kontrol noktası 2 (saat 16)**
6a. **[backend + frontend]** Okul güvenliği ve erken destek (M23): endişe bildirimi formları, ekip kuyruğu ve kontrol listesi, veli bilgilendirme kartı. Yanıt kalitesi (M25) ve zorbalık çok kaynaklı görünümü (M26).
7. **[ai-ml + frontend]** Adalet paneli (model adaleti, müdahale adaleti, v1/v2), yapısal sinyaller, üçgenleme, kör nokta, kapasite ve huni, sistem durumu (M9, M13, M18, M20, M21); **[backend]** aile servisi ve görüşmeler (M19), güvenlik paketi (M22); **[backend]** demo modu (M10), güvenlik duvarı ve kapı kontrolü
8. **[qa-test]** Uçtan uca Playwright akışı + internet kesme testi + kırmızı bayrakta LLM'e istek gitmediğinin testi; **[guvenlik-etik]** son inceleme; **[demo-pitch]** prova ve yedek video

## Engeller ve açık sorular
Ayrıntılı ve işaretlenebilir liste: `docs/10` A bölümü. Özet:
- **Claude API erişimi ve bütçe** (Console hesabı, harcama limitli anahtar). Yoksa zincir önbellek → şablon olarak çalışır.
- **Yerel model indirilmedi:** Kullanıcı kararıyla ertelendi (ADR-015); ihtiyaç olursa konuşulacak. İndirilmezse M15 düşer.
- **Docker → host Ollama erişimi:** Kullanıcı deneyecek (`docs/10` A1.8).
- **Kullanıcı aktarımı bekleniyor:** `docs/kullanici-verileri/oecd-pisa-2022-turkiye.md` (K71 doğrulaması).
- **PISA 2022 dosyası ve değişken adları** (`docs/10` A1.10, A2.9): M24 için ön koşul.
- **Claude Code izin ayarları** (`docs/10` A1.11): kesintisiz çalışma için kullanıcının ayarlaması gerekiyor; Claude bunu kendisi değiştirmez.
- **Ölçek kullanım izni** (aidiyet ve okula bağlılık ölçekleri; `docs/10` A2.8): engel değil; izin yoksa puanlar sentetik.
- **Toplu işlerde `claude-haiku-5-5`** kullanılıp kullanılmayacağı (ekip kararı).
- **Dil gözden geçirenleri:** Arapça için aranıyor; diğer diller bulunamazsa deneysel kalır (engel değil).
- **Ortam:** Bu makinede Node.js yok; Docker ve Ollama kurulumu doğrulanmadı.
- **GitHub uzak deposu:** Yerel git deposu var. Kullanıcı kararı (19.12.2026): uzak depo şimdilik bağlanmayacak; gerekirse kullanıcı klasörü kendisi yükleyecek. Push yapılmaz.

## Notlar
- "Avenox" = Avenor (kullanıcı teyidi, 19.12.2026).
- Hackathon kuralları önceden geliştirmeyi kısıtlamıyor (kullanıcı teyidi, 19.12.2026). Kullanıcı kodlamayı sıfırdan açılan bir Claude Code oturumuyla yapacak ve oturumun yarıda kesilmemesini önemsiyor (`docs/11`).
- Kullanıcı önceliği: yenilikçilik, çözülen sorunun gerçekliği ve arkasındaki mühendislik; sunumda gerçek sayısal veri ve istatistiksel analiz.
- Demo dizüstü: RTX 5070 Ti Laptop GPU (12 GB VRAM), 32 GB RAM.
- Kullanıcı tercihleri: araştırma detaylı, acelesiz ve kaynaklı olmalı, uydurma kaynak yok; plan belgeleri her değişiklikte güncel ve tutarlı tutulmalı; kodlamaya geçişte önce eksik denetimi yapılıp kullanıcı uyarılmalı; internet kesintisine karşı tedbir ve güvenlik önemli.
- Kırmızı bayrak ve KVKK: hackathonda dış uzman yok, ekip içi kısa denetim; gerçek alan uygulamasında hukukçu ve psikolojik danışman desteği zorunlu (kullanıcı kararı). Gerçek alan testi ayrı bir aşama.
- Arayüz dili Türkçe; dil seçimi yalnızca veli mesajı için (mesaj kartı ve hazır yanıt düğmeleri dahil). Doğrulanmış diller: tr, ar, en.
