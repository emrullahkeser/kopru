# 10 — Hackathon Öncesi Hazırlık ve Kodlamaya Geçiş Denetimi

> **Bu belgenin amacı:** Planlamadan kodlamaya geçerken hiçbir şeyin unutulmaması.
> - **A bölümü:** İnsanların hackathondan **önce** yapması gerekenler. Bunların bir kısmı hackathon ağında yapılamaz.
> - **B bölümü:** Claude Code'un klasörü aldığında, kod yazmaya başlamadan **önce** çalıştıracağı denetim (`CLAUDE.md` 0. bölüm). Eksik bulursa kullanıcıyı uyarır ve onay bekler.

## A. Hackathon öncesi (insan işi)

### A1. Makine ve araçlar (demo dizüstü)
| # | Madde | Neden | Durum |
|---|---|---|---|
| A1.1 | Python 3.12+ kurulu | Backend ve ML | [x] Bu makinede 3.13 var |
| A1.2 | Node.js LTS kurulu | Frontend | [ ] Bu makinede yok |
| A1.3 | Docker Desktop kurulu ve çalışıyor | Docker Compose | [ ] |
| A1.4 | Git ve GitHub erişimi; repo oluşturuldu | Devir ve iş birliği | [ ] Klasör henüz git deposu değil |
| A1.5 | NVIDIA sürücüsü güncel; `nvidia-smi` GPU'yu görüyor | Yerel model | [ ] |
| A1.6 | Ollama ≥ 0.17.1 kurulu; `OLLAMA_HOST` **ayarlanmamış** (varsayılan 127.0.0.1) | Yerel model + güvenlik (`04` 10.2) | [ ] |
| A1.7 | Aday modeller indirildi (Qwen3-14B ve Gemma 3 12B, 4-bit; her biri yaklaşık 8-9 GB) | Hackathon ağında inmeyebilir | **Ertelendi** (kullanıcı kararı, ADR-015; ihtiyaç olursa konuşulacak) |
| A1.8 | Docker içinden `host.docker.internal:11434` erişimi denendi | Backend konteyneri Ollama'ya ulaşabiliyor mu? | [ ] Kullanıcı deneyecek; olmazsa backend doğrudan çalıştırılır |
| A1.9 | BitLocker açık | Kayıp veya çalınma | [ ] |
| A1.10 | PISA 2022 öğrenci anketi dosyası (SPSS, yaklaşık 2 GB) OECD'den indirildi; isteğe bağlı IEA IDB Analyzer | M24 analizi | [ ] |
| A1.12 | (İsteğe bağlı) R ve `Rrepest`, `intsvy`, `survey` paketleri; `.sav` görüntülemek için GNU PSPP veya JASP. Hepsi ücretsiz; SPSS lisansı gerekmez (ADR-029) | M24 çapraz kontrolü | [ ] |
| A1.11 | Claude Code izin modu ve izin verilen komutlar kullanıcı tarafından ayarlandı (`11` 5. bölüm) | Oturumun izin beklemeden ilerlemesi | [ ] |

### A2. Hesaplar ve kararlar
| # | Madde | Durum |
|---|---|---|
| A2.1 | Claude Console hesabı ve bütçe. Dizüstünde `ant auth login` ile giriş ya da harcama limitli ayrı bir API anahtarı; hackathon sonrasında iptal edilecek | [ ] |
| A2.2 | Toplu işlerde `claude-haiku-5-5` kullanılacak mı? (ekip kararı) | [ ] |
| A2.3 | Arapça için anadili konuşan bir gözden geçiren | [ ] |
| A2.4 | Diğer diller için gözden geçiren (bulunan her dil "doğrulanmış"a alınabilir; bulunmazsa deneysel kalır, bu engel değil) | [ ] |
| A2.5 | Kişi-persona eşleşmesi (P1-P4, `05` 3. bölüm) | [ ] |
| A2.9 | PISA 2022 kodlama kitabından değişken adlarının doğrulanması (zorbalık, aidiyet, güvende hissetme indeksleri, okul kaçırma maddesi, ağırlıklar); PISA maddelerinin okulda kullanım koşulu; OECD Türkiye ülke notundaki zorbalık oranlarının elle kontrolü [K71]: kullanıcı `docs/kullanici-verileri/oecd-pisa-2022-turkiye.md` dosyasını doldurur | [ ] |
| A2.10 | Güvenli saklama kartı ve endişe bildirimi metinleri: ekip içi denetim (guvenlik-etik); gerçek alanda hukukçu ve psikolojik danışman | [ ] |
| A2.8 | Aidiyet ve okula bağlılık ölçeklerinin yazarlarından kullanım izni (engel değil; izin yoksa puanlar sentetik) | [ ] |
| A2.7 | Rehber haftalık kapasitesinin varsayılanı (öneri 8) ve öğretmen öneri şablonlarının ilk listesi (urun-ux) | [ ] |
| A2.6 | Kırmızı bayrak ifade listesi ve ekran metinleri: ekip içi kısa denetim (guvenlik-etik), Türk hukuku ve KVKK'ya uygunluk. Gerçek alan uygulamasında hukukçu ve psikolojik danışman desteği zorunlu (kullanıcı kararı) | [ ] |

### A3. Ölçümler (hackathondan önce yapılırsa saat kazandırır)
| # | Madde | Durum |
|---|---|---|
| A3.1 | 10 vakalık değerlendirme setinin ilk sürümü (sentetik vakalar) | [ ] |
| A3.2 | (A1.7'ye bağlı, ertelendi) İki yerel aday modelle bu sette Türkçe, Arapça ve İngilizce çıktı: şema uyumu, yasaklı kelime ihlali, insan puanı, yanıt süresi. Kazanan `OLLAMA_MODEL` olur | [ ] |
| A3.3 | Aynı sette Claude çıktısı (karşılaştırma ve önbellek için) | [ ] |

### A4. Ağ ve demo düzeni
| # | Madde | Durum |
|---|---|---|
| A4.1 | Ekibin kendi hotspot'u (WPA2/WPA3, güçlü parola) | [ ] |
| A4.2 | Windows Güvenlik Duvarı: yalnızca 3000 kapısı, yalnızca "Özel" profil | [ ] |
| A4.3 | Telefon → hotspot → dizüstü bağlantısı ve QR kod denendi; veli bağlantısının QR'ı telefonda açılıyor | [ ] |
| A4.4 | Yedek demo videosu için ekran kaydı aracı | [ ] |

## B. Kodlamaya geçiş denetimi (Claude Code çalıştırır)
Kullanıcı "kodlamaya başla" dediğinde orkestratör aşağıdakileri sırayla yapar. **Kod yazmaya ancak kullanıcı raporu onayladıktan sonra başlar.**

### B1. Belgeleri oku
`00`-`10`, `DECISIONS.md`, `PROGRESS.md`, `REQUIREMENTS.md`, `.claude/agents/*.md`.

### B2. Tutarlılık denetimi (her madde "tamam / eksik / çelişkili")
1. `05` içindeki her M-numarasının `04`'te bir uç noktası, veri modeli alanı ve rol menüsü karşılığı var mı?
2. `04` 6. bölümdeki her uç noktanın bir rolü ve bir M-numarası var mı?
3. Veli ve öğrenci uç noktalarının yanıt şemalarında risk skoru alanı bulunmadığı açıkça belirtilmiş mi?
4. Kesme listesi (`05` 4. bölüm), "kesilmez" maddeleri (kırmızı bayrak, insan onayı, yasaklı kelime denetimi) ile çelişiyor mu?
5. `CLAUDE.md` 3. bölümdeki dosya sahipliği tablosu `04` 13. bölümdeki klasör yapısını eksiksiz kapsıyor mu? (Ör. `backend/app/services/guvenlik/` ve `backend/app/onbellek/` kime ait?)
6. `.env.example` içindeki değişkenler `REQUIREMENTS.md` ile ve `04` 8. bölümle aynı mı?
7. `requirements.txt` içindeki sabit sürümler kurulabiliyor mu? (`pip install --dry-run`)
8. Kaynakçada atıf yapılıp tanımlanmamış veya tanımlanıp hiç kullanılmamış kaynak var mı?
9. `DECISIONS.md` ile diğer belgeler arasında çelişki var mı (ör. dağıtım yöntemi, dil listesi)?
10. `04` 4.1'deki rol bazlı bilgi izolasyonu tablosu ile `04` 6. bölümdeki yanıt açıklamaları ve menü tablosu uyumlu mu? Öğretmene skor veya check-in gösteren bir ekran ya da uç nokta kalmış mı?
11. Adalet paneli ile ilgili hiçbir belgede yöneticinin değiştirebileceği bir eşik veya gruba özel eşik kalmış mı (ADR-019)?
12. `.env.example` içindeki triyaj, içe aktarma, veli bağlantısı, güvenlik ve yapısal sinyal ayarları `04` 7.1, 9.3, 10.3 ve 10.4 ile aynı mı?
13. Hiçbir belgede zekâ testi, klinik tarama veya duygu tanıma girdisi kalmış mı (ADR-024)? Ölçek puanı modele girdi olarak geçiyor mu? (Geçmemeli.)
14. Yönetici uç noktalarının hepsinde küçük grup koruması (k ≥ 5) belirtilmiş mi?
15. Hiçbir belgede şiddet tahmin modeli, profil skoru veya gizli izleme kalmış mı (ADR-027)? Endişe bildirimi ve tehdit değerlendirme uç noktalarında LLM çağrısı var mı? (Olmamalı.)
16. Sunum ve demo belgelerinde kaynağı veya analizi gösterilmeyen bir sayı var mı (ADR-028)?
17. Yanıt kalitesi durumu veya zorbalık doğrulama sonucu öğrenci, veli veya öğretmen yanıtlarında görünüyor mu? Kalite işareti bir yaptırıma bağlanmış mı? (İkisi de olmamalı; ADR-030, ADR-031.)
18. `docs/kullanici-verileri/` içinde işlenmemiş kullanıcı aktarımı var mı?

### B3. Ortam denetimi (A bölümündeki makine maddeleri)
`python --version`, `node --version`, `docker --version`, `git --version`, `nvidia-smi`, `ollama --version`, `ollama list`; Claude erişimi için `ant auth status` (çıktının tamamı okunur). Bu komutlar yalnızca okur; hiçbir şey kurmaz.

### B4. Rapor ve onay
Orkestratör kullanıcıya kısa bir rapor sunar:
- **Engelleyiciler:** kod yazmaya başlamayı imkânsız kılan eksikler (ör. Node.js yok).
- **Riskler:** başlanabilir ama saat kaybettirebilecek eksikler (ör. yerel model indirilmemiş).
- **Çelişkiler:** belgeler arasında; her biri için önerilen düzeltme ve gerekiyorsa yeni bir ADR.

Kullanıcı onaylayınca `PROGRESS.md` içinde faz "UYGULAMA" yapılır ve ilk iş paketi başlar.

## C. Bu belge nasıl güncel tutulur
- Planlama fazında her plan değişikliği ilgili belgeye **ve** gerekiyorsa `DECISIONS.md`'ye işlenir; `PROGRESS.md` "Son güncelleme" satırı yenilenir.
- Özet belgeler de aynı turda güncellenir: `00-ozet.md` (tek paragraf, tasarım ilkeleri, açık kararlar, sayılar), `02` 6. bölüm, `03` özgünlük listesi, `REQUIREMENTS.md` (FR/NFR, ortam değişkenleri).
- A bölümündeki kutular yapıldıkça işaretlenir.
