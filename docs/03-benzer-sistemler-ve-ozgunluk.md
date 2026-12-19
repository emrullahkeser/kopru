# 03 — Benzer Sistemler ve Özgünlük (geçerli sürüm, ADR-032 sonrası)

> Eski rakip analizi: `docs/arsiv/03-rakip-ve-ozgunluk.md`.

## 1. Benzer sistemler ve dersleri
| Sistem | Ne yaptı | Sonuç / ders |
|---|---|---|
| Hollanda polisinin ProKid sistemi | Çocukların gelecekteki suç riskini tahmin eden polis aracı | Araştırmacılar çocukları mağdur olarak kayıtlıyken bile potansiyel fail gibi çerçevelediğini yazdı; damgalanan çocukların suça yöneldiği bildirildi; erken sürümleri kaldırıldı [K87] |
| Pasco County (ABD) şerif programı | Okulun "risk altında" listesindeki yaklaşık 20 bin öğrenciyi daralttı | Okul bölgesi veri erişimini kesti; program 2024'te dava sonucunda kapandı, şerif anayasal ihlali kabul etti [K86] |
| Öğrenci çevrimiçi izleme yazılımları (ABD) | Öğrencilerin çevrimiçi etkinliğini tarıyor | Öğrencilerin yaklaşık yarısı izlendiği için gerçek düşüncelerini paylaşmadığını söyledi [K88] |
| MEB Erken Uyarı Sistemi | Okul terki riskini devamsızlık ve başarıdan tespit ediyor | Tespit var; rehber görüşmesinin içeriğine ve rehberin zaman dağılımına dokunmuyor (`docs/01`) |
| Genel amaçlı konuşma analizi ve duygu API'leri | Ses tonundan duygu sınıfı | Çoğu bulut tabanlı, mutlak etiket veriyor, oyuncu verisiyle doğrulanmış; okul bağlamı ve rıza akışı yok [K90][K93] |

## 2. KÖPRÜ'nün farkı
1. **Tahmin değil destek:** Çocuğun geleceğini tahmin etmiyor; onu sürükleyebilecek bugünkü durumları rehbere görünür kılıyor.
2. **Kendi olağanına göre:** Ses tonu mutlak etiketle değil, öğrencinin kalibrasyonla çıkarılan kendi referans çizgisine göre değerlendiriliyor.
3. **Tek skor yok, iki bağımsız kaynak kuralı:** Ses tek başına "öncelikli" öneri üretemiyor.
4. **Güven kapısı:** Düşük güvende alarm yerine "manuel doğrulama"; ağız ve kısık ses kaynaklı belirsizlik ayrı eksende.
5. **Yalan dedektörü değil:** Kaynak uyumsuzluğu yalnızca rehbere, olası nedenleriyle.
6. **Veri bilgisayardan çıkmıyor:** Bütün ses ve metin işleri yerelde; şifreli kasa, gerekçeli açma, değiştirilemez kayıt, rıza geri çekilince silme.
7. **Acil durum önce, yapay zekâ sonra:** Kural tabanlı uyarı modeli beklemiyor; o vakada yapay zekâ metin üretmiyor.
8. **Ölçülen kalite:** Beş ölçüm ve akustik katkı, güven aralığı ve veri kaynağı etiketiyle; bilinen sınırlar açıkça.
9. **Rehberin zamanını geri veriyor:** Özet taslağı, zaman damgalı kanıt, vaka ve süre takibi, veli onay kutusu.
