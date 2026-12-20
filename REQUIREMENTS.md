# KÖPRÜ — Gereksinimler (geçerli sürüm, ADR-032 sonrası)

> İşlevsel gereksinimler `docs/05` M1-M20 ile birebir eşleşir. Eski gereksinimler: `docs/arsiv/REQUIREMENTS-eski.md` (geçerli değil).

## 1. İşlevsel gereksinimler
| No | Gereksinim | M |
|---|---|---|
| FR-1 | Tek komutla kurulum ve başlatma; demo modu GPU ve internet olmadan çalışır | M1 |
| FR-2 | Kullanıcı adı + parola ile giriş; rehber, öğrenci, veli rolleri; nesne düzeyinde yetki; kimlik numarası yok | M2 |
| FR-3 | Rehber öğrencileri listeler ve üstlenir; başka rehbere atanmış öğrenci kilitli ve atanan rehberin adı gizli | M3 |
| FR-4 | Ses kaydı, akustik analiz ve ölçek için ayrı rıza; 18 yaş altında veli rızası; geri çekme yalnızca ilgili türün verilerini ve anahtarlarını siler | M4 |
| FR-5 | Kalibrasyon kaydıyla kişisel referans çizgisi; yetersizse akustik sapma hesaplanmaz | M5 |
| FR-6 | Ses yükleme, şifreli saklama, idempotent iş kuyruğu, ayarlanabilir saklama süresi; hatalı işi yeniden deneme; kayıtsız görüşmede yazılı not | M6 |
| FR-7 | VAD, duraksama ölçümü, konuşmacı ayırma ve rehber düzeltmesi | M7 |
| FR-8 | Zaman damgalı Türkçe döküm ve güven değeri; düşük güvende manuel doğrulama | M8 |
| FR-9 | Kural tabanlı acil durum denetimi; anında uyarı; öğrencinin açık acil vakasında LLM kapalı; SLA yükseltmesi; rehbersiz öğrencide bütün rehberlere uyarı; döküm düzeltmesinde yeniden çalışma | M9 |
| FR-10 | Maskeleme, öğrenci başına anahtarlı kasa, gerekçeli acil açma, hash zincirli denetim, crypto-shredding | M10 |
| FR-11 | Akustik sapma, duraksama değişimi ve metin konusu sinyalleri; akustik modül kapatılabilir | M11 |
| FR-12 | Üç eksenli kart; tek skor yok; iki bağımsız grup kuralı; kaynak uyumsuzluğu yalnızca rehberde | M12 |
| FR-13 | Vaka durum makinesi, SLA, rehber geri bildirimi | M13 |
| FR-14 | Zaman içindeki sapma ve konu trendi | M14 |
| FR-15 | Yaşa göre ölçek kayıt tablosu, form olarak uygulama, yanıt kalitesi | M15 |
| FR-16 | Veli talebi `onay_bekliyor`; maskeli yapılandırılmış girdiyle taslak; rehber onayı; veli hazır yanıtları | M16 |
| FR-17 | Öğrenci portalı: tarih, onaylı özet, hedefler, görüşme isteği; sinyal yok | M17 |
| FR-18 | Görüşme özeti taslağı yalnızca yerel LLM veya şablonla; rehber onayı | M18 |
| FR-19 | Doğrulama laboratuvarı: beş ölçüm, akustik katkı, güven aralıkları, veri kaynağı etiketleri | M19 |
| FR-20 | Sistem durumu ve demo modu | M20 |

## 2. İşlevsel olmayan gereksinimler
| No | Gereksinim | Ölçüt |
|---|---|---|
| NFR-1 Veri yerelliği | Ses ve görüşme metni bilgisayardan çıkmaz | Ağ kaydında Claude'a giden yükte döküm yok (test); kütüphane telemetrisi kapalı (P0'da doğrulanır) |
| NFR-2 Gizlilik | Öğrenci ve veli şemalarında sinyal alanı yok | Şema testleri |
| NFR-3 Acil durum | Metin test setinde kaçırma yok; uyarı ≤ 1 sn | `eval_lab` + entegrasyon testi |
| NFR-4 Performans | 5 dk kayıt → kart hedefi < 2 dk (GPU); API p95 < 300 ms | P0 ve kalite raporu |
| NFR-5 Dayanıklılık | GPU, internet veya model yoksa mock/şablonla devam | Demo modu testi; internet kesme testi |
| NFR-6 Güvenlik | Argon2id, JWT httpOnly, oran sınırı, AES-GCM, 127.0.0.1 bağlama | guvenlik-etik denetimi |
| NFR-7 Denetlenebilirlik | Kasa ve hassas eylemler hash zincirli kayıtta | `GET /sistem/denetim/dogrula` |
| NFR-8 Adalet | Gruplar arası yanlış alarm farkı raporlanır | Kalite raporu |
| NFR-9 Erişilebilirlik | WCAG 2.2 AA hedefi; klavye ile kullanım; 375 px mobil (veli ve öğrenci) | qa-test |
| NFR-10 Türkçe arayüz | Bütün arayüz metinleri Türkçe | Gözden geçirme |
| NFR-11 Tekrarlanabilirlik | Model ve kriter sürümleri her sonuçta kayıtlı | `surumler_json`, `rubric_surumu` |
| NFR-12 Dürüst sayılar | Kalite raporundaki her sayının veri kaynağı ve etiketi var | Rapor şeması testi |

## 3. Ortam değişkenleri
Bütün değişkenler `.env.example` dosyasında açıklamalarıyla listelenir (değersiz). Başlıklar: veritabanı, kimlik, şifreleme ve kasa, ses ve saklama, adaptör modları, model adları ve eşikler, kalibrasyon, SLA, LLM, Ollama, demo modu, ağ.
