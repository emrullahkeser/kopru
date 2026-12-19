# 03 — Rakip Analizi ve Özgünlük

> **Bu belgenin amacı:** "Bu zaten var mı?" sorusunu jüriden önce dürüstçe cevaplamak. Özgünlüğü "hiç kimse yapmadı" iddiasıyla değil, **neyin var olduğunu bilip neyi farklı yaptığımızı** göstererek savunuyoruz.

## 1. Rakip haritası

| Oyuncu | Ne yapıyor? | Ne yapmıyor? (bizim için boşluk) | Kaynak |
|---|---|---|---|
| **MEB Erken Uyarı Sistemi (EUS)** | 9. sınıfta okul terki riskini tespit ediyor; 15 ilde 75 okulda pilot. 2023 kılavuzuna göre 7 başlık altında 29 gösterge ve doğrusal regresyon kullanılıyor (kılavuz PDF'ine erişilemedi, içerik arama özetinden) | Kamuya açık bilgilerde veli kanalı, müdahale planı üretimi, etki takibi ve adalet ölçümü görünmüyor | [K4][K5][K41] |
| **ODAP (MEB)** | Mentorluk, ev ziyareti, telafi ve STEM etkinlik rehberleri; 14 ilde 50 okul | Rehberler PDF olarak duruyor; vakaya göre öneren bir araç yok; sonuç verisi yayımlanmamış | [K5] |
| **e-Okul ve MEB randevu sistemi** | Not, devamsızlık ve veli-öğretmen randevusu | Ham veri gösteriyor ("6 gün devamsızlık"); velinin ne yapması gerektiğini söylemiyor; tek dil | [K36] |
| **MEBİ** | Öğrenciye kişisel çalışma planı, denemeler, KANKA asistanı | Akademik çalışmaya odaklı; kopuş riski ve veli ile rehber iş akışı kapsam dışı | [K6] |
| **K12NET, iOkul ve benzerleri** (özel okul yönetim yazılımları) | Öğrenci bilgi sistemi, veli-öğretmen mesajlaşması | Risk modeli ve müdahale önerisi açıkça belirtilmiyor (kamuya açık bilgiye göre) | [K36] |
| **Panorama Student Success (ABD)** | Erken uyarı + MTSS müdahale takibi + YZ iş akışları; Utah'ın eyalet tedarikçisi | Türkiye'de yok; Türkçe/Arapça veli dili ve KVKK uyumu yok; adalet ölçümünü kullanıcıya gösterdiğine dair kamuya açık bilgi bulunamadı | [K34] |
| **EAB Navigate360 (ABD)** | Üniversitelerde öğrenci başarısı CRM'i; 850'den fazla kurum | Yükseköğretime yönelik; K-12 ve veli kanalı yok | [K35] |

**Yöntem notu:** Özel okul yazılımlarının özellik listeleri kamuya açık tanıtımlardan ve uygulama mağazası kayıtlarından okundu. Satış demosu alınmadı. "Yapmıyor" dediğimiz şeyler "kamuya açık bilgide görünmüyor" anlamında. Jüri karşısında da bu şekilde ifade edilmeli.

## 2. Özgünlük iddiamız (on sekiz katman)

**Çerçeve:** KÖPRÜ bir erken uyarı aracı değil; okuldan kopmaya başlayan öğrencinin etrafında öğretmeni, aileyi ve rehberi aynı plana bağlayan bir destek sistemi. Aşağıdaki 10-17. katmanlar bunu taşıyor.
1. **Kapalı müdahale döngüsü:** Tespit → plan → onay → veli adımı → takip → etkinin geri bildirimi. Oregon verisi tespitin tek başına sınırlı kaldığını gösteriyor [K13]. Biz döngüyü kapatmayı hedefliyoruz.
2. **"Tek somut adım" veli mesajı:** Bergman ve Chan'ın mekanizması (velinin yanlış bildiği bilgiyi düzeltmek) [K10] ile Türkiye'deki ham veri sunumu [K36] arasındaki boşluğu dolduruyor. Mesaj velinin dilinde ve okuma düzeyinde, "ne yapabilirsiniz" cümlesiyle bitiyor.
3. **Görünür adalet ve yanlılığın kaynağı:** Risk modelinin cinsiyete, sosyoekonomik duruma ve göç geçmişine göre duyarlılık, yanlış alarm ve kaçırma oranları yöneticiye gösteriliyor (ABROCA dahil) [K20]. Fark ölçülmekle kalmıyor, **hangi özellikten kaynaklandığı** gösteriliyor (ör. göç geçmişli öğrencide Türkçe dersi notu dil yeterliliğini ölçüyor olabilir). Çözüm gruba özel eşik değil, özelliğin düzeltilmesi; çünkü eşik oynatmak o gruptaki riskli öğrenciyi kaçırır. Literatürde Türkiye bağlamı neredeyse hiç yok [K19]. Bu bir katkı fırsatı.
4. **Eşitliğe dönük veli kanalı:** Mesaj yalnızca çevrilmiyor; kolay okunur Türkçe varsayılan, Arapça ve İngilizce doğrulanmış, veli diğer her dili seçebiliyor (deneysel). Rehber okuyamadığı dilde bir metni **Türkçe geri çevirisini görerek** onaylıyor. Plan yalnızca okul içi müdahale değil, okul dışı kaynakları da öneriyor (belediye etüt merkezi, burs, servis). Çünkü kopuşun sebebi çoğu zaman akademik değil ekonomik. Veli şifre ve uygulama olmadan, tek kullanımlık bir bağlantı ve kısa bir kodla tek bir karta ulaşıyor.
5. **Öğrenci, hakkında karar verilen değil, sürecin ortağı:** Öğrencinin check-in'de seçtiği "bana en çok ne yardımcı olur?" cevabı plana girdi oluyor. Check-in'in başında kimin neyi göreceği dürüstçe yazıyor; öğrenci "önce yalnızca rehberle konuşmak istiyorum" diyebiliyor ve check-in verisi hiçbir zaman veli mesajına girmiyor. Güven olmadan sinyal olmaz. Ayrıca sistem kendi kör noktasını da gösteriyor: modelin kaçırdıkları ve hakkında hiç sinyal olmayan "sessiz öğrenciler".
6. **Önce güvenlik, sonra YZ:** Kendine zarar, istismar veya şiddet işareti taşıyan vakada YZ tamamen devre dışı kalıyor ve karar uzmana geçiyor (kırmızı bayrak protokolü). Veliye otomatik bir şey gitmiyor.
7. **Veri okulda kalabilir:** Aynı sistem internet olmadan, dizüstündeki yerel modelle çalışıyor (demoda Wi-Fi kapatılarak gösteriliyor). Kamu kurulumunda öğrenci verisinin yurt dışına hiç çıkmaması bir yapılandırma seçeneği.
8. **Rehberin kapasitesine göre çalışan sistem:** Liste uzadıkça bırakılan bir alarm aracı değil; iş yükü okulun haftalık rehber kapasitesine göre kesiliyor, orta düzey vakalar sınıf öğretmenine skorsuz bir gözlem ve kısa bir öneri olarak gidiyor. Kapasite açığı da sayıyla görünür oluyor.
9. **Öğretmene etiket değil eylem:** Sınıf öğretmeni risk skoru ve check-in görmüyor; "son 3 haftada 5 gün özürsüz devamsızlık, ders çıkışında 2 dakika konuşun" gibi somut bir gözlem ve eylem görüyor. Öğretmen beklentisi etkisi tasarımla azaltılıyor [K56].
10. **Müdahale adaleti:** Adalet yalnızca modelin hata oranında değil, desteğin her gruba ne kadar ve ne kadar hızlı ulaştığında ölçülüyor; en büyük kayıp adımı ve o gruptaki aile engeli gösteriliyor. Eğitimde YZ adaleti literatürü ağırlıkla model hatasına odaklanıyor [K19]; süreç adaleti bizim katkımız.
11. **Çift yönlü veli kanalı:** Okul velinin neden gelemediğini (mesai, ulaşım, dil) ilk kez yapılandırılmış biçimde öğreniyor ve görüşmeyi velinin saatine taşıyabiliyor [K59].
12. **Yapısal sinyal:** Birlikte kötüleşen gruplar (servis güzergâhı, ders, gün) çoklu test düzeltmesiyle bulunuyor; sistem kaynaklı sorun tek tek çocukların riski gibi gösterilmiyor.
13. **Üç kaynaklı karar:** Model, Türkçe uyarlaması yapılmış geçerli bir ölçek [K57][K58][K61] ve öğretmen gözlemi yan yana; çeliştiklerinde sistem bunu söylüyor.
14. **Ölçülmüş güvenlik:** 40+ vakalık YZ güvenlik değerlendirme seti her LLM katmanında çalışıyor; sonuç jüriye tablo olarak gösteriliyor.
15. **Tahmin değil davranış:** Okul güvenliğinde şiddet tahmin modeli yerine endişe bildirimi ve insan ekibin yürüttüğü davranışsal tehdit değerlendirmesi [K64][K67]; damgasız destek ve bütün velilere aynı güvenli saklama bilgisi [K68].
16. **Gerçek veriyle sınanmış iddia:** Sorunun kendisi PISA 2022 Türkiye verisinde (7.250 öğrenci) önceden yazılmış analiz planıyla sınanıyor; model kalitesi güven aralıklarıyla raporlanıyor (`04` 14).
17. **Verinin kendisi de denetleniyor:** Öğrenci yanıtlarının kalitesi ölçülüyor ve tespit edicinin doğruluk oranı raporlanıyor [K77][K80]; zorbalık öz bildirimi rehber görüşmesiyle doğrulanıyor [K79]. Okul anketlerinin çoğu bunu yapmıyor.
18. **EUS ile rekabet değil, tamamlama:** KÖPRÜ, EUS'un ürettiği risk listesini girdi olarak alabilecek şekilde tasarlanıyor (gelecek faz entegrasyonu). Bu kamu tarafında satışı kolaylaştırıyor.

## 3. Jürinin muhtemel itirazları ve cevaplarımız
- **"Panorama zaten bunu yapıyor."** Evet, ve bu iyi bir haber: model ABD'de eyalet ölçeğinde satın alınıyor [K34], yani pazar gerçek. Bizim farkımız Türkiye'ye uyarlanmış bir ürün olmak: KVKK, açık uçlu veli dili (Türkçe, Arapça, İngilizce doğrulanmış), MEB YZ Etik Kılavuzu uyumu [K9], EUS'u tamamlama ve adaletin görünür olması.
- **"MEB EUS'u yapıyorsa siz neden varsınız?"** EUS tespit yapıyor. Kamuya açık bilgilere göre müdahale ve veli tarafı yok [K4][K5]. Ayrıca özel okullar (15.094 okul [K3]) EUS'un kapsamında değil. Bu, ilk müşteri segmentimiz.
- **"Veliye mesaj atmak zaten var."** Ham bildirim var. Eylem önerisi, kişiselleştirme ve insan onayı yok. Kanıt da mesaj içeriğinin önemli olduğunu söylüyor [K10][K11].
