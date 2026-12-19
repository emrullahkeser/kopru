# 04 — Mühendislik Mimarisi (geçerli sürüm, ADR-032 sonrası)

> **Bu belge kodun ana kaynağıdır.** Eski kapsamın mimarisi `docs/arsiv/04-muhendislik-mimarisi.md` içindedir ve geçerli değildir.
> Kararların gerekçeleri: `docs/DECISIONS.md` ADR-032 - ADR-044. Özellik numaraları (M1-M20): `docs/05`.

## 1. Genel bakış
KÖPRÜ, rehber öğretmenin öğrenciyle yaptığı görüşmenin kaydını (rızayla) bilgisayarda işler ve rehbere üç eksenli bir karar destek kartı sunar. Öğrenciyi puanlamaz, tanı koymaz, kararı vermez: rehberin neye bakması gerektiğini, sinyalin ne kadar güvenilir olduğunu ve hangi adımın önerildiğini kanıtıyla gösterir. Ses ve görüşme metni bilgisayardan çıkmaz.

```
Rehber (tarayıcı) ──► Next.js :3000 (LAN'a açık tek kapı) ──► FastAPI 127.0.0.1:8000
                                                              │
                         ┌────────────────────────────────────┼─────────────────────────┐
                         ▼                                    ▼                         ▼
                 SQLite/PostgreSQL (127.0.0.1)        data/ses (AES-GCM)        is tablosu
                                                                                       │
                                                                     İşçi süreci (python -m app.worker)
                                                                                       │
     VAD ─► konuşmacı ayırma ─► faster-whisper ─► ACİL DURUM KURALI ─► maskeleme/kasa ─► sinyaller ─► kart
                                                        │ (eşleşme: anında uyarı, LLM yok)
                                                        ▼
                                                 Rehber "Acil" kuyruğu
Veli talebi taslağı: Claude (yalnızca maskeli yapılandırılmış alanlar) → Ollama (127.0.0.1) → Jinja2 şablon
```

## 2. Roller, menüler ve görünürlük
### 2.1 Sol menüler (metinleri urun-ux `apps/web/lib/menu.ts` içinde yazar)
| Rol | Menü |
|---|---|
| **Rehber öğretmen** | Bugün (acil uyarılar, süresi dolan vakalar) · Öğrenciler (liste, üstlen/bırak) · Öğrenci detayı (görüşmeler, duygu ve duraksama trendi, ölçekler, hedefler) · Görüşme yükle · Vakalar · Veli onay kutusu · Kasa erişim kayıtlarım · Kalite raporu · Sistem durumu |
| **Öğrenci** | Görüşmelerim (tarih ve onaylı özet) · Hedeflerim · Rehberimle görüşmek istiyorum · Ölçeklerim (atanmışsa) · Gizlilik ve rıza |
| **Veli** | Mesajlar (yalnızca onaylı) · Geri bildirim (hazır yanıtlar) · Çocuğum için rıza |

### 2.2 Kim neyi görür (ADR-040)
| Veri | Atanmış rehber | Başka rehber | Öğrenci | Veli |
|---|---|---|---|---|
| Öğrenci adı, sınıfı | Evet | Evet (liste) | Kendisi | Kendi çocuğu |
| Atanmış rehberin adı | Kendisi | **Hayır** ("kilitli") | Evet | Evet |
| Görüşme dökümü (maskeli) | Evet | Hayır | Hayır | Hayır |
| Onaylı görüşme özeti ve hedefler | Evet | Hayır | **Evet** | Hayır |
| Akustik sinyal, trend, uyumsuzluk notu | Evet | Hayır | Hayır | Hayır |
| Vaka durumu ve öncelik | Evet | Hayır (acil yükseltmede yedek rehber yalnızca o uyarıyı görür) | Hayır | Hayır |
| Ölçek yanıtları ve puanları | Evet | Hayır | Kendi yanıtladığı formlar (puan yok) | Hayır |
| Veli mesajı | Taslak ve onaylı | Hayır | Hayır | Yalnızca onaylı |
| Kasa gerçek değerleri | Gerekçeli acil açma ile tek tek | Hayır | Hayır | Hayır |

Her rol için ayrı Pydantic yanıt şeması yazılır; ortak bir şema rol koşuluyla budanmaz. Öğrenci ve veli şemalarında sinyal, olasılık, öncelik ve vaka alanı **hiç yoktur**.

## 3. İşlem hattı (1. aşama: kayıt sonrası, ADR-042)
Her adım `is` tablosunda bir kayıttır: `(gorusme_id, adim)` benzersiz anahtar; aynı iş iki kez çalışırsa sonuç değişmez. Adım başarısız olursa `deneme` artar (en fazla 3), hata mesajı kaydedilir, rehber ekranında "işlenemedi, yeniden dene" görünür. Her adım süresi ölçülür (p95 için).

| # | Adım | Girdi → çıktı | Kapı / not |
|---|---|---|---|
| 0 | Rıza denetimi | öğrenci → `riza` | Ses kaydı rızası yoksa yükleme 403. Akustik rıza yoksa 6b atlanır. 18 yaş altında veli rızası da gerekir |
| 1 | Yükleme | ses dosyası → `data/ses/<uuid>.enc` | WAV/MP3/M4A/WEBM; `SES_MAKS_MB`; içerik türü dosya başlığından doğrulanır; AES-GCM; `ses_silinme_zamani = yükleme + SES_SAKLAMA_GUN` |
| 2 | Ön işleme | ses → 16 kHz mono, VAD bölümleri, duraksama süreleri | Silero VAD; her bölümün öncesindeki sessizlik `duraksama_oncesi_sn` olarak saklanır |
| 3 | Konuşmacı ayırma | bölümler → `konusmaci` (rehber/öğrenci/bilinmiyor) | 3.2'deki yöntemler; emin olunamayan bölüm "bilinmiyor" ve akustik analize girmez |
| 4 | Yazıya çevirme | bölüm → zaman damgalı metin + `stt_guven` | faster-whisper, dil `tr`; `stt_guven = exp(avg_logprob)` (0-1); `STT_GUVEN_ESIGI` altı "manuel doğrulama önerilir" |
| 5 | **Acil durum kuralı** | ham metin → `acil_uyari` | Maskelemeden **önce**, LLM'siz (3.3). Eşleşmede vaka acil açılır, hattın geri kalanı devam eder ama o görüşme ve vaka için LLM uç noktaları 409 |
| 6a | Maskeleme | ham metin → maskeli metin + kasa token'ları | 3.4. Ham metin diske yazılmaz; yalnızca maskeli metin saklanır |
| 6b | Akustik sinyal | öğrenci bölümleri → duygu olasılıkları, güven, perde, hız, enerji | emotion2vec+; `AKUSTIK_ANALIZ=kapali` veya rıza yoksa atlanır |
| 6c | Metin sinyali | maskeli metin → konu etiketleri, acil olmayan endişe ifadeleri | Gömme modeli + konu prototipleri + sözlük (3.5) |
| 7 | Referans çizgisi | sinyaller → sapma (z) | 3.1; kalibrasyon yetersizse akustik sapma hesaplanmaz |
| 8 | Kart | bütün sinyaller → üç eksenli kart (`rubric_v1`) | 3.6 |
| 9 | Özet taslağı | maskeli döküm → rehber için özet taslağı | Yalnızca yerel LLM (Ollama) → şablon; acil vakada çalışmaz; rehber düzenleyip onaylayınca öğrenciye görünür |
| 10 | Saklama görevi | süresi dolan ses → silinir | Günlük görev; ses silinince kanıt kartında "ses süresi doldu" yazar |

### 3.1 Kalibrasyon ve kişisel referans çizgisi (ADR-042)
- İlk görüşmenin başında rehber 3-4 nötr soru sorar (ör. "Dün okuldan sonra ne yaptın?", "En sevdiğin yemek ne?"). Bu bölüm `tur=kalibrasyon` olarak işaretlenir; toplam 30-60 saniye öğrenci konuşması hedeflenir.
- Referans çizgisi öğrenci başına şu özelliklerin ortanca ve dağılım değerleridir: duygu sınıfı olasılıkları, perde, konuşma hızı (hece/saniye yaklaşık), enerji, duraksama dağılımı. Aykırı değerler (ör. %5-95 dışı) atılır; standart sapma için alt sınır uygulanır (`REFERANS_MIN_SAPMA`).
- Her yeni görüşmenin nötr açılış bölümü ve rehberin "istisna değil" dediği görüşmeler referansı günceller; "istisnaydı" geri bildirimi verilen görüşme referansa eklenmez.
- Toplam kalibrasyon süresi `KALIBRASYON_MIN_SANIYE` (30) altındaysa durum `yetersiz`: akustik sapma hesaplanmaz, kartta "kalibrasyon yetersiz" yazar.

### 3.2 Konuşmacı ayırma
Sırayla denenir (yapılandırma `DIARIZATION_ADAPTOR`):
1. **pyannote.audio** (4.x) hazır konuşmacı ayırma hattı. Hugging Face erişim onayı ve `HF_TOKEN` gerekir; hattın adı ve lisansı ilk pakette (P0) doğrulanır.
2. **Rehber ses kaydı ile eşleme:** Rehber bir kez 10 saniyelik ses örneği kaydeder; bölümlerin konuşmacı gömmesi bu örneğe yakınsa "rehber", değilse "öğrenci". (Konuşmacı gömme modeli adayı ilk pakette seçilir.)
3. **İki kümeli ayrım + rehber seçimi:** Bölümler iki kümeye ayrılır, rehber ilk görüşmede "bu benim" diye seçer.
4. **Mock:** Sırayla değişen konuşmacı (demo ve testler).
Rehber yanlış atanmış bölümü arayüzden düzeltebilir; düzeltme kartı yeniden hesaplatır.

### 3.3 Acil durum kuralı (ADR-038)
- Kural listesi `apps/api/app/services/acil/sozluk/` altında sürümlü dosyalardır: ifade kalıpları (kendine zarar, istismar, ağır şiddet), olumsuzluk kalıpları ("... istemiyorum değil" gibi), mecaz ve ağız sözlüğü (`dialect_lexicon`; ör. "öldüm gülmekten").
- Eşleştirme Türkçe küçük harf, ek ve yazım varyantlarıyla yapılır. Olumsuzluk ve mecaz kontrolü yanlış alarmı azaltmak içindir; **emin olunamayan eşleşme uyarı olarak düşer** (kaçırmak yanlış alarmdan pahalıdır).
- Eşleşmede: `acil_uyari` kaydı, vaka `acil` ve `llm_kapali=true`, rehber ekranında kırmızı uyarı + resmî destek hatları (112, ALO 183). Uyarı `SLA_ACIL_DAKIKA` içinde "görüldü" yapılmazsa yedek rehbere yalnızca o uyarı görünür.
- Kural, ölçek formu ve öğrencinin "görüşmek istiyorum" notu gibi yazılı girişlerde de çalışır.
- Bu modülde LLM, gömme modeli veya ağ çağrısı yoktur.

### 3.4 Maskeleme ve şifreli kasa (ADR-039)
- **Tespit:** Düzenli ifadeler (telefon, e-posta, 11 haneli sayılar, adres kalıpları) + Türkçe NER modeli (aday ilk pakette seçilir) + okulun öğrenci/personel ad listesi (seed'den).
- **Rol korumalı etiketler:** `[OGRENCI]`, `[REHBER]`, `[AKRAN_1]`, `[AILE_1]`, `[MEKAN_1]`, `[OKUL]`, `[TARIH_1]`. Aynı görüşmede aynı değer aynı etiketi alır.
- **Kasa:** `kasa_token(token, tur, deger_sifreli)`; değer öğrenci başına veri anahtarı (DEK, AES-256-GCM) ile şifreli; DEK ana anahtarla (KEK = `KASA_ANA_ANAHTAR`) sarılı olarak `kasa_anahtar` tablosunda. KEK yoksa uygulama başlamaz.
- **Acil açma:** `POST /rehber/kasa/ac` yalnızca atanmış rehber; en az 20 karakter gerekçe zorunlu; tek token döner; `kasa_denetim` kaydı hash zinciriyle (`onceki_ozet` → SHA-256) yazılır, güncelleme ve silme uç noktası yoktur. `GET /sistem/denetim/dogrula` zinciri doğrular.
- **Crypto-shredding:** Rıza geri çekilince öğrencinin DEK'i silinir (token değerleri geri döndürülemez), ses dosyaları ve akustik vektörler silinir; maskeli metin "rıza geri çekildi" işaretiyle analizden çıkarılır ve `RIZA_SONRASI_METIN_SIL=true` ise silinir.

### 3.5 Sinyaller
| Sinyal | Kaynak | Hesap | Bağımsızlık grubu |
|---|---|---|---|
| Akustik sapma | emotion2vec+ (öğrenci bölümleri) | Görüşme ortalaması ile referans arasındaki z; `|z| ≥ 2` ve `duygu_guven ≥ DUYGU_GUVEN_ESIGI` ise "belirgin" | **ses** |
| Duraksama değişimi | VAD | Duraksama oranı ve uzun duraksama sayısının referansa göre z'si | **ses** |
| Metin konuları ve endişe ifadeleri | Gömme modeli + konu prototipleri + sözlük | Konular: aile, akranlar/dışlanma, zorbalık, okul uyumu, okul dışı çevre, madde, güvenlik, gelecek kaygısı. Endişe ifadesi: acil olmayan kaygı kalıpları ("okula gelmek istemiyorum", "kimse benimle konuşmuyor") | **metin** |
| Ölçek sonucu | Form (3.9) | Ölçeğin kaynağında kesme puanı varsa o; yoksa yalnızca puan gösterilir, eşik uygulanmaz | **ölçek** |
| Devam / not trendi (isteğe bağlı) | Rehberin girdiği veya seed verisi | Son 4 hafta ile önceki 4 hafta farkı | **okul verisi** |
| Kaynak uyumsuzluğu | Metin + ses | 3.7 | (tek başına sayılmaz) |

### 3.6 Üç eksenli kart (`rubric_v1`, ADR-034)
- **Eksen 1, alt sinyaller:** Her biri ayrı satır: değer, güven, "referansa göre" ya da "mutlak" etiketi, zaman damgalı kanıt bağlantısı (bölüm, maskeli metin parçası, süre dolmadıysa sesi dinle düğmesi).
- **Eksen 2, güven ve yanlılık:** STT güveni düşük bölüm oranı; kalibrasyon durumu; konuşmacı ayırma güveni; ağız/hız kaynaklı düşük güven ("manuel doğrulama önerilir"); mecaz sözlüğünün süzdüğü eşleşmeler.
- **Eksen 3, kapılı aksiyon:**
  - **Yüksek sinyal:** en az **iki farklı bağımsızlık grubundan** belirgin sinyal (ses grubu tek sayılır; akustik ve duraksama birlikte yalnızca bir gruptur).
  - **Yüksek güven:** ilgili bölümlerin STT güveni eşik üstünde, kalibrasyon hazır (akustik kullanılıyorsa), sinyal güvenleri eşik üstünde.
  - Yüksek sinyal + yüksek güven → "Öncelikli destek görüşmesi önerilir" (vaka `Yeni`, SLA `SLA_ONCELIKLI_SAAT`).
  - Yüksek sinyal + düşük güven → alarm yok; "Yetersiz veri, takibe al".
  - Diğer → "Olağan takip".
  - Acil durum kuralı her zaman ayrı ve önce gelir.
- **Rehber geri bildirimi:** `Gerekli / Gereksiz / İstisnaydı (referansa ekleme)`; doğrulama laboratuvarında yanlış alarm analizine girer.
- Eşikler `apps/api/app/services/sinyal/rubric_v1.py` içindedir; arayüzden değiştirilemez. Değişiklik `rubric_v2` dosyası ve sürüm etiketidir.

### 3.7 Kaynak uyumsuzluğu (ADR-035)
Koşullar birlikte sağlanmalı: (a) metin olumlu/nötr ifade ("iyiyim", "sorun yok") ve ses grubu belirgin olumsuz sapma, ya da tersi; (b) her iki sinyalin güveni eşik üstünde; (c) kalibrasyon hazır. Ekran metni sabit şablondur (ADR-035). Not `kart.eksen1` içinde durur; öğrenci profiline, vaka önceliğine veya trende yazılmaz.

### 3.8 Vaka durum makinesi ve SLA
`Yeni → Görüldü → Aktif Müdahale → Yönlendirildi → İzlemede → Kapandı` (ve her durumdan `Kapandı`). Her geçiş gerekçe ve kişiyle `vaka_gecmisi`ne yazılır. Süre aşımı: acil uyarı `SLA_ACIL_DAKIKA`, öncelikli öneri `SLA_ONCELIKLI_SAAT`; aşımda rozet ve (acilde) yedek rehbere bildirim. Yedek rehber seed'de tanımlıdır.

### 3.9 Ölçek modülü ve yanıt kalitesi (ADR-041, ADR-030)
- `olcek` kayıt tablosu: kod, ad, yaş aralığı, madde sayısı, alt boyutlar, ters maddeler, kesme puanları (varsa), kaynak, izin durumu. Maddeler izin yoksa sentetik yer tutucu metinle gelir ve ekranda "izin bekleniyor" yazar.
- Rehber ölçeği öğrenciye atar; öğrenci portalında tek tek madde gösterilir; madde süreleri ölçülür.
- Kalite göstergeleri: yönerge maddesi, düz çizgi, çok hızlı yanıt. Sonuç `guvenilir / supheli / gecersiz`; şüpheli sonuç kartta düşük ağırlıkla ve not ile gösterilir; öğrenciye "tekrar doldurmak ister misin?" daveti suçlamayan dille gider. "Yalan" ifadesi yoktur.
- RDÖ'nün intihar eğilimi alt boyutunda yüksek yanıt → acil durum yoluna (3.3) ve "uzmana yönlendirme" önerisine gider.

### 3.10 Veli onay akışı ve LLM zinciri (ADR-037)
- Talep iki yolla doğar: rehber elle oluşturur, ya da kart "aile desteği" konusunu öncelikli öneriyle birlikte gösterdiğinde sistem `onay_bekliyor` talebi açar. Acil vakada otomatik talep açılmaz.
- Taslak girdisi yalnızca yapılandırılmış alanlardır: `takma_ad`, `destek_turu` (ör. okula uyum, akran ilişkileri, ders motivasyonu), `onerilen_adim_turu` (görüşmeye davet, evde konuşma önerisi, okul etkinliği), `gorusme_tercihi`. Döküm ve sinyal değerleri gitmez.
- Zincir: `LLM_SAGLAYICI_SIRASI=claude,yerel,sablon`. Claude: `anthropic` SDK, `claude-opus-5-5`, structured outputs (Pydantic şeması), `stop_reason` kontrolü, `LLM_TIMEOUT_SECONDS`; hata, ret veya şema hatasında sonraki katman. Yerel: Ollama `/api/chat`, `format` = JSON şeması. Şablon: Jinja2.
- Ortak doğrulayıcı: şema, uzunluk, yasaklı kelime (teşhis, suçlama, "yalan", "risk", "tehlike"), Türkçe. Sonuç `uretici` alanına yazılır.
- Rehber metni düzenler ve onaylar; gerçek ad gösterim anında sunucuda yerleştirilir; veli portalına yalnızca `onaylandi` mesajlar düşer. Veli hazır yanıtlarla döner ("Teşekkürler, görüşmeye gelebilirim", "Akşam saatlerinde arayabilir misiniz?", "Bu konuyu konuşmak istiyorum").

### 3.11 Rıza
- Türler: `ses_kaydi`, `akustik_analiz`, `olcek`. Veren: öğrenci ve (18 yaş altında) veli. Rıza metinleri urun-ux tarafından sade dille yazılır ve ne kaydedildiğini, kimin gördüğünü, ne kadar saklandığını, gizliliğin sınırlarını (kendine veya başkasına zarar riski, istismar şüphesi) açıkça söyler.
- Rıza yoksa rehber yine görüşme yapar ve kendi yazılı notunu girebilir; not acil durum kuralından geçer, akustik analiz yapılmaz.
- Geri çekme: 3.4 crypto-shredding; geri çekme hiçbir hizmeti azaltmaz.

### 3.12 2. aşama: gerçek zamanlı akış (MVP dışı)
İstemci sesi cümle/duraksama bazlı parçalar hâlinde `(gorusme_id, parca_no)` anahtarıyla gönderir; aynı işlem hattı parça başına çalışır; acil durum kuralı her parçada anında çalışır. MVP'de yalnızca arayüz tasarımı ve uç nokta taslağı (`POST /rehber/gorusmeler/{id}/parca`, 501 döner) bulunur.

## 4. Veri modeli (SQLModel; MVP'de `create_all` + seed)
```
kullanici(id, kullanici_adi UNIQUE, parola_ozeti, rol[rehber|ogrenci|veli], gorunen_ad_sifreli, aktif, olusturma)
ogrenci(id, kullanici_id, takma_ad, yas_grubu[ortaokul|lise|universite], resit_degil, sinif,
        rehber_id NULL, atama_zamani, yedek_rehber_id NULL)
veli_ogrenci(veli_id, ogrenci_id)
riza(id, ogrenci_id, tur[ses_kaydi|akustik_analiz|olcek], veren[ogrenci|veli], durum[verildi|geri_cekildi], zaman, geri_cekme_zamani)
gorusme(id, ogrenci_id, rehber_id, tarih, tur[kalibrasyon|normal], durum[yuklendi|isleniyor|hazir|hata],
        ses_yolu NULL, ses_silinme_zamani, sure_sn, ozet_taslak, ozet_onayli NULL, ozet_uretici, llm_kapali)
is(id, gorusme_id, adim, durum[bekliyor|calisiyor|bitti|hata], deneme, hata, sure_ms, UNIQUE(gorusme_id, adim))
segment(id, gorusme_id, sira, konusmaci[rehber|ogrenci|bilinmiyor], baslangic, bitis, metin_maskeli,
        stt_guven, duraksama_oncesi_sn, notr_acilis, surumler_json)       -- surumler: stt_model, vad, diarization
akustik_sinyal(id, segment_id, duygu_olasiliklari_json, duygu_guven, perde, hiz, enerji, model_surumu)
referans_cizgisi(id, ogrenci_id, istatistikler_json, toplam_saniye, durum[yetersiz|hazir], guncelleme)
kart(id, gorusme_id, rubric_surumu, eksen1_json, eksen2_json, eksen3_json, olusturma)
geri_bildirim(id, kart_id, rehber_id, tur[gerekli|gereksiz|istisna], not, zaman)
acil_uyari(id, gorusme_id NULL, kaynak[segment|olcek|ogrenci_notu], kaynak_id, kural_kodu, kural_surumu,
           zaman, gorulme_zamani NULL, yukseltildi)
vaka(id, ogrenci_id, durum, oncelik[acil|oncelikli|olagan], sla_bitis, sorumlu_rehber_id, llm_kapali, olusturma)
vaka_gecmisi(id, vaka_id, onceki, sonraki, gerekce, kisi_id, zaman)
kasa_anahtar(ogrenci_id PK, dek_sarili, durum[aktif|silindi])
kasa_token(id, ogrenci_id, token, tur, deger_sifreli, gorusme_id)
kasa_denetim(id, kisi_id, token_id, gerekce, zaman, onceki_ozet, ozet)       -- yalnızca ekleme
olcek(id, kod, ad, yas_araligi, madde_sayisi, alt_boyutlar_json, ters_maddeler_json, kesmeler_json NULL, kaynak, izin_durumu)
olcek_uygulama(id, ogrenci_id, olcek_id, atayan_id, durum, yanitlar_sifreli, madde_sureleri_json,
               alt_puanlar_json, kalite_durumu, zaman)
hedef(id, ogrenci_id, metin, durum[aktif|tamam], olusturma)
gorusme_istegi(id, ogrenci_id, not_sifreli NULL, zaman, durum)
veli_talebi(id, ogrenci_id, durum[onay_bekliyor|onaylandi|reddedildi], girdi_json, taslak, uretici,
            onaylanan_metin NULL, onaylayan_id NULL, zaman)
veli_yaniti(id, talep_id, yanit_kodu, zaman)
okul_verisi(id, ogrenci_id, hafta, devamsizlik_gun, not_ortalamasi NULL)     -- isteğe bağlı (M11 okul verisi alt sinyali)
denetim_log(id, kisi_id, eylem, hedef, zaman, onceki_ozet, ozet)            -- görüntüleme, onay, kasa, rıza
```
Şifreli alanlar AES-GCM ile (`ALAN_SIFRELEME_ANAHTARI`); kasa değerleri öğrenci DEK'i ile.

## 5. API (FastAPI; OpenAPI → `packages/shared`)
| Uç nokta | Rol | Not |
|---|---|---|
| `POST /auth/giris`, `POST /auth/cikis`, `GET /auth/ben` | hepsi | JWT httpOnly çerez; oran sınırı |
| `GET /rehber/ogrenciler` | rehber | `durum: benim / bos / kilitli`; kilitlide rehber adı yok |
| `POST /rehber/ogrenciler/{id}/ustlen` · `POST .../birak` | rehber | Atomik; kilitliyse 409 |
| `GET /rehber/ogrenciler/{id}` | atanmış rehber | Görüşmeler, referans durumu, ölçekler, hedefler |
| `GET /rehber/ogrenciler/{id}/trend` | atanmış rehber | Görüşme bazında sapmalar (akustik, duraksama, konular) |
| `POST /rehber/gorusmeler` · `POST /rehber/gorusmeler/{id}/ses` | atanmış rehber | Rıza denetimi; dosya doğrulama; iş kuyruğa düşer |
| `GET /rehber/gorusmeler/{id}` | atanmış rehber | Durum, adım ilerlemesi, maskeli bölümler |
| `PUT /rehber/segmentler/{id}` | atanmış rehber | Döküm veya konuşmacı düzeltme → kart yeniden hesaplanır |
| `GET /rehber/gorusmeler/{id}/kart` · `POST /rehber/kartlar/{id}/geri-bildirim` | atanmış rehber | |
| `GET /rehber/gorusmeler/{id}/ses?bolum=` | atanmış rehber | Süre dolmadıysa bölüm sesi akışı; denetim kaydı |
| `PUT /rehber/gorusmeler/{id}/ozet` | atanmış rehber | Onaylı özet öğrenciye görünür; acil vakada LLM taslağı yok |
| `POST /rehber/ogrenciler/{id}/hedefler` · `PUT /rehber/hedefler/{id}` | atanmış rehber | |
| `GET /rehber/acil` · `POST /rehber/acil/{id}/goruldu` | rehber (atanmış veya yükseltilmiş yedek) | |
| `GET /rehber/vakalar` · `PUT /rehber/vakalar/{id}/durum` | atanmış rehber | Gerekçe zorunlu |
| `POST /rehber/kasa/ac` · `GET /rehber/kasa/kayitlarim` | atanmış rehber | Gerekçe ≥ 20 karakter |
| `GET /olcekler?yas_grubu=` · `POST /rehber/ogrenciler/{id}/olcek-ata` | rehber | |
| `GET /ogrenci/olcekler` · `POST /ogrenci/olcekler/{uygulama_id}/yanit` | öğrenci | Yanıt acil durum kuralından geçer |
| `GET /rehber/veli-talepleri` · `POST /rehber/veli-talepleri` · `PUT .../{id}` · `POST .../{id}/onayla` · `POST .../{id}/reddet` | atanmış rehber | Acil vakada taslak uç noktası 409 |
| `GET /veli/mesajlar` · `POST /veli/mesajlar/{id}/yanit` | veli | Yalnızca kendi çocuğu, yalnızca onaylı |
| `GET /ogrenci/gorusmeler` · `GET /ogrenci/hedefler` · `POST /ogrenci/gorusme-istegi` | öğrenci | Yanıt şemasında sinyal alanı yok |
| `GET/POST /ogrenci/riza` · `GET/POST /veli/riza/{ogrenci_id}` | öğrenci / veli | Geri çekme → silme işi |
| `GET /rehber/kalite-raporu` | rehber | `eval_lab` son raporu (JSON); "sentetik/oyuncu verisi" etiketleriyle |
| `GET /sistem/durum` | rehber | Adaptör modları, GPU, model sürümleri, LLM katmanı, kuyruk; sır içermez |
| `GET /sistem/denetim/dogrula` | rehber | Hash zinciri doğrulaması |
| `POST /rehber/gorusmeler/{id}/parca` | rehber | 2. aşama taslağı; MVP'de 501 |

## 6. Klasör yapısı
```
apps/
  web/                         Next.js (frontend; lib/menu.ts urun-ux)
    app/(rehber)/ app/(ogrenci)/ app/(veli)/ app/giris/   middleware.ts (rol yönlendirme)
    lib/api/ (packages/shared tiplerini kullanan istemci)   tests/ (Playwright; qa-test)
  api/
    app/
      main.py config.py db.py guvenlik.py worker.py seed.py
      models/  schemas/ (rol bazlı yanıt şemaları)  routers/
      services/
        auth/ ogrenci_atama/ riza/ gorusme/ (yükleme, iş tablosu, işlem hattı orkestrasyonu)
        acil/ (kural motoru; sozluk/ ai-ml)  maskeleme/ kasa/ vaka/ veli_onay/ olcek/ llm/ denetim/ saklama/
        sinyal/ (ai-ml: referans çizgisi, rubric_v1, uyumsuzluk)
      ai/ (ai-ml: vad.py stt.py diarization.py duygu.py gomme.py ner.py; her biri gercek + mock)
      prompts/ (ai-ml)  templates/ (Jinja2)
    tests/ (qa-test)
packages/shared/               OpenAPI'den üretilen TypeScript tipleri (frontend)
eval_lab/                      eval_lab.py, veri_hazirla.py, senaryolar/, test_setleri/, raporlar/ (ai-ml)
scripts/                       kurulum.ps1, baslat.ps1, sentetik_ses_kaydi.md (backend)
data/                          (git dışı) ses/, modeller/, veri_setleri/, kopru.db
```

## 7. Yapay zekâ bileşenleri ve adaptörler
Her bileşen bir Python `Protocol` arayüzü uygular; `*_ADAPTOR=gercek|mock` ile seçilir. Mock'lar deterministik çıktılar üretir ve testlerde kullanılır.

| Bileşen | Gerçek | Yedek | Mock | Not |
|---|---|---|---|---|
| VAD | Silero VAD | enerji eşiği | sabit bölümler | CPU yeterli |
| Konuşmacı ayırma | pyannote.audio 4.x | rehber örneği ile eşleme / iki küme + seçim | sırayla değişen | 3.2 |
| STT | faster-whisper (`WHISPER_MODEL`, `WHISPER_COMPUTE_TYPE`) | daha küçük Whisper modeli | senaryo dökümü | Türkçe çocuk konuşmasında hata oranı bilinmiyor [K97][K98] |
| Akustik duygu | emotion2vec+ (`DUYGU_MODEL`) | daha küçük sürüm / CPU | sentetik olasılıklar | Oyuncu verisiyle doğrulanmış [K92]; gerçek konuşmada düşüş beklenir [K99] |
| Gömme | Bilge-embedding-1B (`GOMME_MODEL`, `GOMME_REVIZYON` sabit) [K96] | başka bir Türkçe/çok dilli gömme modeli | anahtar kelime sözlüğü | Erişim onayı ve `trust_remote_code`; revizyon sabitlenmeden çalıştırılmaz |
| NER | Türkçe NER modeli (P0'da seçilir) | düzenli ifade + ad listesi | düzenli ifade | |
| Yerel LLM | Ollama (`OLLAMA_MODEL`) | şablon | şablon | 127.0.0.1 |

**GPU belleği:** İşçi işleri sırayla işler; modeller ilk kullanımda yüklenir ve `MODEL_SICAK_TUT=true` ise bellekte kalır. 12 GB'a sığmazsa sırayla yükle-boşalt moduna geçilir. Ollama `keep_alive` kısa tutulur. İlk paket (P0) her modelin gerçek bellek kullanımını ve dakika başına işleme süresini ölçer ve `PROGRESS.md`'ye yazar.

**Ekran kartı uyumu:** RTX 5070 Ti (Blackwell) için PyTorch ve CTranslate2'nin CUDA 12.8 destekli sürümleri gerekir; P0'da `torch.cuda.is_available()` ve faster-whisper GPU denemesiyle doğrulanır. Çalışmazsa CPU modu (`WHISPER_DEVICE=cpu`) ve mock ile devam edilir.

## 8. Güvenlik
- **Kimlik:** Argon2id (`argon2-cffi`); JWT `JWT_SECRET`, `JWT_EXPIRE_MINUTES`; httpOnly, `SameSite=Lax` çerez; giriş uç noktasında oran sınırı ve art arda hatalı denemede geçici kilit.
- **Yetki:** Her uç noktada rol bağımlılığı + nesne düzeyinde sahiplik denetimi (atanmış rehber, kendi çocuğu, kendisi). Kilitli öğrenci için 404 döner (varlığı bile sızdırılmaz, listedeki "kilitli" satırı hariç).
- **Ağ (ADR-011):** `uvicorn --host 127.0.0.1`; tarayıcı API'ye Next.js `/api` yeniden yazma kuralıyla gider; Ollama ve PostgreSQL 127.0.0.1; Windows Güvenlik Duvarı yalnızca 3000.
- **Dosya yükleme:** Boyut sınırı, uzantı + dosya başlığı doğrulaması, rastgele dosya adı, `data/ses` dışında yazma yok, çözümleme ayrı süreçte (işçi).
- **Şifreleme:** Ses dosyaları ve hassas alanlar AES-GCM (`cryptography`); anahtarlar yalnızca `.env`.
- **Denetim:** Öğrenci detayı görüntüleme, ses dinleme, kasa açma, rıza değişikliği, veli mesajı onayı `denetim_log`'a hash zinciriyle.
- **LLM güvenliği:** Claude'a yalnızca maskeli yapılandırılmış alan; çıktı doğrulayıcısı; LLM'e araç verilmez; acil vakada LLM uç noktaları 409.

## 9. Doğrulama laboratuvarı (`eval_lab/`, ADR-044)
- **Veri:** TurEV-DB (Türkçe, amatör oyuncu, 4 duygu) [K91]; CREMA-D ve RAVDESS (İngilizce, oyuncu; lisanslar A2'de doğrulanır); gürültü, oda yankısı, kısık ses ve hız değişikliği simülasyonu (bellekte, dağıtılmaz); sentetik görüşme senaryoları (5 profil: Olağan, Kısık/Yorgun, Kaynak Uyumsuzluğu, Zaman İçinde Kötüleşen, Acil Durum) metin olarak ve ekip üyelerinin okuduğu ses kayıtları olarak.
- **Ölçümler:**
  1. **Acil durum kuralı:** yakalama oranı ve yanlış alarm oranı; test setini kuralı yazmayan bir ekip üyesi yazar (olumsuzluk ve mecaz içeren cümlelerle); metin üzerinden ve ses (STT dahil) üzerinden ayrı ayrı. Hedef: metinde kaçırma yok; sesle STT kaynaklı kaçırmalar ayrıca raporlanır.
  2. **Gereksiz alarm düşüşü:** güven kapısı ve kişisel referans çizgisi olmadan ve onlarla "öncelikli" öneri oranı (olağan profillerde).
  3. **Gruplar arası yanlış alarm farkı:** CREMA-D yaş, cinsiyet, etnik köken grupları; hız/perde dayanıklılığı. Ağız etiketli veri olmadığı raporda yazılır.
  4. **Maskeleme:** sentetik metinlerde ad/yer duyarlılık ve kesinliği.
  5. **Performans:** dakika başına işleme süresi, adım bazında p95, v1→v2 yeniden puanlama süresi (sentetik arşivde).
  - **Ek, akustik katkı:** emotion2vec+'nın TurEV-DB'de temiz ve bozulmuş seste doğruluğu ve kalibrasyonu (güven aralığıyla); kişisel normalizasyonun gruplar arası farka etkisi; kart kararlarının akustik açık/kapalı farkı (sentetik senaryolarda; döngüsellik sınırı raporda yazılır).
- **Çıktı:** `eval_lab/raporlar/<tarih>.json` + Markdown; `GET /rehber/kalite-raporu` en sonuncuyu sunar. Her sayının yanında veri kaynağı ve "sentetik / oyuncu verisi" etiketi bulunur. Bootstrap %95 güven aralığı.

## 10. Çalıştırma
- `scripts/kurulum.ps1`: Python sanal ortamı, `requirements.txt` (çekirdek) ve isteğe bağlı `requirements-ai.txt` (GPU; PyTorch CUDA 12.8 dizininden), Node bağımlılıkları, `.env` yoksa `.env.example`'dan kopya ve anahtar üretimi uyarısı, veritabanı + seed.
- `scripts/baslat.ps1`: API (127.0.0.1:8000), işçi ve Next.js (:3000) birlikte; `-Demo` bayrağı bütün adaptörleri mock ve LLM'i şablon yapar.
- **Seed:** 2 rehber (biri yedek), 8 öğrenci (farklı yaş grupları, biri başka rehbere atanmış = kilitli örneği), 4 veli, rızalar, örnek kalibrasyon ve görüşme kayıtları (sentetik), RDÖ yer tutucu maddeleri. Demo kullanıcı adları ve parolaları yalnızca seed çıktısında ve `scripts/` içindeki demo notunda; gerçek ortamda kullanılmaz.
- **Demo modu:** `DEMO_MODE=true` → mock adaptörler + şablon; internet ve GPU gerekmez.

## 11. Performans hedefleri (P0 ölçümünden sonra kesinleşir)
- 5 dakikalık görüşme kaydı, GPU ile, toplamda 2 dakikadan kısa sürede kartı üretmeli (hedef; P0'da ölçülür).
- API yanıtları (işlem hattı hariç) p95 < 300 ms.
- Acil durum kuralı, yazıya çevirme bittikten sonra 1 saniye içinde uyarıyı düşürmeli.

## 12. Bilinen sınırlar (sunumda söylenecek)
- Akustik ve STT modelleri yetişkin/oyuncu verisiyle doğrulanmış; gerçek çocuk konuşmasındaki doğruluk bilinmiyor.
- Ağız (yöresel telaffuz) etiketli Türkçe veri yok; adalet ölçümü vekil gruplarla.
- Kişisel referans çizgisi kısa kalibrasyonla gürültülüdür; görüşme sayısı arttıkça iyileşir.
- Ölçek izinleri alınmadan gerçek maddeler kullanılmaz.
- AB pazarında akustik modül kapalı sürüm gerekir (ADR-033).
