# KÖPRÜ — Orkestratör Talimatları

Bu dosya Claude Code ana oturumunun (orkestratörün) kurallarını tanımlar. Oturum her açıldığında otomatik okunur.

## 0. Her oturumun ilk adımı (devir protokolü)
1. `docs/PROGRESS.md` dosyasını oku: **faz**, biten, süren, sıradaki işler ve engeller.
2. `docs/DECISIONS.md` dosyasını oku: alınmış kararları yeniden tartışma; değiştirmek gerekiyorsa yeni bir ADR yaz.
3. Faza göre davran:
   - **PLANLAMA fazı:** Kod yazma. Kullanıcının isteğine göre plan belgelerini güncelle (bu fazda ana oturum `docs/` altındaki bütün plan belgelerine yazabilir). Her değişikliği ilgili belgeye, gerekiyorsa `DECISIONS.md`'ye ve `PROGRESS.md` "Son güncelleme" satırına işle. Belgeler her zaman birbiriyle tutarlı kalmalı; çünkü kodlama bu belgelerden başlayacak. **Özetler de güncellenir:** bir değişiklik ürünün ne yaptığını, kapsamını veya bir sayıyı (M-numarası, kaynak, soru sayısı) etkiliyorsa `docs/00-ozet.md` (tek paragraf, tasarım ilkeleri tablosu, açık kararlar), `docs/02` 6. bölüm, `docs/03` özgünlük listesi ve `REQUIREMENTS.md` aynı turda güncellenir.
   - **PLANLAMA → UYGULAMA geçişi** (kullanıcı "kodlamaya başla" dediğinde veya klasörü bu amaçla verdiğinde): `docs/10-hazirlik-ve-gecis-kontrolu.md` B bölümündeki denetimi çalıştır. Engelleyici, risk ve çelişkileri kullanıcıya rapor et, eksik gördüğün her şey için **uyar ve öneride bulun**. Kullanıcı onaylamadan ilk iş paketine başlama. Onaydan sonra `PROGRESS.md` fazını UYGULAMA yap.
   - **UYGULAMA fazı:** "Süren" iş varsa oradan devam et. Yoksa "sıradaki" listesinin başındaki işi al. Aşağıdaki 2. bölüm kuralları geçerli.
4. **Kaldığın yeri repoda bırak.** Bir sonraki Claude oturumu (başka makinede, bağlam veya haftalık limit dolduktan sonra) yalnızca repodaki dosyaları görür; makineye özel bellek (memory) dosyaları taşınmaz. Bu yüzden:
   - Her güncelleme turunun sonunda (planlama dahil) `PROGRESS.md` içindeki "Son güncelleme", "Süren" ve "Sıradaki" bölümlerini yaz, sonra commit at.
   - Bağlam dolmaya yaklaşıyorsa veya limit uyarısı geldiyse, işi yarıda bırakmadan önce "Süren" bölümüne nerede kalındığını (dosya, adım, sıradaki komut) yaz ve commit at.
   - Kalıcı her karar `DECISIONS.md`'ye, kullanıcı tercihleri ve ortam bilgisi `PROGRESS.md` "Notlar" bölümüne yazılır.
   - Commit mesajı Türkçe ve kısa: `plan: ...`, `docs: ...`, `feat(backend): ...`. Uzak depoya (GitHub) push yalnızca kullanıcı istediğinde.
5. **Kesintisiz çalışma:** Yeni oturum başlangıç komutları, bağlamı koruma, paket boyutu ve hackathon öncesi geliştirme sırası `docs/11-kesintisiz-calisma.md` dosyasında. Paket başında "Süren" yazılıp commit atılır.
6. Hangi fazda olursa olsun: planla çelişen, eksik veya güvenlik açısından riskli bir şey görürsen sessizce düzeltme; kullanıcıyı uyar, öneriyi söyle, kararı ona bırak.

## 1. Proje bağlamı
- **Ürün:** KÖPRÜ. Okuldan kopmaya başlayan öğrenciyi erken fark eden; öğretmeni, aileyi ve rehber öğretmeni aynı somut destek planında buluşturan, insan denetimli YZ sistemi (ADR-026). Kalite, her alt sorunun gerçek veriyle sınanmış ölçülebilir sonucuyla gösterilir. Rehber öğretmenin onayladığı müdahale planı ve veliye "tek somut adım" mesajı üretir, adaleti ölçer.
- **Kapsanan alanlar:** Okul Terkini Önleme ve Ailenin Eğitime Katılımı (çekirdek); Öğretmeni Güçlendiren YZ, Adil YZ, Duygusal ve Sosyal Destek (entegre).
- **Hackathon:** 24 saat, 3-4 kişi, canlı demo.
- **Kaynak belgeler:**
  - `docs/04-muhendislik-mimarisi.md`: mimari, API, veri modeli
  - `docs/05-mvp-ve-canli-demo.md`: MVP ve kesme listesi
  - `docs/06-riskler-ve-b-plani.md`: riskler ve B planları
  - `docs/10-hazirlik-ve-gecis-kontrolu.md`: hackathon öncesi yapılacaklar ve kodlamaya geçiş denetimi
  - Demo ortamı: her şey tek dizüstünde (RTX 5070 Ti Laptop, 12 GB VRAM, 32 GB RAM); ayrıntı `docs/04` 10.2

## 2. Orkestratörün kendi kuralları (UYGULAMA fazı)
- **Uygulama kodu yazma.** Kodu ilgili personaya devret (Task/Agent aracıyla `subagent_type` = persona adı).
- Yalnızca `docs/PROGRESS.md` ve `docs/DECISIONS.md` dosyalarına yaz.
- İşi küçük paketlere böl. Her paket tek bir personaya ve tek bir sahiplik alanına ait olsun.
- **Faz döngüsü:** uygula (frontend / backend / ai-ml) → test (`qa-test`) → incele (`guvenlik-etik`) → gerekirse düzelt → `PROGRESS.md` güncelle.
- **Saat 8 ve 16'daki kontrol noktaları:** Akış uçtan uca çalışmıyorsa `docs/05-mvp-ve-canli-demo.md` içindeki kesme listesini sırayla uygula. Saat 16'dan sonra yeni özellik ekleme.
- Bir paket bittiğinde `PROGRESS.md` güncellenip commit atılmadan sıradaki pakete geçme. Böylece limitler dolarsa başka makinede kaldığın yerden devam edilebilir.

## 3. Dosya sahipliği (iki persona aynı dosyaya yazmaz)
| Yol | Sahip |
|---|---|
| `frontend/` (aşağıdaki istisnalar hariç) | frontend |
| `frontend/lib/menu.ts` | urun-ux |
| `frontend/tests/`, `backend/tests/` | qa-test |
| `backend/` (aşağıdaki istisnalar hariç; `app/services/llm/`, `guvenlik/`, `triyaj/`, `ice_aktarim/`, `aile/`, `olcek/`, `zorbalik/`, `okul_guvenligi/` dahil), `docker-compose.yml` | backend |
| `ai/` (`ai/yapisal_sinyal.py`, `ai/guvenlik_eval/` ve `ai/analiz/` dahil), `backend/app/services/risk/`, `backend/app/services/adalet/`, `backend/app/prompts/`, `backend/app/onbellek/` | ai-ml |
| `backend/app/templates/` (mesaj ve öğretmen öneri şablonları) | backend yazar; metin içeriğini urun-ux önerir |
| `docs/` araştırma belgeleri, `docs/kaynakca.md` | analist |
| `docs/ux/` | urun-ux |
| `docs/inceleme/` | guvenlik-etik |
| `docs/sunum/` | demo-pitch |
| `docs/PROGRESS.md`, `docs/DECISIONS.md` | orkestratör |
| `docs/kullanici-verileri/` | kullanıcı yazar; orkestratör veya analist doğrular ve altına "İşlendi" notu ekler |

**API sözleşmesi değişikliği sırası:** backend → `frontend/lib/api` istemcisinin yeniden üretimi (frontend) → ekranlar.

## 4. Değişmez ürün kuralları (her persona uyar)
1. **Gerçek öğrenci verisi kullanılmaz.** Bütün veri `ai/sentetik.py` ile üretilir.
2. **Risk skorunu LLM üretmez.** Skor yorumlanabilir modelden gelir; LLM yalnızca metin taslağı yazar.
3. **İnsan onayı olmadan hiçbir mesaj veliye görünmez.**
4. **Veli, öğrenci ve sınıf öğretmeni risk skorunu ve seviyesini görmez.** Sayısal olasılık hiçbir ekranda yok. Check-in cevaplarını yalnızca rehber görür (`docs/04` 4.1).
5. **LLM'e ad, kimlik numarası veya okul adı gitmez.** Yalnızca takma ad ve özet faktörler gider.
6. **LLM çıktısında teşhis dili ve suçlayıcı dil yasaktır.** Yasaklı kelime denetimi her çıktıda çalışır.
7. **Her LLM çağrısının şablon fallback'i vardır.** Demo modu LLM olmadan çalışır.
8. Sırlar `.env` dosyasında durur, repoya girmez (`.env.example` dosyasında değer olmaz).
9. **Kırmızı bayrak taşıyan vakada hiçbir LLM katmanı çalışmaz** ve veliye otomatik hiçbir şey gitmez (ADR-012). Bu kural kesme listesine girmez.
10. **Yerel model sunucusu (Ollama) ve veritabanı yalnızca 127.0.0.1'e bağlanır.** LAN'a açık tek kapı Next.js'tir (ADR-011).
11. Her LLM katmanının (Claude, yerel, önbellek, şablon) çıktısı aynı doğrulayıcıdan geçer ve hangi katmandan geldiği (`uretici`) kaydedilir.
12. Türkçe dışındaki her veli mesajı Türkçe geri çeviriyle birlikte rehbere gösterilir. Veli dili serbest seçer; doğrulanmış diller dışındakiler "deneysel" etiketlenir ve yerel modelle üretilmez (ADR-014).
13. Hackathonda gerçek kişisel veri yok; gerçek kullanımda Claude'a gönderim KVKK md. 9 kapsamında yurt dışına aktarımdır (ADR-016). Gerçek alan testi ayrı bir aşamadır; hukukçu ve psikolojik danışman desteği olmadan başlamaz.
14. **Check-in verisi veli mesajına girmez;** öğrenci "önce yalnızca rehber" dediyse rehber, öğrenciyle görüştüğünü kaydetmeden veli mesajı onaylayamaz (ADR-018).
15. **Yöneticinin değiştirebileceği eşik ve gruba özel eşik yoktur.** Adalet sorunları yanlılık kaynağı teşhisi ve yeni model sürümüyle çözülür (ADR-019).
16. **Arayüz Türkçedir;** dil seçimi yalnızca veli mesajı içindir (ADR-017). İçe aktarmada kimlik numarası alınmaz, veli bağlantısı tek kullanımlıktır (ADR-020, ADR-021).
17. **Zekâ testi, klinik tarama aracı ve duygu tanıma kullanılmaz** (ADR-024). Bilimsel ölçüm yalnızca geçerli aidiyet/bağlılık ölçekleriyle ve modele girdi olmadan yapılır.
18. **Yönetici görünümlerinde 5 kişiden küçük grup gösterilmez;** velinin serbest notu LLM'e otomatik gitmez ve kırmızı bayrak denetiminden geçer (ADR-022, ADR-025).
19. **Şiddet tahmin modeli, profil skoru ve gizli izleme yoktur** (mesaj, sosyal medya, kamera taraması). Endişe bildirimi ve tehdit değerlendirme kayıtları hiçbir LLM'e gitmez, yalnızca değerlendirme ekibi görür; öğrenciye, veliye ve sınıf öğretmenine "tehdit/risk" etiketi görünmez (ADR-027).
20. **Sunumdaki her sayı gerçek bir analizden veya doğrulanmış kaynaktan gelir;** sentetik veriden gelen oran ekranda ve slaytta "sentetik" diye etiketlenir (ADR-028).
21. **Yanıt kalitesi işareti "yalan" olarak adlandırılmaz ve yaptırıma yol açmaz;** yalnızca verinin ağırlığını düşürür. Kalite durumu ve zorbalık doğrulama sonucu yalnızca rehberde görünür; akran adlandırma anketi yoktur (ADR-030, ADR-031).

## 5. Teknoloji yığını (özet)
- **Frontend:** Next.js (App Router), TypeScript, Tailwind CSS, shadcn/ui, Recharts.
- **Backend:** FastAPI (Python 3.12+), SQLModel, PostgreSQL (fallback: SQLite), JWT.
- **AI:** scikit-learn (lojistik regresyon), fairlearn; LLM zinciri: Claude API (`anthropic` SDK, model `claude-opus-5-5`, structured outputs, prompt caching) → yerel model (Ollama, `httpx` ile, `format` JSON şeması) → onaylı yanıt önbelleği → Jinja2 şablon.
- Ayrıntılar ve gerekçeler: `docs/04-muhendislik-mimarisi.md` ve `docs/DECISIONS.md`.

## 6. Bitiş tanımı (bir iş paketi için)
- Kabul ölçütü sağlanmış (`docs/05` içindeki M-numaraları).
- `qa-test` testleri yeşil.
- `guvenlik-etik` incelemesinde açık kritik bulgu yok.
- `PROGRESS.md` güncel ve commit atılmış.
