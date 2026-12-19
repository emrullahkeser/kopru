# PROGRESS — Orkestratör Durum Kaydı

> Bu dosyaya yalnızca orkestratör yazar. Her iş paketinden sonra güncellenip commit'lenir.
> Biçim: Faz / Biten / Süren / Sıradaki / Engeller / Notlar.

## Faz
**PLANLAMA.** Kod yazılmadı. Kodlamaya geçiş, kullanıcı "kodlamaya başla" dediğinde `docs/10` B bölümündeki denetimle ve kullanıcının onayıyla başlar.

## Son güncelleme
19.12.2026 (3. tur): Dil desteği açık uçlu yapıldı (ADR-014); yerel model indirme ertelendi (ADR-015); KVKK yurt dışına aktarım yaklaşımı (ADR-016); kırmızı bayrak için ekip içi kısa denetim kararı (ADR-012 güncellemesi); git deposu kuruldu, devir kuralları `CLAUDE.md` 0. bölüm 4. maddeye yazıldı.
Önceki tur (2. tur): Avenor teyidi, LLM zinciri (ADR-010), ağ güvenliği (ADR-011), kırmızı bayrak (ADR-012), M11-M15 (ADR-013), `docs/10`.

## Biten
- [x] İki tema ve 12 alanın araştırılması (`docs/01`)
- [x] Karar matrisi ve seçim: KÖPRÜ (`docs/02`), seçim sonrası genişletme (`docs/02` 6. bölüm)
- [x] Rakip ve özgünlük analizi, sekiz katmanlı özgünlük iddiası (`docs/03`)
- [x] Mühendislik mimarisi (`docs/04`), MVP ve demo (`docs/05`), riskler (`docs/06`)
- [x] Büyüme (`docs/07`), jüri hazırlığı ve somut durum örnekleri (`docs/08`), ajan orkestrasyonu (`docs/09`), kaynakça
- [x] Hazırlık ve kodlamaya geçiş denetimi (`docs/10`)
- [x] `CLAUDE.md`, `.claude/agents/` (8 persona), `REQUIREMENTS.md`, `requirements.txt`, `.env.example`

## Süren
- (yok; planlama kullanıcıdan gelecek geri bildirime açık)

## Sıradaki (kodlama fazı başladığında, sırayla)
0. **[orkestratör]** `docs/10` B bölümü: tutarlılık + ortam denetimi → rapor → kullanıcı onayı
1. **[backend]** FastAPI iskeleti, SQLModel modelleri, `seed.py`, JWT + RBAC (M1)
2. **[frontend]** Next.js + shadcn iskeleti, rol route grupları, `middleware.ts`, `/api` yeniden yazma kuralı (M1); **[urun-ux]** `lib/menu.ts`
3. **[ai-ml]** `ai/sentetik.py`, `ai/egit.py`, açıklama fonksiyonu, model kartı (M2)
4. **[backend + frontend]** Risk Radarı, vaka uç noktaları, kırmızı bayrak kuralı (M3, M4, M14 arka uç). **Kontrol noktası 1 (saat 8)**
5. **[backend + ai-ml]** LLM geçidi: zincir, devre kesici, doğrulayıcı; Claude ve şablon sağlayıcıları; istemler, okul dışı katalog, geri çeviri şeması (M5, M6, M11, M12)
6. **[frontend + backend]** Plan/mesaj ekranları, veli mobil, öğrenci check-in, acil vaka ekranı; yerel model sağlayıcısı (M5-M8, M14, M15). **Kontrol noktası 2 (saat 16)**
7. **[ai-ml + frontend]** Adalet paneli, kör nokta, huni, sistem durumu (M9, M13); **[backend]** demo modu (M10), güvenlik duvarı ve kapı kontrolü
8. **[qa-test]** Uçtan uca Playwright akışı + internet kesme testi + kırmızı bayrakta LLM'e istek gitmediğinin testi; **[guvenlik-etik]** son inceleme; **[demo-pitch]** prova ve yedek video

## Engeller ve açık sorular
Ayrıntılı ve işaretlenebilir liste: `docs/10` A bölümü. Özet:
- **Claude API erişimi ve bütçe** (Console hesabı, harcama limitli anahtar). Yoksa zincir önbellek → şablon olarak çalışır.
- **Yerel model indirilmedi:** Kullanıcı kararıyla ertelendi (ADR-015); ihtiyaç olursa konuşulacak. İndirilmezse M15 düşer.
- **Docker → host Ollama erişimi:** Kullanıcı deneyecek (`docs/10` A1.8).
- **Toplu işlerde `claude-haiku-5-5`** kullanılıp kullanılmayacağı (ekip kararı).
- **Dil gözden geçirenleri:** Arapça için aranıyor; diğer diller bulunamazsa deneysel kalır (engel değil).
- **Ortam:** Bu makinede Node.js yok; Docker ve Ollama kurulumu doğrulanmadı.
- **GitHub uzak deposu:** Yerel git deposu kuruldu; uzak depo (GitHub) henüz bağlanmadı, kullanıcı kararı bekliyor.

## Notlar
- "Avenox" = Avenor (kullanıcı teyidi, 19.12.2026).
- Demo dizüstü: RTX 5070 Ti Laptop GPU (12 GB VRAM), 32 GB RAM.
- Kullanıcı tercihleri: araştırma detaylı, acelesiz ve kaynaklı olmalı, uydurma kaynak yok; plan belgeleri her değişiklikte güncel ve tutarlı tutulmalı; kodlamaya geçişte önce eksik denetimi yapılıp kullanıcı uyarılmalı; internet kesintisine karşı tedbir ve güvenlik önemli.
- Kırmızı bayrak ve KVKK: MVP'de dış uzman yok, ekip içi kısa denetim; Türk hukuku ve KVKK'ya uygun ilerlenecek (kullanıcı kararı).
