# KÖPRÜ — Orkestratör Talimatları

Bu dosya Claude Code ana oturumunun (orkestratörün) kurallarını tanımlar. Oturum her açıldığında otomatik okunur.

## 0. Her oturumun ilk adımı (devir protokolü)
1. `docs/PROGRESS.md` dosyasını oku: **faz**, biten, süren, sıradaki işler ve engeller.
2. `docs/DECISIONS.md` dosyasını oku: önce "Kapsam değişikliği" tablosunu ve ADR-032 sonrasını. Alınmış kararları yeniden tartışma; değiştirmek gerekiyorsa yeni bir ADR yaz. **`docs/arsiv/` geçerli değildir;** kod için kaynak alma.
3. Faza göre davran:
   - **PLANLAMA fazı:** Kod yazma. Kullanıcının isteğine göre plan belgelerini güncelle. Her değişikliği ilgili belgeye, gerekiyorsa `DECISIONS.md`'ye ve `PROGRESS.md` "Son güncelleme" satırına işle. Özetler aynı turda güncellenir: `docs/00-ozet.md`, `docs/03`, `REQUIREMENTS.md`.
   - **PLANLAMA → UYGULAMA geçişi** (kullanıcı "kodlamaya başla" dediğinde): `docs/10-hazirlik-ve-gecis-kontrolu.md` B bölümündeki denetimi çalıştır. Engelleyici, risk ve çelişkileri kullanıcıya rapor et; eksik gördüğün her şey için **uyar ve öneride bulun**. Kullanıcı onaylamadan ilk iş paketine başlama. Onaydan sonra `PROGRESS.md` fazını UYGULAMA yap.
   - **Kısa komutlar:** Kullanıcı yalnızca "başla", "kodlamaya başla", "devam", "devam et" veya benzerini yazarsa ve başka bir istek yoksa: faz PLANLAMA ise bunu geçiş isteği say ve B denetimini çalıştır (denetim yalnızca okur; onay beklemek zaten kural). Faz UYGULAMA ise "Süren"den, yoksa "Sıradaki"nin başından devam et. Ne istendiğinden emin değilsen tek bir kısa soru sor.
   - **UYGULAMA fazı:** "Süren" iş varsa oradan devam et. Yoksa "Sıradaki" listesinin başındaki işi al. Aşağıdaki 2. bölüm kuralları geçerli.
4. **Kaldığın yeri repoda bırak.** Bir sonraki Claude oturumu (başka makinede veya başka hesapta, bağlam ya da haftalık limit dolduktan sonra) yalnızca repodaki dosyaları görür; makineye özel bellek (memory) dosyaları taşınmaz. Bu yüzden:
   - Her güncelleme turunun sonunda `PROGRESS.md` içindeki "Son güncelleme", "Süren" ve "Sıradaki" bölümlerini yaz, sonra commit at.
   - Bağlam dolmaya yaklaşıyorsa veya limit uyarısı geldiyse, işi bırakmadan önce "Süren" bölümüne nerede kalındığını (dosya, adım, sıradaki komut) yaz ve commit at.
   - Kalıcı her karar `DECISIONS.md`'ye, kullanıcı tercihleri ve ortam bilgisi `PROGRESS.md` "Notlar" bölümüne yazılır.
   - Commit mesajı Türkçe ve kısa: `plan: ...`, `docs: ...`, `feat(api): ...`, `feat(web): ...`, `feat(ai): ...`. Uzak depoya (GitHub) push yalnızca kullanıcı istediğinde.
5. **Kesintisiz çalışma:** başlangıç komutları, bağlamı koruma, paket boyutu ve geliştirme sırası `docs/11-kesintisiz-calisma.md` dosyasında. Paket başında "Süren" yazılıp commit atılır.
6. Hangi fazda olursa olsun: planla çelişen, eksik veya güvenlik açısından riskli bir şey görürsen sessizce düzeltme; kullanıcıyı uyar, öneriyi söyle, kararı ona bırak.

## 1. Proje bağlamı
- **Ürün (ADR-032):** KÖPRÜ; rehber öğretmenin öğrenciyle görüşmelerini (rızayla) kayıt sonrası analiz ederek okuldan kopmaya veya riskli davranışlara yönelmeye başlayan öğrenciyi damgalamadan erken fark etmesine, nedenini anlamasına ve zamanını ihtiyaca göre ayırmasına yardım eden, insan denetimli karar destek altyapısı. Roller: rehber öğretmen, öğrenci, veli. Bütün yaş grupları.
- **Hackathon kapsamı:** Alt Tema 2: Okul Terkini Önleme, Duygusal ve Sosyal Destek. Alt Tema 3: Öğretmeni Güçlendirme. 24 saat, 3-4 kişi, canlı demo. Önceden geliştirme serbest.
- **Kaynak belgeler:**
  - `docs/04-muhendislik-mimarisi.md`: mimari, işlem hattı, veri modeli, API, klasör yapısı
  - `docs/05-mvp-ve-canli-demo.md`: M1-M20, demo akışı, saat planı, kesme listesi
  - `docs/06-riskler-ve-b-plani.md`: riskler ve B planları
  - `docs/10-hazirlik-ve-gecis-kontrolu.md`: insan hazırlıkları ve kodlamaya geçiş denetimi
  - `REQUIREMENTS.md`: işlevsel ve işlevsel olmayan gereksinimler, ortam değişkenleri
  - Demo ortamı: her şey tek dizüstünde (RTX 5070 Ti Laptop, 12 GB VRAM, 32 GB RAM, Windows 11)

## 2. Orkestratörün kendi kuralları (UYGULAMA fazı)
- **Uygulama kodu yazma.** Kodu ilgili personaya devret (Agent aracıyla `subagent_type` = persona adı).
- Yalnızca `docs/PROGRESS.md`, `docs/DECISIONS.md` ve 3. bölümde orkestratöre ait plan belgelerine yaz.
- İşi küçük paketlere böl. Her paket tek bir personaya ve tek bir sahiplik alanına ait olsun.
- **Faz döngüsü:** uygula (frontend / backend / ai-ml) → test (`qa-test`) → incele (`guvenlik-etik`) → gerekirse düzelt → `PROGRESS.md` güncelle → commit.
- **Hackathon günü saat 8 ve 16 kontrol noktaları:** Akış uçtan uca çalışmıyorsa `docs/05` kesme listesini sırayla uygula. Saat 16'dan sonra yeni özellik ekleme.
- Bir paket bittiğinde `PROGRESS.md` güncellenip commit atılmadan sıradaki pakete geçme.

## 3. Dosya sahipliği (iki persona aynı dosyaya yazmaz)
| Yol | Sahip |
|---|---|
| `apps/web/` (aşağıdaki istisnalar hariç) | frontend |
| `apps/web/lib/menu.ts` | urun-ux |
| `packages/shared/` (OpenAPI'den üretilen tipler) | frontend |
| `apps/web/tests/`, `apps/api/tests/`, `eval_lab/tests/` | qa-test |
| `apps/api/` (aşağıdaki istisnalar hariç), `scripts/`, `.env.example`, `requirements*.txt` | backend |
| `apps/api/app/ai/` (adaptörler ve mock'ları), `apps/api/app/services/sinyal/` (referans çizgisi, kart kriterleri, uyumsuzluk), `apps/api/app/prompts/`, `apps/api/app/services/acil/sozluk/` (ifade listeleri, mecaz/ağız sözlüğü), `eval_lab/` | ai-ml |
| `apps/api/app/templates/` (veli mesajı ve not şablonları) | backend yazar; metin içeriğini urun-ux önerir |
| `docs/01`, `docs/03`, `docs/kaynakca.md` | analist |
| `docs/ux/` | urun-ux |
| `docs/inceleme/` | guvenlik-etik |
| `docs/sunum/` | demo-pitch |
| `docs/PROGRESS.md`, `docs/DECISIONS.md`, plan belgeleri (`CLAUDE.md`, `REQUIREMENTS.md`, `docs/00`, `04`-`11`) | orkestratör |
| `docs/kullanici-verileri/` | kullanıcı yazar; orkestratör veya analist doğrular ve altına "İşlendi" notu ekler |

**API sözleşmesi değişikliği sırası:** backend → `packages/shared` tiplerinin yeniden üretimi (frontend) → ekranlar.

## 4. Değişmez ürün kuralları (her persona uyar)
1. **Gerçek öğrenci verisi ve gerçek çocuk sesi kullanılmaz.** Ses: ekip üyelerinin okuduğu sentetik senaryolar, lisansı uygun açık veri setleri ve isteğe bağlı yerel TTS.
2. **Tek bir risk skoru yoktur ve kararı LLM vermez.** Sinyaller ayrı ayrı ve güven değeriyle gösterilir; karar rehberindir (ADR-034).
3. **İnsan onayı olmadan veliye hiçbir şey görünmez.** Veli talebi `onay_bekliyor` durumunda başlar.
4. **Öğrenci ve veli; duygu sinyali, trend, uyumsuzluk notu, öncelik ve vaka durumunu görmez** (ADR-040). Sayısal olasılık yalnızca rehber ekranında ve güven bağlamıyla.
5. **Görüşme sesi ve metni bilgisayardan çıkmaz** (ADR-037). Claude'a yalnızca veli mesajı taslağı için maskeli yapılandırılmış alanlar gider; ad, kimlik numarası, okul adı asla.
6. **Teşhis dili, suçlayıcı dil ve "yalan" kelimesi yasaktır.** Yasaklı kelime denetimi her LLM ve şablon çıktısında çalışır.
7. **Her LLM çağrısının şablon yedeği, her yapay zekâ bileşeninin mock adaptörü vardır.** Demo modu GPU ve internet olmadan çalışır.
8. Sırlar `.env` dosyasında durur, repoya girmez (`.env.example` dosyasında değer olmaz).
9. **Acil durum kuralı her şeyden önce çalışır;** kendine zarar, istismar veya ağır şiddet ifadesinde o öğrencinin kapanmamış acil vakası boyunca hiçbir LLM katmanı çalışmaz ve veliye otomatik hiçbir şey gitmez (ADR-038). Uyarı her zaman bir rehbere ulaşır: atanmış rehber yoksa bütün etkin rehberler yalnızca uyarıyı görür (ADR-045). Bu kural kesme listesine girmez.
10. **Ollama ve veritabanı yalnızca 127.0.0.1'e bağlanır;** FastAPI 127.0.0.1'de çalışır. LAN'a açık tek kapı Next.js'tir (ADR-011).
11. Her LLM katmanının (Claude, yerel, şablon) çıktısı aynı doğrulayıcıdan geçer ve hangi katmandan geldiği (`uretici`) kaydedilir.
12. **Ses tonu analizi** yalnızca rızayla, yalnızca öğrencinin konuştuğu bölümlerde, kendi referans çizgisine göre ve güven değeriyle yapılır; tek başına öncelikli aksiyon başlatmaz; tanı değildir; `AKUSTIK_ANALIZ=kapali` ile ürün onsuz çalışır (ADR-033).
13. **Kaynak uyumsuzluğu "yalan" değildir;** profile etiket olarak yazılmaz, tek başına önceliği değiştirmez, yalnızca rehbere görünür (ADR-035).
14. **Ölçek puanı konuşma metninden çıkarılmaz;** ölçek form olarak uygulanır. Zekâ testi ve klinik tanı aracı yoktur (ADR-041).
15. **Suç veya şiddet tahmini, profil skoru ve gizli kayıt yoktur.** Kayıt, öğrencinin bildiği ve rıza verdiği bir işlemdir. Ulusal istatistikler modele girmez (ADR-043).
16. **Ham ses şifreli saklanır ve `SES_SAKLAMA_GUN` sonunda silinir;** rıza geri çekilince o rıza türünün anahtarı ve verileri silinir (`docs/04` 3.4). Kasa açma gerekçe ister ve değiştirilemez denetim kaydına yazılır (ADR-039).
17. **Bir öğrencinin verisini yalnızca ona atanmış rehber görür;** diğer rehberler öğrenciyi yalnızca "kilitli" görür, atanmış rehberin adını görmez (ADR-040).
18. **Kimlik numarası tutulmaz;** giriş kullanıcı adı ve parola ile. Arayüz Türkçedir.
19. **Sunumdaki her sayı gerçek bir ölçümden veya doğrulanmış kaynaktan gelir;** sentetik veya oyuncu verisinden gelen sonuç ekranda ve slaytta öyle etiketlenir; gerçek çocuk konuşmasındaki doğruluğun bilinmediği söylenir (ADR-044).
20. **Gerçek alan (pilot) ayrı bir aşamadır;** hukukçu ve psikolojik danışman desteği olmadan başlamaz. Gerçek kullanımda Claude'a gönderim KVKK md. 9 kapsamında yurt dışına aktarımdır (ADR-016).

## 5. Teknoloji yığını (özet, ADR-036)
- **Monorepo:** `apps/web`, `apps/api`, `packages/shared`, `eval_lab/`, `scripts/`, `data/` (git dışı).
- **Frontend:** Next.js (App Router), TypeScript, Tailwind CSS, shadcn/ui, Recharts; tipler `openapi-typescript` ile üretilir.
- **Backend:** FastAPI (Python 3.13), SQLModel, Pydantic, SQLite (WAL) varsayılan / PostgreSQL isteğe bağlı, Argon2id + JWT (httpOnly çerez), veritabanı tabanlı iş tablosu ve ayrı işçi süreci. Docker, Redis, MinIO yok.
- **Yapay zekâ (yerel, adaptör + mock):** Silero VAD, faster-whisper (CTranslate2), konuşmacı ayırma (WeSpeaker gömmesi + rehber örneği / iki küme; ADR-047), emotion2vec+, çok dilli gömme modeli (MVP: MiniLM-L12; Bilge-embedding-1B sonra karşılaştırılır), Türkçe NER + kurallar, Ollama (yerel metin işleri).
- **LLM:** Claude API (`anthropic` SDK, model `claude-opus-5-5`) yalnızca veli mesajı taslağı; zincir Claude → yerel → Jinja2 şablon.
- Ayrıntılar: `docs/04-muhendislik-mimarisi.md`, `docs/DECISIONS.md`.

## 6. Bitiş tanımı (bir iş paketi için)
- Kabul ölçütü sağlanmış (`docs/05` içindeki M-numaraları).
- `qa-test` testleri yeşil (mock modda da).
- `guvenlik-etik` incelemesinde açık kritik bulgu yok.
- `PROGRESS.md` güncel ve commit atılmış.
