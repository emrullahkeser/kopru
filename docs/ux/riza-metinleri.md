# Rıza Metinleri

> **Taslaktır. Gerçek alanda kullanılmadan önce hukukçu ve psikolojik danışman incelemesi gerekir** (ADR-016, `CLAUDE.md` 4.20). Hackathonda yalnızca sentetik kişilerle kullanılır.
> Davranış kaynağı: `docs/04` 2.2, 3.3, 3.4, 3.11. Sahibi: urun-ux.

## Ekran kuralları
- Önce **ortak bölüm**, ardından üç ayrı izin kartı gösterilir. Bir rıza metni = ortak bölüm + ilgili kart.
- Her kartta iki eşit görünümlü düğme vardır: "İzin veriyorum" ve "İzin vermiyorum". Önceden seçili kutu ve "hepsine izin ver" düğmesi yoktur.
- Ses tonu analizi izni, ses kaydı izni yoksa verilemez.
- Sürüm seçimi: `yas_grubu=ortaokul` → A; `lise` ve `universite` → B; veli → C.
- `{SES_SAKLAMA_GUN}` ve `{SLA_ACIL_DAKIKA}` sunucudan gelir. `SES_SAKLAMA_GUN=0` ise "yüklendikten {SES_SAKLAMA_GUN} gün sonra silinir" yerine "analiz bittikten sonra silinir" yazılır.
- `[18 yaş altı]` ile başlayan cümle yalnızca `resit_degil=true` ise gösterilir.
- Geri çekme onay penceresi: `metinler.md` 15. bölüm. `RIZA_SONRASI_METIN_SIL=false` ise oradaki seçenek cümle bu metinlerde de kullanılır.

---

## A. Öğrenci, ortaokul

### A.0 Ortak bölüm
**Karar senin**
Rehber öğretmeninle görüşürken bazı araçlar kullanılabilir. Bunun için sana üç ayrı soru soruyoruz. Birine evet, ötekine hayır diyebilirsin. Anlamadığın bir yer olursa önce rehber öğretmenine sor.

**Hayır dersen ne olur?**
Rehber öğretmeninle yine görüşürsün. Aldığın destek azalmaz. Rehberin kayıt yerine kendi notunu yazabilir.

**Velinin izni**
[18 yaş altı] Velinin de izin vermesi gerekir. İkinizden biri hayır derse o araç kullanılmaz.

**Kim görür?**
- Rehber öğretmenin: kaydını, görüşmenin yazısını, form yanıtlarını ve bilgisayarın dikkat çektiği noktaları görebilir. Rehberin değişirse yeni rehberin de görebilir.
- Velin: uygulamada yalnızca rehberinin onayladığı kısa mesajları görür. Kaydın, görüşmenin yazısı ve form yanıtların ona gösterilmez.
- Sen: görüşme tarihlerini, rehberinin onayladığı özeti ve hedeflerini görürsün. Bilgisayarın dikkat çektiği noktalar senin ekranında yer almaz. Merak edersen rehberine sorabilirsin.

**Her şey gizli kalır mı?**
Hayır, bir sınırı var. Sen ya da bir başkası zarar görebilecekse, kendine zarar vermekten söz edersen ya da birinin sana kötü davrandığı anlaşılırsa rehberin seni korumak için başka yetişkinlere veya kurumlara haber verebilir.

Böyle bir söz geçtiğinde bilgisayar rehberine acil uyarı gönderir. Rehberin uyarıya {SLA_ACIL_DAKIKA} dakika içinde bakmazsa yedek rehber öğretmen, o yoksa okuldaki bütün rehber öğretmenler de uyarıyı görür. Sana atanmış bir rehber yoksa uyarı hemen okuldaki bütün rehber öğretmenlere gider. Uyarıda adın, sınıfın, uyarının türü ve saati yazar; görüşmenin yazısı yer almaz.

**Fikrini değiştirirsen**
"Gizlilik ve rıza" sayfasından iznini istediğin zaman geri çekebilirsin. Nedenini açıklaman gerekmez. Aldığın destek azalmaz. Daha önce bir acil uyarı oluştuysa uyarının ve rehberinin takip kaydı (vaka kaydı) ile işlem kayıtları kalır; içlerinde görüşmenin yazısı yer almaz.

### A.1 Ses kaydı
**Görüşmemiz kaydedilsin mi?**
- **Ne olur?** Rehberin görüşmeyi kaydeder ve bilgisayara yükler. Bilgisayar konuşmayı yazıya çevirir, adları gizlemeye çalışır ve konuştuğunuz konuları rehberine gösterir. Bazen yanlış yazabilir ya da bir adı gizlemeyi kaçırabilir.
- **Nerede durur?** Ses ve görüşmenin yazısı bu sistemin çalıştığı bilgisayarda durur, internetteki bir yapay zekâya gönderilmez. Ses şifreli saklanır. Gizlenen bir adı rehberin, nedenini yazarak açabilir.
- **Ne kadar kalır?** Ses, yüklendikten {SES_SAKLAMA_GUN} gün sonra silinir. Adları gizlenmiş yazı, sen iznini geri çekene kadar kalır.
- **İznini geri çekersen:** Ses kayıtların, gizlenen adlar, ses tonu sonuçları, görüşmenin yazısı ve ondan hazırlanan kartlar silinir. Ses tonu analizi izni de biter. Form yanıtların, hedeflerin, rehberinin onayladığı özetler ve yazdığı notlar kalır.

### A.2 Ses tonu analizi
**Ses tonuna da bakılsın mı?**
- **Ne olur?** Bilgisayar yalnızca senin konuştuğun bölümlerde sesinin tonuna, hızına ve duraksamalarına bakar. Duygulara dair tahminler hesaplar ve sesini kendi önceki kayıtlarınla karşılaştırır.
- **Ne değildir?** Hastalık ya da sorun bulmaz, düşüncelerini okumaz, doğru söyleyip söylemediğini ölçmez. Yanılabilir; çocukların sesinde ne kadar doğru çalıştığı henüz bilinmiyor. Ses tonu tek başına öncelikli bir öneri başlatmaz. Kararı rehberin verir.
- **Kim görür?** Sonuçlar rehberinin ekranında görünür. Sözlerin ile sesin farklı yönde görünürse rehberine bir not çıkabilir; bu not, bunun birçok nedeni olabileceğini söyler. Sen ve velin bu sonuçları uygulamada görmezsiniz.
- **Ne kadar kalır?** Sonuçlar şifreli saklanır ve sen iznini geri çekene kadar kalır.
- **İznini geri çekersen:** Ses tonu sonuçları, karşılaştırma bilgisi ve duraksama ölçümleri silinir. Ses kaydın süresi bitene kadar, görüşmenin yazısı ve form yanıtların ise kalır.

### A.3 Formlar (ölçekler)
**Rehberin sana form gönderebilsin mi?**
- **Ne olur?** Rehberin sana, kendin ve okul yaşamın hakkında sorular içeren bir form gönderebilir. Formu kendin doldurursun. Her soruda ne kadar kaldığın da ölçülür.
- **Kim görür?** Yanıtlarını ve puanını rehberin görür. Sen kendi yanıtlarını görürsün, puanı görmezsin. Velin uygulamada ikisini de görmez.
- **Önemli:** Bazı yanıtlar, zarar görebileceğini düşündürürse acil uyarı oluşturabilir.
- **Ne kadar kalır?** Yanıtların şifreli saklanır ve sen iznini geri çekene kadar kalır.
- **İznini geri çekersen:** Form yanıtların ve puanların silinir. Görüşme verilerin kalır.

---

## B. Öğrenci, lise ve üniversite

### B.0 Ortak bölüm
**Karar senin**
Rehber öğretmeninle yaptığın görüşmelerde üç araç kullanılabilir: ses kaydı, ses tonu analizi ve formlar. Her biri için ayrı karar verirsin.

**İzin vermezsen**
Görüşmelerin sürer, aldığın destek azalmaz. Kayıt yapılmazsa rehberin kendi yazılı notunu tutabilir.

**Veli izni**
[18 yaş altı] 18 yaşından küçük olduğun için velinin de izni gerekir. İkinizden biri izin vermezse o araç kullanılmaz.

**Kim neyi görür?**
- **Rehber öğretmenin:** ses kaydını, adları gizlenmiş dökümü, form yanıtlarını ve puanlarını, bir de sistemin hazırladığı karar destek kartını. Rehberin değişirse yeni rehberin de bunlara erişebilir.
- **Velin:** uygulamada yalnızca rehberinin onayladığı mesajları. Kayıt, döküm, form yanıtları ve kart gösterilmez.
- **Sen:** görüşme tarihlerini, rehberinin onayladığı özetleri, hedeflerini ve kendi form yanıtlarını. Karttaki sinyaller ve takip bilgileri sana gösterilmez; bunları rehberine sorabilirsin.

**Gizliliğin sınırları**
Kendine veya başkasına zarar verme ihtimali ya da istismar şüphesi varsa rehberin, güvenliğin için ilgili kişi ve kurumlara bilgi verebilir.

Bu tür bir ifade geçtiğinde kural tabanlı bir denetim rehberine acil uyarı gönderir. Uyarı {SLA_ACIL_DAKIKA} dakika içinde görülmezse yedek rehber öğretmene, o yoksa okuldaki bütün rehber öğretmenlere de düşer. Sana atanmış bir rehber yoksa uyarı hemen bütün rehber öğretmenlere gider. Uyarıda adın, sınıfın, uyarının türü ve zamanı bulunur; görüşmenin metni bulunmaz. Kural bazen gereksiz uyarı verebilir, bazen bir ifadeyi kaçırabilir. Yardıma ihtiyacın varsa bunu doğrudan söylemen en güvenlisidir.

**Veliye giden mesajlar**
Rehberin veline mesaj hazırlarken yapay zekâdan taslak alabilir. Bunun için çevrimiçi bir yapay zekâ hizmetine takma ad, destek türü, önerilen adım ve görüşme tercihi gönderilebilir. Gerçek adın, okulunun adı, ses kaydın ve görüşmenin metni gönderilmez. Mesaj, rehberin onaylamadan veline görünmez.

**Kararını değiştirme**
İznini "Gizlilik ve rıza" sayfasından istediğin zaman, neden belirtmeden geri çekebilirsin. Bu, aldığın desteği azaltmaz. Daha önce oluşmuş acil uyarı, vaka (takip) ve işlem kayıtları kalır; bunlar görüşmenin metnini içermez. Silinen veri geri getirilemez.

### B.1 Ses kaydı
**Görüşmelerimin kaydedilmesine izin veriyorum**
- **Ne kaydedilir?** Rehberinle görüşmenin sesi. Kayıt yazıya çevrilir, kişi ve yer adları otomatik olarak gizlenir ve metinde geçen konular ile endişe ifadeleri rehberine gösterilir. Yazıya çevirme ve ad gizleme hata yapabilir; rehberin dökümü düzeltebilir.
- **Nerede işlenir?** Ses ve görüşme metni sistemin çalıştığı bilgisayarda işlenir; çevrimiçi bir yapay zekâ hizmetine gönderilmez. Ses şifreli saklanır. Gizlenen bir adı rehberin ancak gerekçe yazarak açabilir ve bu işlem kaydedilir.
- **Ne kadar saklanır?** Ses, yüklendikten {SES_SAKLAMA_GUN} gün sonra silinir. Adları gizlenmiş döküm ve kart, sen iznini geri çekene kadar kalır.
- **Geri çekersen silinenler:** Ses kayıtları, gizlenen adların gerçek karşılıkları, ses tonu ve duraksama sonuçları, adları gizlenmiş döküm ve ondan hazırlanan kartlar. Ses tonu analizi iznin de sona erer.
- **Kalanlar:** Form yanıtların, hedeflerin, onaylanmış özetler ve rehberinin yazılı notları.

### B.2 Ses tonu analizi
**Ses tonumun analiz edilmesine izin veriyorum**
- **Nedir?** Bir yapay zekâ modeli, yalnızca senin konuştuğun bölümlerde ses tonundan duygu olasılıkları hesaplar; perde, hız, enerji ve duraksamaları ölçer. Sonuç başkalarıyla değil, senin kendi olağan konuşmanla karşılaştırılır. Bunun için bir görüşmenin başında birkaç gündelik soru sorulur.
- **Ne değildir?** Tanı değildir. Ne düşündüğünü veya doğru söyleyip söylemediğini göstermez. Tek başına öncelikli bir öneri başlatmaz ve rehberinin yerine karar vermez.
- **Sınırları:** Model yetişkin ve oyuncu sesleriyle sınandı; çocuk ve genç konuşmasında ne kadar doğru olduğu bilinmiyor. Yorgunluk, hastalık veya utangaçlık da sonucu değiştirebilir.
- **Kim görür?** Sonuçlar rehberinin ekranında görünür; sana ve veline gösterilmez. Sözlerin ile ses örüntün farklı yönde görünürse rehberine, bunun yorgunluk veya utangaçlık gibi birçok nedeni olabileceğini belirten bir not gösterilebilir.
- **Ne kadar saklanır?** Hesaplanan değerler şifreli tutulur ve sen iznini geri çekene kadar kalır.
- **Geri çekersen silinenler:** Ses tonu sonuçları, karşılaştırma bilgisi ve duraksama ölçümleri. Kartlar bunlar olmadan yeniden hesaplanır.
- **Kalanlar:** Ses kaydı (saklama süresi bitene kadar), adları gizlenmiş döküm ve form yanıtların.

### B.3 Formlar (ölçekler)
**Bana form gönderilmesine izin veriyorum**
- **Nedir?** Rehberinin gönderdiği formu kendin doldurursun. Sorular okul yaşamın, alışkanlıkların ve nasıl hissettiğin gibi konularda olabilir; bazıları hassas gelebilir. Yanıtların ve her maddede geçen süre kaydedilir. Süre, formun rahat doldurulup doldurulmadığını anlamak için kullanılır.
- **Kim görür?** Yanıtlarını ve puanları rehberin görür. Sen kendi yanıtlarını görürsün, puanları görmezsin. Veline uygulamada gösterilmez.
- **Acil durum:** Kendine zarar verme düşüncesine işaret eden yanıtlar acil uyarı oluşturabilir.
- **Ne kadar saklanır?** Yanıtların şifreli tutulur ve sen iznini geri çekene kadar kalır.
- **Geri çekersen silinenler:** Form yanıtların ve puanların. **Kalanlar:** Görüşme verilerin.

---

## C. Veli

### C.0 Ortak bölüm
**Çocuğunuz için üç ayrı izin**
Rehber öğretmen, çocuğunuzla yaptığı görüşmelerde üç araç kullanabilir: ses kaydı, ses tonu analizi ve formlar. Amaç, çocuğunuzun ihtiyaç duyduğu desteği zamanında görebilmektir. Her izne ayrı karar verirsiniz. Çocuğunuzun da izin vermesi gerekir; ikinizden biri izin vermezse o araç kullanılmaz.

**İzin vermezseniz**
Çocuğunuz rehber öğretmenle görüşmeye devam eder ve aldığı destek azalmaz. Rehber öğretmen kayıt yerine yazılı not tutabilir.

**Kim neyi görür?**
- **Rehber öğretmen:** ses kaydını, adları gizlenmiş dökümü, form sonuçlarını ve sistemin hazırladığı karar destek kartını. Rehber öğretmen değişirse yeni rehber öğretmen de erişebilir.
- **Çocuğunuz:** görüşme tarihlerini, onaylanmış özetleri, hedeflerini ve kendi form yanıtlarını.
- **Siz:** rehber öğretmenin onaylayıp gönderdiği mesajları. Ses kaydı, döküm, form yanıtları ve analiz sonuçları size gösterilmez. Bu, çocuğunuzun rahat konuşabilmesi içindir. Sorularınızı rehber öğretmene iletebilirsiniz.

**Gizliliğin sınırları**
Çocuğunuzun kendine veya başkasına zarar verme ihtimali ya da istismar şüphesi varsa rehber öğretmen ilgili kişi ve kurumlara bilgi verebilir. Böyle bir durumda size sistemden otomatik mesaj gönderilmez; sizinle nasıl iletişim kurulacağını rehber öğretmen ve okulun koruma süreci belirler.

Bu tür bir ifade geçtiğinde rehber öğretmene acil uyarı düşer. Uyarı {SLA_ACIL_DAKIKA} dakika içinde görülmezse yedek rehber öğretmen, o yoksa okuldaki bütün rehber öğretmenler de görür. Çocuğunuza atanmış bir rehber öğretmen yoksa uyarı hemen hepsine gider. Uyarıda çocuğunuzun adı, sınıfı, uyarının türü ve zamanı bulunur; görüşmenin metni bulunmaz. Kural tabanlı bu denetim bir ifadeyi kaçırabilir veya gereksiz uyarı verebilir.

**Size gelen mesajlar**
Rehber öğretmen mesaj hazırlarken yapay zekâdan taslak alabilir. Bunun için çevrimiçi bir yapay zekâ hizmetine takma ad, destek türü, önerilen adım ve görüşme tercihi gönderilebilir. Çocuğunuzun gerçek adı, okulunun adı, ses kaydı ve görüşme metni gönderilmez. Mesajı rehber öğretmen onaylamadan görmezsiniz.

**Kararınızı değiştirme**
İzninizi "Çocuğum için rıza" sayfasından istediğiniz zaman, neden belirtmeden geri çekebilirsiniz. Bu, çocuğunuzun aldığı desteği azaltmaz. Daha önce oluşmuş acil uyarı, vaka (takip) ve işlem kayıtları kalır; bunlar görüşmenin metnini içermez. Silinen veri geri getirilemez.

### C.1 Ses kaydı
**Çocuğumun görüşmelerinin kaydedilmesine izin veriyorum**
- **Ne kaydedilir?** Çocuğunuzun rehber öğretmenle görüşmesinin sesi. Kayıt yazıya çevrilir, kişi ve yer adları otomatik olarak gizlenir, metinde geçen konular ve endişe ifadeleri rehber öğretmene gösterilir. Yazıya çevirme ve ad gizleme hata yapabilir.
- **Nerede işlenir?** Ses ve görüşme metni sistemin çalıştığı bilgisayarda işlenir; çevrimiçi bir yapay zekâ hizmetine gönderilmez. Ses şifreli saklanır. Gizlenen bir adı rehber öğretmen ancak gerekçe yazarak açabilir ve bu işlem kaydedilir.
- **Ne kadar saklanır?** Ses, yüklendikten {SES_SAKLAMA_GUN} gün sonra silinir. Adları gizlenmiş döküm ve kart, izin geri çekilene kadar kalır.
- **Geri çekerseniz silinenler:** Ses kayıtları, gizlenen adların gerçek karşılıkları, ses tonu ve duraksama sonuçları, adları gizlenmiş döküm ve ondan hazırlanan kartlar. Ses tonu analizi izni de sona erer.
- **Kalanlar:** Form yanıtları, hedefler, onaylanmış özetler ve rehber öğretmenin yazılı notları.

### C.2 Ses tonu analizi
**Çocuğumun ses tonunun analiz edilmesine izin veriyorum**
- **Nedir?** Bir yapay zekâ modeli, yalnızca çocuğunuzun konuştuğu bölümlerde ses tonundan duygu olasılıkları hesaplar; perde, hız, enerji ve duraksamaları ölçer. Sonuç başka çocuklarla değil, çocuğunuzun kendi olağan konuşmasıyla karşılaştırılır. Bunun için bir görüşmenin başında birkaç gündelik soru sorulur.
- **Ne değildir?** Tanı değildir. Çocuğunuzun ne düşündüğünü veya doğru söyleyip söylemediğini göstermez. Tek başına öncelikli bir öneri başlatmaz; kararı rehber öğretmen verir.
- **Sınırları:** Model yetişkin ve oyuncu sesleriyle sınandı; çocuk ve genç konuşmasında ne kadar doğru olduğu bilinmiyor.
- **Kim görür?** Sonuçlar rehber öğretmenin ekranında görünür; size ve çocuğunuza gösterilmez. Çocuğunuzun sözleri ile ses örüntüsü farklı yönde görünürse rehber öğretmene, bunun yorgunluk veya utangaçlık gibi birçok nedeni olabileceğini belirten bir not gösterilebilir.
- **Ne kadar saklanır?** Hesaplanan değerler şifreli tutulur ve izin geri çekilene kadar kalır.
- **Geri çekerseniz silinenler:** Ses tonu sonuçları, karşılaştırma bilgisi ve duraksama ölçümleri. Kartlar bunlar olmadan yeniden hesaplanır.
- **Kalanlar:** Ses kaydı (saklama süresi bitene kadar), adları gizlenmiş döküm ve form yanıtları.

### C.3 Formlar (ölçekler)
**Çocuğuma form gönderilmesine izin veriyorum**
- **Nedir?** Rehber öğretmen çocuğunuza, yaşına uygun bir form gönderebilir. Sorular okul yaşamı, alışkanlıklar ve nasıl hissettiği gibi konularda olabilir; bazıları sigara, alkol, madde kullanımı veya kendine zarar verme düşüncesi gibi hassas konulara değinebilir. Yanıtlar ve her maddede geçen süre kaydedilir.
- **Ne değildir?** Zekâ testi veya klinik tanı aracı değildir.
- **Kim görür?** Yanıtları ve puanları rehber öğretmen görür. Çocuğunuz kendi yanıtlarını görür. Size uygulamada gösterilmez.
- **Acil durum:** Kendine zarar verme düşüncesine işaret eden yanıtlar acil uyarı oluşturabilir.
- **Ne kadar saklanır?** Yanıtlar şifreli tutulur ve izin geri çekilene kadar kalır.
- **Geri çekerseniz silinenler:** Form yanıtları ve puanları. **Kalanlar:** Görüşme verileri.

---

## Uzman incelemesinde sorulacaklar
1. Ses tonu analizi için verilen açık rıza geçerli ve yeterli mi; "biyometrik veri" sayılır mı?
2. Çevrimiçi yapay zekâ hizmetine takma adlı alan gönderimi ayrı bir aktarım rızası ister mi (KVKK md. 9, ADR-016)?
3. Acil uyarı, vaka ve işlem kayıtları rıza geri çekildikten sonra ne kadar saklanabilir (ADR-045)?
4. Döküm, kart, akustik değerler ve form yanıtları için üst saklama süresi ne olmalı? Planda yalnızca sesin süresi tanımlı.
5. Ortaokul metni bu yaş grubunca anlaşılıyor mu; zarar ve istismar anlatımı uygun mu?
