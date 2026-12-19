# REQUIREMENTS — KÖPRÜ

Bu dosyanın iki amacı var:
1. Ürünün işlevsel ve işlevsel olmayan gereksinimlerini tek yerde toplamak.
2. Proje GitHub'dan **başka bir bilgisayara** alındığında ortamı kurup ajan orkestrasyonunun kaldığı yerden devam etmesini sağlamak.

---

## A. Yeni makinede kurulum ve devam

### A1. Ön koşullar
| Araç | Sürüm | Neden |
|---|---|---|
| Git | 2.40+ | Repo |
| Python | 3.12+ (3.13 ile test edildi) | Backend ve AI |
| Node.js | 20 LTS+ | Next.js frontend |
| Docker Desktop | güncel | Docker Compose; yoksa SQLite ve doğrudan çalıştırma |
| Claude Code | güncel sürüm | Orkestratör ve persona ajanları |
| Claude API erişimi | — | 1. LLM katmanı; yoksa zincir yerel model → önbellek → şablon |
| NVIDIA GPU + güncel sürücü | ≥ 12 GB VRAM önerilir (demo dizüstü: RTX 5070 Ti Laptop, 32 GB RAM) | 2. LLM katmanı (yerel model) |
| Ollama | ≥ 0.17.1, yalnızca 127.0.0.1 | Yerel model sunucusu; model dosyası (~9 GB) önceden indirilir |

Hackathon öncesi yapılacakların işaretlenebilir listesi: [docs/10-hazirlik-ve-gecis-kontrolu.md](docs/10-hazirlik-ve-gecis-kontrolu.md).

### A2. Adımlar (Windows PowerShell)
```powershell
git clone <REPO_URL> kopru
```
```powershell
cd kopru
```
```powershell
python -m venv .venv
```
```powershell
.\.venv\Scripts\Activate.ps1
```
```powershell
pip install -r requirements.txt
```
```powershell
Copy-Item .env.example .env
```
Ardından `.env` dosyasını düzenle. Claude API için önerilen yol tarayıcıdan giriş yapmak: `ant auth login` (Anthropic CLI). Alternatif olarak `ANTHROPIC_API_KEY` değişkenini kendin doldurabilirsin. Anahtarı kimseyle, sohbet dahil, paylaşma.

Yerel model (seçilen modelin adı `docs/10` A3.2 ölçümünden sonra `.env` içindeki `OLLAMA_MODEL`'e yazılır):
```powershell
ollama pull qwen3:14b
```
```powershell
ollama pull gemma3:12b
```

Frontend iskeleti kurulduktan sonra:
```powershell
cd frontend; npm install
```

macOS / Linux için aynı adımlar geçerli; yalnızca etkinleştirme komutu `source .venv/bin/activate` ve kopyalama komutu `cp .env.example .env`.

### A3. Orkestrasyona devam
1. Proje klasöründe Claude Code'u aç. `CLAUDE.md` otomatik okunur.
2. Orkestratöre şunu yaz:
   - Planlama fazındaysan: **"Devir protokolünü uygula; plan belgelerini güncel tut."**
   - Kodlamaya geçmek istiyorsan: **"Kodlamaya başla."** Orkestratör önce `docs/10` B bölümündeki denetimi çalıştırır, eksikleri raporlar ve onayını bekler.
   - Kodlama sürüyorsa: **"Devir protokolünü uygula ve süren işe devam et."**
3. Orkestratör önce `docs/PROGRESS.md` ve `docs/DECISIONS.md` dosyalarını okur, sonra işi `.claude/agents/` altındaki personalara dağıtır.

### A4. Limitler dolmadan önce yapılacaklar
- Orkestratörden `PROGRESS.md` dosyasını güncellemesini iste.
- `git add -A` ve `git commit` yap, ardından `git push`.
- `.env` dosyası commit'lenmez. Yeni makinede `.env.example` dosyasından yeniden oluşturulur.

---

## B. İşlevsel gereksinimler (MVP)
Kabul ölçütleri `docs/05-mvp-ve-canli-demo.md` içindeki M1-M26 ile birebir eşleşiyor.

| Kod | Gereksinim |
|---|---|
| FR-1 | Sistem beş rolü (öğretmen, rehber, veli, öğrenci, yönetici) ayırır. Her rol farklı sol menü ve ana sayfa görür (M1) |
| FR-2 | Sentetik veri üreteci ve eğitim betiği tek komutla model ve model kartı üretir (M2) |
| FR-3 | Öğretmen kendi sınıfı için skorsuz destek önerileri görür: somut gözlem + şablon öneri. Olasılık, seviye, kademe ve check-in verisi öğretmene hiç gönderilmez (M3) |
| FR-4 | Sistem öğrencileri rehberin haftalık kapasitesine göre kademelendirir (acil, rehber vakası, öğretmen takibi, bekleyen, izleme); öğretmen rehbere danışabilir; rehber kademeyi gerekçeyle değiştirebilir (M4) |
| FR-5 | Rehber, katalogdan seçilmiş 1-3 müdahale içeren bir plan taslağı üretir, düzenler ve onaylar (M5) |
| FR-6 | Rehber, velinin seçtiği dilde veli mesajı taslağı üretir (doğrulanmış: kolay okunur Türkçe, Arapça, İngilizce; deneysel: diğer bütün diller; arayüz Türkçe); Türkçe dışındakiler Türkçe geri çeviriyle gelir. Onay olmadan mesaj veliye görünmez (M6) |
| FR-7 | Veli onaylı mesajı velinin dilinde tek kartta görür ve hazır yanıtla (düğmeler de velinin dilinde) cevap verir (M7) |
| FR-8 | Öğrenci gönüllü haftalık check-in gönderir (ruh hali, aidiyet, yardım tercihi, isteğe bağlı not, "önce yalnızca rehber" tercihi); formun başında görünürlük sınırı yazar; check-in verisi veli mesajına girmez (M8) |
| FR-9 | Yönetici grup bazında duyarlılık, YPO, YNO, ABROCA, yanlılık kaynağı teşhisini, v1/v2 model karşılaştırmasını ve müdahale hunisini görür; eşiği değiştiremez, yalnızca salt okunur simülasyon yapar (M9) |
| FR-10 | Demo modunda LLM çağrılmadan şablon veya önbellekle çalışılır; etkin katman ekranda görünür (M10) |
| FR-11 | Müdahale kataloğu okul dışı kaynakları içerir ve plan bunları önerebilir (M11) |
| FR-12 | Öğrencinin yardım tercihi plana girdi olur (M12) |
| FR-13 | Adalet paneli kaçırılanları ve check-in doldurmayan öğrencileri gösterir (M13) |
| FR-14 | Kırmızı bayraklı check-in acil vaka açar; o vakada hiçbir LLM katmanı çalışmaz, veliye otomatik bir şey gitmez (M14) |
| FR-15 | İnternet yokken plan ve mesaj taslağı yerel modelden üretilir (M15) |
| FR-16 | Yönetici CSV/XLSX dosyasıyla toplu öğrenci verisi yükler: önizleme, hatalı satır raporu, sütun eşleme, kimlik numarası sütunu reddi, geri alma; özürlü ve özürsüz devamsızlık ayrı (M16) |
| FR-17 | Veli şifresiz girer: tek kullanımlık bağlantı + 6 haneli kod; 72 saat, tek kullanım, 5 yanlış denemede kilit (M17) |
| FR-18 | Yönetici müdahale hunisini gruba göre, adım dönüşüm oranları, en büyük kayıp adımı, ulaşma süresi ve o gruptaki en sık aile engeliyle görür; 5 kişiden küçük grup gösterilmez (M18) |
| FR-19 | Veli kendi dilinde engel ve görüşme tercihi bildirir; rehber uyan görüşme saatini önerir; engel kodları plana girer; veli notu kırmızı bayrak denetiminden geçer (M19) |
| FR-20 | Sistem operasyonel gruplarda birlikte kötüleşmeyi binom testi ve Benjamini-Hochberg düzeltmesiyle bulur; bireysel risk düzeyini değiştirmez (M20) |
| FR-21 | Öğrenci dönem anketini gönüllü doldurur; puan kural tabanlı ve referans aralıklı; rehber model, ölçek ve öğretmen gözlemini yan yana ve uyum durumuyla görür (M21) |
| FR-22 | YZ güvenlik değerlendirme seti her LLM katmanında çalışır ve rapor üretir; LLM çıktısı kişisel veri için taranır; hassas serbest metinler şifreli; denetim logu doğrulanabilir (M22) |
| FR-23 | Öğrenci (adsız seçenekli), öğretmen ve veli yapılandırılmış endişe bildirimi yapar; kural tabanlı aciliyet denetimi; ekip kontrol listesi; LLM yok; "tehdit/risk" etiketi ekip dışına görünmez; bütün velilere aynı bilgilendirme kartı (M23) |
| FR-24 | PISA 2022 Türkiye analizi ve model kalite/kararlılık raporu güven aralıklarıyla üretilir ve yönetici "Kalite Raporu" ekranında görünür (M24) |
| FR-25 | Dönem anketi yanıtlarının kalite durumu (güvenilir / şüpheli / geçersiz) kural tabanlı göstergelerle hesaplanır; şüpheli veri üçgenlemede ağırlık kaybeder; tespit edicinin doğruluğu enjeksiyon testiyle raporlanır (M25) |
| FR-26 | Rehber bir öğrencinin zorbalık kaynaklarını yan yana görür ve görüşme sonucunu kaydeder; yönetici yalnızca toplu sıcak noktaları görür (M26) |

## C. İşlevsel olmayan gereksinimler
| Kod | Gereksinim | Ölçüt |
|---|---|---|
| NFR-1 Responsive | Veli ve öğrenci 375 pikselde, rehber ve yönetici 1280 pikselde kusursuz | Playwright ekran görüntüsü kontrolü |
| NFR-2 Erişilebilirlik | WCAG 2.1 AA | Kontrast, klavye ile gezinme, etiketler |
| NFR-3 Performans | Panel yüklemesi 2 saniyenin altında; Claude ilk token 2 saniyenin altında, plan tamamı 10 saniyenin altında; Claude zaman aşımı 8 saniye; yerel model planı 20 saniyenin altında | Demo provasında ölçülür |
| NFR-4 Gizlilik | Gerçek kişisel veri yok; LLM'e yalnızca takma adlı özet gider; erişimler loglanır | guvenlik-etik incelemesi |
| NFR-5 Güvenlik | RBAC + `okul_id` izolasyonu, bcrypt, kısa ömürlü JWT, oran sınırlama, sırlar `.env` dosyasında | pytest RBAC testleri |
| NFR-6 Etik | Veli ve öğrenciye skor gösterilmez; teşhis dili yasak; insan onayı zorunlu | Testler ve inceleme |
| NFR-7 Dayanıklılık | LLM hatası veya internet kesintisi demoyu durdurmaz | Taklit (mock) testleri, Wi-Fi kapalı prova |
| NFR-12 Rol bazlı bilgi izolasyonu | Her rolün API yanıtı yalnızca o rolün görebileceği alanları içerir (`04` 4.1) | Rol başına yanıt şeması testleri |
| NFR-13 Dosya ve bağlantı güvenliği | `04` 10.3'teki önlemler | pytest + guvenlik-etik incelemesi |
| NFR-14 YZ güvenliği | Güvenlik değerlendirme setinde kişisel veri sızıntısı ve kırmızı bayrak atlatma vakalarının tamamı engelleniyor; diğer vakalarda sonuç raporlanıyor | `ai/guvenlik_eval/` raporu |
| NFR-15 Küçük grup koruması | Yönetici görünümlerinde k ≥ 5 | pytest |
| NFR-17 Kalite tespitinde yanlış alarm | Geçerli yanıtlarda yanlış alarm ≤ %5; "şüpheli" oranında gruplar arası belirgin fark yok | Enjeksiyon testi + adalet paneli |
| NFR-16 Tekrarlanabilir analiz | `ai/analiz/` tek komutla aynı sayıları üretir; analiz planı sonuçlardan önce commit'lenmiş | Tohum + commit geçmişi |
| NFR-11 Ağ güvenliği | LAN'a yalnızca Next.js (3000) açık; FastAPI, PostgreSQL ve Ollama yalnızca 127.0.0.1 | Kapı taraması, guvenlik-etik incelemesi |
| NFR-8 Taşınabilirlik | Tek komutla kurulum; Docker yoksa SQLite | Bu dosyanın A bölümü |
| NFR-9 Tekrarlanabilirlik | Sentetik veri ve model sabit seed ile üretilir | Aynı seed ile aynı metrikler |
| NFR-10 Web tabanlı | Kurulum gerektirmeyen tarayıcı uygulaması (masaüstü, tablet, telefon) | — |

## D. Ortam değişkenleri
Ayrıntılar ve açıklamalar `.env.example` dosyasında.

| Değişken | Açıklama |
|---|---|
| `ANTHROPIC_API_KEY` | Opsiyonel; `ant auth login` kullanılıyorsa boş bırak |
| `LLM_MODEL` | Varsayılan `claude-opus-5-5` |
| `LLM_SAGLAYICI_SIRASI` | Zincir; varsayılan `claude,yerel,onbellek,sablon` |
| `DEMO_MODE` | `true` olursa Claude ve yerel model atlanır |
| `OLLAMA_URL`, `OLLAMA_MODEL`, `YEREL_LLM_TIMEOUT_SECONDS` | Yerel model; URL yalnızca 127.0.0.1 |
| `DOGRULANMIS_DILLER`, `KAPALI_DILLER`, `ORNEK_VELI_DILLERI` | Dil düzeyleri; listede olmayan her dil deneysel (ADR-014) |
| `API_IC_URL` | Next.js'in `/api` isteklerini yönlendirdiği iç FastAPI adresi |
| `DATABASE_URL` | PostgreSQL veya `sqlite:///./kopru.db` |
| `JWT_SECRET` | Rastgele uzun bir dize |
| `CORS_ORIGINS` | Frontend adresleri |
| `REHBER_HAFTALIK_KAPASITE`, `OGRETMEN_TAKIBI_YUKSELTME_HAFTA` | Triyaj (ADR-018); varsayılan 8 ve 2 |
| `DEVAMSIZLIK_OZURSUZ_SINIR`, `DEVAMSIZLIK_TOPLAM_SINIR` | Yönetmelik sınırı uyarısı; 2013 metnine göre 10 ve 30, gerçek kullanımdan önce doğrulanacak |
| `ICE_AKTARMA_MAKS_MB`, `ICE_AKTARMA_MAKS_SATIR` | İçe aktarma sınırları (ADR-020) |
| `VELI_BAGLANTI_SURE_SAAT`, `VELI_KOD_MAKS_DENEME`, `VELI_OTURUM_GUN` | Veli bağlantısı (ADR-021) |
| `ALAN_SIFRELEME_ANAHTARI`, `SAKLAMA_SURESI_GUN` | Alan şifreleme (değer `.env` dosyasında, repoya girmez) ve serbest not saklama süresi (ADR-025) |
| `YAPISAL_FDR`, `YAPISAL_MIN_GRUP`, `YAPISAL_MIN_ETKILENEN`, `KUCUK_GRUP_ESIGI` | Yapısal sinyal (ADR-023) ve küçük grup koruması |
