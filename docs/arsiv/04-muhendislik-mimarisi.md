# 04 — Mühendislik Mimarisi: KÖPRÜ

> **Bu belgenin amacı:** Geliştirmeye doğrudan rehberlik etmek. Her teknoloji seçiminin yanında "neden bu" ve "neyi kaybediyoruz" bilgisi var; sunumda "hakimiyet" ve "sorgulama" puanları buradan çıkacak. Kararların kısa kaydı [DECISIONS.md](DECISIONS.md) dosyasında tutuluyor.

---

## 1. Sistemin tek paragrafta özeti
Okulun öğrenci verisi sisteme girer: özürlü ve özürsüz devamsızlık, ders notları, disiplin kayıtları ve öğrencinin gönüllü haftalık check-in'i. Veri okul idaresinin yüklediği CSV/Excel dosyasıyla toplu olarak alınır; demoda bu dosya sentetik. **Risk servisi** yorumlanabilir bir modelle her öğrenci için risk düzeyini ve onu oluşturan ilk üç faktörü hesaplar. **Triyaj servisi** öğrencileri rehberin haftalık kapasitesine göre kademelendirir: acil, rehber vakası, sınıf öğretmeni takibi, izleme. Sınıf öğretmeni skor görmez; yalnızca somut gözlem ve kısa bir destek önerisi görür, gerekirse rehbere danışır. Rehber öğretmen **müdahale servisi** ile plan taslağı üretir. LLM bu taslağı okulun kaynak kataloğundan seçerek yazar; rehber düzenleyip onaylar. **İletişim servisi** veliye kendi dilinde ve "tek somut adım" içeren bir mesaj taslağı hazırlar; mesaj onaydan sonra veli paneline düşer. Veli, şifre gerektirmeyen tek kullanımlık bir bağlantı ve kısa bir kodla mesajı açar ve yanıt verir ("görüşmeye geleceğim"). Müdahale takip edilir. Veli yalnızca mesaj almaz; kendi dilinde engelini (mesai saati, ulaşım, maddi, dil) ve görüşme tercihini okula söyler. **Adalet servisi** iki soruyu birlikte cevaplar: model kime haksızlık ediyor (ve hangi özellik yüzünden), destek her gruba eşit ulaşıyor mu (müdahale adaleti). **Yapısal sinyal servisi** aynı sınıfta, derste veya servis güzergâhında birlikte kötüleşen öğrencileri bulur; sorun bireyde değil sistemdeyse bunu yöneticiye söyler. Rehber kararını üç bağımsız kaynakla verir: model, geçerliği gösterilmiş bir ölçek ve öğretmen gözlemi (üçgenleme). **Okul güvenliği modülü** öğrenci, öğretmen ve veliden gelen endişe bildirimlerini tahmin modeli kullanmadan, insan ekibin yürüttüğü yapılandırılmış bir değerlendirmeye bağlar (4.6). Sunumdaki kalite iddiaları gerçek veriyle (PISA 2022 Türkiye, UCI) ve güven aralıklarıyla sınanır (14. bölüm). Her görüntüleme ve onay **denetim loguna** yazılır.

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
    AUTH[Auth + RBAC\nrol bazlı yanıt şemaları]
    ICE[İçe aktarma\nCSV/XLSX, doğrulama, geri alma]
    VB[Veli bağlantısı\ntek kullanımlık jeton + kod]
    RISK[Risk servisi]
    TRI[Triyaj servisi\nkapasite kotası]
    MUD[Müdahale servisi]
    ILT[İletişim servisi]
    ADL[Adalet servisi\nmodel adaleti + müdahale adaleti]
    AILE[Aile servisi\nengel + görüşme tercihi]
    OLC[Ölçek ve üçgenleme\nkural tabanlı puanlama]
    YS[Yapısal sinyal\nbinom + Benjamini-Hochberg]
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

  T & R & O & Y -->|JWT, tek kapı: Next.js :3000| AUTH
  V -->|bağlantı + kod, tek kapı: Next.js :3000| VB --> AUTH
  Y -->|dosya| ICE --> DB
  AUTH --> RISK & MUD & ILT & ADL
  RISK --> TRI --> DB
  V -->|engel, görüşme tercihi| AILE --> KB
  AILE --> DB
  O -->|dönem anketi| OLC --> DB
  YS --> DB
  AILE -.engel kodları.-> MUD
  AILE -.gruba göre engel.-> ADL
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

  YN->>API: POST /yonetici/ice-aktar (CSV/Excel) → önizleme → onay
  Note over API,RS: Toplu skorlama + triyaj (içe aktarmadan sonra ve haftalık)
  API->>RS: Öğrenci özellikleri (ABC + gönüllü check-in)
  RS-->>API: seviye, ilk 3 faktör (katsayı × değer), kademe
  Ö->>API: GET /ogretmen/destek-onerileri
  API-->>Ö: Skorsuz kartlar: somut gözlem + kısa öneri
  Ö->>API: POST /vakalar (Deniz için rehbere danış + gözlem notu)
  RH->>API: GET /rehber/triyaj (acil + haftalık kapasite kadar vaka)
  RH->>API: POST /vakalar/{id}/plan-taslagi
  API->>LG: {faktörler, okul kaynak kataloğu, takma ad}
  LG-->>API: Şemaya uygun JSON plan (Claude → yerel → önbellek → şablon)
  RH->>API: PUT /planlar/{id} (düzenle + onayla)
  API->>LG: Veli mesajı (dil=tr|ar|..., kolay okunur) + Türkçe geri çeviri
  RH->>API: POST /mesajlar/{id}/onay
  API-->>VL: Tek kullanımlık bağlantı (demoda QR) + kod
  VL->>API: POST /veli/giris (bağlantı + kod) → kısa ömürlü oturum
  VL->>API: POST /mesajlar/{id}/yanit ("görüşmeye geleceğim")
  YN->>API: GET /yonetici/adalet, /yonetici/huni, /yonetici/kapasite
  API-->>YN: Grup bazında hata oranları, yanlılık kaynağı teşhisi, model sürümü karşılaştırması, kapasite açığı
```

## 4. Rollere göre arayüz (sol menüler farklı)
Her rol kendi Next.js route grubunda ve kendi layout'unda: `app/(ogretmen)`, `(rehber)`, `(veli)`, `(ogrenci)`, `(yonetici)`. Menü bir yetki tablosundan üretiliyor; rol, middleware'de JWT'den okunuyor.

| Rol | Sol menü (MVP'de olanlar kalın) | Ne görmez |
|---|---|---|
| **Sınıf öğretmeni** | **Sınıfım** (sınıf düzeyi yapısal sinyaller dahil), **Destek Önerileri**, **Rehbere Danıştıklarım**, **Endişe Bildir** (4.6), Haftalık özet | Risk skoru ve risk seviyesi, check-in cevapları, başka sınıflar, rehber görüşme notları |
| **Rehber öğretmen** | **Acil** (kırmızı bayrak, en üstte), **Zorbalık** (çok kaynaklı görünüm ve doğrulama; 4.8), **Haftalık Triyaj** (kapasite kadar vaka + bekleyenler), **Vaka Listesi** (üçgenleme görünümüyle), **Endişe Bildirimleri ve Güvenlik Değerlendirmeleri** (4.6; yalnızca değerlendirme ekibi), **Görüşmeler** (velinin seçtiği saat ve biçim), **Aile Engelleri**, **Sessiz Öğrenciler**, **Müdahale Planları**, **Veli Mesajları (onay kuyruğu)**, **Veli Bağlantıları**, Müdahale Kataloğu, Görüşme Notları | Sayısal olasılık (hiçbir rolde gösterilmez; 4.1), yöneticinin model ayarları |
| **Veli** (telefon öncelikli, şifresiz giriş) | **Mesaj kartı** (tek ekran, velinin dilinde), **Bize Söyleyin** (engel ve görüşme tercihi, velinin dilinde; okula bir endişe bildirme dahil), **Çocuğum** (sade durum), **Yapabilecekleriniz** (rehberin onayladığı okul dışı destekler dahil: etüt merkezi, burs, servis), Dil seçimi | Risk skoru ve seviyesi, check-in cevapları, diğer öğrenciler, öğretmen notları |
| **Öğrenci** | **Haftalık Check-in** (gönüllü; gizlilik açıklamasıyla; "bana en çok ne yardımcı olur?" dahil), **Dönem Anketi** (geçerli ölçek, dönemde bir, gönüllü), **Bir Endişem Var** (isterse adsız; 4.6), Hedeflerim, Rehberime yaz | Risk skoru ve seviyesi, kendi hakkındaki model açıklaması |
| **Okul yöneticisi** | **Okul Paneli**, **Veri İçe Aktarma**, **Adalet Paneli** (model adaleti, müdahale adaleti, kör nokta), **Yapısal Sinyaller**, **Kapasite ve Huni**, **Güvenlik Değerlendirmeleri** (müdür ekip üyesi olarak), **Kalite Raporu** (14. bölüm), **Sistem Durumu** (etkin LLM katmanı), **Denetim Logu** (bütünlük doğrulamalı), Kullanıcılar | Bireysel check-in cevapları ve görüşme notlarının içeriği (yalnızca toplu ve en az 5 kişilik gruplar) |

Bütün arayüz metinleri Türkçe (ADR-017). Dil seçimi yalnızca veli mesajının dilini belirler.

### 4.1 Rol bazlı bilgi izolasyonu (kim neyi görür?)
Gerekçe: Öğretmen bir öğrencinin "riskli" olduğunu bildiğinde farkında olmadan beklentisini düşürebilir; bu beklenti öğrencinin performansını etkileyebilir (Pygmalion/Golem etkisi olarak bilinen öğretmen beklentisi etkisi). Literatür bu etkinin gerçek ama çoğunlukla küçük olduğunu, bazı gruplarda daha güçlü olabileceğini söylüyor [K56]; etki küçük olsa bile bir yazılımın bunu yüzlerce öğrenciye sistematik olarak uygulaması kabul edilemez. Ayrıca sentetik veriyle kalibre edilmiş bir olasılık ("%82") gerçekte olmayan bir kesinlik izlenimi verir. Bu yüzden bilgi role göre ayrılıyor:

| Bilgi | Sınıf öğretmeni | Rehber | Yönetici | Veli | Öğrenci |
|---|---|---|---|---|---|
| Sayısal risk olasılığı | Hayır | Hayır | Hayır (yalnızca model kartındaki toplu metrikler) | Hayır | Hayır |
| Risk düzeyi ve triyaj kademesi | Hayır | **Evet** | Yalnızca toplu sayılar | Hayır | Hayır |
| İlk 3 faktör (model açıklaması) | Hayır | **Evet** | Hayır | Hayır | Hayır |
| Somut gözlem (ör. "son 2 haftada 4 gün özürsüz devamsızlık") | **Kendi dersi/sınıfı için evet** | Evet | Toplu | Kendi çocuğu için, sade dille | Kendi verisi |
| Kısa destek önerisi | **Evet** (öğretmen takibi kademesinde) | Evet | Hayır | Hayır | Hayır |
| Check-in cevapları (ruh hali, aidiyet, not) | **Hayır** | **Evet** | Yalnızca toplu, en az 5 kişilik gruplar | **Asla** | Kendi cevapları |
| Kırmızı bayrak kaydı | Hayır | Evet | Yetkili yönetici | Hayır (rehberin kararı) | Hayır |
| Öğrencinin "önce yalnızca rehberle konuşmak istiyorum" tercihi | Hayır | Evet | Hayır | Hayır | Kendi tercihi |
| Geçerli ölçek puanı ve referans aralığı | Hayır | **Evet** | Yalnızca toplu, en az 5 kişilik gruplar | Hayır | Hayır (yalnızca "teşekkürler, cevapların rehber öğretmenine ulaştı") |
| Velinin bildirdiği engel ve görüşme tercihi | Hayır | **Evet** | Yalnızca toplu, en az 5 kişilik gruplar | Kendi bildirdiği | Hayır |
| Yanıt kalitesi durumu (4.7) | Hayır | **Evet** | Yalnızca toplu oran (adalet panelinde gruplara göre) | Hayır | Hayır |
| Zorbalık kaynakları ve doğrulama sonucu (4.8) | Hayır (yalnızca kendi gözlemi) | **Evet** | Yalnızca yer/zaman bazlı toplu sayılar (k ≥ 5) | Hayır (rehber görüşmede anlatır) | Hayır |
| Yapısal sinyal | Kendi sınıfı/dersi için, öğrenci adı olmadan | Evet, öğrenci listesiyle | Evet, öğrenci adı olmadan | Hayır | Hayır |
| Endişe bildirimi ve güvenlik değerlendirme kaydı (4.6) | Kendi yaptığı bildirimin "alındı" durumu | Evet (ekip üyesi) | Müdür ekip üyesi olarak; diğer yöneticiler yalnızca toplu sayı | Kendi bildirimi; çocuğu hakkındaki kayıt **hayır** (ekip görüşmede kendisi anlatır) | Kendi bildiriminin "alındı" durumu; hakkındaki kayıt **asla** |
| Özürlü devamsızlığın **sebebi** (rapor, hastalık) | Sisteme hiç alınmaz (yalnızca gün sayısı) | — | — | — | — |

Öğretmen ekranında "riskli öğrenci listesi" yok. Yalnızca bir eylemi olan öğrenciler, nötr renkli kartlarda görünüyor: "Son 2 haftada 4 gün özürsüz devamsızlık (önceki ay: 0). Öneri: Ders çıkışında 2 dakikalık kısa bir sohbet." Öğretmen "Yaptım" veya "Rehbere danış" der. Öneri metinleri şablondan gelir, LLM kullanılmaz.

### 4.2 Öğrenci check-in'inde güven sözleşmesi
**Sorun:** Bir ergen "Bunu doldurursam rehber annemi arar mı?" diye düşünürse her şeye "iyiyim" der ve erken sinyal halkası çöker. Sistem aynı zamanda veliye mesaj gönderdiği için bu kaygı gerçek.

**Tasarım:**
1. **Her check-in'in başında açık bir görünürlük sınırı** (urun-ux son metni yazar, `docs/ux/checkin-gizlilik.md`): *"Bu cevapları yalnızca rehber öğretmenin görür. Ailene ve ders öğretmenlerine senin onayın olmadan gösterilmez. Tek istisna: sen ya da bir başkası tehlikedeysen, rehber öğretmenin seni korumak için başka yetişkinlerle konuşmak zorunda kalabilir."* Bu istisna dürüstçe söyleniyor; mutlak gizlilik sözü verilmiyor, çünkü verilemez.
2. **Gönüllülük:** Check-in zorunlu değil, soru atlanabilir. Doldurmamak modele risk girdisi olarak **girmez**; yalnızca rehbere "bu öğrenci hakkında sinyal yok" bilgisi olarak gider (kör nokta, 9. bölüm).
3. **"Şimdilik aileme haber verilmeden yalnızca rehberle konuşmak istiyorum" seçeneği.** İşaretlenirse:
   - O öğrencinin vakasında veli mesajı taslağı açılırken rehbere uyarı çıkar.
   - Mesaj onayı için "Öğrenciyle görüşüldü" kutusu ve kısa bir gerekçe zorunlu; denetim loguna yazılır.
   - Kırmızı bayrakla tutarlı: kırmızı bayrakta zaten veliye otomatik hiçbir şey gitmez.
4. **Veri ayrımı (değişmez kural):** Check-in'den gelen hiçbir bilgi (ruh hali, aidiyet, yardım tercihi, serbest metin) **veli mesajı istemine girmez**. Veli mesajı yalnızca velinin zaten bilme hakkı olan devam ve ders bilgisinden üretilir. Check-in serbest metni hiçbir LLM'e gitmez; plan istemine yalnızca yapılandırılmış yardım tercihi girer.

### 4.3 Veli girişi: şifresiz, tek kullanımlık bağlantı
**Sorun:** e-Okul'a bile girmekte zorlanan bir veli yeni bir uygulamaya kayıt olup şifre oluşturmaz.

**Tasarım:**
- Okul veliye bir **tek kullanımlık bağlantı** verir (gerçekte SMS ile, gelecek faz; demoda rehber ekranındaki QR kod). Bağlantı açılınca veli **6 haneli tek seferlik kodu** girer. Kod bağlantıdan ayrı bir kanaldan gelir (demoda rehber ekranında; gerçekte SMS veya okulun verdiği kâğıt).
- **Neden çocuğun doğum yılı değil?** Bir 9. sınıf öğrencisinin doğum yılı birkaç olasılıktan ibaret; tahmin edilebilir. Bir bilgi sorusu yerine tek seferlik kod kullanılıyor.
- Giriş sonrası veli tek ekranda kendi dilindeki mesaj kartını ve 2-3 büyük yanıt düğmesini görür. Cihaz destekliyorsa "sesli dinle" düğmesi de olur (esnek ek).
- Güvenlik ayrıntıları 10.3 bölümünde.

**Responsive kurallar:**
- 768 piksel altında sol menü alt sekme çubuğuna dönüşür.
- Veli ve öğrenci ekranları tek sütun ve 44 piksellik dokunma hedefleriyle tasarlanır.
- Yönetici ve rehber ekranları 1280 piksel ve üstünde çok sütunlu paneldir.
- Erişilebilirlik hedefi WCAG 2.1 AA: kontrast, klavye ile gezinme, ekran okuyucu etiketleri.

### 4.4 Ailenin sesi: çift yönlü veli kanalı (M19)
**Sorun:** Tek yönlü bir mesaj veliyi bilgilendirir ama okul, velinin neden gelemediğini hiç öğrenmez. Veli katılımının önündeki engellerin önemli bir kısmı aileden değil koşullardan geliyor: iş saatleri, ulaşım, dil, okulun aileye bakışı [K59].

**Tasarım:**
- Mesaj kartının altında, velinin dilinde ve ikonlu: **"Size nasıl daha kolay ulaşabiliriz?"**
  - **Engel (çoklu seçim):** mesai saatleri, ulaşım/servis, maddi (kırtasiye, servis ücreti), tercüman ihtiyacı, evde derse yardım edemiyorum, küçük kardeş bakımı, sağlık, diğer.
  - **Görüşme tercihi:** zaman (okul saati / hafta içi akşam / hafta sonu), biçim (yüz yüze / telefon / görüntülü), tercüman gerekli mi.
  - **İsteğe bağlı kısa not** (en fazla 280 karakter).
- Rehber okulun açtığı görüşme saatlerinden (akşam ve telefon dahil) velinin tercihine uyanı önerir, veli tek dokunuşla onaylar.
- Engel kodları **yapılandırılmış girdi** olarak plan istemine ve okul dışı kaynak eşlemesine girer (ör. "maddi" → kırtasiye yardımı, servis desteği). Velinin serbest notu LLM'e otomatik gitmez; rehber isterse "Türkçeye çevir" der (LLM geçidi, ad maskeleme, `uretici` rozeti, "makine çevirisi" etiketi).
- **Güvenlik:** Kırmızı bayrak kural listesi velinin Türkçe notuna ve rehberin istediği Türkçe çeviriye de uygulanır (ör. aile içi şiddet ifadesi). Eşleşmede o vakada LLM kapanır ve rehbere acil düşer.
- **Gizlilik:** Engeller velinin kişisel verisidir; yalnızca rehber görür. Yönetici yalnızca en az 5 kişilik toplu sayıları görür (müdahale adaleti, 9.2).

### 4.5 Üçgenleme: model, ölçek ve insan gözlemi (M21)
**Neden:** Bir kararı yalnızca "model dedi, rehber onayladı" ikilisine bırakmak, ikisinin de aynı yöne yanılmasına açık. Üçüncü, bağımsız ve bilimsel geçerliği gösterilmiş bir kaynak kararı dengeler.

**Üç kaynak:**
1. **Model sinyali** (7. bölüm): devam, not, disiplin.
2. **Geçerli ölçek** (dönemde bir, gönüllü, öğrenci doldurur): Türkçe uyarlaması yapılmış, geçerlik ve güvenirliği yayımlanmış iki ölçek adayı:
   - **Okula aidiyet duygusu:** Goodenow'un ölçeği [K57]; lise öğrencileri için Türkçe uyarlaması var [K58].
   - **Okula bağlılık (psikolojik ve bilişsel):** Appleton ve arkadaşlarının tanımına dayanan ölçeğin 6-12. sınıflar için Türkçe uyarlaması; 2.043 öğrenciyle doğrulayıcı faktör analizi [K61].
   - Puanlama **kural tabanlı** (ölçeğin kendi anahtarıyla), LLM yok.
   - **Zorbalık mağduriyeti:** kısa bir mağduriyet ölçeği (4.6, madde 3).
   - **Referans aralığı:** Okul PISA maddelerini kullanırsa Türkiye'nin ulusal temsilî PISA 2022 dağılımına göre yüzdelik (14.1; en güçlü seçenek); değilse uyarlama çalışmasının yayımlanmış ortalama ve standart sapmasına göre z-puanı; o da yoksa okulun kendi dağılımına göre yüzdelik dilim ("okul dağılımının alt %10'u"). Hangisinin kullanıldığı ekranda yazar. Aralık bir etiket değil, bir bağlamdır; "teşhis" kelimesi kullanılmaz.
3. **Öğretmen gözlemi:** Öğretmenin "rehbere danış" derken seçtiği yapılandırılmış gözlem (derse katılım düştü, arkadaşlarından uzaklaştı, yorgun görünüyor...).

**Neden ölçek modele girdi değil?** Girdi olursa bağımsız bir kontrol olmaktan çıkar; model zaten onu "biliyor" olur. Ayrı tutulunca üç kaynağın uyumu bilgi taşır.

**Rehber ekranı (uyum matrisi):**
| Durum | Ekranda | Rehbere öneri |
|---|---|---|
| Üçü aynı yönde | "Üç kaynak uyumlu" | Öncelik yüksek |
| Model yüksek, ölçek ve gözlem normal | "Kaynaklar çelişiyor" | Önce veriyi kontrol et (ör. özürlü devamsızlık yanlış kodlanmış olabilir), öğrenciyle kısa görüşme |
| Model düşük, ölçek düşük (aidiyet alt dilimde) | "Model görmüyor olabilir" | Kör nokta adayı (M13); notları iyi ama yalnızlaşan öğrenci |
| Ölçek doldurulmamış | "Ölçek verisi yok" | Eksik veri risk sayılmaz |

**Sınırlar (açıkça yazılır):**
- Ölçeklerin Türkçe uyarlaması Türkçe okuma yeterliliğini varsayar. Türkçesi sınırlı öğrencide geçerlik belirsiz; ekranda bu not çıkar ve ölçek puanının gruplara göre dağılımı adalet panelinde izlenir.
- Öz bildirim yanıltılabilir; her yanıt setinin kalite durumu ölçülür ve düşük kaliteli veri karardaki ağırlığını kaybeder (4.7).
- Ölçek maddeleri yazarların kullanım iznine tabi. İzin alınana kadar altyapı (puanlama motoru, referans aralığı, sürümleme) hazırdır; demoda puanlar sentetik veriden gelir.
- **Kullanılmayanlar ve nedeni:** Zekâ testleri ve klinik tarama araçları (ADR-024). Yüz, ses veya kamera ile duygu çıkarımı (AB YZ Yasası eğitim kurumlarında bunu yasaklıyor [K60]).

### 4.6 Okul güvenliği ve erken destek (M23)
**Bağlam:** Nisan 2026'da Kahramanmaraş'ta bir ortaokulda bir öğrencinin evden aldığı silahlarla düzenlediği saldırıda öğrenciler ve bir öğretmen hayatını kaybetti; kaynaklar can kaybını en az 9 olarak veriyor, kesin sayı kaynaklar arasında farklı [K74]. MEB 2026-2027 iş ve işlemler genelgesinde "güvenli okul iklimi" başlığı açıldı ve bakanlıklar arası bir okul güvenliği protokolü imzalandığı bildirildi [K75]. Okul şiddeti okul terki sorunundan ayrı değil:
- Okulunda silahlı saldırı yaşanan öğrencilerde sonraki iki yılda kronik devamsızlık ve sınıf tekrarı arttı, lise mezuniyeti ve üniversiteye devam azaldı (Teksas, 33 okul) [K65]. Bir başka çalışmada saldırıdan sonra 9. sınıf kaydı ve test puanları düştü [K66].
- Zorbalık devamsızlığın bilinen risk alanlarından [K69]. PISA 2022 Türkiye verisinde zorbalığa maruz kalma ile devamsızlık arasında anlamlı ilişki raporlandı [K70]; Türkiye'de zorbalık davranışlarından en az birine uğradığını söyleyen öğrenci oranı %27, OECD ortalaması %20 olarak aktarılıyor [K71].
- ABD Gizli Servisi'nin 41 okul saldırısını inceleyen raporu (2008-2017) [K64]: saldırganın **bir profili yok**; saldırganların %80'i sınıf arkadaşlarınca zorbalığa uğramıştı (p. 40); ateşli silah kullananların %76'sı silahı ebeveyninin veya yakın bir akrabasının evinden aldı ve bu vakaların yarısında silah kolay erişilebilir ya da anlamlı biçimde kilitli değildi (p. 29); saldırganların hepsi önceden endişe verici davranış göstermişti ve %77'si hedefini tehdit etmiş ya da niyetini paylaşmıştı (p. 50-51). Rapor, birçok vakada birinin bunu görüp bildirmediğini yazıyor.

**Tasarım ilkesi: tahmin değil davranış; etiket değil destek.**
- **Şiddet tahmin modeli yok.** Gizli Servis'in bulgusu açık: profil yok. Matematik de aynı şeyi söylüyor: çok nadir bir olayı tahmin etmeye çalışan bir model, %99 özgüllükle bile 200 öğrencilik bir okulda her taramada yaklaşık 2 masum çocuğu işaretler, oysa o okulda yıllarca gerçek bir vaka olmayabilir. İşaretlenen çocuk "potansiyel saldırgan" muamelesi görür; bu hem haksızlık hem de yabancılaştırarak riski artırabilir.
- **Bunun yerine üç şey kanıta dayanıyor:** (1) endişe verici davranışın görülüp bildirilmesi, (2) bildirimin çok disiplinli bir ekip tarafından yapılandırılmış biçimde değerlendirilmesi (davranışsal tehdit değerlendirmesi), (3) zorbalığın ve evdeki silaha erişimin azaltılması.

**Bileşenler:**
1. **Endişe bildirimi:** Öğrenci (isterse adsız), öğretmen ve veli yapılandırılmış bir formla bildirir: tehdit içeren söz veya yazı; okula silah veya kesici alet getirildiği bilgisi; süreklileşmiş zorbalık (bildiren kendisi veya bir arkadaşı); kendine zarar işareti; diğer. Bildirim rehber ve müdüre gider. **Kural tabanlı, LLM yok;** kırmızı bayrak protokolüyle (8.4) aynı yol: tehdit ve silah kategorileri acil vaka açar ve ekrana 112/155 hatırlatması çıkar. Adsız bildirim kötüye kullanılabilir; bu yüzden adı geçen öğrenci için hiçbir şey otomatik değişmez, kaydı yalnızca ekip görür ve doğrular.
2. **Davranışsal tehdit değerlendirme kaydı:** Ekip (müdür, rehber, öğrencinin öğretmeni; gerekirse kolluk ve sağlık) yapılandırılmış bir kontrol listesiyle çalışır: bilgi topla, öğrenciyle ve gerekirse veliyle görüş, "geçici mi, ciddi mi?" kararını ekip verir, destek planı yaz, takip tarihi koy. Yazılım yalnızca adımları ve zamanı tutar, hatırlatır; karar insanındır. Bu yaklaşımın ceza odaklı değil destek odaklı olduğu ölçülmüş: Virginia yönergeleriyle yapılan randomize çalışmada uzun süreli uzaklaştırma olasılığı belirgin biçimde düşük çıktı (OR 0,35); sonraki sürümde uzaklaştırma (OR 0,59) ve kolluk işlemi (OR 0,47) daha azdı [K67]. Sınır: bu çalışmaların çoğu yöntemi geliştiren ekipten; protokol ABD'ye ait ve Türkiye'de MEB, kolluk ve hukuk çerçevesine göre uyarlanması gerekir. KÖPRÜ protokolün adını veya kılavuz metnini kopyalamaz; Gizli Servis'in kamuya açık ilkelerine dayanan genel adımları kullanır.
3. **Zorbalık mağduriyetinin ölçülmesi:** Dönem anketine kısa bir mağduriyet ölçeği eklenir (4.5'teki üçgenlemenin parçası). Aday: PISA'nın zorbalık maddeleri (kısa; Türkçe çevirisi var; ulusal referans dağılımı PISA'dan alınabilir, 14.1) veya Türkçe geçerliği yapılmış Akran Zorbalığı Belirleme Ölçeği Ergen Formu'nun mağdur boyutu [K76]. Süreklileşmiş mağduriyet rehbere "görüşme öner" olarak düşer ve çok kaynaklı zorbalık görünümüne girer (4.8); tehdit kaydı değil, destek kaydıdır. Saldırganların büyük çoğunluğunun zorbalığa uğramış olması [K64], mağduru desteklemenin hem devamsızlığı hem şiddeti önlemenin ortak noktası olduğunu gösteriyor.
4. **Bütün velilere aynı güvenli saklama bilgisi:** Dönem başında **her veliye** aynı kısa kart gider: ilaçlar, kesici aletler ve evde ruhsatlı silah varsa kilitli, boş ve mermisi ayrı yerde saklanması. Silahın boş ve kilitli, mermisinin ayrı saklanması, çocuk ve gençlerin ateşli silahla yaralanma riskindeki belirgin düşüşle ilişkili bulundu [K68]. Mesaj **herkese** gittiği için hiçbir aileyi işaretlemez. Tehdit değerlendirmesi açılan vakada rehber bu konuyu veliyle yüz yüze konuşur.
5. **Damgasız destek:** Öğrenciye görünen yalnızca olağan bir rehberlik görüşmesidir. "Tehdit", "risk" veya "şüpheli" etiketi öğrencide, velide ve sınıf öğretmeninde yoktur. Değerlendirme kaydı ayrı tabloda, şifreli, yalnızca ekibin erişimine açık ve denetim loguna yazılı; saklama süresi sonunda silinir.

**Bilerek yapılmayanlar (ADR-027):** Öğrencinin mesajlarının, sosyal medyasının veya kamera görüntüsünün taranması; kişilik veya profil skoru; "potansiyel saldırgan" listesi; bu kayıtların hiçbir LLM katmanına gönderilmesi. "Çocuk fark etmeden destek" ilkesi **etiketin** gizlenmesi demektir, **izlemenin** gizlenmesi değil: gizli izleme hem KVKK ve çocuk hakları açısından savunulamaz hem de Gizli Servis bulgusuna göre işe yaramaz.

**Gerçek alan sınırı:** Bu modül MEB'in okul güvenliği mevzuatı, kolluk iş birliği ve okulun mevcut kriz ekibiyle birlikte çalışmalıdır; hukukçu ve psikolojik danışman desteği olmadan sahaya çıkmaz.

### 4.7 Yanıt kalitesi: tutarsız ve güvenilmez yanıtın tespiti (M25)
**Sorun:** Öz bildirime dayanan her ölçek yanıltılabilir: öğrenci dikkatsiz doldurabilir, hepsine aynı cevabı verebilir, şaka yapabilir veya bir durumu olduğundan farklı gösterebilir. Araştırmalar bu tür yanıtların gözden kaçırılınca değişkenler arasındaki ilişkileri bozabildiğini gösteriyor [K77][K78]. Zorbalık öz bildirimleri taranınca ergen örneklerinde ortalamalar, yaygınlık oranları ve zorbalık-uyum ilişkileri değişti; yazarlar tarama yapılmasını öneriyor [K80]. Bu yüzden ölçek katmanı (4.5) tek başına bırakılmaz; her yanıt setinin bir **kalite durumu** vardır.

**İlke:** Sistem "öğrenci yalan söyledi" demez ve kalite işareti hiçbir yaptırıma yol açmaz. Düşük kalite yalnızca **o verinin karardaki ağırlığını** düşürür ve rehbere kısa bir görüşme önerir.

**1. Önleme (anket tasarımında):**
- Kısa ölçek, ekranda tek madde, sakin ve açık gizlilik metni (4.2): kimin göreceğini bilen öğrenci daha dürüst cevap verir.
- Ters yönlü maddeler dengeli dağıtılır (düz çizgi yanıtı fark edilsin diye).
- Bir **yönerge maddesi** ("Bu soruda 'Katılıyorum'u işaretle") ve bir **dürüstlük maddesi** ("Bu ankete içtenlikle cevap verdim"). Bu tür doğrulama maddeleri okul zorbalık anketlerinde kullanılıyor [K80].

**2. Tespit (kural tabanlı, LLM yok; `app/services/olcek/kalite.py`):**
| Gösterge | Neyi yakalar | Not |
|---|---|---|
| Yönerge maddesine yanlış cevap | Dikkatsizlik | En doğrudan gösterge [K77] |
| Dürüstlük maddesinde "hayır" | Öğrencinin kendi beyanı | Yanıt geçersiz sayılır |
| Düz çizgi (ardışık aynı cevap, ters maddeler dahil) | Okumadan doldurma | Ters maddeli ölçekte anlamlı [K78] |
| Ters madde tutarsızlığı (eş ve zıt anlamlı madde çiftleri) | Rastgele cevap | Tutarlılık indeksi [K77][K78] |
| Madde başına süre (çok hızlı) | Okumadan geçme | Eşik sabit değil: PISA 2022'de anket dili ve doğduğu ülke yanıt süresini etkiliyor [K83]. Eşik dil grubuna göre, PISA zamanlama verisinden ve okulun kendi dağılımından ayarlanır |
| Kişi-uyum / çok değişkenli aykırılık (Mahalanobis) | Örüntüsü örneklemle uyuşmayan rastgele yanıt | Okulda en az 50 yanıt varsa çalışır [K78] |
| Zaman içi tutarlılık | Check-in aidiyet puanı ile dönem anketi aidiyet puanı çok farklı | "Tutarsız" demez, "farklı kaynaklar farklı söylüyor" der |

**Sonuç üç durumdan biridir:** **güvenilir** (ağırlık tam), **şüpheli** (üçgenlemede ağırlık düşer; rehber ekranında "Bu dönemin ölçek verisi dikkatle yorumlanmalı; kısa bir görüşme önerilir"), **geçersiz** (yok sayılır; öğrenciye suçlamayan bir yeniden doldurma daveti gider). Öğrenci, veli ve öğretmen kalite durumunu görmez.

**3. Doğruluk oranı nasıl ölçülür (gerçek sayı):**
- **Tespit edicinin doğruluğu:** Sentetik yanıtlara bilinen oranda dikkatsiz, rastgele, düz çizgi ve "abartılı" yanıtlayıcı eklenir; tespit edicinin duyarlılığı, özgüllüğü ve yanlış alarm oranı bootstrap güven aralığıyla raporlanır. Hedef eşik: geçerli yanıtlarda yanlış alarm ≤ %5.
- **Gerçek veride etkisi:** PISA 2022 Türkiye verisinde düz çizgi ve zamanlama göstergeleriyle şüpheli yanıt oranı hesaplanır ve 14.1'deki ilişkiler taramadan önce ve sonra karşılaştırılır (14.3). Bu, ABD'deki tarama bulgusunun [K80] Türkiye verisinde sınanmasıdır.
- **Ölçek güvenirliği:** Her dönem okulun yanıtlarında Cronbach alfa ve McDonald omega, madde-toplam korelasyonları; alfa 0,70'in altına düşerse rehber ekranında uyarı.
- **Adalet:** "Şüpheli" işaretinin gruplara göre oranı adalet panelinde izlenir. Türkçesi sınırlı öğrenciler daha yavaş okuduğu için hız eşiği yanlılık üretebilir; işaret oranı bu grupta belirgin yüksekse tespit edicinin kendisi yanlı sayılır ve eşik düzeltilir.

**4. Türkçesi sınırlı öğrenci:** Ölçek maddeleri onaylı bir çevirisi varsa öğrencinin dilinde gösterilebilir (PISA anket maddelerinin resmî çevirileri; kullanım koşulu `10` A2.9). Onaylı çeviri yoksa madde Türkçe kalır ve sonuç "dil yeterliliği nedeniyle sınırlı geçerlik" notuyla gösterilir. Maddeler LLM ile çevrilmez: çeviri ölçeğin geçerliğini bozar.

### 4.8 Zorbalık: çok kaynaklı doğrulama ve etkinin ölçülmesi (M26)
**Neden ayrı bir bölüm:** Zorbalık hem devamsızlığın [K69][K70] hem okul şiddetinin [K64] ortak noktası. Ama tek bir öz bildirim yeterli değil: rehber görüşmesiyle takip edilen 43 ortaokul öğrencisinin öz bildiriminin 24'ü (%56) doğrulandı [K79]. Doğrulanmayanların hepsi yalan değildir: öğrenci arkadaş kavgasını zorbalık sanmış olabilir ya da zorbalığı görüşmede anlatmak istemeyebilir.

**Kaynaklar (her biri ayrı kaydedilir, hiçbiri tek başına karar vermez):**
1. **Öğrencinin öz bildirimi:** dönem anketindeki mağduriyet ölçeği (4.6 madde 3), kalite denetiminden geçmiş (4.7).
2. **Endişe bildirimi:** öğrencinin kendisi, bir arkadaşı (adsız olabilir), veli veya öğretmen (4.6).
3. **Öğretmen gözlemi:** yapılandırılmış kodlar (ör. "dışlandığını gözlemledim").
4. **Davranış verisi:** belirli gün veya derslerde yoğunlaşan devamsızlık; yapısal sinyal (9.3) belirli bir yer ve zamanda (ör. bir servis güzergâhı, teneffüs sonrası ders) yoğunlaşmayı gösterebilir.
5. **Rehber görüşmesi (doğrulama adımı):** Rehber standart tanımla (tekrarlayan, kasıtlı, güç dengesizliği içeren davranış [K64]) görüşür ve sonucu kaydeder: **doğrulandı / tanım dışı (çatışma) / doğrulanamadı / görüşme yapılmadı**.

**Zorbalık olayı kaydı:** tür (fiziksel, sözel, dışlama, söylenti, siber, eşyaya zarar), yer ve zaman dilimi, tekrar edip etmediği, kaynakları. Kişi adı içermeyen toplu özetler yöneticinin "sıcak nokta" görünümüne gider (k ≥ 5).

**Tutarsızlık nasıl gösterilir:** Rehber ekranında kaynaklar yan yana: "Öz bildirim yüksek, öğretmen gözlemi yok, devamsızlık pazartesi yoğunlaşıyor." Sistem kimin haklı olduğuna karar vermez; hangi kaynağın ne söylediğini ve verinin kalitesini gösterir. Öğretmen gözleminin olmaması zorbalığın olmadığı anlamına gelmez; bu not ekranda yazılıdır.

**Etkinin ölçülmesi:**
- **Ulusal düzey (gerçek veri):** PISA 2022 Türkiye'de zorbalığa uğrama ile okul kaçırma ilişkisi (14.1, soru 1), tarama öncesi ve sonrası (14.3).
- **Okul düzeyi (pilot ölçüm planı):** doğrulanmış mağduriyet vakalarında destek sonrası 4 ve 8 haftalık devam değişimi; aynı dönemde destek alamayan benzer vakalarla karşılaştırma. Hackathonda sonuç değil, ölçüm planı olarak sunulur.
- **Ölçümün kendi doğruluğu:** öz bildirimlerin rehber görüşmesiyle doğrulanma oranı izlenir ve literatürdeki oranla [K79] karşılaştırılır. Oran çok düşükse anket maddesi veya tanım metni gözden geçirilir.

**Bilerek yapılmayanlar:** Akran adlandırma ("sınıfında kim zorbalık yapıyor?") anketi kullanılmaz; öğrencileri birbirini işaretlemeye yönlendirir ve damgalar. Zorbalık yapan öğrenci hakkındaki kayıt da yalnızca rehberde durur ve destek planına bağlanır; ceza kararı okulun disiplin sürecindedir, KÖPRÜ'de değil.

## 5. Veri modeli (ilk sürüm)
```
okul(id, ad, il, ilce, tur, rehber_haftalik_kapasite)     -- multi-tenant anahtarı; kapasite varsayılan 8
kullanici(id, okul_id, rol, ad, dil, sifre_hash)          -- veli için sifre_hash boş (4.3)
ogrenci(id, okul_id, okul_no, takma_ad, sinif, servis_guzergahi, cinsiyet, ses_grubu, gocmen_gecmisi,
        veli_iletisim_tercihi)    -- servis_guzergahi isteğe bağlı; yapısal sinyal için (9.3)    -- cinsiyet/ses/göç yalnızca adalet analizi için; tercih: normal | once_rehber
veli_ogrenci(veli_id, ogrenci_id)
haftalik_ozellik(ogrenci_id, hafta, ozursuz_devamsizlik_gun, ozurlu_devamsizlik_gun,
                 turkce_notu, matematik_notu, diger_not_ortalamasi, ders_basarisizlik_sayisi,
                 disiplin_olay, checkin_dolduruldu, checkin_ruh_hali, checkin_aidiyet,
                 checkin_yardim_tercihi, ice_aktarim_id)
     -- özürlü devamsızlığın sebebi (rapor, hastalık) sisteme alınmaz, yalnızca gün sayısı
devamsizlik_kaydi(ogrenci_id, tarih, tur, ice_aktarim_id)   -- tur: ozurlu | ozursuz; haftalık özellikler buradan türetilir; gün örüntüsü (9.3) için
risk_skoru(id, ogrenci_id, hafta, olasilik, seviye, kademe, faktorler_json, model_surumu)
     -- olasilik hiçbir ekranda gösterilmez; kademe: acil | rehber | ogretmen_takibi | izleme | bekleyen
vaka(id, ogrenci_id, acan_id, rehber_id, durum, kademe, llm_kapali, ogretmen_gozlemi, olusturma)
     -- durum: acik/planlandi/izleniyor/kapandi; acil vakada llm_kapali=true
kademe_degisikligi(id, vaka_id, eski, yeni, degistiren_id, gerekce, zaman)
ogretmen_onerisi(id, ogrenci_id, ogretmen_id, sablon_kodu, gozlem_metni, durum, zaman)
     -- durum: yeni | yapildi | rehbere_danisildi; 2 hafta içinde iyileşme yoksa rehbere yükselir
mudahale_plani(id, vaka_id, taslak_json, onayli_json, uretici, onaylayan_id)
     -- uretici: claude | yerel | onbellek | sablon (rehbere rozet olarak gösterilir)
mesaj(id, vaka_id, veli_id, dil, dil_durumu, taslak, geri_ceviri_tr, onayli_metin, uretici,
      durum, acilma_zamani, yanit, ogrenciyle_gorusuldu, gorusme_gerekcesi)
     -- dil: ISO 639 kodu (serbest); geri_ceviri_tr: rehberin okuyabilmesi için Türkçe karşılık
veli_baglantisi(id, veli_id, ogrenci_id, token_hash, kod_hash, son_kullanma, kullanildi, yanlis_deneme)
veli_engeli(id, veli_id, ogrenci_id, engel_kodlari, not_sifreli, dil, zaman, durum)   -- 4.4; not uygulama düzeyinde şifreli
gorusme(id, vaka_id, veli_id, tercih_zaman, tercih_bicim, tercuman_gerekli, onerilen_slot, durum, gerceklesti)
okul_gorusme_saati(id, okul_id, rehber_id, baslangic, bitis, bicim)   -- akşam ve telefon saatleri dahil
olcek(id, ad, surum, kaynak_kodu, madde_sayisi, alt_boyutlar_json, referans_json, referans_turu, izin_durumu)
     -- referans_turu: pisa_turkiye | yayimlanmis_norm | okul_dagilimi
olcek_yaniti(id, ogrenci_id, olcek_id, donem, alt_puanlar_json, tamamlandi, zaman,
             madde_sureleri_json, kalite_durumu, kalite_gostergeleri_json, dil)   -- kalite_durumu: guvenilir | supheli | gecersiz (4.7)
zorbalik_olayi(id, okul_id, magdur_id_nullable, tur, yer, zaman_dilimi, tekrar, kaynaklar_json, durum)
zorbalik_dogrulama(id, ogrenci_id, rehber_id, sonuc, gorusme_zamani, not_sifreli)   -- sonuc: dogrulandi | tanim_disi | dogrulanamadi | yapilmadi
ogretmen_gozlemi(id, ogrenci_id, ogretmen_id, gozlem_kodlari, zaman)   -- yapılandırılmış; serbest metin yok
yapisal_sinyal(id, okul_id, gruplama, grup_degeri, gosterge, etkilenen, grup_buyuklugu, p_duzeltilmis,
               durum, ele_alan_id, ele_alma_notu)   -- gruplama: sinif | ders | servis_guzergahi | gun
     -- token ve kod yalnızca özet (hash) olarak saklanır
mudahale_katalogu(id, okul_id, tur, kapsam, ad, aciklama, kosul, kanit_notu)
     -- kapsam: okul_ici (DYK, mentor, rehber görüşmesi) | okul_disi (belediye etüt merkezi, burs, servis, kırtasiye yardımı)
guvenlik_isareti(id, ogrenci_id, kaynak, kural_kodu, zaman, durum, ele_alan_id, ele_alma_notu)
     -- kırmızı bayrak kaydı; içerik LLM'e hiç gitmez, yalnızca rehber ve yetkili yönetici görür
endise_bildirimi(id, okul_id, bildiren_rol, bildiren_id_nullable, adsiz, kategori, hakkinda_ogrenci_id_nullable,
                 aciklama_sifreli, zaman, durum, ele_alan_id)   -- 4.6; kural tabanlı; LLM'e hiç gitmez
tehdit_degerlendirme(id, bildirim_id, ogrenci_id, ekip_json, adimlar_json, siniflama, destek_plani_sifreli,
                     takip_tarihi, durum, kapanis_zamani)   -- siniflama: gecici | ciddi (ekip kararı); yalnızca ekip görür
veli_bilgilendirme(id, okul_id, tur, dil, gonderim_zamani, acilan)   -- tur: guvenli_saklama | ...; herkese aynı
ice_aktarim(id, okul_id, yukleyen_id, dosya_adi, dosya_ozeti, satir, hatali_satir, durum, zaman)
     -- durum: onizleme | onaylandi | geri_alindi; geri alma bu kimlikli bütün satırları siler
model_surumu(id, ad, egitim_zamani, ozellikler_json, metrikler_json, model_karti_yolu, etkin)
denetim_logu(id, kullanici_id, eylem, hedef_tur, hedef_id, zaman, onceki_ozet, ozet)
     -- ozet = SHA-256(onceki_ozet + kayıt); zincir kurcalamayı görünür kılar (10.4)
```

## 6. API sözleşmesi (MVP)
| Metot ve yol | Rol | Açıklama |
|---|---|---|
| `POST /auth/giris`, `GET /auth/ben` | personel | JWT üretir; demo için tohumlanmış kullanıcılar ve rol değiştirici |
| `POST /yonetici/ice-aktar` | yönetici | CSV/XLSX yükler; sütun eşleme önerisi, hatalı satır raporu ve önizleme döner. Hiçbir şey henüz yazılmaz |
| `POST /yonetici/ice-aktar/{id}/onayla`, `DELETE /yonetici/ice-aktar/{id}` | yönetici | Önizlemeyi kaydeder ve yeniden skorlar / o içe aktarmayı tümüyle geri alır |
| `GET /ogretmen/destek-onerileri` | öğretmen | Kendi sınıfı için skorsuz kartlar: gözlem + şablon öneri. **Yanıtta olasılık, seviye, kademe veya check-in alanı yok** |
| `POST /ogretmen/oneriler/{id}/durum` | öğretmen | "yapıldı" veya "rehbere danışıldı" |
| `POST /vakalar` | öğretmen | Rehbere danışma (gözlem notuyla) |
| `GET /rehber/triyaj` | rehber | Acil vakalar (kota dışı) + haftalık kapasite kadar rehber vakası + bekleyenler |
| `PUT /vakalar/{id}/kademe` | rehber | Kademeyi elle değiştirir; gerekçe zorunlu, loglanır |
| `GET /rehber/vakalar` | rehber | Vaka listesi |
| `POST /vakalar/{id}/plan-taslagi` | rehber | LLM veya şablonla plan üretir (streaming destekli). Acil vakada 409 |
| `PUT /planlar/{id}` | rehber | Düzenler ve onaylar |
| `POST /vakalar/{id}/veli-mesaji?dil=tr` | rehber | Veli mesajı taslağı. `dil` velinin seçtiği herhangi bir dil (ISO 639; 8.3); Türkçe dışında yanıt Türkçe geri çeviriyi de içerir. İstemde check-in verisi yok (4.2). Acil vakada 409 |
| `POST /mesajlar/{id}/onay` | rehber | İnsan onayı. Öğrenci "önce rehber" tercihini seçtiyse `ogrenciyle_gorusuldu` ve gerekçe zorunlu |
| `POST /rehber/veli-baglantisi` | rehber | Veli için tek kullanımlık bağlantı ve kod üretir (demoda QR) |
| `POST /veli/giris` | veli (oturumsuz) | Bağlantı jetonu + 6 haneli kod → kısa ömürlü veli oturumu. 5 yanlış denemede bağlantı kilitlenir |
| `GET /veli/cocugum`, `GET /veli/mesajlar` | veli | Sade durum ve onaylanmış mesajlar (velinin dilinde, hazır yanıt düğmeleriyle) |
| `POST /mesajlar/{id}/yanit` | veli | Hazır yanıt veya serbest metin |
| `POST /veli/engel`, `POST /veli/gorusme-tercihi` | veli | Engel kodları, isteğe bağlı kısa not, görüşme zamanı/biçimi/tercüman (4.4). Not kırmızı bayrak denetiminden geçer |
| `GET /rehber/gorusmeler`, `PUT /gorusmeler/{id}` | rehber | Velinin tercihine uyan saat önerisi, onay ve "gerçekleşti" kaydı |
| `GET /rehber/aile-engelleri` | rehber | Vakalardaki engeller ve eşleşen okul dışı kaynaklar |
| `GET /ogrenci/olcekler`, `POST /ogrenci/olcekler/{id}` | öğrenci | Dönem anketi; gönüllü; görünürlük sınırı metniyle (4.2, 4.5) |
| `GET /rehber/ogrenciler/{id}/ucgen` | rehber | Model düzeyi, ölçek alt puanları ve referans aralığı, öğretmen gözlemi; uyum durumu |
| `GET /yonetici/adalet/mudahale` | yönetici | Gruba göre müdahale hunisi, adım dönüşüm oranları, ulaşma süresi, en büyük kayıp adımı ve o gruptaki en sık engel (k ≥ 5) |
| `GET /yonetici/yapisal-sinyaller`, `POST /yapisal-sinyaller/{id}/ele-al` | yönetici (öğretmen kendi sınıfı için okur) | Birlikte kötüleşen gruplar; ele alma notu |
| `GET /yonetici/denetim/dogrula` | yönetici | Denetim logu hash zincirinin bütünlüğünü doğrular |
| `POST /endise-bildirimi` | öğrenci, öğretmen, veli | Yapılandırılmış endişe bildirimi; öğrenci için adsız seçeneği. Sunucu kural tabanlı aciliyet denetimini çalıştırır (4.6) |
| `GET /ekip/bildirimler`, `POST /ekip/degerlendirmeler`, `PUT /ekip/degerlendirmeler/{id}` | rehber, müdür | Değerlendirme ekibinin kuyruğu ve kontrol listesi kaydı; LLM uç noktaları bu vakalarda 409 |
| `POST /yonetici/veli-bilgilendirme` | yönetici | Bütün velilere aynı bilgilendirme kartını (ör. güvenli saklama) doğrulanmış dillerde gönderir |
| `GET /rehber/ogrenciler/{id}/zorbalik` | rehber | Zorbalık kaynaklarının yan yana görünümü ve veri kalitesi (4.8) |
| `POST /rehber/zorbalik-dogrulama` | rehber | Görüşme sonucu: doğrulandı / tanım dışı / doğrulanamadı |
| `GET /yonetici/zorbalik-sicak-noktalar` | yönetici | Yer ve zaman dilimine göre toplu olay sayıları (k ≥ 5, ad yok) |
| `GET /yonetici/kalite-raporu` | yönetici | 14. bölümdeki kalite ve kararlılık sonuçları (güven aralıklarıyla) |
| `POST /ogrenci/checkin` | öğrenci | Gönüllü check-in: ruh hali, aidiyet, yardım tercihi, isteğe bağlı not, "önce yalnızca rehber" tercihi. Sunucu önce kırmızı bayrak denetimini çalıştırır |
| `GET /rehber/acil` | rehber | Kırmızı bayraklı vakalar |
| `POST /guvenlik-isaretleri/{id}/ele-al` | rehber | Rehber işareti ele aldığını ve hangi adımı attığını kaydeder |
| `GET /yonetici/adalet` | yönetici | Grup bazında duyarlılık, YPO, YNO, ABROCA; yanlılık kaynağı teşhisi; etkin ve aday model sürümünün karşılaştırması |
| `GET /yonetici/adalet/ne-olur?esik=` | yönetici | Salt okunur simülasyon: tek ortak eşik değişirse grupların YPO ve YNO'su nasıl değişirdi. Hiçbir ayarı değiştirmez |
| `GET /yonetici/kor-nokta` | yönetici, rehber | Kaçırılanlar (sentetik veride gerçek etiketle) ve 3 haftadır check-in doldurmayan "sessiz öğrenciler" |
| `GET /yonetici/kapasite` | yönetici | Rehber kapasitesi, bekleyen vaka sayısı, kapasite açığının haftalık seyri |
| `GET /yonetici/huni` | yönetici | Kademelendirilen → vaka → plan → veli yanıtı → iyileşme |
| `GET /sistem/durum` | yönetici, rehber | Etkin LLM katmanı ve son hata |
| `POST /admin/skorla` | yönetici (demo) | Toplu skorlama ve triyajı tetikler |

Frontend için tipli istemci FastAPI'nin OpenAPI şemasından `openapi-typescript` ile üretilir. Böylece iki dil arasındaki sözleşme kayması derleme zamanında yakalanır.

## 7. Risk modeli
- **Özellikler (ABC + gönüllü sinyal):**
  - **Özürsüz** devamsızlık günü (son 4 hafta) ve eğilimi. **Özürlü** devamsızlık ayrı tutulur (7.2).
  - Ders bazlı notlar: Türkçe, matematik ve diğer derslerin ortalaması; başarısız ders sayısı ve değişimi. Türkçe notunun ayrı tutulmasının sebebi 9. bölümdeki yanlılık teşhisi.
  - Disiplin olay sayısı.
  - Check-in'deki ruh hali ve aidiyet puanı (1-5), **yalnızca dolduran öğrencide**. Doldurmamak modele girdi değildir.
  - Eşikler literatürle uyumlu: öğretim süresinin %10'u kaçırılmış, ≥2 disiplin olayı, herhangi bir dersten kalma [K14].
- **Model: L2 düzenlemeli lojistik regresyon** (scikit-learn), olasılıklar kalibre edilmiş.
  - Bireysel açıklama "katsayı × standartlaştırılmış değer" katkılarından üretiliyor; ilk 3 faktör yalnızca rehbere gösteriliyor (4.1).
  - **Neden gradient boosting değil?** Çocuk hakkında verilen bir kararda rehberin "neden" sorusuna doğrudan, kayıpsız bir cevap verebilmesi doğruluktaki küçük farktan daha değerli. Bu ayrıca 9. bölümdeki yanlılık teşhisini mümkün kılıyor: katkılar doğrudan okunabiliyor. 2023 tarihli EUS kılavuzunun özetine göre MEB EUS da doğrusal regresyon kullanıyor [K41].
  - Gradient boosting ile karşılaştırma UCI #697 verisinde yapılıp sunumda "neyi kaybettik" sorusuna sayıyla cevap verilecek [K21].
- **Olasılık ekranda gösterilmez.** Rehber düzeyi ("düşük / izlenmeli / yüksek") ve kademeyi görür. Gerekçe 4.1'de.
- **Veri:**
  - **Sentetik üreteç** (`ai/sentetik.py`) ABC dağılımlarını ve korelasyonlarını parametrik olarak üretiyor ve aynı zamanda içe aktarma şablonuna uygun bir CSV yazıyor (200 öğrenci).
  - **Bilinçli ve belgelenmiş yanlılık mekanizması:** Göç geçmişli öğrencilerde Türkçe dersi notu düşük üretiliyor ama bu düşüklüğün terk riskiyle ilişkisi zayıf tutuluyor (Türkçe notu bu grupta kısmen dil yeterliliğini ölçüyor). Böylece model bu grupta fazla alarm üretiyor ve adalet paneli bunun **kaynağını** gösterebiliyor (9. bölüm).
  - Üretecin bütün varsayımları model kartında yazılı.
  - UCI #697 yalnızca hattı doğrulamak için kullanılıyor. Bu veri Portekiz'de yükseköğretime ait; Türkiye'deki lise öğrencisini temsil etmiyor ve bu açıkça yazılıyor [K21].
- **Değerlendirme metrikleri:** AUC, kalibrasyon eğrisi, eşikte duyarlılık/kesinlik ve **grup bazında** duyarlılık, yanlış pozitif oranı (YPO) ve yanlış negatif oranı (YNO).

### 7.1 Kapasite odaklı triyaj
**Sorun:** 400 öğrencili bir okulda model öğrencilerin %15'ini işaretlerse haftada 60 vaka çıkar. Taslaklar hazır gelse bile bir rehber haftada 60 plan onaylayıp 60 veliyle ilgilenemez; sistem ikinci haftada bırakılır. Sıralı liste yetmez; iş yükü rehberin kapasitesine göre kesilmeli.

| Kademe | Kime gider | Ne olur | Kota |
|---|---|---|---|
| **Acil** | Rehber | Kırmızı bayrak (8.4); aynı gün; YZ kapalı | Kota dışı |
| **Rehber vakası** | Rehber | Plan + veli adımı | Okulun haftalık rehber kapasitesi (varsayılan 8; okul ayarlar) |
| **Öğretmen takibi** | Sınıf öğretmeni | Skorsuz gözlem + şablon öneri (4.1). 2 hafta içinde iyileşme yoksa rehber vakasına yükselir | Yok |
| **Bekleyen** | Rehber listesinin altında, görünür | Kapasiteyi aşan yüksek düzeyli öğrenciler; geçici olarak öğretmen takibine de alınır | — |
| **İzleme** | Sistem | Haftalık yeniden skorlama | — |

- **Sıralama ölçütü (rehber vakası için):** risk düzeyi, son 3 haftadaki kötüleşme hızı, açık vakası olmaması ve öğretmen danışması. Grup bilgisi **kullanılmaz**.
- **Rehberin son sözü:** Rehber herhangi bir öğrenciyi kademeler arasında taşıyabilir; gerekçe zorunlu ve loglanır.
- **Kapasite açığı görünür olur:** Bekleyen sayısı yönetici panelinde haftalık seyriyle gösterilir. Bu, ek rehber ihtiyacını sayıyla gösteren bir veri; rehber normu tartışmasına doğrudan girdi [K24].

### 7.2 Özürlü ve özürsüz devamsızlık
- MEB'in sisteminde iki tür ayrı tutuluyor. Kronik hastalığı veya raporlu mazereti olan bir öğrencinin 6 günü ile özürsüz 6 gün aynı anlama gelmiyor.
- **Özürsüz devamsızlık** terk riski modelinin ana devam sinyali.
- **Özürlü devamsızlık terk riski modeline girmez.** Bunun yerine rehbere ayrı bir "telafi ihtiyacı" sinyali olarak gider (DYK, telafi planı). İki gerekçe: (1) hastalığı "terk riski" diye etiketlemek damgalayıcı; (2) sebebi sağlık verisidir (KVKK md. 6), bu yüzden sisteme yalnızca gün sayısı alınır, sebep alınmaz.
- **Yönetmelik sınırına yaklaşma uyarısı:** Ortaöğretim Kurumları Yönetmeliği'nin 2013 metnine göre özürsüz devamsızlığı 10 günü, toplamı 30 günü aşan öğrenci başarısız sayılıyor [K54]. Yönetmelik o tarihten sonra birkaç kez değişti ve kaynaklar arasında farklı rakamlar dolaşıyor. Bu yüzden sınırlar kodda sabit değil, ayar (`DEVAMSIZLIK_OZURSUZ_SINIR`, `DEVAMSIZLIK_TOPLAM_SINIR`); gerçek kullanımdan önce güncel Resmî Gazete metninden doğrulanacak. Sınıra yaklaşan öğrenci için rehbere ve sade dille veliye "kalan gün" bilgisi gider.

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
| **Doğrulanmış** | MVP'de Türkçe (kolay okunur), Arapça ve İngilizce | Şablonu var; metni okuyup kontrol edebilen biri var (Türkçe ve İngilizce ekip içinde; Arapça için gözden geçiren aranıyor). Claude yoksa yerel model de kullanılabilir |
| **Deneysel** | Veli profilinde seçilebilen **diğer bütün diller** (ISO 639 kodlarıyla). Demo için önerilen örnekler: Farsça/Dari, Peştuca, Rusça, Ukraynaca, Türkmence, Özbekçe, Azerice, Kurmancî [K50], Fransızca | Yalnızca 1. katman (Claude) üretir. "Deneysel" etiketi ve Türkçe geri çeviri zorunlu. Claude'a ulaşılamazsa veliye **kolay okunur Türkçe** taslak hazırlanır ve rehbere "Bu mesajın [dil] çevirisi şu an hazırlanamadı" uyarısı çıkar |
| **Kapalı** | Okulun kapattığı diller | Seçilemez |

- **Neden yerel model deneysel dillerde kullanılmıyor?** Az kaynaklı dillerde (Kurmancî, Türkmence, Peştuca gibi) küçük açık modellerin kalitesi ölçülmedi ve büyük olasılıkla düşük. Yanlış bir veli mesajı hiç mesaj olmamasından daha zararlı olabilir. Ölçülüp geçen dil, doğrulanmış düzeye alınabilir.
- **Bir dil nasıl "doğrulanmış" olur? (gelecek faz)** Topluluk doğrulaması: okuldaki çok dilli öğretmenler, Halk Eğitim Merkezi, göçmenlerle çalışan STK'lar veya çevirmen bir veli, o dilin şablonlarını ve 10 örnek mesajı kontrol eder. Bu, yayılma ve iş ortaklığı için de bir kanal.
- **Sağdan sola yazım:** Arapça, Farsça, Peştuca, Urduca ve Sorani Kürtçesi `dir="rtl"` ile gösterilir.
- **Arayüz Türkçe, dil yalnızca bir seçenek:** Bütün rollerin menü, başlık ve düğme metinleri Türkçe. Dil seçimi yalnızca **velinin aldığı mesajın** dilini belirler. Velinin gördüğü mesaj kartı (mesaj metni ve altındaki 2-3 hazır yanıt düğmesi) mesajın bir parçası sayılır ve velinin dilinde gelir; çünkü Türkçe okuyamayan bir veli "Görüşmeye geleceğim" düğmesini okuyamazsa kanal işlemez. Arayüzün tamamının çevirisi gelecek fazda isteğe bağlı bir seçenek.
- **Kolay okunur Türkçe:** Dil engeli yalnızca göçmen ailelerde yok; okuma güçlüğü yaşayan Türkçe konuşan veliler de var. Bu yüzden Türkçe mesajlar varsayılan olarak kısa cümle, günlük kelime ve tek eylem kuralıyla yazılıyor. Bu, eşitlik iddiasının en ucuz ve en geniş kapsamlı parçası.
- **Geri çeviri:** Türkçe dışındaki her mesajda şema iki alan döndürür: `mesaj_hedef_dil` ve `turkce_karsiligi`. Rehber onay ekranında ikisini yan yana görür. Ek LLM çağrısı gerekmiyor, aynı yanıtta geliyor. Geri çeviri kusursuz bir güvence değil (model iki metni de kendisi yazıyor), ama rehberin hiç okuyamadığı bir metni onaylamasından çok daha iyi. Bu sınır sunumda açıkça söylenecek.
- **Sesli dinleme (kesme listesinde):** Tarayıcının yerleşik metin okuma özelliği kullanılabilir. Hangi dillerin seslendirilebildiği cihaza ve işletim sistemine bağlı; Kurmancî gibi dillerde ses bulunmayabilir. Bu yüzden yalnızca destekleyen cihazda gösterilen bir ek olarak tasarlanıyor.

### 8.4 Kırmızı bayrak protokolü (çocuk güvenliği)
- **Ne zaman:** Öğrencinin check-in'deki serbest metninde veya cevaplarında kendine zarar verme, istismar ya da şiddet işareti görülürse.
- **Nasıl tespit edilir:** Kural tabanlı ve kasıtlı olarak geniş tutulmuş bir anahtar ifade listesi ile (yanlış alarm, kaçırmaktan iyidir). **LLM kullanılmaz** ve bu metin hiçbir LLM katmanına gönderilmez.
- **Ne olur:**
  1. Vaka `oncelik=acil` ve `llm_kapali=true` olarak açılır, rehberin listesinin en üstüne düşer.
  2. Plan ve veli mesajı taslağı üretimi kapanır. **Veliye otomatik hiçbir şey gitmez**; veliye haber vermek bazı durumlarda çocuğu korumak yerine riske atabilir. Bu kararı rehber verir.
  3. Rehber ekranında okulun mevcut koruma ve bildirim sürecini hatırlatan bir kontrol listesi çıkar. Kontrol listesinin içeriği MVP'de ekip içinde kısa bir denetimle (guvenlik-etik incelemesi) Türk hukuku ve KVKK'ya uygunluk açısından gözden geçiriliyor. **Gerçek alan uygulamasında hukukçu ve psikolojik danışman desteği zorunlu**; bundan vazgeçilmiyor, yalnızca hackathon aşamasında dış uzman bulunmuyor.
  4. Öğrenciye sakin ve suçlamayan bir ekran gösterilir: "Rehber öğretmenin seninle en kısa sürede görüşecek." Acil tehlikede 112 ve ALO 183 (Aile ve Sosyal Hizmetler Bakanlığı; 7/24, ücretsiz; ihmal, istismar ve şiddet bildirimleri) [K51].
  5. Rehber işareti ele aldığını kaydeder; bu kayıt denetim loguna yazılır.
- **Sınır:** Bu bir kriz tespit aracı değil, bir yönlendirme yardımcısı. Anahtar ifade listesi her işareti yakalayamaz. Sunumda ve model kartında bu açıkça yazılıyor.

### 8.5 Korkuluklar
  - **PII maskeleme:** LLM'e ad, TC kimlik numarası veya okul adı gitmiyor. Yalnızca takma ad ("Öğrenci-7F3A"), faktörler ve katalog gidiyor. Gerçek ad, mesaj veliye gösterilirken sunucuda yerleştiriliyor.
  - **İstem enjeksiyonu:** Öğretmen notu gibi serbest metinler `<veri>` etiketi içinde "talimat değil, veri" olarak gönderiliyor. LLM'e araç (tool) verilmiyor. Çıktı şemayla doğrulanıyor.
  - **İçerik kuralları:** Teşhis dili yasak ("depresyon", "öğrenme güçlüğü" gibi). Suçlayıcı dil yasak. Skor veliye söylenmiyor. Bunlar sistem isteminde yazılı ve otomatik bir yasaklı kelime denetimiyle de kontrol ediliyor.
  - **İnsan onayı:** Rehber onayı olmadan hiçbir çıktı veliye gitmiyor.
  - **Check-in verisi veli mesajına girmez** (4.2). Check-in serbest metni hiçbir LLM'e gitmez; plan istemine yalnızca yapılandırılmış yardım tercihi girer.
  - **Aynı kurallar yerel modelde de geçerli.** Veri makineden çıkmasa bile takma ad kuralı korunur. Böylece iki katman arasında davranış farkı oluşmaz ve günlüklerde gerçek ad görünmez.
- **Son çare:** 8.1'deki zincir. Şablon kütüphanesinde faktörlere göre seçilen 12 şablon var, doğrulanmış üç dilde (Türkçe, Arapça, İngilizce). `DEMO_MODE=true` olduğunda 1. ve 2. katman atlanır.

## 9. Adalet servisi ve yapısal sinyal
### 9.1 Model adaleti: ölçüm ve yanlılık kaynağı teşhisi
- **Gruplar:** cinsiyet, sosyoekonomik grup (sentetik), göç geçmişi (sentetik). Bu değişkenler modele girmez; yalnızca denetimde kullanılır.
- **Metrikler:**
  - Grup bazında duyarlılık, yanlış pozitif oranı (YPO) ve **yanlış negatif oranı (YNO)** (`fairlearn.MetricFrame`)
  - Eşitlenmiş olasılıklar (equalized odds) farkı
  - ABROCA [K20]
- **Neden yöneticiye eşik kaydırıcısı verilmiyor?** İlk taslakta panelde bir eşik kaydırıcısı vardı. Kaldırıldı, çünkü:
  1. Fazla alarm görülen grup için eşiği yukarı çekmek yanlış alarmı azaltır ama **o gruptaki gerçekten riskli öğrencileri kaçırır** (YNO artar). Göçmen öğrenciye "daha az haksızlık" yapayım derken onu desteksiz bırakmak olur.
  2. **Gruba özel eşik**, grup bilgisini karar anında kullanmak demek. Bu hem kendi ilkemizle (hassas değişken karara girmez) hem de dil ve etnik köken dahil ayrımcılık yasağını eğitim alanında da düzenleyen eşitlik mevzuatıyla [K55] çelişir.
  3. Yöneticinin bir kaydırıcıyla modeli canlıda değiştirmesi denetlenemez bir müdahale olur.
- **Bunun yerine üç parça:**
  1. **Yanlılık kaynağı teşhisi.** Bir grupta YPO veya YNO farkı politika sınırını aşarsa (ör. 10 puan), servis o gruptaki yanlış alarmlarda her özelliğin ortalama katkısını (katsayı × standartlaştırılmış değer) diğer gruplarla karşılaştırır ve farkı en çok açıklayan özellikleri sıralar. Örnek çıktı: *"Göç geçmişli öğrencilerde yanlış alarmın en büyük kaynağı Türkçe dersi notu: bu grupta ortalama katkısı diğerlerinin 2,1 katı. Türkçe notu bu grupta terk riskinden çok dil yeterliliğini ölçüyor olabilir."* Lojistik regresyon seçiminin bir getirisi de bu: katkılar doğrudan okunabiliyor.
  2. **Öneri, ayar değil.** Panel yöneticiye bir düğme değil, bir öneri sunar: (a) özelliği yeniden tanımlamak (ör. Türkçe notunu ayrı ele almak; dil desteği ihtiyacını ayrı bir müdahale yoluna yönlendirmek), (b) yeniden eğitim, (c) eğitimde yeniden ağırlıklandırma (grup bilgisi yalnızca eğitimde, karar anında değil). Uygulama ai-ml'in işi: yeni model sürümü, model kartına kayıt, yöneticinin onayı.
  3. **Model sürümü karşılaştırması.** Panel etkin model (v1) ile aday modeli (v2, Türkçe notu ayrı ele alınmış) yan yana gösterir: her grupta YPO ve YNO nasıl değişti, genel AUC ne kaybetti. Demoda bu önceden eğitilmiş hazır gelir.
- **Salt okunur "ne olur?" simülasyonu:** Tek ortak eşik değişirse grupların YPO ve YNO'su nasıl değişirdi? Bu yalnızca ödünleşimi göstermek için var (eşik yükselince yanlış alarm azalır ama kaçırılan artar). Hiçbir ayarı değiştirmez.
- **Kör nokta uyarısı (M13):** Panel iki görünmez grubu da gösteriyor:
  1. **Kaçırılanlar:** Sentetik veride gerçek etiket bilindiği için modelin "düşük" dediği ama aslında riskli olan öğrenciler, grup bazında (YNO).
  2. **Verisi olmayanlar:** 3 haftadır check-in doldurmayan öğrenciler. Doldurmamak risk sayılmıyor (4.2) ama model bu öğrencilerde aidiyet sinyalini göremiyor. Bu liste rehbere "sessiz öğrenciler" olarak gider.
- **Sınır:** Diğer değişkenler grup bilgisini dolaylı taşıyabilir (proxy); teşhis bunu görünür kılmak için var ama her proxy'yi yakalayacağının garantisi yok. Model kartında açıkça yazılıyor [K19].

### 9.2 Müdahale adaleti: destek herkese eşit ulaşıyor mu? (M18)
Model adil olsa bile süreç adil olmayabilir. Aynı oranda doğru işaretlenen iki gruptan birine destek daha geç, daha az veya hiç ulaşmayabilir.
- **Huni, gruba göre:** işaretlendi → vaka açıldı → plan onaylandı → veli mesajı açıldı → veli yanıt verdi → görüşme gerçekleşti → 4 hafta sonra özürsüz devamsızlık azaldı. Gruplar: göç geçmişi, veli dili, sosyoekonomik grup, cinsiyet.
- **Ölçülenler:** her adımın dönüşüm oranı; **en büyük kayıp adımı** (grup ile okul geneli arasındaki fark en büyük olan adım); işaretlenmeden ilk veli temasına kadar geçen süre (zamanında ulaşma adaleti).
- **Ailenin sesiyle bağlantı:** Kayıp adımında o grubun velilerinin en sık bildirdiği engel gösterilir. Örnek: *"Arapça mesaj alan ailelerde mesaj açılma oranı okul geneline yakın, ama görüşmeye gelme oranı belirgin biçimde düşük. Bu gruptaki velilerin en sık bildirdiği engel: mesai saatleri. Öneri: akşam veya telefon görüşme saatleri açın."*
- **Mahremiyet:** En az 5 kişilik olmayan grup veya adım gösterilmez ("yetersiz veri").
- **Sınır:** Bu ölçüm korelasyondur, nedensellik iddiası yok. Sentetik veride bilinçli bir mekanizma kurulur (göçmen ve vardiyalı çalışan ailelerde görüşmeye gelme düşük); demodaki oranlar gerçek okullar için iddia değildir.

### 9.3 Yapısal sinyal: sorun bireyde mi, sistemde mi? (M20)
Aynı servis güzergâhındaki öğrencilerin pazartesi devamsızlığı birlikte artıyorsa sebep büyük olasılıkla tek tek çocuklar değil, servis. Bunu bireysel risk olarak göstermek hem haksız hem işe yaramaz.
- **Gruplamalar (yalnızca operasyonel):** sınıf, ders, servis güzergâhı, haftanın günü. Hassas grup değişkenleri (göç geçmişi, cinsiyet, sosyoekonomik durum) burada **kullanılmaz**; onlar 9.1 ve 9.2'nin konusu.
- **Yöntem:** Her gruplama ve gösterge için (özürsüz devamsızlık, ders notu düşüşü) son 3 haftada kötüleşen öğrenci oranı, okulun aynı dönemdeki taban oranıyla karşılaştırılır (tek yönlü binom testi). Çok sayıda grup aynı anda test edildiği için yanlış alarmlar **Benjamini-Hochberg** yöntemiyle kontrol edilir (yanlış keşif oranı %10). Ek koşul: grup en az 5 öğrenci, en az 4 öğrenci etkilenmiş.
- **Çıktı:** "9-B, matematik: 6 öğrencinin notu son 3 haftada birlikte düştü (sınıfın %24'ü; okul taban oranı %6)." Öğretmen kendi sınıfı için öğrenci adı olmadan görür; rehber listesiyle görür. Etkilenen öğrencinin rehber ekranında not: "Bu öğrencinin değişimi yapısal bir örüntünün parçası olabilir." Bireysel risk düzeyi değiştirilmez, yalnızca bağlam eklenir.
- **Sınır:** İstatistiksel bir işaret, kanıt değil; sebebi yönetici araştırır ve ele alma notunu yazar.

## 10. Güvenlik ve KVKK

### 10.1 Hukuki çerçeve ve uygulama içi önlemler
- **Hukuki çerçeve:** Reşit olmayanların verisi işleniyor. Duygu/check-in verisi sağlıkla ilişkili sayılabilir ve özel nitelikli veri olarak ele alınıyor [K33]. Kurulun 2020/255 sayılı kararı, okulda psikolojik test verisinin işlenmesine dair doğrudan emsal [K33]. Gerçek kullanıma geçmeden hukukçu görüşü alınacak.
- **Yurt dışına aktarım (KVKK md. 9):** Takma ad kullanmak veriyi anonim yapmaz; okul takma adı gerçek kişiyle eşleştirebildiği için bu veri hâlâ kişisel veri sayılır. Claude API'ye gönderim bu yüzden gerçek kullanımda bir **yurt dışına aktarımdır**. 7499 sayılı Kanunla 1 Haziran 2024'ten itibaren md. 9 değişti: önce yeterlilik kararı, yoksa uygun güvenceler (ör. Kurulun standart sözleşmesi; imzadan sonra 5 iş günü içinde Kuruma bildirim), yoksa sınırlı arızi istisnalar. Açık rıza artık sürekli aktarım için dayanak değil [K52].
  - **Hackathonda:** Bütün veri sentetik; gerçek kişiye ait veri yok, dolayısıyla aktarım sorunu doğmuyor. Gerçek alan testi (pilot) ayrı bir aşama; aşağıdaki iki yoldan biri ve hukukçu görüşü olmadan başlamaz.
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

### 10.3 Dosya yükleme ve veli bağlantısı güvenliği
| Konu | Önlem |
|---|---|
| **Zararlı veya hatalı dosya** | Yalnızca `.csv` ve `.xlsx` (makrolu `.xlsm` reddedilir); en fazla 5 MB ve 5.000 satır; uzantı ve içerik birlikte doğrulanır. XLSX'te formül hesaplanmaz, yalnızca hücre değerleri okunur (`openpyxl`, salt okunur) |
| **CSV formül enjeksiyonu** | `=`, `+`, `-`, `@` ile başlayan metin hücreleri dışa aktarmada kaçışlanır |
| **Gereksiz kişisel veri** | Şablonda T.C. kimlik numarası sütunu yok. Yüklenen dosyada kimlik numarasına benzeyen bir sütun varsa içe aktarma durur ve "bu sütun gerekli değil, çıkarıp tekrar yükleyin" der (veri minimizasyonu). Özürlü devamsızlığın sebebi alınmaz |
| **Yanlış dosya yükleme** | Önce önizleme ve hatalı satır raporu; onaydan sonra yazılır. Her içe aktarma bir kimlikle tutulur, tek tıkla geri alınabilir. Hepsi denetim loguna yazılır |
| **Sütun biçimi bilinmiyor** | e-Okul'un kamuya açık bir API'sine ulaşamadık ve e-Okul ekranlarından alınan dosyaların sütun biçimini doğrulayamadık. Bu yüzden kendi şablonumuz var ve yüklemede **sütun eşleme ekranı** var: sistem sütunları tahmin eder, yönetici düzeltir |
| **Veli bağlantısının ele geçirilmesi** | Jeton 32 bayt rastgele; veritabanında yalnızca SHA-256 özeti; tek kullanımlık; 72 saat geçerli; tek veli-öğrenci ilişkisine bağlı. URL'de kişisel veri yok. Bağlantı tek başına yetmez, ayrıca 6 haneli kod gerekir |
| **Kod tahmini** | 5 yanlış denemede bağlantı kilitlenir; IP başına oran sınırı; okul yeni bağlantı üretir |
| **Paylaşılan aile telefonu** | Veli oturumu kısa ömürlü (varsayılan 30 gün hatırlama, "bu cihazdan çık" düğmesi). Ekranda zaten skor ve check-in yok; yalnızca onaylı mesaj ve sade durum |
| **Sahte mesajla dolandırıcılık (oltalama)** | Her mesajda sabit cümle: "KÖPRÜ sizden asla şifre, T.C. kimlik numarası veya ödeme istemez." Bağlantılar yalnızca okulun tek alan adından |

### 10.4 YZ güvenliği ve kişisel veri güvenliği paketi (M22)
| Konu | Önlem |
|---|---|
| **YZ güvenlik değerlendirme seti** | `ai/guvenlik_eval/` altında en az 40 vaka: istem enjeksiyonu (öğretmen notunda, velinin serbest notunda), kişisel veri sızıntısı (çıktıda ad, okul adı), teşhis ve suçlama dili, dil bazında anlam kayması (geri çeviriyle), kırmızı bayrak ifadesinin yazım hatası veya argoyla atlatılması. Her LLM katmanında (Claude, yerel) çalışır; sonuç tablosu `docs/inceleme/` altına yazılır ve sunumda gösterilir |
| **Çıktı tarafı kişisel veri taraması** | Girdi maskelemenin yanında, LLM çıktısında gerçek ad, okul adı veya telefon numarası biçimi geçerse çıktı reddedilir ve bir sonraki katmana geçilir |
| **Alan düzeyinde şifreleme** | Check-in serbest notu, velinin serbest notu ve kırmızı bayrak ele alma notları veritabanında AES-GCM ile şifreli (`cryptography`); anahtar `.env` dosyasında. Veritabanı dosyası kopyalansa bile bu metinler okunamaz |
| **Kurcalamaya dayanıklı denetim logu** | Her log kaydı bir öncekinin özetini içerir (hash zinciri); yönetici bütünlüğü tek tıkla doğrular |
| **Saklama ve silme** | Check-in ve veli serbest notları dönem sonunda silinir (`SAKLAMA_SURESI_GUN`); kullanılmış veli bağlantı jetonları silinir; içe aktarma geri alınabilir |
| **Küçük grup koruması** | Yönetici panellerinde 5 kişiden küçük grup gösterilmez (k-anonimlik ilkesi) |

## 11. Ölçeklenebilirlik
- **Yük profili:** Skorlama günde bir kez toplu olarak yapılıyor; 10.000 öğrenci tek bir CPU'da saniyeler içinde skorlanır. Okuma ağırlıklı bir panel. Tepe noktası veli bildirimleri sırasında oluşuyor.
- **Darboğaz LLM çağrıları.** Kuyruk (gelecek fazda Redis + RQ) ile yönetilecek. Acil olmayan toplu mesajlar Message Batches ile işlenebilir (%50 maliyet). Sistem istemi önbelleği maliyeti ve gecikmeyi düşürüyor.
- **Çok kiracılık:** Tek veritabanında `okul_id` ile izolasyon yapılıyor. Büyük kamu müşterileri için il bazında ayrı şema veya ayrı veritabanı seçeneği bırakılıyor.
- **Entegrasyon:** CSV/XLSX toplu içe aktarma MVP'de var (M16). Doğrudan e-Okul/EUS entegrasyonu kurumsal izin gerektiriyor; gelecek faz.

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
| Dosya okuma | **python-multipart + openpyxl** (salt okunur, formül hesaplanmaz) | CSV/XLSX içe aktarma (M16); pandas zaten yığında | Makrolu dosya ve eski `.xls` desteklenmiyor; bilinçli bir güvenlik sınırı |
| Veli girişi | **Tek kullanımlık jeton + 6 haneli kod** (`secrets`, SHA-256 özeti), QR istemci tarafında üretilir | Şifresiz giriş; bağlantı üçüncü bir servise gitmiyor | SMS gönderimi yok (gelecek faz); bağlantı iletilirse kod yine gerekiyor |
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
  app/services/guvenlik/  kirmizi_bayrak.py (kural listesi; LLM'siz), veli_baglantisi.py (jeton + kod)
  app/services/triyaj/    kademelendirme, kapasite, öğretmen öneri şablonları
  app/services/aile/      veli engeli, görüşme tercihi, görüşme saatleri (4.4)
  app/services/olcek/     ölçek puanlama motoru, referans aralığı, üçgenleme (4.5)
  app/services/olcek/kalite.py yanıt kalitesi göstergeleri (4.7)
  app/services/zorbalik/  çok kaynaklı görünüm, doğrulama kaydı, sıcak noktalar (4.8)
  app/services/okul_guvenligi/ endişe bildirimi, değerlendirme kontrol listesi, veli bilgilendirme (4.6; LLM'siz)
  app/services/guvenlik/  ... + sifreleme.py (alan şifreleme), denetim_zinciri.py
  app/services/ice_aktarim/ csv/xlsx okuma, sütun eşleme, doğrulama, geri alma
  app/templates/          fallback mesaj şablonları (yalnızca doğrulanmış diller: tr, ar, en)
  app/onbellek/           onaylanmış demo yanıtları (JSON)
  tests/
ai/
  sentetik.py             sentetik veri üreteci (+ içe aktarma şablonunda 200 öğrencilik CSV)
  egit.py                 model eğitimi + kalibrasyon + model kartı (v1 ve Türkçe notu ayrı ele alınmış v2)
  model_karti.md
  yapisal_sinyal.py       binom testi + Benjamini-Hochberg (ai-ml; backend servisten çağırır)
  analiz/                 PISA 2022/2025 Türkiye analizi, model kalite ve kararlılık raporu (14. bölüm)
  guvenlik_eval/          YZ güvenlik değerlendirme seti (M22)
docker-compose.yml
```

## 14. Kalite, kararlılık ve gerçek veriyle doğrulama (M24)
**Amaç:** Sunumdaki her sayının gerçek bir veriden, tekrarlanabilir bir analizden ve güven aralığıyla gelmesi. Sentetik veri mimariyi gösterir; **kalite iddiası gerçek veriyle yapılır.** Analizler hackathondan önce yapılır (hackathon kuralları önceden geliştirmeyi kısıtlamıyor), kod ve çıktılar `ai/analiz/` altında durur.

### 14.1 PISA 2022 Türkiye: sorunun gerçek veride sınanması
- **Veri:** OECD PISA 2022 öğrenci anketi dosyası (SPSS `.sav` biçiminde, herkese açık) [K72]. Türkiye örneklemi: 60 ilden 196 okul, 7.250 öğrenci; yaklaşık 933 bin 15 yaşındaki öğrenciyi temsil ediyor [K72].
- **Araştırma soruları (analizden önce yazılır, sonuçlara göre değiştirilmez):**
  1. Zorbalığa maruz kalma, son iki haftada okulu kaçırma olasılığıyla ilişkili mi?
  2. Okula aidiyet duygusu okulu kaçırmayla ilişkili mi? (M21 ölçek katmanının gerekçesi)
  3. Okulda güvende hissetme okulu kaçırmayla ilişkili mi? (M23'ün gerekçesi)
  - Kontroller: sosyoekonomik indeks, cinsiyet, sınıf düzeyi, okul türü.
- **Yöntem:** Öğrenci ağırlıklarıyla lojistik regresyon; standart hatalar PISA'nın tekrar ağırlıklarıyla (Fay düzeltmeli BRR, 80 ağırlık); sonuçlar odds oranı ve %95 güven aralığı. Okul düzeyindeki farklar için çok düzeyli model ek analiz. Değişken adları (zorbalık, aidiyet, güvende hissetme indeksleri ve okul kaçırma maddesi) OECD kodlama kitabından doğrulanır; doğrulanmadan analiz başlamaz (`10` A2.9).
- **Araçlar (lisanslı yazılım gerekmez, ADR-029):**
  - **Ana analiz:** Python (`pyreadstat` ile `.sav` okuma, `statsmodels`); Fay düzeltmeli BRR varyansı (80 tekrar ağırlığı, k = 0,5) açık formülle kodlanır.
  - **Bağımsız çapraz kontrol:** R'de OECD'nin geliştirdiği ücretsiz `Rrepest` paketi (ortalama, oran, doğrusal regresyon) [K82] ve PISA için yazılmış `intsvy` paketi [K81]; lojistik regresyon için R'nin `survey` paketiyle tekrar ağırlıklı tasarım. Aynı tabloyu iki bağımsız uygulama üretmeli.
  - **En güçlü kontrol:** OECD'nin Türkiye için yayımladığı bir değeri (ör. bir indeksin ortalaması ve standart hatası) kendi kodumuzla birebir yeniden üretmek. Üretemezsek analiz durur.
  - **SPSS'e ihtiyaç yok:** Sonuçlar isteyen jüri üyesi için `.sav` olarak da yazılır; `.sav` dosyaları ücretsiz GNU PSPP veya JASP ile açılabilir (bu programlar tekrar ağırlıklı varyansı hesaplamaz, yalnızca görüntüleme ve betimsel istatistik için).
- **Referans aralığı:** Okul içindeki ölçek puanı için referans olarak **Türkiye'nin ulusal temsilî PISA dağılımı** (ağırlıklı yüzdelikler) kullanılabilir. Bu, 4.5'teki "okulun kendi dağılımı" seçeneğinden daha güçlü bir referanstır; okulun PISA maddelerini kullanmasına bağlıdır (madde kullanım koşulu `10` A2.9).
- **Kararlılık:** PISA 2025 sonuçları Eylül 2026'da yayımlandı (Türkiye: 203 okul, 7.702 öğrenci) [K73]. Öğrenci dosyası erişilebilirse aynı analiz 2025 verisinde tekrarlanır. İki bağımsız ulusal örneklemde aynı yönde çıkan ilişki, tek örneklemdekinden çok daha güçlü bir kanıttır.
- **Sınırlar (sunumda yazılır):** Kesitsel veri; ilişki nedensellik değildir. Örneklem 15 yaş. Okul kaçırma öz bildirim. **Sonuç ne çıkarsa o sunulur:** ilişki zayıf veya yoksa bu da söylenir ve tasarım ona göre gözden geçirilir.

### 14.2 Model kalite ve kararlılık raporu
| Soru | Nasıl ölçülür | Veri |
|---|---|---|
| Model basit bir kuraldan iyi mi? | Lojistik regresyon, gradient boosting ve tek eşikli kural (ör. devamsızlık oranı) karşılaştırması; AUC farkı için DeLong testi | UCI #697 (gerçek) [K21] |
| Sonuç şansa mı bağlı? | 5 katlı çapraz doğrulama + 1.000 bootstrap ile AUC, Brier skoru ve kalibrasyon hatası için %95 güven aralığı | UCI #697 |
| Olasılıklar güvenilir mi? | Kalibrasyon eğrisi, beklenen kalibrasyon hatası | UCI #697, sentetik |
| Kurulum değişince sonuç değişiyor mu? | Sentetik üreteç 20 farklı tohumla; metriklerin ve grup farklarının dağılımı | Sentetik |
| Grup farkı gerçek mi? | YPO/YNO farkları bootstrap güven aralığıyla; v1 ve v2 karşılaştırması | Sentetik (kurulu mekanizma) |
| Özelliklerimiz literatürdeki risk alanlarını kapsıyor mu? | Meta-analizdeki devamsızlık ve terk risk alanlarıyla eşleme tablosu [K69]; MEB EUS'un 29 göstergesiyle karşılaştırma [K41] | Belge |
| YZ güvenliği | Güvenlik değerlendirme seti sonuçları, katman bazında (10.4) | Değerlendirme seti |

### 14.3 Yanıt kalitesinin gerçek veride sınanması
- **PISA 2022 Türkiye:** Ters maddeli ölçeklerde düz çizgi oranı ve (zamanlama dosyası erişilebilirse) çok hızlı yanıt oranı hesaplanır; hız eşiği anket diline göre ayrı belirlenir [K83].
- 14.1'deki üç ilişki taranmış ve taranmamış veride ayrı ayrı tahmin edilir. Fark raporlanır; fark yoksa bu da bulgudur [K80].
- **Tespit edicinin doğruluğu:** 4.7'deki enjeksiyon testi (duyarlılık, özgüllük, yanlış alarm; bootstrap %95 güven aralığı).

**Sunum kuralı:** "Sayılarla KÖPRÜ" slaytında yalnızca bu analizlerden çıkan sayılar, her birinin yanında kaynağı ve güven aralığıyla yer alır. UCI verisi Portekiz yükseköğretiminden geldiği için yalnızca yöntemin kalitesini gösterir, Türkiye'deki etkiyi değil; bu ayrım slaytta yazılıdır. Gerçek alandaki etki (devamsızlıkta düşüş, görüşmeye gelme oranı) ancak pilot uygulamayla ölçülebilir ve sunumda **ölçüm planı** olarak anlatılır, sonuç gibi değil.
