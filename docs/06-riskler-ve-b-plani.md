# 06 — Riskler ve B Planları (geçerli sürüm, ADR-032 sonrası)

> Eski risk listesi: `docs/arsiv/06-riskler-ve-b-plani.md`. Hackathon günü kesme listesi: `docs/05` 4. bölüm (12 adım).

## 1. Teknik riskler
| # | Risk | Etki | B planı |
|---|---|---|---|
| T1 | PyTorch/CTranslate2'nin RTX 5070 Ti (Blackwell) ile çalışmaması | Gerçek adaptörler GPU'da çalışmaz | P0'da ilk iş GPU duman testi; CUDA 12.8 sürümleri; olmazsa `WHISPER_DEVICE=cpu`, küçük model ve önceden işlenmiş demo kayıtları |
| T2 | Modellerin 12 GB VRAM'e birlikte sığmaması | Bellek hatası, yavaşlık | İşçi sırayla çalışır; yükle-boşalt modu; Ollama `keep_alive` kısa; Bilge CPU'da |
| T3 | Türkçe çocuk/genç konuşmasında STT hatası | Yanlış döküm, kaçırılan acil ifade | Güven kapısı ve "manuel doğrulama"; rehber dökümü düzeltebilir; acil kural yazılı girişte de çalışır; sınır sunumda söylenir [K97][K98] |
| T4 | emotion2vec+'nın gerçek konuşmada düşük doğruluğu | Gereksiz alarm, yanlış uyumsuzluk notu | Kişisel referans çizgisi; ses grubu tek başına öncelik üretemez; akustik katkı ölçülür; gerekirse `AKUSTIK_ANALIZ=kapali` [K93][K99][K100] |
| T5 | Konuşmacı ayırmanın hatalı olması | Rehberin sesi öğrenciye atanır | Rehber ses örneği ile eşleme; "bilinmiyor" bölümler akustiğe girmez; rehber düzeltmesi |
| T6 | pyannote ve Bilge erişim onayının gecikmesi | Bileşen kullanılamaz | Yedek yöntemler (`docs/04` 7); onaylar hackathondan önce alınır (`docs/10` A2) |
| T7 | `trust_remote_code` ile uzaktan kod | Tedarik zinciri riski | Revizyon sabitlenir, kod okunur, model dosyaları yerel dizinden yüklenir |
| T8 | Uzun kayıtta işleme süresinin demoda uzaması | Demo akışı bekler | Demo kaydı 2-3 dakika; önceden işlenmiş kayıt yedekte; adım ilerlemesi gösterilir |
| T9 | SQLite eşzamanlılığı (API + işçi) | Kilitlenme hatası | WAL modu, kısa işlemler; gerekirse PostgreSQL |
| T10 | Kasa anahtarının kaybı | Maskeli değerler geri döndürülemez | Demo için seed'de anahtar üretimi belgeli; gerçek ortamda anahtar yedekleme politikası (gerçek alan) |
| T11 | Node.js bu makinede yok | Frontend başlamaz | `docs/10` A1.2 engelleyici; kurulum hackathondan önce |

## 2. Ürün, etik ve hukuk riskleri
| # | Risk | B planı |
|---|---|---|
| E1 | Jürinin AB Yapay Zekâ Yasası'ndaki okul ortamında duygu tanıma yasağını sorması [K89] | Türkiye'de yasak yok; akustik modül tek bayrakla kapanır ve ürün onsuz çalışır; AB sürümü planı (ADR-033) |
| E2 | "Duygu tanıma bilimsel olarak güvenilir mi?" eleştirisi [K90] | Duygu adı yerine "kendi olağanından sapma"; tanı değil; ölçülen doğruluk ve sınırlar kalite raporunda |
| E3 | Öğrencinin izlendiğini hissedip açılmaması [K88] | Rıza ayrı ayrı; gizliliğin sınırları baştan; öğrenci hiçbir sinyal görmez ama ne toplandığını bilir; kayda hayır demek hizmeti azaltmaz |
| E4 | Maskeleyen, "iyiyim" diyen öğrencinin gözden kaçması | Hiçbir öğrencinin takibi sıfırlanmaz; öğrenci her zaman görüşme isteyebilir; "olağan takip" asla "takip yok" değildir |
| E5 | Damgalama ve etiketin rehber dışına sızması [K86][K87] | Tek skor yok; öğrenci/veli şemalarında sinyal yok; kilitli öğrenci verisi kapalı; tahmin dili yok (ADR-043) |
| E6 | Veri seti lisanslarının ticari kullanıma izin vermemesi | Yalnızca iç değerlendirme; türev dağıtılmaz; girişim sürümünde lisanslı veya kendi toplanmış (rızalı) veri (gerçek alan) |
| E7 | 18 yaş altı rıza ve KVKK açık rıza geçerliliği | Veli + öğrenci rızası; metinler hukukçu incelemesine (gerçek alan) |
| E8 | Acil durum kuralının kaçırması veya aşırı alarm | Ayrı test seti; emin olunamayan eşleşme uyarı olur; SLA ve yedek rehber |

## 3. Demo riskleri
| # | Risk | B planı |
|---|---|---|
| D1 | GPU veya model hatası | `baslat.ps1 -Demo` (mock) ve önceden işlenmiş kayıtlar |
| D2 | İnternet yok | Claude yerine yerel veya şablon; görüşme işleri zaten yerel |
| D3 | Telefon dizüstüne bağlanamıyor | Veli portalı dizüstünde ikinci tarayıcı penceresinde |
| D4 | Zaman yetmiyor | Kesme listesi (`docs/05` 4) |
| D5 | Canlı akış çöküyor | Yedek ekran kaydı videosu |
