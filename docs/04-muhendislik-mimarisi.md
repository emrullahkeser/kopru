# 04 — Mühendislik Mimarisi: KÖPRÜ

> **Bu belgenin amacı:** Geliştirmeye doğrudan rehberlik etmek. Her teknoloji seçiminin yanında "neden bu" ve "neyi kaybediyoruz" bilgisi var; sunumda "hakimiyet" ve "sorgulama" puanları buradan çıkacak. Kararların kısa kaydı [DECISIONS.md](DECISIONS.md) dosyasında tutuluyor.

---

## 1. Sistemin tek paragrafta özeti
Okulun öğrenci verisi sisteme girer: devamsızlık, notlar, disiplin kayıtları ve öğrencinin haftalık check-in'i. Demoda bu veri sentetik; gelecekte e-Okul/EUS'tan aktarılacak. **Risk servisi** yorumlanabilir bir modelle her öğrenci için risk puanı ve bu puanı oluşturan ilk üç faktörü hesaplar. Öğretmen risk radarında öğrenciyi görür ve rehbere yönlendirir. Rehber öğretmen **müdahale servisi** ile plan taslağı üretir. LLM bu taslağı okulun kaynak kataloğundan seçerek yazar; rehber düzenleyip onaylar. **İletişim servisi** veliye kendi dilinde ve "tek somut adım" içeren bir mesaj taslağı hazırlar; mesaj onaydan sonra veli paneline düşer. Veli yanıt verir ("görüşmeye geleceğim"). Müdahale takip edilir. **Adalet servisi** modelin gruplar arası hata oranlarını yöneticiye gösterir. Her görüntüleme ve onay **denetim loguna** yazılır.

## 2. Mimari diyagram
```mermaid
flowchart LR
  subgraph İstemci["Next.js (responsive web)"]
    T[Öğretmen paneli]
    R[Rehber paneli]
    V[Veli paneli - mobil öncelikli]
    O[Öğrenci paneli]
    Y[Yönetici paneli]
  end

  subgraph API["FastAPI (Python)"]
    AUTH[Auth + RBAC]
    RISK[Risk servisi]
    MUD[Müdahale servisi]
    ILT[İletişim servisi]
    ADL[Adalet servisi]
    LOG[Denetim logu]
    KB[Kırmızı bayrak denetimi\nkural tabanlı, LLM'siz]
    LLMGW[LLM geçidi\nPII maskeleme + doğrulayıcı + devre kesici]
  end

  DB[(PostgreSQL\nfallback: SQLite)]
  MODEL[[Eğitilmiş model\nmodel.joblib + model kartı]]
  CLAUDE[(1. Claude API\ninternet)]
  YEREL[(2. Yerel model\nOllama, aynı dizüstü GPU\nyalnızca 127.0.0.1)]
  ONB[[3. Onaylı yanıt önbelleği]]
  TPL[[4. Şablon kütüphanesi]]

  T & R & V & O & Y -->|JWT, tek kapı: Next.js :3000| AUTH
  AUTH --> RISK & MUD & ILT & ADL
  O -->|check-in| KB
  KB -->|acil vaka, LLM kapalı| MUD
  RISK --> MODEL
  RISK & MUD & ILT & ADL --> DB
  MUD & ILT --> LLMGW
  LLMGW -->|takma adlı özet| CLAUDE
  LLMGW -.internet yok / zaman aşımı / ret.-> YEREL
  YEREL -.o da başarısız.-> ONB
  ONB -.kayıt yok.-> TPL
  AUTH & MUD & ILT & KB --> LOG --> DB
```

**Fiziksel yerleşim (demo ve okul içi kurulum):** Yukarıdaki kutuların hepsi tek bir dizüstünde çalışıyor (Docker Compose + yerel Ollama). İnternete çıkan tek bağlantı 1. katmandaki Claude API çağrısı. Ayrıntı 10.2 bölümünde.

## 3. Uçtan uca veri akışı (demo senaryosunun teknik karşılığı)
```mermaid
sequenceDiagram
  participant Ö as Öğretmen
  participant API as FastAPI
  participant RS as Risk servisi
  participant RH as Rehber
  participant LG as LLM geçidi
  participant VL as Veli
  participant YN as Yönetici

  Note over API,RS: Gece toplu skorlama (demoda butonla)
  API->>RS: Öğrenci özellikleri (ABC + check-in)
  RS-->>API: risk_puani, seviye, ilk 3 faktör (katsayı × değer)
  Ö->>API: GET /ogretmen/risk-radar
  API-->>Ö: Sınıf listesi + açıklamalar
  Ö->>API: POST /vakalar (Deniz'i rehbere yönlendir)
  RH->>API: POST /vakalar/{id}/plan-taslagi
  API->>LG: {faktörler, okul kaynak kataloğu, takma ad}
  LG-->>API: Şemaya uygun JSON plan (Claude → yerel → önbellek → şablon)
  RH->>API: PUT /planlar/{id} (düzenle + onayla)
  API->>LG: Veli mesajı (dil=tr|ar|..., kolay okunur) + Türkçe geri çeviri
  RH->>API: POST /mesajlar/{id}/onay
  API-->>VL: Veli panelinde yeni mesaj
  VL->>API: POST /mesajlar/{id}/yanit ("görüşmeye geleceğim")
  YN->>API: GET /yonetici/adalet, /yonetici/huni
  API-->>YN: Grup bazında duyarlılık/YPO, ABROCA, müdahale hunisi
```

## 4. Rollere göre arayüz (sol menüler farklı)
Her rol kendi Next.js route grubunda ve kendi layout'unda: `app/(ogretmen)`, `(rehber)`, `(veli)`, `(ogrenci)`, `(yonetici)`. Menü bir yetki tablosundan üretiliyor; rol, middleware'de JWT'den okunuyor.

| Rol | Sol menü (MVP'de olanlar kalın) | Ne görmez |
|---|---|---|
| **Sınıf öğretmeni** | **Sınıfım**, **Risk Radarı**, **Yönlendirmelerim**, Haftalık özet | Başka sınıflar, rehber görüşme notları |
| **Rehber öğretmen** | **Acil** (kırmızı bayrak, en üstte), **Vaka Listesi**, **Sessiz Öğrenciler**, **Müdahale Planları**, **Veli Mesajları (onay kuyruğu)**, Müdahale Kataloğu, Görüşme Notları | Yönetici adalet ayarları |
| **Veli** (telefon öncelikli) | **Çocuğum** (sade durum), **Mesajlar**, **Yapabilecekleriniz** (rehberin onayladığı okul dışı destekler dahil: etüt merkezi, burs, servis), Dil seçimi | **Risk skoru**, diğer öğrenciler, öğretmen notları |
| **Öğrenci** | **Haftalık Check-in** ("bana en çok ne yardımcı olur?" dahil), Hedeflerim, Rehberime yaz | **Risk skoru**, kendi hakkındaki model açıklaması |
| **Okul yöneticisi** | **Okul Paneli**, **Adalet Paneli** (kör nokta dahil), **Müdahale Hunisi**, **Sistem Durumu** (etkin LLM katmanı), Denetim Logu, Kullanıcılar | Bireysel görüşme notlarının içeriği |

**Responsive kurallar:**
- 768 piksel altında sol menü alt sekme çubuğuna dönüşür.
- Veli ve öğrenci ekranları tek sütun ve 44 piksellik dokunma hedefleriyle tasarlanır.
- Yönetici ve rehber ekranları 1280 piksel ve üstünde çok sütunlu paneldir.
- Erişilebilirlik hedefi WCAG 2.1 AA: kontrast, klavye ile gezinme, ekran okuyucu etiketleri.

## 5. Veri modeli (ilk sürüm)
```
okul(id, ad, il, ilce, tur)                          -- multi-tenant anahtarı
kullanici(id, okul_id, rol, ad, dil, sifre_hash)
ogrenci(id, okul_id, takma_ad, sinif, cinsiyet, ses_grubu, gocmen_gecmisi)  -- son üçü yalnızca adalet analizi için
veli_ogrenci(veli_id, ogrenci_id)
haftalik_ozellik(ogrenci_id, hafta, devamsizlik_gun, ders_basarisizlik_sayisi,
                 not_ortalamasi, disiplin_olay, checkin_ruh_hali, checkin_aidiyet,
                 checkin_dolduruldu, checkin_yardim_tercihi)     -- yardım tercihi: "öğrencinin sesi" (M12)
risk_skoru(id, ogrenci_id, hafta, puan, seviye, faktorler_json, model_surumu)
vaka(id, ogrenci_id, acan_id, rehber_id, durum, oncelik, llm_kapali, olusturma)
     -- durum: acik/planlandi/izleniyor/kapandi; oncelik: normal/acil; acil vakada llm_kapali=true
mudahale_plani(id, vaka_id, taslak_json, onayli_json, uretici, onaylayan_id)
     -- uretici: claude | yerel | onbellek | sablon (rehbere rozet olarak gösterilir)
mesaj(id, vaka_id, veli_id, dil, dil_durumu, taslak, geri_ceviri_tr, onayli_metin, uretici, durum, yanit)
     -- dil: ISO 639 kodu (serbest); dil_durumu: dogrulanmis | deneysel; geri_ceviri_tr: rehberin okuyabilmesi için Türkçe karşılık
mudahale_katalogu(id, okul_id, tur, kapsam, ad, aciklama, kosul, kanit_notu)
     -- kapsam: okul_ici (DYK, mentor, rehber görüşmesi) | okul_disi (belediye etüt merkezi, burs, servis, kırtasiye yardımı)
guvenlik_isareti(id, ogrenci_id, kaynak, kural_kodu, zaman, durum, ele_alan_id, ele_alma_notu)
     -- kırmızı bayrak kaydı; içerik LLM'e hiç gitmez, yalnızca rehber ve yetkili yönetici görür
denetim_logu(id, kullanici_id, eylem, hedef_tur, hedef_id, zaman)
```

## 6. API sözleşmesi (MVP)
| Metot ve yol | Rol | Açıklama |
|---|---|---|
| `POST /auth/giris`, `GET /auth/ben` | hepsi | JWT üretir; demo için tohumlanmış kullanıcılar |
| `GET /ogretmen/risk-radar` | öğretmen | Kendi sınıfı: puan, seviye, ilk 3 faktör |
| `POST /vakalar` | öğretmen | Rehbere yönlendirme |
| `GET /rehber/vakalar` | rehber | Vaka listesi |
| `POST /vakalar/{id}/plan-taslagi` | rehber | LLM veya şablonla plan üretir (streaming destekli) |
| `PUT /planlar/{id}` | rehber | Düzenler ve onaylar |
| `POST /vakalar/{id}/veli-mesaji?dil=tr` | rehber | Veli mesajı taslağı üretir. `dil` velinin seçtiği herhangi bir dil (ISO 639; 8.3); Türkçe dışındaki dillerde yanıt Türkçe geri çeviriyi de içerir. Acil vakada 409 döner |
| `POST /mesajlar/{id}/onay` | rehber | İnsan onayı; onaysız mesaj veliye görünmez |
| `GET /veli/cocugum`, `GET /veli/mesajlar` | veli | Sade durum ve onaylanmış mesajlar |
| `POST /mesajlar/{id}/yanit` | veli | Hazır yanıt veya serbest metin |
| `POST /ogrenci/checkin` | öğrenci | Haftalık check-in: ruh hali, aidiyet, "bana en çok ne yardımcı olur?" ve isteğe bağlı "rehberime yazmak istediklerim". Sunucu önce kırmızı bayrak denetimini çalıştırır |
| `GET /rehber/acil` | rehber | Kırmızı bayraklı vakalar, listenin en üstünde |
| `POST /guvenlik-isaretleri/{id}/ele-al` | rehber | Rehber işareti ele aldığını ve hangi adımı attığını kaydeder |
| `GET /yonetici/adalet` | yönetici | Grup bazında metrikler ve ABROCA |
| `GET /yonetici/kor-nokta` | yönetici | Modelin kaçırdıkları (sentetik veride gerçek etiketle) ve 3 haftadır check-in doldurmayan, "verisi olmayan" öğrenciler |
| `GET /yonetici/huni` | yönetici | Riskli → vaka → plan → veli yanıtı → iyileşme |
| `GET /sistem/durum` | yönetici, rehber | Hangi LLM katmanının etkin olduğu (Claude / yerel / önbellek / şablon) ve son hata |
| `POST /admin/skorla` | yönetici (demo) | Toplu skorlamayı tetikler |

Frontend için tipli istemci FastAPI'nin OpenAPI şemasından `openapi-typescript` ile üretilir. Böylece iki dil arasındaki sözleşme kayması derleme zamanında yakalanır.

## 7. Risk modeli
- **Özellikler (ABC + sinyal):**
  - Son 4 haftada devamsızlık günü ve eğilimi
  - Başarısız ders sayısı, not ortalaması ve değişimi
  - Disiplin olay sayısı
  - Check-in'deki ruh hali ve aidiyet puanı (1-5)
  - Eşikler literatürle uyumlu: öğretim süresinin %10'u kaçırılmış, ≥2 disiplin olayı, herhangi bir dersten kalma [K14].
- **Model: L2 düzenlemeli lojistik regresyon** (scikit-learn), olasılıklar kalibre edilmiş.
  - Bireysel açıklama "katsayı × standartlaştırılmış değer" katkılarından üretiliyor; ilk 3 faktör gösteriliyor.
  - **Neden gradient boosting değil?** Çocuk hakkında verilen bir kararda öğretmen ve rehberin "neden" sorusuna doğrudan, kayıpsız bir cevap verebilmesi doğruluktaki küçük farktan daha değerli. 2023 tarihli EUS kılavuzunun özetine göre MEB EUS da doğrusal regresyon kullanıyor [K41].
  - Gradient boosting ile karşılaştırma UCI #697 verisinde yapılıp sunumda "neyi kaybettik" sorusuna sayıyla cevap verilecek [K21].
- **Seviye eşikleri:** "Düşük / izlenmeli / öncelikli." Eşikler duyarlılığı önceleyecek şekilde seçiliyor. Gerekçe: riskli bir öğrenciyi kaçırmanın maliyeti gereksiz bir rehber görüşmesinin maliyetinden yüksek. Bunun bedeli olan yanlış pozitifler adalet panelinde izleniyor.
- **Veri:**
  - **Sentetik üreteç** (`ai/sentetik.py`) ABC dağılımlarını ve korelasyonlarını parametrik olarak üretiyor. Gruplar arasında **bilinçli bir veri dengesizliği** ekleniyor ki adalet paneli gerçek bir şey gösterebilsin.
  - Üretecin bütün varsayımları model kartında yazılı.
  - UCI #697 yalnızca hattı doğrulamak için kullanılıyor. Bu veri Portekiz'de yükseköğretime ait; Türkiye'deki lise öğrencisini temsil etmiyor ve bu açıkça yazılıyor [K21].
- **Değerlendirme metrikleri:** AUC, kalibrasyon eğrisi, "öncelikli" eşiğinde duyarlılık/kesinlik ve **grup bazında** duyarlılık ile yanlış pozitif oranı.

## 8. LLM katmanı
- **Kullanım alanı (yalnızca dil işleri):**
  1. Müdahale planı taslağı: okulun kataloğundan 1-3 müdahale seçilir, gerekçesi ve takip tarihi yazılır. Katalog okul dışı kaynakları da içerir (belediye etüt merkezi, burs, servis; M11). Öğrencinin check-in'de seçtiği "bana en çok ne yardımcı olur?" cevabı plana girdi olarak verilir (M12).
  2. Veli mesajı: velinin dilinde ve "kolay okunur" düzeyde, en fazla 4 cümle, son cümle "yapabilecekleriniz". Türkçe dışındaki dillerde aynı yanıt Türkçe geri çeviriyi de içerir (8.3).
  3. Rehberin görüşme notunu özetleme (gelecek faz).
- **LLM'in hiç çalışmadığı yer:** Kırmızı bayrak taşıyan vakalar (8.4). Bu vakalarda plan ve mesaj taslağı üretilmez; karar tamamen rehberindir.

### 8.1 Katmanlı üretim zinciri (internet kesilse de demo akar)
| Sıra | Katman | Ne zaman devreye girer | Kalite | Veri nereye gider |
|---|---|---|---|---|
| 1 | **Claude API** (`claude-opus-5-5`) | Varsayılan | En yüksek; Türkçe ve Arapça için birincil | Takma adlı özet, Anthropic'e |
| 2 | **Yerel model** (Ollama, dizüstünün GPU'su) | İnternet yok, zaman aşımı, kota veya ret | Orta; Türkçe kalitesi hackathon öncesi 10 vakalık setle ölçülecek | **Makineden çıkmaz** |
| 3 | **Onaylı yanıt önbelleği** | Yerel model de başarısız olursa | Daha önce üretilip insan tarafından onaylanmış gerçek çıktı | — |
| 4 | **Şablon kütüphanesi** (Jinja2) | Önbellekte kayıt yoksa | Sabit ama güvenli; yalnızca doğrulanmış dillerde | — |

**Dil kuralı:** 2-4. katmanlar yalnızca doğrulanmış dillerde çalışır. Deneysel bir dilde Claude'a ulaşılamazsa zincir kolay okunur Türkçeye döner ve rehber uyarılır (8.3).

- **Ortak doğrulayıcı:** Hangi katmandan gelirse gelsin her çıktı aynı denetimden geçer: şema, uzunluk, yasaklı kelime, hedef dil kontrolü. Ardından insan onayı gelir. Yerel model daha zayıf olduğu için bu denetim orada daha da önemli.
- **Devre kesici:** Claude API art arda 2 kez başarısız olursa geçit 5 dakika boyunca doğrudan 2. katmana gider. Böylece her istekte 8 saniyelik zaman aşımı beklenmez.
- **Şeffaflık:** Rehber, taslağın hangi katmandan geldiğini rozet olarak görür ("Claude", "Yerel model", "Önbellek", "Şablon"). Bu bilgi `uretici` alanında saklanır ve denetim loguna yazılır.
- **`LLM_SAGLAYICI_SIRASI`** ortam değişkeni zinciri belirler (ör. `claude,yerel,onbellek,sablon`). Kamu kurulumunda `yerel,onbellek,sablon` verilerek veri hiç dışarı çıkmadan çalışılabilir.

### 8.2 Model seçimleri
- **1. katman:** Claude API, `claude-opus-5-5` (Kasım 2026 fiyatı 4 $ / 20 $ MTok) [K38].
  - Kısa ve yapılandırılmış işler için düşük `effort` kullanılıyor; adaptive thinking açık.
  - Mesaj başına maliyet kaba hesapla yaklaşık 0,012 $: 1.500 girdi + 300 çıktı token. 1.000 öğrencili bir okulda ayda yaklaşık 600 mesaj ≈ 7 $.
  - Toplu çeviri ve özet için `claude-haiku-5-5` (0,10 $ / 0,50 $) seçeneği **ekip kararına bırakıldı** [K38].
- **2. katman: yerel açık ağırlıklı model, Ollama ile.**
  - **Donanım:** Ekibin dizüstünde RTX 5070 Ti Laptop GPU (12 GB GDDR7) [K47] ve 32 GB RAM var. 12 GB VRAM'e 4-bit nicemlenmiş 12-14 milyar parametreli bir model sığar.
  - **Adaylar:** Qwen3-14B (Apache 2.0, 119 dil ve lehçeyle eğitilmiş [K45]) ve Gemma 3 12B. Hackathon tarihindeki en güncel sürümler denenecek. **Seçim kağıt üzerinde değil, ölçümle yapılacak:** 10 vakalık değerlendirme setinde Türkçe ve Arapça çıktılar şema uyumu, yasaklı kelime ihlali ve insan puanıyla karşılaştırılacak.
  - **Beklenti dürüst tutulmalı:** Türkçe belge soru-cevap görevinde 7-8 milyar parametreli açık modellerin doğruluğu %49 ile %75 arasında ölçülmüş [K46]. Yerel model, Claude'un yerine geçen bir eşdeğer değil; **internet yokken akışın durmaması için bir güvenlik ağı.**
  - **Şema:** Ollama'nın `format` alanına aynı Pydantic şemasından üretilen JSON şeması verilir [K43]. Yine de çıktı her zaman doğrulanır, çünkü yerel modeller şemanın dışına taşabiliyor.
  - **İstemci:** Ek kütüphane yok; `httpx` ile `http://127.0.0.1:11434/api/chat` çağrılır. Zaman aşımı 20 saniye. Demo başlamadan önce model belleğe yüklenir (`keep_alive`), böylece ilk istekte yükleme gecikmesi yaşanmaz.
- **Teknik kurallar (1. katman):**
  - SDK: Python `anthropic`.
  - Çıktı **structured outputs** ile Pydantic şemasına bağlanıyor (`MudahalePlani`, `VeliMesaji`). Bu modelde zorunlu `tool_choice` desteklenmiyor; şema kontrolü structured outputs ile yapılıyor.
  - Uzun yanıtlar akışla (streaming) alınıyor.
  - Sabit sistem istemi ve katalog önbelleğe alınıyor (prompt caching). Değişken veri son kırılma noktasından sonra geliyor.
  - `stop_reason` her yanıtta kontrol ediliyor. Ret (refusal) gelirse bir sonraki katmana geçiliyor.

### 8.3 Dil desteği: kapalı liste değil, açık uçlu
**Neden sabit bir liste yok?** İlk taslakta yalnızca Türkçe ve Arapça, ikinci taslakta beş dil vardı. İkisi de yanlış bir sınırdı: Türkiye'de pek çok farklı dili konuşan yabancı yaşıyor. Arapça konuşan aileler en büyük grup (geçici koruma altında yaklaşık 2,26 milyon Suriyeli [K48]). Ama ikamet izniyle yaşayan yaklaşık 1,29 milyon yabancının en kalabalık uyrukları arasında Türkmenistan, Özbekistan, Rusya, Azerbaycan, Fas, İran, Afganistan ve Ukrayna var [K53]. Okullardaki yabancı uyruklu öğrencilerin ikinci büyük grubu Afganistan uyruklu [K49].

Bu yüzden **veli kendi dilini serbestçe seçer** ve sistem o dilde mesaj taslağı üretir. Asıl kısıt kod değil, **doğrulama:** model çok sayıda dilde yazabiliyor, ama rehber o dili okuyamıyorsa veliye ne gittiğini bilemiyor. Bu yüzden diller sabit bir listeyle değil, **güven düzeyiyle** yönetiliyor:

| Düzey | Hangi diller | Kurallar |
|---|---|---|
| **Doğrulanmış** | MVP'de Türkçe (kolay okunur) ve Arapça | Şablonu var; anadili konuşan biri kontrol etti (Arapça için gözden geçiren aranıyor). Claude yoksa yerel model de kullanılabilir |
| **Deneysel** | Veli profilinde seçilebilen **diğer bütün diller** (ISO 639 kodlarıyla). Demo için önerilen örnekler: Farsça/Dari, Peştuca, Rusça, Ukraynaca, Türkmence, Özbekçe, Azerice, Kurmancî [K50], Fransızca, İngilizce | Yalnızca 1. katman (Claude) üretir. "Deneysel" etiketi ve Türkçe geri çeviri zorunlu. Claude'a ulaşılamazsa veliye **kolay okunur Türkçe** taslak hazırlanır ve rehbere "Bu mesajın [dil] çevirisi şu an hazırlanamadı" uyarısı çıkar |
| **Kapalı** | Okulun kapattığı diller | Seçilemez |

- **Neden yerel model deneysel dillerde kullanılmıyor?** Az kaynaklı dillerde (Kurmancî, Türkmence, Peştuca gibi) küçük açık modellerin kalitesi ölçülmedi ve büyük olasılıkla düşük. Yanlış bir veli mesajı hiç mesaj olmamasından daha zararlı olabilir. Ölçülüp geçen dil, doğrulanmış düzeye alınabilir.
- **Bir dil nasıl "doğrulanmış" olur? (gelecek faz)** Topluluk doğrulaması: okuldaki çok dilli öğretmenler, Halk Eğitim Merkezi, göçmenlerle çalışan STK'lar veya çevirmen bir veli, o dilin şablonlarını ve 10 örnek mesajı kontrol eder. Bu, yayılma ve iş ortaklığı için de bir kanal.
- **Sağdan sola yazım:** Arapça, Farsça, Peştuca, Urduca ve Sorani Kürtçesi `dir="rtl"` ile gösterilir.
- **Arayüz dili ile mesaj dili ayrı:** Velinin aldığı **mesaj** her dilde olabilir. Veli ekranının **menü ve düğme metinleri** MVP'de Türkçe ve Arapça; diğer arayüz çevirileri gelecek faz. Bu sınır sunumda söyleniyor.
- **Kolay okunur Türkçe:** Dil engeli yalnızca göçmen ailelerde yok; okuma güçlüğü yaşayan Türkçe konuşan veliler de var. Bu yüzden Türkçe mesajlar varsayılan olarak kısa cümle, günlük kelime ve tek eylem kuralıyla yazılıyor. Bu, eşitlik iddiasının en ucuz ve en geniş kapsamlı parçası.
- **Geri çeviri:** Türkçe dışındaki her mesajda şema iki alan döndürür: `mesaj_hedef_dil` ve `turkce_karsiligi`. Rehber onay ekranında ikisini yan yana görür. Ek LLM çağrısı gerekmiyor, aynı yanıtta geliyor. Geri çeviri kusursuz bir güvence değil (model iki metni de kendisi yazıyor), ama rehberin hiç okuyamadığı bir metni onaylamasından çok daha iyi. Bu sınır sunumda açıkça söylenecek.
- **Sesli dinleme (kesme listesinde):** Tarayıcının yerleşik metin okuma özelliği kullanılabilir. Hangi dillerin seslendirilebildiği cihaza ve işletim sistemine bağlı; Kurmancî gibi dillerde ses bulunmayabilir. Bu yüzden yalnızca destekleyen cihazda gösterilen bir ek olarak tasarlanıyor.

### 8.4 Kırmızı bayrak protokolü (çocuk güvenliği)
- **Ne zaman:** Öğrencinin check-in'deki serbest metninde veya cevaplarında kendine zarar verme, istismar ya da şiddet işareti görülürse.
- **Nasıl tespit edilir:** Kural tabanlı ve kasıtlı olarak geniş tutulmuş bir anahtar ifade listesi ile (yanlış alarm, kaçırmaktan iyidir). **LLM kullanılmaz** ve bu metin hiçbir LLM katmanına gönderilmez.
- **Ne olur:**
  1. Vaka `oncelik=acil` ve `llm_kapali=true` olarak açılır, rehberin listesinin en üstüne düşer.
  2. Plan ve veli mesajı taslağı üretimi kapanır. **Veliye otomatik hiçbir şey gitmez**; veliye haber vermek bazı durumlarda çocuğu korumak yerine riske atabilir. Bu kararı rehber verir.
  3. Rehber ekranında okulun mevcut koruma ve bildirim sürecini hatırlatan bir kontrol listesi çıkar. Kontrol listesinin içeriği MVP'de ekip içinde kısa bir denetimle (guvenlik-etik incelemesi) Türk hukuku ve KVKK'ya uygunluk açısından gözden geçiriliyor; gerçek kullanımdan önce hukukçu ve psikolojik danışman görüşü alınacak (gelecek faz).
  4. Öğrenciye sakin ve suçlamayan bir ekran gösterilir: "Rehber öğretmenin seninle en kısa sürede görüşecek." Acil tehlikede 112 ve ALO 183 (Aile ve Sosyal Hizmetler Bakanlığı; 7/24, ücretsiz; ihmal, istismar ve şiddet bildirimleri) [K51].
  5. Rehber işareti ele aldığını kaydeder; bu kayıt denetim loguna yazılır.
- **Sınır:** Bu bir kriz tespit aracı değil, bir yönlendirme yardımcısı. Anahtar ifade listesi her işareti yakalayamaz. Sunumda ve model kartında bu açıkça yazılıyor.

### 8.5 Korkuluklar
  - **PII maskeleme:** LLM'e ad, TC kimlik numarası veya okul adı gitmiyor. Yalnızca takma ad ("Öğrenci-7F3A"), faktörler ve katalog gidiyor. Gerçek ad, mesaj veliye gösterilirken sunucuda yerleştiriliyor.
  - **İstem enjeksiyonu:** Öğretmen notu gibi serbest metinler `<veri>` etiketi içinde "talimat değil, veri" olarak gönderiliyor. LLM'e araç (tool) verilmiyor. Çıktı şemayla doğrulanıyor.
  - **İçerik kuralları:** Teşhis dili yasak ("depresyon", "öğrenme güçlüğü" gibi). Suçlayıcı dil yasak. Skor veliye söylenmiyor. Bunlar sistem isteminde yazılı ve otomatik bir yasaklı kelime denetimiyle de kontrol ediliyor.
  - **İnsan onayı:** Rehber onayı olmadan hiçbir çıktı veliye gitmiyor.
  - **Aynı kurallar yerel modelde de geçerli.** Veri makineden çıkmasa bile takma ad kuralı korunur. Böylece iki katman arasında davranış farkı oluşmaz ve günlüklerde gerçek ad görünmez.
- **Son çare:** 8.1'deki zincir. Şablon kütüphanesinde faktörlere göre seçilen 12 şablon var, doğrulanmış iki dilde (Türkçe ve Arapça). `DEMO_MODE=true` olduğunda 1. ve 2. katman atlanır.

## 9. Adalet servisi
- **Gruplar:** cinsiyet, sosyoekonomik grup (sentetik), göç geçmişi (sentetik).
- **Metrikler:**
  - Grup bazında duyarlılık (recall) ve yanlış pozitif oranı (`fairlearn.MetricFrame`)
  - Eşitlenmiş olasılıklar (equalized odds) farkı
  - ABROCA [K20]
- **Gösterim:** Yönetici panelinde grup çubukları ve bir eşik kaydırıcısı var. Eşik değişince gruplar arasındaki fark canlı olarak değişiyor. Bu, sunumda "sorgulama" puanı için ana görsel.
- **Kör nokta uyarısı (M13):** Panel yalnızca yanlış alarmı değil, iki görünmez grubu da gösteriyor:
  1. **Kaçırılanlar:** Sentetik veride gerçek etiket bilindiği için modelin "düşük" dediği ama aslında riskli olan öğrenciler, grup bazında.
  2. **Verisi olmayanlar:** 3 haftadır check-in doldurmayan öğrenciler. Model bu öğrencilerde aidiyet sinyalini göremiyor; en kırılgan öğrenci, hakkında hiç sinyal olmayan öğrenci olabilir. Bu liste rehbere "sessiz öğrenciler" olarak gider.
- **Politika:** Gruplar arası fark belirlenen eşiği aşarsa (ör. duyarlılık farkı 10 puandan fazla) panel uyarı gösteriyor ve model kartına not düşülüyor. Hassas grup değişkenleri **modele girdi olarak verilmiyor**, yalnızca denetimde kullanılıyor. Bunun da bir sınırı var: diğer değişkenler grup bilgisini dolaylı taşıyabilir (proxy). Bu durum model kartında açıkça yazılıyor [K19].

## 10. Güvenlik ve KVKK

### 10.1 Hukuki çerçeve ve uygulama içi önlemler
- **Hukuki çerçeve:** Reşit olmayanların verisi işleniyor. Duygu/check-in verisi sağlıkla ilişkili sayılabilir ve özel nitelikli veri olarak ele alınıyor [K33]. Kurulun 2020/255 sayılı kararı, okulda psikolojik test verisinin işlenmesine dair doğrudan emsal [K33]. Gerçek kullanıma geçmeden hukukçu görüşü alınacak.
- **Yurt dışına aktarım (KVKK md. 9):** Takma ad kullanmak veriyi anonim yapmaz; okul takma adı gerçek kişiyle eşleştirebildiği için bu veri hâlâ kişisel veri sayılır. Claude API'ye gönderim bu yüzden gerçek kullanımda bir **yurt dışına aktarımdır**. 7499 sayılı Kanunla 1 Haziran 2024'ten itibaren md. 9 değişti: önce yeterlilik kararı, yoksa uygun güvenceler (ör. Kurulun standart sözleşmesi; imzadan sonra 5 iş günü içinde Kuruma bildirim), yoksa sınırlı arızi istisnalar. Açık rıza artık sürekli aktarım için dayanak değil [K52].
  - **Hackathonda:** Bütün veri sentetik; gerçek kişiye ait veri yok, dolayısıyla aktarım sorunu doğmuyor.
  - **Gerçek kullanımda iki yol:** (a) sağlayıcıyla standart sözleşme imzalanıp bildirilir, ya da (b) `LLM_SAGLAYICI_SIRASI=yerel,onbellek,sablon` ile veri hiç yurt dışına çıkmaz. Kamu için varsayılan öneri (b).
- **KVKK uyum özeti (MVP'de tasarımla karşılananlar):** veri minimizasyonu (md. 4), amaçla sınırlılık (skor yalnızca rehberlik amacıyla), erişim yetkisi ve loglama (md. 12), özel nitelikli verinin ayrı yetkiyle korunması (md. 6), aydınlatma metni taslağı veli ve öğrenci ekranında (md. 10; metin `docs/ux/` altında urun-ux yazar), saklama ve imha politikası (gelecek faz).
- **Teknik önlemler:**
  - Rol tabanlı erişim (RBAC) ve okul düzeyinde kiracı izolasyonu: her sorgu `okul_id` filtresiyle çalışıyor.
  - Şifreler bcrypt ile saklanıyor; JWT kısa ömürlü.
  - Bağlantılar HTTPS. Veri tabanında hassas alanlar sütun düzeyinde şifreleniyor (gelecek faz).
  - Denetim logu: kim, hangi öğrencinin kaydını ne zaman gördü veya onayladı.
  - Veri minimizasyonu: LLM'e yalnızca takma adlı özet gidiyor.
  - Saklama politikası: öğrenci okuldan ayrıldığında verisi anonimleştiriliyor (gelecek faz).
- **Kamu sözleşmesine hazırlık:** MEB YZ Etik Kılavuzu ve YAZEK beyanı için hizalama belgesi ve model kartı hazırlanıyor [K9]. Kamu sözleşmelerinde yurt içinde barındırma veya yerel model gerekebilir. LLM geçidi bunun için zaten soyutlandı: `LLM_SAGLAYICI_SIRASI=yerel,onbellek,sablon` ile veri okuldan hiç çıkmadan çalışılabiliyor (8.1).
- **OWASP önlemleri:** Girdiler Pydantic ile doğrulanıyor. ORM parametreli sorgu kullanıyor. CORS beyaz listesi ve oran sınırlama (rate limiting) var. Gizli anahtarlar `.env` dosyasında tutuluyor ve repoya girmiyor.

### 10.2 Yerel çalışma ve ağ güvenliği (demo topolojisi)
**Karar:** Bütün sistem tek dizüstünde çalışıyor (ADR-010). Sunumdaki doğru cümle: *"Demo bu dizüstündeki yerel sunucuda, üretimde kullanılacak aynı konteynerlerle çalışıyor."* "Bulutta çalışıyor" izlenimi verilmeyecek; böyle bir iddia jüri sorusunda çöker ve gerekmiyor da.

```
 Telefon (veli ekranı) ──Wi-Fi (kendi hotspot'umuz, WPA2/WPA3)──┐
                                                                ▼
 ┌──────────────────────────── Dizüstü ────────────────────────────────┐
 │  Next.js :3000   ◄── LAN'a açık TEK kapı (güvenlik duvarı kuralı)    │
 │     │ /api/* yeniden yazma (rewrite)                                 │
 │     ▼                                                                │
 │  FastAPI 127.0.0.1:8000 ──► PostgreSQL 127.0.0.1:5432 (dışa kapalı)  │
 │     │                                                                │
 │     ├──► Ollama 127.0.0.1:11434 (yalnızca loopback, kimlik doğrulaması yok) │
 │     └──► Claude API (HTTPS, internete çıkan tek bağlantı)            │
 └─────────────────────────────────────────────────────────────────────┘
```

| Tehdit | Önlem |
|---|---|
| **Yerel model sunucusunun ağa açılması.** Ollama'nın API'sinde yerleşik kimlik doğrulaması yok. Varsayılan olarak yalnızca 127.0.0.1'i dinliyor, ama `OLLAMA_HOST=0.0.0.0` ile ağa açılan yüz binlerce sunucu internette bulunmuş [K44] | Ollama **asla** `0.0.0.0`'a bağlanmaz; yalnızca backend erişir. Ollama'nın bilinen bellek sızıntısı açığı (CVE-2026-7482) 0.17.1 sürümünde kapatılmış [K44]; en az bu sürüm kurulur. Model ağırlıkları yalnızca resmi kayıt deposundan çekilir |
| Telefonla bağlanmak için uygulamanın ağa açılması | Yalnızca Next.js'in 3000 numaralı kapısı LAN'a açık. API istekleri Next.js üzerinden FastAPI'ye yönlendiriliyor; FastAPI ve PostgreSQL yalnızca loopback'te. Windows Güvenlik Duvarı'nda tek gelen kuralı: 3000 kapısı, yalnızca hotspot alt ağından, "Özel" ağ profilinde |
| Ortak hackathon Wi-Fi'ında trafik dinleme | Telefon ile dizüstü arasındaki bağlantı ortak ağdan değil, ekibin kendi hotspot'undan (güçlü parola) kuruluyor. Ortak ağ yalnızca Claude API'nin HTTPS çağrısı için kullanılıyor |
| LAN'da şifresiz HTTP | Demo sentetik veriyle ve kapalı bir hotspot'ta çalışıyor; risk kabul edildi ve sunumda söyleniyor. İstenirse `mkcert` ile yerel TLS. Üretimde TLS zorunlu. JWT `httpOnly` ve `SameSite=Lax` çerezde |
| API anahtarının sızması (ekranda, repoda, günlükte) | Anahtar yalnızca `.env` içinde. Console'da harcama limiti olan, hackathon sonrasında iptal edilecek ayrı bir anahtar. Projeksiyonda terminal ve `.env` gösterilmez. Anahtar asla günlüğe yazılmaz |
| Dizüstünün kaybolması veya çalınması | BitLocker açık (Windows 11 Pro'da var). Diskte yalnızca sentetik veri var |
| Tedarik zinciri | `requirements.txt` ve `package-lock.json` sabit sürümlü. Demo öncesinde `pip-audit` ve `npm audit` çalıştırılıyor |
| Konteyner kapılarının yanlışlıkla ağa açılması | Compose'da kapılar `127.0.0.1:8000:8000` biçiminde yayımlanır (konteyner içi `0.0.0.0` dinlese de host'ta yalnızca loopback). Yalnızca Next.js'in 3000'i LAN'a açık |
| Docker içinden host'taki Ollama'ya erişim | Docker Desktop'ta `host.docker.internal` ile erişim **hackathon öncesi test edilecek**. Sorun çıkarsa backend konteyner yerine doğrudan dizüstünde (`uvicorn`) çalıştırılır |

## 11. Ölçeklenebilirlik
- **Yük profili:** Skorlama günde bir kez toplu olarak yapılıyor; 10.000 öğrenci tek bir CPU'da saniyeler içinde skorlanır. Okuma ağırlıklı bir panel. Tepe noktası veli bildirimleri sırasında oluşuyor.
- **Darboğaz LLM çağrıları.** Kuyruk (gelecek fazda Redis + RQ) ile yönetilecek. Acil olmayan toplu mesajlar Message Batches ile işlenebilir (%50 maliyet). Sistem istemi önbelleği maliyeti ve gecikmeyi düşürüyor.
- **Çok kiracılık:** Tek veritabanında `okul_id` ile izolasyon yapılıyor. Büyük kamu müşterileri için il bazında ayrı şema veya ayrı veritabanı seçeneği bırakılıyor.
- **Entegrasyon:** e-Okul/EUS verisinin CSV ile içe aktarılması (MVP sonrası ilk iş). API entegrasyonu ise kurumsal izin gerektiriyor.

## 12. Teknoloji yığını ve gerekçeler
| Katman | Seçim | Neden | Neyi kaybediyoruz / alternatif |
|---|---|---|---|
| Frontend | **Next.js (App Router) + TypeScript** | Route grupları rol bazlı layout'u doğal olarak sağlıyor; SSR ilk yüklemeyi hızlandırıyor; ekosistem geniş | Server Components öğrenme eğrisi. Alternatif: Vite + React SPA (daha basit ama rol layout'larını elle kurmak gerekiyor) |
| UI | **Tailwind CSS + shadcn/ui** | Hazır ve erişilebilir bileşenler (Radix tabanlı) sayesinde 24 saatte tutarlı tasarım | "Herkesinki gibi" görünme riski. Kendi renk paleti ve tipografiyle aşılacak |
| Grafik | **Recharts** | Adalet ve huni grafikleri için yeterli, React ile uyumlu | Çok büyük veri setlerinde yavaşlar; bizim ölçeğimizde sorun değil |
| Backend | **FastAPI (Python 3.12)** | ML ve adalet kütüphaneleri Python'da; OpenAPI otomatik üretiliyor; asenkron | İki dil (TS + Python). Tipli istemci üretimiyle telafi ediliyor. Alternatif: Next.js API routes (tek dil ama ML ekosistemi zayıf) |
| ORM / DB | **SQLModel + PostgreSQL** (fallback SQLite) | Pydantic ile aynı modeller; PostgreSQL üretime hazır; SQLite sıfır kurulum | Alembic göçleri 24 saatte ek yük. MVP'de `create_all` kullanılacak |
| ML | **scikit-learn, pandas, fairlearn** | Olgun, yorumlanabilir, adalet metrikleri hazır | Derin öğrenme yok; bu kasıtlı bir tercih |
| LLM (1. katman) | **Claude API (`claude-opus-5-5`)** | Türkçe ve Arapça üretim kalitesi; structured outputs; prompt caching; ret durumunda bir sonraki katman | Veri yurt dışına çıkıyor (takma adla azaltılıyor); maliyet, kota ve internet bağımlılığı |
| LLM (2. katman) | **Ollama + açık ağırlıklı model** (Qwen3-14B veya Gemma 3 12B, ölçümle seçilecek) | İnternet olmadan çalışıyor; veri makineden çıkmıyor; ekibin GPU'su (12 GB) yetiyor; kamu için "veri okulda kalır" hikâyesini canlı gösteriyor | Türkçe ve Arapça kalitesi daha düşük; ilk yüklemede gecikme; GPU belleğini demoda başka işlerle paylaşıyor; ~9 GB model dosyası önceden indirilmeli |
| Auth | **JWT + bcrypt** (FastAPI) | Bağımlılık az, demo için kontrol tamamen bizde | SSO yok. Gelecek fazda MEB/e-Devlet veya okul SSO'su |
| Test | **pytest + Playwright** | API ve rol bazlı uçtan uca akışlar | Yazma süresi; yalnızca demo akışını kapsayacak kadar yazılacak |
| Dağıtım | **Docker Compose, tek dizüstünde** (Ollama dizüstünde doğrudan, GPU erişimi için) | Ağ ve barındırma riskini ortadan kaldırıyor; okul içi sunucu kurulumunun birebir provası | Jüri uygulamayı kendi telefonundan açamaz (yalnızca hotspot'a bağlanırsa). Bulut yayını (Vercel + Render) isteğe bağlı ve demo için gerekli değil |

## 13. Klasör yapısı (hackathonda kurulacak)
```
frontend/                 Next.js
  app/(ogretmen)/... (rehber)/... (veli)/... (ogrenci)/... (yonetici)/...
  components/ui/          shadcn bileşenleri
  lib/api/                openapi-typescript ile üretilen istemci
backend/
  app/main.py, app/auth/, app/routers/, app/models/, app/services/{risk,mudahale,iletisim,adalet,llm,guvenlik}/
  app/services/llm/       gecit.py (zincir + devre kesici + doğrulayıcı), saglayicilar/{claude,yerel,onbellek,sablon}.py
  app/services/guvenlik/  kirmizi_bayrak.py (kural listesi; LLM'siz)
  app/templates/          fallback mesaj şablonları (yalnızca doğrulanmış diller: tr, ar)
  app/onbellek/           onaylanmış demo yanıtları (JSON)
  tests/
ai/
  sentetik.py             sentetik veri üreteci
  egit.py                 model eğitimi + kalibrasyon + model kartı
  model_karti.md
docker-compose.yml
```
