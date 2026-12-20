# 10 — Hazırlık ve Kodlamaya Geçiş Denetimi (geçerli sürüm, ADR-032 sonrası)

> - **A bölümü:** İnsanların kodlamadan ve hackathondan **önce** yapması gerekenler.
> - **B bölümü:** Claude Code'un klasörü aldığında kod yazmaya başlamadan **önce** çalıştıracağı denetim (`CLAUDE.md` 0. bölüm). Eksik bulursa kullanıcıyı uyarır ve onay bekler.

## A. Hazırlık (insan işi)

### A1. Makine ve araçlar (demo dizüstü, Windows 11)
| # | Madde | Neden | Durum |
|---|---|---|---|
| A1.1 | Python 3.13 (`librosa` 1.1 en az 3.13 istiyor) | Backend ve yapay zekâ | [x] 3.13.14; `py` komutu 3.14 açıyor, betikler sürümü açıkça seçer |
| A1.2 | Node.js LTS | Frontend | [x] 26.15.1 (20.12.2026) |
| A1.3 | Git | Devir | [x] Yerel depo var |
| A1.4 | NVIDIA sürücüsü güncel; `nvidia-smi` GPU'yu görüyor; CUDA 12.8 destekli sürücü | Blackwell GPU (`docs/04` 7) | [x] Sürücü 621.47, 12 GB görünüyor; PyTorch denemesi P0'da |
| A1.5 | Ollama kurulu; `OLLAMA_HOST` **ayarlanmamış** (127.0.0.1); bir Türkçe metin modeli indirildi (aday: Qwen3-14B, Gemma 3 12B veya erişim onaylı Bilge 9B; 4-bit) | Yerel özet ve veli taslağı yedeği | [ ] (ADR-015'in yerini ADR-036 aldı: artık gerekli) |
| A1.6 | En az 30 GB boş disk (tahmin: modeller + veri setleri) | İndirmeler | [x] 200 GB boş |
| A1.7 | PowerShell betik izni: kullanıcı kendisi `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` çalıştırır (Claude değiştirmez) | `scripts/*.ps1` | [x] RemoteSigned |
| A1.8 | Claude Code izin modu ve izin verilen komutlar kullanıcı tarafından ayarlandı (`11` 5. bölüm) | Kesintisiz çalışma | [ ] |
| A1.9 | BitLocker açık | Kayıp veya çalınma | [ ] |
| A1.10 | (İsteğe bağlı) ffmpeg | Bazı ses biçimlerini çözmek için yedek | [x] 9.1 |

### A2. Hesaplar, erişimler ve lisanslar
| # | Madde | Durum |
|---|---|---|
| A2.1 | Hugging Face hesabı ve okuma anahtarı (`HF_TOKEN`); pyannote konuşmacı ayırma hattının koşullarının kabulü; Bilge-embedding-1B lisans onayı [K96] | [ ] |
| A2.2 | Claude Console: dizüstünde `ant auth login` ya da harcama limitli ayrı bir API anahtarı (yalnızca veli taslağı için; yoksa yerel/şablon) | [ ] |
| A2.3 | Veri setlerinin indirilmesi: TurEV-DB [K91], CREMA-D, RAVDESS; lisanslarının okunup `docs/kullanici-verileri/veri-lisanslari.md` dosyasına işlenmesi | [ ] |
| A2.4 | emotion2vec+ lisans dosyasının okunması [K92] | [ ] |
| A2.5 | Riskli Davranışlar Ölçeği için yazardan kullanım izni [K94][K95] (engel değil; izin yoksa yer tutucu maddeler) | [ ] |
| A2.6 | ÇEDDÖ'nün açık adı ve kaynağı: kullanıcı `docs/kullanici-verileri/olcekler.md` dosyasına yazar | [ ] |
| A2.7 | Kişi-persona eşleşmesi (ekip içinde kim hangi alanı denetler) | [ ] |

### A3. Veri ve test setleri (insan işi; gerçek öğrenci yok)
| # | Madde | Durum |
|---|---|---|
| A3.1 | Sentetik görüşme senaryoları: 5 profil × en az 2 senaryo (Olağan, Kısık/Yorgun, Kaynak Uyumsuzluğu, Zaman İçinde Kötüleşen, Acil Durum). Metin taslağını ai-ml yazar, ekip gözden geçirir | [ ] |
| A3.2 | Senaryoların ses kayıtları: iki ekip üyesi (rehber ve öğrenci rolü), sessiz oda; her senaryo 2-3 dakika; kalibrasyon bölümüyle. Ekip üyeleri kendi sesleri için yazılı onay verir | [ ] |
| A3.3 | Acil durum test seti: **kuralı yazmayan** bir ekip üyesi en az 60 cümle yazar (yarısı gerçek acil ifade, yarısı olumsuzluk/mecaz/benzer ama acil olmayan) | [ ] |
| A3.4 | Kalibrasyon soruları ve rıza metinleri (urun-ux taslak, ekip içi denetim; gerçek alanda hukukçu ve psikolojik danışman) | [ ] |

### A4. Ağ ve demo düzeni
| # | Madde | Durum |
|---|---|---|
| A4.1 | Ekibin kendi hotspot'u (WPA2/WPA3) | [ ] |
| A4.2 | Windows Güvenlik Duvarı: yalnızca 3000 kapısı, yalnızca "Özel" profil | [ ] |
| A4.3 | Telefondan veli portalına erişim denendi | [ ] |
| A4.4 | Yedek demo videosu için ekran kaydı aracı | [ ] |

## B. Kodlamaya geçiş denetimi (Claude Code çalıştırır)
Kullanıcı "kodlamaya başla" dediğinde orkestratör aşağıdakileri sırayla yapar. **Kod yazmaya ancak kullanıcı raporu onayladıktan sonra başlar.**

### B1. Belgeleri oku
`CLAUDE.md`, `00`, `03`-`08`, `10`, `11`, `DECISIONS.md` (kapsam tablosu + ADR-032 sonrası), `PROGRESS.md`, `REQUIREMENTS.md`, `.claude/agents/*.md`. **`docs/arsiv/` okunmaz ve kaynak alınmaz.**

### B2. Tutarlılık denetimi (her madde "tamam / eksik / çelişkili")
1. `05` içindeki her M-numarasının `04`'te uç noktası, veri modeli alanı ve menü karşılığı var mı?
2. `04` 5. bölümdeki her uç noktanın bir rolü ve bir M-numarası var mı?
3. Öğrenci ve veli yanıt şemalarında sinyal, olasılık, öncelik veya vaka alanı bulunmadığı açık mı (`04` 2.2)?
4. Kesme listesi "asla kesilmez" maddeleriyle çelişiyor mu?
5. `CLAUDE.md` 3. bölümdeki sahiplik tablosu `04` 6. bölümdeki klasörleri eksiksiz kapsıyor mu?
6. `.env.example`, `REQUIREMENTS.md` ve `04` içindeki değişken adları aynı mı?
7. `requirements.txt` kurulabiliyor mu (`pip install --dry-run -r requirements.txt`)? `requirements-ai.txt` uyumu P0'a bırakılır.
8. Kaynakçada atıf yapılıp tanımlanmamış veya hiç kullanılmamış kaynak var mı?
9. Geçerli belgelerde arşivlenmiş bir özelliğe (sınıf öğretmeni ekranı, yönetici, adalet paneli, triyaj, toplu içe aktarma, PISA) bağımlılık kalmış mı?
10. Ses veya görüşme dökümünün bilgisayar dışına (Claude dahil) gittiği bir akış var mı? (Olmamalı, ADR-037.)
11. Ses grubunun tek başına "öncelikli" öneri ürettiği bir kural var mı? (Olmamalı, ADR-034.)
12. "Yalan", teşhis, suç tahmini veya "risk skoru" dili kalmış mı?
13. Acil durum vakasında LLM çağrısı yapan bir yol var mı? Alıcısı olmayan acil uyarı veya kuralı atlayan bir metin girişi var mı? (Olmamalı, ADR-038, ADR-045.)
14. Rıza denetimi olmadan ses yüklenen veya akustik analiz yapılan bir yol var mı?
15. Kilitli öğrencinin verisini veya atanmış rehberin adını sızdıran bir uç nokta var mı?
16. Kalite raporu şemasında veri kaynağı ve "sentetik/oyuncu verisi" etiketi zorunlu mu?
17. `docs/kullanici-verileri/` içinde işlenmemiş kullanıcı aktarımı var mı?

### B3. Ortam denetimi (yalnızca okur, hiçbir şey kurmaz)
`python --version`, `node --version`, `git --version`, `nvidia-smi`, `ollama --version`, `ollama list`, `Get-ExecutionPolicy -List`, boş disk alanı; Claude erişimi için `ant auth status` (çıktının tamamı okunur).

### B4. Rapor ve onay
- **Engelleyiciler:** kod yazmayı imkânsız kılan eksikler (ör. Node.js yok).
- **Riskler:** başlanabilir ama saat kaybettirecek eksikler (ör. HF erişim onayı yok, GPU sürücüsü eski).
- **Çelişkiler:** belgeler arasında; her biri için önerilen düzeltme ve gerekiyorsa yeni ADR.
Kullanıcı onaylayınca `PROGRESS.md` fazı "UYGULAMA" yapılır ve P0 başlar.

## C. Bu belge nasıl güncel tutulur
- Her plan değişikliği ilgili belgeye ve gerekiyorsa `DECISIONS.md`'ye işlenir; `PROGRESS.md` "Son güncelleme" yenilenir.
- Özetler aynı turda: `00`, `03`, `REQUIREMENTS.md`.
- A bölümündeki kutular yapıldıkça işaretlenir.
