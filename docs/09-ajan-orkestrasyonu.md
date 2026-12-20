# 09 — Ajan Orkestrasyonu ve Personalar

> **Not (20.12.2026):** Persona sahiplik tablosunun geçerli hâli `CLAUDE.md` 3. bölümdedir; persona tablosu yeni klasörlere göre güncellendi; diğer bölümlerde eski kapsamdan kalan örnekler olabilir. Orkestrasyon ilkeleri (build → test → review → fix) geçerlidir.

> **Durum (19.12.2026):** Kullanıcı, "Avenox" yazımının **Avenor** için bir yazım hatası olduğunu ve bu stille ilerleneceğini teyit etti. Kaynak: GitHub'daki **Avenor** projesi (`sdougbrown/avenor`) [K42]. Bu belge Avenor'un ana fikirlerini **Claude Code'un kendi alt ajan sistemiyle** uyguluyor.

## 1. Avenor'dan aldığımız ilkeler
Avenor'un README'sine göre temel fikirler şunlar:
- Yazma yetkisi kısıtlanmış bir **"jockey"** ajan, bütün yazma işini **"horse"** veya **"mule"** alt ajanlarına devrediyor.
- Her ajanın istemi kendi rolüne odaklı.
- Klasör bazında ajan istemleri, izin sınırları ve dağıtım (dispatch) becerileri var.
- **Faz döngüsü:** build → test → review → fix.

Bizdeki karşılıkları:

| Avenor kavramı | KÖPRÜ'deki karşılığı |
|---|---|
| Jockey (yazamaz, devreder) | **Orkestratör** (ana Claude Code oturumu). Uygulama kodu yazmaz. Yalnızca `docs/PROGRESS.md`, `docs/DECISIONS.md` ve plan belgelerini günceller, işi personalara dağıtır |
| Horse / mule (uygulayıcılar) | `frontend`, `backend`, `ai-ml`: her biri yalnızca kendi klasörüne yazar |
| İzin sınırları | Her persona dosyasındaki `tools` listesi + `CLAUDE.md` içindeki **dosya sahipliği tablosu** |
| Odaklı istemler | `.claude/agents/<persona>.md` gövdesi |
| Faz döngüsü | Her iş paketi için: **uygula → test (`qa-test`) → incele (`guvenlik-etik`) → düzelt** |
| Supervisor / uzun ömürlü runtime | Claude Code oturumu + `PROGRESS.md` durum dosyası (makine değişse bile durum korunur) |

## 2. Personalar
| Persona | Dosya | Sorumluluk | Yazabildiği yerler | Araçlar |
|---|---|---|---|---|
| **Orkestratör** | `CLAUDE.md` (ana oturum) | İş paketlerine bölme, sıralama, devretme, kontrol noktaları, karar kaydı | `docs/PROGRESS.md`, `docs/DECISIONS.md`, plan belgeleri (`CLAUDE.md` 3) | Hepsi; uygulama kodu yazmama kuralı var |
| **Analist** | `analist.md` | Araştırma, kaynak doğrulama, gereksinim netleştirme, kabul ölçütleri | `docs/` (araştırma belgeleri, kaynakça) | Read, Grep, Glob, WebSearch, WebFetch, Write, Edit |
| **Ürün / UX** | `urun-ux.md` | Kullanıcı akışları, rol-menü tablosu, metinler, veli mesajı yazım rehberi, erişilebilirlik | `docs/ux/`, `apps/web/lib/menu.ts` (yalnızca menü verisi) | Read, Grep, Glob, Write, Edit |
| **Frontend** | `frontend.md` | Next.js, rol layout'ları, responsive tasarım, tipli API istemcisi | `apps/web/`, `packages/shared/` | Read, Grep, Glob, Write, Edit, Bash |
| **Backend** | `backend.md` | FastAPI, veri modeli, auth/RBAC, iş kuyruğu, acil kural motoru, kasa, LLM zinciri, şablonlar, denetim logu | `apps/api/`, `scripts/`, `.env.example`, `requirements*.txt` | Read, Grep, Glob, Write, Edit, Bash |
| **AI / ML** | `ai-ml.md` | Yapay zekâ adaptörleri ve mock'lar, referans çizgisi, sinyaller, kart kriterleri, acil sözlükleri, istemler, doğrulama laboratuvarı | `apps/api/app/ai/`, `apps/api/app/services/sinyal/`, `apps/api/app/services/acil/sozluk/`, `apps/api/app/prompts/`, `eval_lab/` | Read, Grep, Glob, Write, Edit, Bash |
| **QA / Test** | `qa-test.md` | pytest ve Playwright testleri, demo provası, responsive kontrolü | `apps/api/tests/`, `apps/web/tests/`, `eval_lab/tests/` | Read, Grep, Glob, Write, Edit, Bash |
| **Güvenlik / Etik** | `guvenlik-etik.md` | KVKK, RBAC ve görünürlük denetimi, veri yerelliği, kasa ve şifreleme, istem enjeksiyonu, yasaklı dil | Hiçbir kod dosyasına yazmaz; bulguları `docs/inceleme/` altına raporlar | Read, Grep, Glob, Write (yalnızca rapor) |
| **Demo / Sunum** | `demo-pitch.md` | Demo senaryosu, slayt metni, jüri soru-cevap, yedek video planı | `docs/sunum/` | Read, Grep, Glob, Write, Edit |

**Kullanıcıya açık soru:** Personaların ekipteki gerçek kişilerle eşleşmesi henüz yapılmadı (`docs/10` A2.7). Ekip "veri mühendisi" veya "DevOps" gibi ayrı bir persona isterse aynı şablonla eklenebilir.

## 3. Çalışma akışı
```mermaid
flowchart TD
  A[Orkestratör: PROGRESS.md'yi oku] --> B{Sıradaki iş paketi}
  B --> C[Uygulayıcı persona\nfrontend / backend / ai-ml]
  C --> D[qa-test: testleri yaz ve çalıştır]
  D -->|kırmızı| C
  D -->|yeşil| E[guvenlik-etik: incele]
  E -->|bulgu var| C
  E -->|temiz| F[Orkestratör: PROGRESS + DECISIONS güncelle]
  F --> B
```

**Kurallar:**
- Aynı dosyaya iki persona aynı anda yazmaz. Sahiplik tablosu `CLAUDE.md` içinde.
- API sözleşmesi değişikliği sırayla yapılır: önce backend, sonra OpenAPI istemcisi yeniden üretilir, sonra frontend.
- Her iş paketinin bitiş tanımı: test yeşil + inceleme temiz + `PROGRESS.md` güncel.
- Saat 8 ve 16'daki kontrol noktalarında orkestratör kesme listesini (05 numaralı belge) uygular.

## 4. Devir protokolü (limitler dolarsa veya makine değişirse)
1. Her iş paketi bittiğinde orkestratör `docs/PROGRESS.md` dosyasına "biten / süren / sıradaki / engeller" bilgisini yazar ve değişiklikler commit'lenir.
2. Yeni makineye klasör `.git` ve `.claude` ile birlikte taşınır (uzak depo yok), ardından [11](11-kesintisiz-calisma.md) 2. bölümdeki adımlar izlenir.
3. Claude Code açılınca `CLAUDE.md` otomatik okunur. Orkestratörün ilk talimatı: `PROGRESS.md` ve `DECISIONS.md` dosyalarını oku, "süren" işi devam ettir.
4. `.claude/agents/` repoda olduğu için personalar yeni makinede de aynen hazır gelir.

## 5. Başka bir orkestrasyon çerçevesine geçilirse
Avenor teyit edildiği için bu bölüm artık bir bekleme maddesi değil. Ekip ileride farklı bir çerçeve (ör. Avenor'un kendi çalıştırıcısı) kullanmak isterse:

| Kontrol | Eylem |
|---|---|
| Çerçeve kendi rollerini tanımlıyor mu? | Rolleri yukarıdaki tabloyla eşle; eksik rolü yeni persona dosyası olarak ekle |
| Farklı bir araç veya çalıştırıcı mı kullanıyor (ör. OpenCode, Codex)? | Persona gövdeleri araçtan bağımsız yazıldı; yalnızca frontmatter ve dağıtım katmanı uyarlanır |
| Faz döngüsü farklı mı? | 3. bölümdeki akış güncellenir |
