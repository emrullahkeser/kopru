# P0b ölçüm raporu: model belleği, süre ve seçimler

- **Tarih:** 20.12.2026
- **Kaynak:** `eval_lab/p0/sonuc.json` (`olcum.py tumu`, çıkış kodu 0). Bu rapor yazılırken hiçbir adım yeniden çalıştırılmadı.
- **Veri etiketi:** Bütün doğruluk sayıları **sentetik veriden** gelir: Windows yerel TTS sesleri (Microsoft Tolga, Türkçe; Microsoft Zira, İngilizce) ve elle yazılmış uydurma cümleler. Gerçek konuşmada, hele **gerçek çocuk konuşmasında doğruluk bilinmiyor** (ADR-044). Bu sayılar sunumda doğruluk kanıtı olarak kullanılmaz; yalnızca "duman testi geçti" anlamına gelir.
- **Ölçüm yöntemi:** VRAM değerleri NVML ile alınan farktır, CUDA bağlamını da içerir. Ortam tabanı 283 MiB. Her ölçüm temiz bir alt süreçte 3 kez tekrarlandı; tekrarlar arasındaki fark en çok %16 (gömme), çekirdek hatta %0,8. İlk yükleme süreleri işletim sistemi dosya önbelleği boşaltılmadan ölçüldü, yani gerçek "soğuk disk" süresi biraz daha uzun olabilir.

## 1. Ortam ve GPU uyumu

| Öğe | Değer |
|---|---|
| GPU | NVIDIA GeForce RTX 5070 Ti Laptop GPU, 12 227 MiB, sürücü 621.47 |
| Python | 3.13.14 |
| PyTorch | 2.11.0+cu128 (CUDA 12.8) |
| CTranslate2 / faster-whisper | 4.9.4 / 1.2.1, `device="cuda"`, `compute_type="int8_float16"` |
| Sonuç | **Blackwell + CUDA 12.8 çalışıyor.** PyTorch modelleri (emotion2vec+, WeSpeaker, BERT, MiniLM) ve CTranslate2 (Whisper) GPU'da hatasız çalıştı. CPU yedeğine gerek kalmadı. |

P0a'dan gelen kural geçerli: CTranslate2 GPU'da kullanılmadan önce aynı süreçte `import torch` yapılmalı, yoksa `cublas64_12.dll` bulunamıyor.

## 2. Model başına ölçüm (tek başına)

"Dakika ses başına" = 1 dakikalık sesi (NER ve gömmede o sesin dökümünü) işleme süresi, GPU sıcakken, 3 tekrarın ortancası.

| Bileşen | Model (revizyon sabit, `sonuc.json`) | VRAM yüklü / tepe (MiB) | Yükleme ilk / ikinci (sn) | İçe aktarma (sn) | sn / dk ses |
|---|---|---|---|---|---|
| VAD | Silero VAD 6.3 (CPU) | 0 / 0 | 0,05 / 0,03 | 0,01 | 0,363 |
| STT | Systran/faster-whisper-large-v3 (int8_float16, beam 5, kelime damgası) | 1641 / 2133 | 6,25 / 5,07 | 2,1 | 3,815 |
| Duygu | emotion2vec/emotion2vec_plus_large | 765 / 995 | 5,05 / 1,24 | 9,5 | 0,240 |
| Konuşmacı gömmesi | pyannote/wespeaker-voxceleb-resnet34-LM (256 boyut) | 167 / 269 | 0,87 / 0,04 | 3,11 | 0,082 |
| NER (büyük/küçük harf duyarlı) | akdeniz27/bert-base-turkish-cased-ner | 593 / 665 | 2,64 / 0,37 | 0,5 | 0,009 |
| NER (küçük harfli) | saribasmetehan/bert-base-turkish-uncased-ner | 593 / 665 | 2,63 / 0,36 | 0,48 | 0,009 |
| Gömme | sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 (384 boyut) | 599 / 669 | 1,78 / 0,87 | 2,42 | 0,008 |

### "Birlikte" adımı (bütün seçili modeller aynı süreçte, 303,9 sn ses)

Seçim: large-v3 + emotion2vec+ large + WeSpeaker + akdeniz cased NER + MiniLM.

| Ölçü | Değer |
|---|---|
| Biriken VRAM (yükleme sırasıyla) | STT 1641 → +duygu 2269 → +konuşmacı 2299 → +NER 2753 → +gömme 3213 MiB |
| Hepsi yüklü | 3213 MiB |
| **Toplam tepe** | **3831 MiB / 12 227 MiB (%31)**; `nvidia-smi` sondası 3416 MiB |
| 12 GB'a sığıyor mu | **Evet**, yaklaşık 8,4 GB boşluk. `MODEL_SICAK_TUT=true` güvenle açılabilir; yükle-boşalt moduna gerek yok. |
| Hepsini yükleme | 14,9 sn |

NER modeli saribas uncased ile değiştirilirse sonuç değişmez: iki model aynı mimari ve aynı bellek/süre değerinde (tek başına ölçüm).

## 3. Hedef: 5 dk kayıt → kart < 2 dk (`docs/04` 11)

5 dakikalık ses için "birlikte" adımında ölçülen süreler (sn):

| Adım | İlk çalışma | Sıcak (ortanca) |
|---|---|---|
| VAD (CPU) | 1,84 | 1,85 |
| STT | 19,40 | 18,20 |
| Duygu (107 bölüm, hepsi) | 1,89 | 1,21 |
| NER | 0,23 | 0,05 |
| Konuşmacı gömmesi | 1,25 | 0,43 |
| Gömme | 0,46 | 0,04 |
| **Toplam (ölçülen yapay zekâ adımları)** | **25,1** | **21,8** |
| Model yükleme (bir kez) | 14,9 | 0 (`MODEL_SICAK_TUT`) |
| **Soğuk başlangıç toplamı** | **38,2** (+ içe aktarma, kabaca 15-18 sn) | |

**Hedef tutuyor.** En kötü durumda (işçi yeni açılmış, modeller yüklenmemiş) tahmin 55-60 sn, sıcak işçide yaklaşık 22 sn; 120 sn sınırının altında 2-5 kat pay var. STT toplam sürenin %80'inden fazlası.

Bu toplama **girmeyenler** (ölçülmedi, P5a'da ölçülmeli): ses şifresinin çözülmesi, akustik özellikler (perde, hız, enerji; `librosa`), acil durum kuralı, maskeleme, referans çizgisi ve kart hesabı, veritabanı yazımı. Bunların CPU işi olması ve birkaç saniyeyi geçmemesi beklenir; tek istisna `librosa.pyin` ile perde çıkarımıdır, 5 dakikalık seste onlarca saniye sürebilir (bkz. 8). Yerel LLM özeti (adım 9) karttan sonra çalışır ve bu hedefe dahil değildir; Ollama ölçülmedi.

## 4. Seçimler

| Bileşen | Seçim | Gerekçe |
|---|---|---|
| **STT** | **faster-whisper large-v3, int8_float16** | 5 dk ses 18,2 sn, tepe 2,1 GB. TTS sesinde WER %0,9 (5 dk, 535 kelime) ve %3,5 (60 sn); `stt_guven` en düşük 0,816. **Turbo gerekmiyor**: indirme koşulu (hedef tutmazsa veya sığmazsa) oluşmadı. |
| **Duygu** | **emotion2vec+ large** | 765 MiB, 0,24 sn/dk. **Base gerekmiyor**: indirme koşulu (sığmazsa) oluşmadı. 9 çıktı sınıfı Çince/İngilizce adla geliyor (`生气/angry` … `<unk>`); adaptör bunları sabit bir eşlemeyle iç adlara çevirmeli, `其他/other` ve `<unk>` sinyal olarak kullanılmamalı. Duygu adları arayüzde tanı gibi sunulmaz (ADR-033). |
| **NER** | **saribasmetehan/bert-base-turkish-uncased-ner** (öneri) | Döküm küçük harfli olduğunda akdeniz cased çöküyor; uncased model tutuyor (aşağıdaki tablo). Uncased modelin yanlış alarmları hitaplar (`hanım`, `abi`, `teyze`, `bey`); bunlar kısa bir hitap listesiyle elenebilir. Maskelemede kaçırma, fazla maskelemeden pahalı olduğu için duyarlılık öne alındı. |
| **Gömme** | **MiniLM-L12-v2** (MVP için, karar orkestratörde) | 8 konuda 24 cümleden 20'si doğru (%83), konulu/nötr ayrımı AUC 0,979, 600 MiB, uzaktan kod yok, Apache-2.0. **e5 ve bge-m3 indirmek gerekmiyor.** Ancak plan belgesinde birincil model Bilge-embedding-1B (`.env.example` `GOMME_MODEL`); o **ölçülmedi** (erişim onayı ve `trust_remote_code` gerekir). Bkz. 8. |
| **Konuşmacı gömmesi** | **pyannote/wespeaker-voxceleb-resnet34-LM** | 167 MiB, 0,08 sn/dk. Duman testinde aynı ses kosinüs ≥0,531 (ortanca 0,786), farklı ses ≤0,381; iki küme doğruluğu 1,0 (24 parça). `docs/04` 3.2 yöntem 2 (rehber örneği) ve 3 (iki küme) için kullanılabilir. |
| VAD | Silero VAD (CPU) | 0,36 sn/dk, GPU belleği yok. |

### NER: küçük harfli dökümde karşılaştırma (32 uydurma cümle; 20 PER, 8 LOC, 3 ORG)

| Model | Kip | PER | LOC | ORG | Yanlış alarm |
|---|---|---|---|---|---|
| akdeniz cased | yazılı (düzgün büyük harf) | 20/20 | 8/8 | 3/3 | 0 |
| akdeniz cased | döküm (küçük harf) | 16/20 | 2/8 | **0/3** | 0 |
| akdeniz cased | döküm, sözcük başı büyük + birleşim | 18/20 | 4/8 | 1/3 | 0 |
| saribas uncased | yazılı | 20/20 | 8/8 | 3/3 | 11 (hitaplar ve tek harfli ek parçaları: `a`, `nda`, `e`, `ta`, `ne`) |
| saribas uncased | **döküm (küçük harf)** | **19/20** | **7/8** | **3/3** | 4 (`hanım`, `abi`, `teyze`, `bey`) |

saribas'ın kaçırdıkları: `barış` (aynı zamanda cins isim), `bağlıca` (küçük yer adı). Bunlar ad listesi + düzenli ifade katmanıyla (`docs/04` 7 yedeği) yakalanmalı. Yazılı kipteki tek harfli yanlış alarmların kesme işaretinden sonraki ekler olduğu tahmin ediliyor, doğrulanmadı. Seçim aynı küçük küme üzerinde yapıldığı için sayılar iyimserdir.

Not: Whisper large-v3 TTS sesinde büyük harf ve noktalama üretti (`dokum_ornegi`), "birlikte" adımında akdeniz cased iki adı (`Elif`, `Kerem`) buldu. Gerçek konuşmada Whisper'ın özel isimleri büyük harfle yazacağı garanti değil; bu yüzden büyük/küçük harften bağımsız model güvenli seçim.

### Ertelenen modeller: indirilmesi gereken var mı

| Model | İndirme koşulu | Durum |
|---|---|---|
| faster-whisper-large-v3-turbo | large-v3 hedefi tutmazsa / sığmazsa | **Gerekmiyor** |
| emotion2vec_plus_base | large sığmazsa | **Gerekmiyor** |
| akdeniz XLM-R, yeniguno, isakulaksiz, btniq, OpenMed NER | ilk iki NER adayı küçük harfte yetersizse | **Gerekmiyor** (saribas yeterli) |
| multilingual-e5-base, bge-m3 | MiniLM 8 konuyu ayıramazsa | **Gerekmiyor** (isteğe bağlı: konu doğruluğu yetmezse önce e5-base, uzaktan kod yok) |
| Bilge-embedding-1B (plandaki birincil) | ölçüm listesinde yoktu | **Karar gerekli** (bkz. 8) |
| pyannote konuşmacı ayırma hattı | ölçüm listesinde yoktu | **Ölçülmedi**; `HF_TOKEN` ve erişim onayı gerekir (bkz. 8) |

## 5. Ağ denetimi ve güvenlik

### Ağ (üç kip; Python soket denemeleri kaydedilip engellendi, süreç TCP bağlantıları ayrıca izlendi)

| Kip | Ayarlar | Dışarı deneme | Kaynak |
|---|---|---|---|
| **korumalı (ürün ayarı)** | `HF_HUB_OFFLINE=1`, `HF_HUB_DISABLE_TELEMETRY=1`, `PYANNOTE_METRICS_ENABLED=false` + kodda `local_files_only=True`, `trust_remote_code=False`, FunASR `disable_update=True` | **0** | - |
| yalnız ortam değişkeni | aynı değişkenler, kod argümanları varsayılan | 1 | FunASR `AutoModel` yüklenirken `pypi.org` (sürüm denetimi) |
| varsayılan | hiçbiri | 7 | 1 × `pypi.org` (FunASR), 6 × `otel.pyannote.ai` (pyannote OpenTelemetry) |

Üç kipte de bütün aşamalar "tamam" ve süreçte gerçekleşmiş dış TCP bağlantısı yok (denemeler engellendiği için). Sonuç: **ürün ayarlarıyla tamamen çevrimdışı çalışıyor**, ama ortam değişkenleri tek başına yetmiyor; FunASR için `disable_update=True` kod argümanı şart. Engelleyici kanca üründe olmayacağı için bu ayarlar unutulursa gerçek bağlantı açılır.

### Ağırlık dosyaları ve uzaktan kod

| Model | Ağırlık biçimi | Depoda/yerelde kod dosyası | Not |
|---|---|---|---|
| Whisper large-v3 | CTranslate2 ikili (pickle değil) | yok | |
| emotion2vec+ large | pickle (`model.pt`) | yok | Statik taramada izin dışı tür yok; FunASR `torch.load`'a `weights_only` vermiyor, torch 2.11 varsayılanı `True` olduğu için güvenli kipte okundu |
| WeSpeaker | pickle (`pytorch_model.bin`) | yok | 4 izin dışı tür (`Problem`, `Resolution`, `Specifications`, `TorchVersion`). pyannote'un `Model.from_pretrained` yolu `weights_only=False` kullanıyor; ölçümde bunun yerine `torch.serialization.safe_globals([...4 tür])` + `weights_only=True` ile okunup `WeSpeakerResNet34().load_state_dict(strict=True)` yapıldı |
| akdeniz / saribas NER, MiniLM | safetensors | yok | |

Hiçbir modelde `trust_remote_code` gerekmedi ve hiçbir depoda `.py` dosyası yok.

## 6. Doğruluk uyarısı (ADR-044)

- STT WER, NER sayıları, konu doğruluğu ve konuşmacı ayrımı **sentetik TTS sesi ve uydurma cümlelerle** ölçüldü. TTS sesi temiz, akıcı ve yetişkin sesidir; konuşmacılardan biri İngilizce TTS sesidir, bu yüzden konuşmacı ayrımı yapay olarak kolaydır.
- **Gerçek çocuk konuşmasında, ağızlarda, gürültülü odada ve aynı cinsiyetten rehber-öğrenci çiftlerinde doğruluk bilinmiyor.** Kaynakçadaki çalışmalar çocuk konuşmasında Whisper hata oranının belirgin yükseldiğini gösteriyor [K97][K98].
- Duygu modelinin çıktısı yalnızca biçim olarak doğrulandı (örnek bölüm: nötr 0,758); doğruluğu ölçülmedi. TurEV-DB ölçümü `eval_lab` akustik katkı ölçümünde yapılacak.
- Örneklemler çok küçük (NER 32 cümle, gömme 24 cümle, konuşmacı 24 parça) ve seçim aynı kümede yapıldı; güven aralığı hesaplanmadı. Bu sayılar sunumda doğruluk iddiası olarak kullanılmaz.

## 7. `requirements-ai.txt` için önerilen kesin sürümler

`.venv` içindeki `pip freeze` çıktısından. Dosyayı backend düzenler.

```text
# PyTorch CUDA 12.8 dizininden ÖNCE ve ayrı kurulur (RTX 5070 Ti / Blackwell):
#   pip install torch==2.11.0+cu128 torchaudio==2.11.0+cu128 --index-url https://download.pytorch.org/whl/cu128
torch==2.11.0+cu128
torchaudio==2.11.0+cu128
torchcodec==1.0.0            # pyannote ister; paylaşımlı FFmpeg DLL'i olmadığı için dosya açamaz, ses av/soundfile ile bellekte çözülür

silero-vad==6.3
faster-whisper==1.2.1
ctranslate2==4.9.4           # faster-whisper bağımlılığı; CUDA 12 derlemesi, açıkça sabitlenmeli
av==18.1.1                   # 19.x faster-whisper 1.2.1 ile uyumsuz; mevcut dosyada yok, EKLENMELİ
soundfile==0.14.0            # bellekte çözme; EKLENMELİ
funasr==1.4.29               # emotion2vec+; disable_update=True ile kullanılmalı
modelscope==1.40.3           # funasr bağımlılığı
pyannote.audio==4.2.0        # PYANNOTE_METRICS_ENABLED=false zorunlu
sentence-transformers==6.3.0
transformers==5.27.1
tokenizers==0.23.3
safetensors==0.8.0
huggingface_hub==2.8.0       # HF_HUB_OFFLINE=1 davranışı bu sürümle doğrulandı
librosa==1.1.0
scikit-learn==1.10.0         # iki küme konuşmacı ayrımı
numpy==2.5.5
onnxruntime==1.32.0          # isteğe bağlı; P0'da kullanılmadı, gerekmiyorsa çıkarılabilir
```

Notlar:
- `+cu128` eki bilinçli olarak kalmalı: PyPI'da olmadığı için pip, CUDA derlemesini sessizce CPU sürümüyle değiştiremez.
- `av` mevcut `requirements-ai.txt` dosyasında yok; yalnızca dolaylı bağımlılık olarak kuruluyor ve pip 19.x seçerse faster-whisper bozulur. Açıkça `18.1.1` sabitlenmeli.
- pyannote, kullanılmayan `pyannoteai-sdk` ve `opentelemetry-*` paketlerini de getiriyor. Kaldırılamıyor, telemetri değişkenle kapatılıyor.
- Ayrıca görüldü (backend'e not): `slowapi==0.1.10` hâlâ kurulu, oysa P1b'de `limits` ile değiştirildi. `requirements.txt` içinde kalmadığı denetlenmeli.

## 8. P5a (gerçek adaptörler) için riskler ve öneriler

| # | Risk | Öneri |
|---|---|---|
| 1 | **Gömme modeli planla uyuşmuyor:** `docs/04` 7 ve `.env.example` Bilge-embedding-1B diyor; ölçülen ve önerilen MiniLM. Bilge `trust_remote_code` ister ve uzaktan kodu okunmadı. | Orkestratör kararı (ADR): MVP'de MiniLM birincil, Bilge yalnızca erişim onayı + `GOMME_REVIZYON` sabit + kod incelemesi sonrası eval_lab'da karşılaştırılır. |
| 2 | **Çevrimdışı ayarlar unutulursa ağ trafiği açılır** (FunASR → pypi.org, pyannote → otel.pyannote.ai). | Üç ortam değişkeni işçi başlarken (herhangi bir içe aktarmadan önce) kodda zorla ayarlanmalı; FunASR `disable_update=True`; HF yüklemelerinde `local_files_only=True`, `trust_remote_code=False`. Sistem durumu ekranında gösterilmeli. |
| 3 | **pyannote `from_pretrained` `weights_only=False` kullanıyor** (pickle ile kod çalıştırma riski). | WeSpeaker ağırlığı `olcum.py`'deki gibi `safe_globals` + `weights_only=True` ile okunmalı; izinli tür listesi dışı tür çıkarsa yükleme durmalı. |
| 4 | **pyannote konuşmacı ayırma hattı ölçülmedi**; `HF_TOKEN` ve erişim onayı istiyor, hattın kendi bellek/süresi bilinmiyor. | MVP'de `docs/04` 3.2 yöntem 2 (rehber örneği) ve 3 (iki küme) WeSpeaker ile uygulanmalı; pyannote hattı ancak onay alınırsa ayrıca ölçülmeli. Duman testi İngilizce + Türkçe TTS ile yapıldığından gerçek ayrım gücü bilinmiyor; ekip üyelerinin okuduğu kayıtlarla sınanmalı. Benzerlik eşiği (ör. ~0,45-0,5 arası) güvensiz bölgede "bilinmiyor" dönmeli. |
| 5 | **Perde çıkarımı yavaş olabilir** (`librosa.pyin` uzun seste CPU'da onlarca saniye). | Yalnızca öğrenci bölümlerinde çalıştır; gerekirse `librosa.yin` veya daha düşük çözünürlük; P5a'da adım süresi ölçülmeli. |
| 6 | **İşçi soğuk başlangıcı** ~40 sn + içe aktarma (FunASR tek başına 9,5 sn). | İşçi açılışında modeller ön yüklensin (`MODEL_SICAK_TUT=true`); demo öncesi bir ısınma işi çalıştırılsın. |
| 7 | **Ollama aynı GPU'da ölçülmedi.** Yapay zekâ modelleri 3,8 GB tepe; kalan ~8 GB. | P5a/P6'da Ollama modeli yüklüyken "birlikte" ölçümü tekrarlanmalı; `keep_alive` kısa tutulmalı. |
| 8 | **Duygu sınıf adları Çince/İngilizce**, `other`/`<unk>` sınıfı var. | Sabit eşleme tablosu; bilinmeyen sınıflar sinyale girmez; arayüzde yalnızca "kendi olağan örüntüsünden belirgin sapma" dili. |
| 9 | **NER küçük örneklemde seçildi**; `barış` gibi cins isimle karışan adlar ve küçük yer adları kaçıyor; hitaplar yanlış alarm. | Uncased NER + ad/yer listesi + düzenli ifade birleşimi; hitap listesi ile eleme; yalnızca PERSON/PER, LOC, GPE, ORG, FAC etiketleri maskelenir (saribas 20 etiket döndürüyor). eval_lab maskeleme ölçümünde (ölçüm 4) bootstrap güven aralığıyla yeniden değerlendirilmeli. |
| 10 | **Konu sınıflamasında güvenlikle ilgili kaçırma**: "çıkışta seni bekleyeceğiz dediler" güvenlik yerine okul dışı çevre, "beni gruptan çıkardılar" dışlanma yerine güvenlik. | Konu prototiplerine daha çok örnek; güvenlik konusu sözlükle desteklensin. Konu sınıflaması acil durum kuralının yerine geçmez; acil kural ayrı ve önce çalışır. |
| 11 | STT `vad_filter=False` ile tüm ses üzerinde ölçüldü. | Üründe Silero bölümleri üzerinden yazıya çevirme yapılırsa süre değişebilir; P5a'da yeniden ölçülmeli. Halüsinasyon (sessizlikte uydurma metin) için `stt_guven` eşiği ve VAD birlikte kullanılmalı. |
| 12 | emotion2vec+ model kartında lisans "other". | Lisans metni A2 lisans denetiminde doğrulanmalı (hackathon demosu için kullanım koşulu). |
