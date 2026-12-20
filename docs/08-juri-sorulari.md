# 08 — Jüri Soruları ve Cevaplarımız (geçerli sürüm)

> Eski soru seti (39 soru, eski kapsam): `docs/arsiv/08-sorgulama-ve-juri-hazirligi.md`. demo-pitch bu listeyi provada genişletir.

1. **"Çocuğun sesinden duygu okumak etik mi?"** Rızayla, yalnızca rehbere, tanı olarak değil ve çocuğun kendi olağan örüntüsüne göre. Ses tek başına öncelik üretemez. Öğrenci ve veli hiçbir sinyal görmez. Modül tek ayarla kapanır.
2. **"AB'de bu yasak değil mi?"** Evet, eğitimde biyometrik veriden duygu çıkarımı AB'de yasak [K89]. Türkiye'de değil. AB sürümünde akustik modül kapalı; ürünün geri kalanı çalışıyor.
3. **"Doğruluğunuz ne?"** Kalite raporundaki beş ölçümü gösteririz. Akustik modelin doğruluğu Türkçe oyuncu verisinde (TurEV-DB) ölçüldü; gerçek çocuk konuşmasındaki doğruluk bilinmiyor ve bunu söylüyoruz.
4. **"Öğrenci yalan söylerse?"** Yalan dedektörü yapmıyoruz. Söyledikleri ile ses örüntüsü ayrı yöndeyse rehbere olası nedenleriyle not düşer; karar rehberin.
5. **"Yöresel ağızla konuşan çocuk haksızlığa uğramaz mı?"** Düşük STT güveni alarm değil "manuel doğrulama" üretir; ses kendi referansına göre ölçülür; gruplar arası yanlış alarm farkını ölçüyoruz. Ağız etiketli Türkçe veri olmadığını da söylüyoruz.
6. **"Acil bir durumu kaçırırsanız?"** Acil durum kuralı modeli beklemez, kural tabanlıdır, ayrı test setinde ölçülür; emin olunamayan eşleşme uyarı olur; süre aşımında yedek rehbere, öğrencinin rehberi yoksa hemen bütün rehberlere gider.
7. **"Veriler nereye gidiyor?"** Hiçbir yere. Ses ve döküm bilgisayarda işlenir; ses şifreli tutulur ve süresi dolunca silinir. Claude'a yalnızca veli mesajı için maskeli birkaç alan gider.
8. **"Rıza geri çekilirse?"** Geri çekilen rızaya ait anahtar silinir: ses rızasında ses, kasa ve akustik veriler, akustik rızada yalnızca akustik veriler geri döndürülemez biçimde gider. Hizmet azalmaz.
9. **"Bu bir suç tahmin sistemi mi?"** Hayır. Benzer tahmin sistemleri damgaladı ve kapatıldı [K86][K87]. Biz çocuğun geleceğini değil, onu sürükleyebilecek bugünkü durumları rehbere gösteriyoruz.
10. **"Rehberin işini mi alıyorsunuz?"** Hayır; zamanını geri veriyoruz: özet taslağı, zaman damgalı kanıt, vaka takibi. Kararı her zaman rehber verir.
11. **"Kalibrasyon 30 saniye yeter mi?"** Başlangıç için gürültülü bir tahmin; her görüşmeyle güncellenir. Yetersizse sistem akustik sapma hesaplamaz.
12. **"Hangi ölçekleri kullanıyorsunuz?"** Yaşa göre seçilen, Türkçe geçerlik çalışması olan ölçekler; ilk olarak Riskli Davranışlar Ölçeği [K94][K95]. Ölçek form olarak uygulanır, konuşmadan puan çıkarılmaz.
13. **"Girişim olarak nasıl para kazanırsınız?"** Kurum lisansı ve yerel kurulum (`docs/07`).
14. **"Okul terkiyle ne ilgisi var?"** Okul terki ve suça sürüklenme ortak köklerden besleniyor; okulu tamamlamak suçu azaltıyor [K85]. Rehberin bu köklere zamanında dokunmasını sağlıyoruz.
15. **"İnternet giderse?"** Görüşme işleri zaten yerel; veli taslağı yerel model veya şablonla devam eder; demo modu GPU olmadan da çalışır.
