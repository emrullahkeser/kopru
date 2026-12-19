# 08 — Sorgulama Becerisi ve Jüri Hazırlığı

> **Bu belgenin amacı:** Neyi neden kullandığımızı, nerede avantajlı ve nerede dezavantajlı olduğunu açıkça ortaya koymak. Ekipteki herkes bu belgeyi sunumdan önce okumalı.

## 1. Kararlarımızın artısı ve eksisi
| Karar | Artısı | Eksisi | Eksiyi nasıl yönetiyoruz |
|---|---|---|---|
| Risk için LLM değil lojistik regresyon | Şeffaf, açıklaması kayıpsız, denetlenebilir, ucuz | Etkileşimleri yakalayamaz; GBM'e göre biraz daha düşük AUC olabilir | UCI'de iki modeli karşılaştırıp farkı sayıyla gösteriyoruz [K21] |
| LLM yalnızca taslak üretir, insan onaylar | Hata ve zarar riski düşük; öğretmen iş yükü azalır [K16] | Rehberin onay kuyruğu birikebilir | Onay ekranında tek tıkla onay ve düzenleme; şablonla hızlı yol |
| Veliye skor gösterilmez | Damgalama ve kendini gerçekleştiren kehanet riskini azaltır | Şeffaflık talebi: "çocuğum hakkında ne düşünülüyor?" | Veli "durum + adım" görür; talep ederse rehberle görüşme hakkı |
| Hassas grup değişkenleri modele girmez | Doğrudan ayrımcılığı engeller | Dolaylı değişkenler (proxy) yanlılığı taşıyabilir; ayrıca adaleti düzeltmek zorlaşır | Denetimde grupları ölçüyoruz ve panelde gösteriyoruz [K19][K20] |
| Duyarlılığı önceleyen eşik | Riskli öğrenciyi kaçırmayız | Yanlış pozitif artar; rehberin yükü artar | Kapasite odaklı triyaj yükü sınırlıyor; adalet panelinde YPO ve YNO birlikte izleniyor |
| Yöneticiye eşik kaydırıcısı vermemek | Göçmen öğrenciyi "daha az alarm" uğruna desteksiz bırakmayı ve gruba özel eşiği engelliyor | Hızlı bir "düzeltme" düğmesi yok; düzeltme yeniden eğitim gerektiriyor | Yanlılık kaynağı teşhisi + hazır aday model (v2) + salt okunur "ne olur?" simülasyonu |
| Öğretmene skor göstermemek | Beklenti etkisi ve damgalama azalıyor [K56] | Öğretmen "neden bu öğrenci?" diye sorabilir; şeffaflık talebi | Öğretmen somut gözlemi (gün sayısı, not) görüyor; ayrıntı için rehbere danışıyor |
| Zekâ testi yerine geçerli aidiyet/bağlılık ölçeği | Değiştirilebilir ve eyleme dönük etkenleri ölçüyor; damgalama ve dil yanlılığı riski düşük; okulda uygulanabilir | Ölçek kendi beyanı; öğrenci yanıltabilir; Türkçesi sınırlı öğrencide geçerlik belirsiz | Üçgenleme (tek başına karar vermiyor), gönüllülük, ölçek puanının gruplara göre dağılımı izleniyor |
| Yapısal sinyal | Sistem kaynaklı sorunu bireye yüklemiyor | Çoklu testte yanlış alarm riski | Benjamini-Hochberg, en küçük grup şartı, yanlış sinyal oranının ölçülmesi |
| Rehber kapasitesine göre kota | Sistem kullanılabilir kalıyor, alarm yorgunluğu yok | Kota dışında kalan yüksek düzeyli öğrenci bekleyebilir | Bekleyenler görünür ve öğretmen takibinde; rehber elle öne alabiliyor; kapasite açığı yöneticiye raporlanıyor |
| Veliye şifresiz bağlantı | Giriş engeli kalkıyor; kayıt ve uygulama yok | Bağlantı iletilirse başkası açabilir | Ayrı kanaldan kod, tek kullanım, 72 saat, kilit; ekranda skor ve check-in zaten yok |
| Sentetik veri | KVKK uyumlu, hemen kullanılabilir | Gerçeklik iddiası yok | Açık çerçeveleme, model kartı, UCI karşılaştırması |
| Claude API (bulut LLM) | Türkçe/Arapça kalite, structured outputs, hız | Veri yurt dışına çıkıyor; kota, maliyet ve internet bağımlılığı | Takma adlı özet; 4 katmanlı zincir (Claude → yerel model → önbellek → şablon) |
| Yerel model katmanı (Ollama) | İnternetsiz çalışma; veri makineden çıkmıyor; kamu hikâyesi | Türkçe/Arapça kalitesi daha düşük [K46]; GPU ve ~9 GB model dosyası gerekiyor | Yalnızca yedek katman; aynı doğrulayıcı ve insan onayı; rehbere "Yerel model" rozeti |
| Açık uçlu dil desteği (2 doğrulanmış, gerisi deneysel) | Türkiye'deki her dil grubundan aileye ulaşma; eşitlik | Deneysel dilleri anadili konuşan biri kontrol etmedi | "Deneysel" etiketi + Türkçe geri çeviri; geri çevirinin de kusursuz olmadığını söylüyoruz |
| Kırmızı bayrakta YZ'yi kapatmak | Çocuk güvenliği; kararı uzmana bırakmak | Kural listesi her işareti yakalayamaz; yanlış alarm rehberi yorabilir | Geniş liste (yanlış alarm tercih edilir); "kriz tespit aracı değil" diye çerçeveleme |
| Her şeyin tek dizüstünde çalışması | Ağ ve barındırma riski yok; okul içi kurulumun provası | Jüri uygulamayı kendi cihazından açamaz | Hotspot + QR ile telefonda gösterim; açık anlatım: "yerel sunucu, aynı konteynerler" |
| Next.js + FastAPI (iki dil) | Her katman kendi güçlü ekosisteminde | Entegrasyon yükü | OpenAPI'den tipli istemci; tek `docker compose up` |

## 1.5 Sorunu somut durumlarla anlatmak
Sunumda sorun sayılarla değil, sistemin bugün kaçırdığı **somut durumlarla** anlatılmalı. Aşağıdakiler kurgusal persona örnekleri; her biri bir kanıta veya tasarım kararına bağlı.

| Durum | Bugün ne oluyor | KÖPRÜ'de ne değişiyor | Eşitlikle bağı |
|---|---|---|---|
| **Deniz, 9. sınıfa yeni geçmiş;** devamsızlığı 3 haftada arttı | e-Okul'da "6 gün" yazıyor, kimse bunu bir vaka olarak görmüyor [K36] | Öğretmen skorsuz bir gözlem kartı görüyor, rehbere danışıyor; triyajla rehberin haftalık listesine giriyor, plan çıkıyor | Liseye geçiş terk riskinin en yüksek olduğu eşik; MEB'in sistemi de bu yüzden 9. sınıfı hedefliyor [K4] |
| **Velisi notları olduğundan iyi sanıyor** | Ham tabloya bakmıyor veya yorumlayamıyor | "Matematikte iki düşük not var; perşembe öğretmenle 10 dakika görüşebilirsiniz" | Bilgiye en az ulaşan aile çoğunlukla dezavantajlı aile; mesaj bu açığı kapatıyor [K10][K11] |
| **Velisi Türkçe okuyamıyor** | Okulun mesajı yerine ulaşmıyor | Mesaj velinin seçtiği dilde (Arapça, Farsça, Rusça, Türkmence...); rehber Türkçe karşılığını görüp onaylıyor | Dil yüzünden geride kalan aile [K48][K49][K53] |
| **Ailenin servis parası yok** | Devamsızlık "ilgisizlik" diye okunuyor | Plan, belediyenin ücretsiz servisini veya burs başvurusunu öneriyor (M11) | Kopuşun ekonomik sebebi görünür oluyor |
| **Rehberin 400 öğrencisi var** | En gürültülü vakaya koşuyor | Öncelik sıralı liste ve hazır plan taslağı | Sessiz öğrenci de görülüyor |
| **Notları iyi ama yalnızlaşan öğrenci** | Not odaklı sistem onu görmüyor | Check-in'de aidiyet düşüşü sinyal veriyor; check-in doldurmayan "sessiz öğrenciler" listesine düşüyor (M13) | Aidiyet kaybı çoğu zaman akademik düşüşten önce geliyor [K40] |
| **Model göç geçmişli öğrencileri fazla işaretliyor** | Kimse fark etmiyor, damgalama başlıyor | Adalet panelinde fark ve kaynağı (Türkçe notu) görünüyor; eşik oynatılmıyor, özellik düzeltilmiş model öneriliyor | Algoritmanın kendisinin eşitsizlik üretmemesi [K19][K20] |

## 2. Kanıtların sınırlarını biliyoruz
- **Bergman ve Chan** ABD'de, tek bir ilçede yapıldı. Standart testlerde etki görülmedi, yalnızca not ve devamda etki var [K11]. Bizim iddiamız da "terki önler" değil, "**devam ve ders başarısını iyileştirmeye dönük kanıtlı bir kanalı** Türkiye'ye uyarlar."
- **Oregon EIIS çalışması** randomize değil ve yalnızca ilk yıla bakıyor [K13]. Yine de "yalnızca tespit yetmez" yönünde tutarlı bir sinyal veriyor.
- **Bastani çalışması** tek bir lisede, tek bir derste ve YZ'nin yeni olduğu bir dönemde yapıldı [K17]. Bizim çıkardığımız ders genel bir ilke: YZ'nin doğrudan cevap vermesi yerine insan denetimli taslak.
- **EEF denemesi** ders hazırlığı hakkında [K16]. Müdahale planı yazımına genellemek bir varsayım ve öyle söylüyoruz.
- **Erken okul terki oranı** Eurostat'ın ikincil aktarımından alındı [K2]. Birincil tablodan teyit edilmeli.

## 3. Bilerek yapmadıklarımız
- Duygu analizi veya yüz tanıma gibi gözetim teknolojileri kullanmıyoruz. AB YZ Yasası eğitim kurumlarında biyometrik veriden duygu çıkarımını yasaklıyor [K60]; Türkiye'de bağlayıcı değil ama doğru ölçüt.
- Zekâ testi ve klinik tarama aracı kullanmıyoruz (ADR-024); yerine Türkçe uyarlaması olan aidiyet ve okula bağlılık ölçekleri var.
- Teşhis koyan bir "YZ psikolog" yapmıyoruz. Check-in yalnızca rehbere sinyal veriyor.
- Öğrencinin sosyal medyasını veya konum verisini kullanmıyoruz.
- Otomatik mesaj göndermiyoruz; her mesajda insan onayı var.
- Kırmızı bayrak taşıyan vakada YZ kullanmıyoruz ve veliye otomatik bildirim yapmıyoruz.

## 4. Olası jüri soruları ve cevaplarımız (39 soru)
1. **"MEB EUS'tan farkınız ne?"** EUS riski tespit ediyor; kamuya açık bilgilere göre müdahale, veli ve etki takibi katmanı yok [K4][K5]. Biz tespitten sonrasını yapıyoruz ve EUS'u girdi olarak alabilecek şekilde tasarlıyoruz.
2. **"Panorama zaten var."** ABD'de var ve satın alınıyor [K34]; bu pazarın gerçek olduğunu gösteriyor. Türkiye'ye özgü KVKK, dil, MEB etik uyumu ve görünür adalet bizim farkımız.
3. **"Modeliniz gerçek veriyle mi eğitildi?"** Hayır, bilerek. Reşit olmayanların verisi demo için kullanılamaz. Hat UCI'deki gerçek bir veri setinde doğrulandı; o verinin bağlam farkını da söylüyoruz [K21].
4. **"Modeliniz göçmen çocuklara haksızlık ediyorsa?"** İşte bunu göstermek için adalet paneli var. Gruplar arası duyarlılık ve YPO farkını ölçüyoruz, eşiği canlı olarak değiştirip etkisini gösteriyoruz [K20].
5. **"Neden derin öğrenme yok?"** Bu veri boyutunda ve bu karar türünde yorumlanabilirlik doğruluktan daha değerli. GBM karşılaştırmasıyla ne kaybettiğimizi sayıyla gösteriyoruz.
6. **"LLM halüsinasyon görürse?"** LLM'e karar verdirmiyoruz. Yalnızca katalogdan seçim yapıp metin yazıyor. Çıktı şemayla doğrulanıyor ve insan onayından geçiyor. Katalog dışı bir müdahale önerirse şema reddediyor.
7. **"Veri yurt dışına çıkıyor, KVKK?"** Demoda bütün veri sentetik. Gerçek kullanımda takma adlı veri de kişisel veri sayılır ve Claude'a gönderim KVKK md. 9 kapsamında yurt dışına aktarımdır; bunun için standart sözleşme ve bildirim gerekir [K52]. Alternatifi, yalnızca yerel katmanla çalışmak. LLM'e ad ve kimlik bilgisi zaten gitmiyor. Yerel model katmanı MVP'de çalışıyor; kamu kurulumunda yalnızca yerel katmanla, veri okuldan hiç çıkmadan çalışılabiliyor [K33].
8. **"Etkiyi nasıl ölçeceksiniz?"** Pilotta okul içi kontrollü tasarım yapılacak. Bergman çalışmasındaki gibi devam ve dersten kalma sonuç değişkeni olacak [K10].
9. **"Veliler mesajı okumazsa?"** Okunma ve yanıt oranı huni panelinde izleniyor. Gelecek fazda SMS ve sesli mesaj. Kanıt, kısa ve sık mesajın etkili olduğunu gösteriyor [K11][K12].
10. **"Rehber öğretmen zaten çok yoğun, bir araç daha mı?"** Amaç yük eklemek değil, azaltmak. Sistem rehbere haftalık kapasitesinden fazla vaka vermiyor (varsayılan 8, okul ayarlar); orta düzey vakalar sınıf öğretmenine kısa bir öneri olarak gidiyor; plan ve mesaj taslağı hazır geliyor. Kapasiteyi aşan öğrenci sayısı da yöneticiye raporlanıyor; bu, ek rehber ihtiyacının verisi [K16][K24].
11. **"Öğrencinin kendisi ne görüyor?"** Skor görmüyor. Check-in, hedefler ve rehberine yazma imkânı görüyor.
12. **"Yanlış pozitifin bedeli ne?"** Gereksiz bir rehber görüşmesi. Yanlış negatifin bedeli ise kaçırılan bir öğrenci. Eşik bu asimetriye göre seçildi. Yanlış pozitifin rehbere yükü triyajla sınırlanıyor; eşik bir grup için ayrıca değiştirilmiyor (bkz. 25. soru).
13. **"Nasıl para kazanacaksınız?"** Önce özel okullara öğrenci başına SaaS, sonra kamu pilotları. LLM birim maliyeti okul başına ayda birkaç dolar [K38].
14. **"Bunu 24 saatte siz mi yaptınız, YZ mi?"** Mimariyi, kararları ve ödünleşimleri biz verdik ve [DECISIONS.md](DECISIONS.md) dosyasında belgeledik. Kodlamada ajanları rol sınırlarıyla yönettik (09 numaralı belge). Her ekip üyesi kendi katmanını açıklayabiliyor.
15. **"Arapça mesajı kim kontrol etti?"** (Bulunduysa) anadili konuşan biri. Bulunamadıysa "deneysel" olarak etiketledik. Rehber her yabancı dildeki mesajı Türkçe geri çevirisiyle birlikte görüyor. Bunu saklamıyoruz.
16. **"Sistem çökerse?"** Canlı gösteriyoruz: Wi-Fi'ı kapatıyoruz, plan yerel modelden geliyor; o da kapanırsa önbellek ve şablon devreye giriyor.
17. **"Neden okul terki? MEBİ gibi bir öğrenme platformu daha kolay değil mi?"** Kolay ama MEBİ ücretsiz ve yaygın [K6]. Karar matrisinde özgünlük ve kanıt gücü bu alanı öne çıkardı (02 numaralı belge).
18. **"Türkiye'de erken terk zaten düşüyor, sorun çözülüyor mu?"** On yılda yarıdan fazla düştü ama hâlâ AB ortalamasının iki katı ve Avrupa'da birinci [K2]. Geriye kalanlara ulaşmak, son kilometre gibi en zor kısım.
19. **"Duygusal check-in verisi hassas değil mi?"** Evet, özel nitelikli veri gibi ele alıyoruz [K33]. Check-in cevaplarını yalnızca rehber görüyor; öğretmen ve veli hiç görmüyor; yönetici yalnızca en az 5 kişilik toplu sayıları görüyor. Check-in gönüllü ve veli mesajına hiç girmiyor. Her erişim loglanıyor.
20. **"Ölçeklenirse ilk ne kırılır?"** LLM çağrı hacmi ve veri entegrasyonu. Kuyruk, batch işleme, önbellek ve CSV/API içe aktarma planlandı (04 numaralı belge, 11. bölüm).

21. **"Uygulamanız bulutta mı?"** Hayır, demo bu dizüstündeki yerel sunucuda, üretimde kullanılacak aynı konteynerlerle çalışıyor. Bu bilinçli: okul içi kurulum ve "veri okulda kalır" senaryosunun provası.
22. **"Öğrenci kendine zarar vereceğini yazarsa sisteminiz ne yapar?"** YZ o vakada tamamen kapanır. Vaka rehberin ekranına "acil" olarak düşer, okulun koruma süreci hatırlatılır, öğrenciye 112 ve ALO 183 bilgisi gösterilir [K51]. Veliye otomatik bir şey gitmez, çünkü bazı durumlarda veliye haber vermek çocuğu riske atabilir. Bu bir kriz tespit aracı değil; kural listesi her işareti yakalayamaz.
23. **"Hangi dilleri destekliyorsunuz?"** Veli her dili seçebiliyor; sabit liste yok. Türkiye'de Arapçanın yanında Farsça, Rusça, Ukraynaca, Türkmence, Özbekçe, Azerice konuşan aileler var [K53]; Kurmancî de MEB'de seçmeli ders [K50]. Ama yalnızca Türkçe, Arapça ve İngilizceyi "doğrulanmış" sayıyoruz; diğerleri deneysel etiketli ve rehber Türkçe geri çeviriyle onaylıyor. En geniş etkili çözüm yine kolay okunur Türkçe.
24. **"Yerel model Claude kadar iyi mi?"** Hayır ve öyle iddia etmiyoruz. Türkçede açık modellerin belirgin biçimde zayıf kaldığını gösteren ölçümler var [K46]. Yerel model, internet yokken akışın durmaması için bir güvenlik ağı; çıktısı aynı denetimden ve insan onayından geçiyor.

25. **"Göçmen öğrencilerde yanlış alarm fazlaysa neden onlar için eşiği yükseltmiyorsunuz?"** Çünkü eşiği yükseltmek yanlış alarmı azaltır ama o gruptaki gerçekten riskli öğrenciyi de kaçırır; yani "daha az haksızlık" derken desteği kesmiş oluruz. Gruba özel eşik ayrıca grup bilgisini karar anında kullanmak demek; dil ve etnik köken temelli ayrımcılık yasağı eğitimi de kapsıyor [K55]. Biz farkın kaynağını buluyoruz (demoda Türkçe dersi notu) ve özelliği düzeltilmiş bir modeli öneriyoruz. Demodaki oranlar sentetik verinin bilinçli mekanizmasından geliyor; gerçek okullar için bir iddia değil.
26. **"Öğrenci check-in'e neden dürüst cevap versin? Rehber ailesini arar."** Check-in'in başında kimin neyi göreceği açıkça yazıyor; aile ve öğretmen görmüyor. Tek istisna hayati tehlike ve bunu saklamıyoruz, çünkü mutlak gizlilik sözü verilemez. Öğrenci "önce yalnızca rehberle konuşmak istiyorum" diyebiliyor; o durumda rehber veliye mesaj onaylamadan önce öğrenciyle görüştüğünü kaydetmek zorunda.
27. **"Öğretmen neden skoru görmüyor? Daha şeffaf olmaz mı?"** Öğretmen beklentisinin öğrenci performansını etkileyebildiği biliniyor [K56]. "Bu öğrenci %80 riskli" bilgisi öğretmene bir eylem vermiyor, bir etiket veriyor. Öğretmen somut gözlemi (gün sayısı, not) ve ne yapabileceğini görüyor; model açıklamasını rehber görüyor.
28. **"Veriyi kim girecek?"** Kimse yeniden girmeyecek. Okul idaresi elindeki dosyayı CSV/Excel olarak yüklüyor; sistem sütunları eşliyor, hatalı satırları gösteriyor, kimlik numarası gibi gereksiz sütunları reddediyor. e-Okul'un açık bir API'si olmadığı için doğrudan entegrasyon kurumsal izin gerektiriyor; o gelecek faz.
29. **"Veli e-Okul'a bile giremiyor, sizinkine nasıl girecek?"** Şifre yok, kayıt yok, uygulama yok. Okulun verdiği tek kullanımlık bağlantı ve kısa bir kodla tek bir kart açılıyor: velinin dilinde mesaj ve iki-üç büyük düğme.

30. **"Bu bir okul terki aracı değil mi? Neden Tema 3 diyorsunuz?"** Okul terki uzun vadeli hedefimiz. Ama bir yarışmada "terki azalttık" diyemeyiz; bu yüzden kalitemizi çözdüğümüz her alt sorunun ölçülebilir sonucuyla gösteriyoruz. Çözdüğümüz şey öğrencinin etrafındaki kopukluk: veliyi ortak yapan çift yönlü kanal, öğretmeni yormayan triyaj ve desteğin her gruba eşit ulaşıp ulaşmadığını ölçen adalet. Bunlar Tema 3'ün üç alanı.
31. **"Neden zekâ testi veya psikolojik test kullanmıyorsunuz? Daha bilimsel olmaz mı?"** Bilimsel ölçümü kullanıyoruz, ama doğru aracı seçerek. Zekâ testi değişmeyen bir özelliği ölçer, ne yapılacağını söylemez; okul terkini ise değiştirilebilir etkenler (devam, aidiyet, bağlılık) belirler. Zekâ testleri dil ve kültür yükü taşır, iki dilli çocukta yeteneği düşük gösterebilir [K63]; yani tam ölçmeye çalıştığımız yanlılığı büyütür. Uygulanması RAM'ın uzman kurulunun işidir [K62]. Bunun yerine Türkçe uyarlaması yapılmış aidiyet ve okula bağlılık ölçeklerini [K57][K58][K61] üçüncü bağımsız kaynak olarak kullanıyoruz.
32. **"Müdahale adaleti ne demek, model adaletinden farkı ne?"** Model iki grubu aynı doğrulukla işaretlese bile destek birine geç veya hiç ulaşmayabilir. Biz huniyi gruba göre kırıyoruz ve en büyük kayıp adımını gösteriyoruz; demoda bu, Arapça mesaj alan ailelerin mesajı okuyup görüşmeye gelememesi ve en sık engelin mesai saati olması.
33. **"Yapısal sinyal yanlış alarm üretmez mi? Onlarca grubu test ediyorsunuz."** Ediyoruz, bu yüzden çoklu test düzeltmesi (Benjamini-Hochberg) uyguluyor, en az 5 kişilik grup ve en az 4 etkilenen öğrenci şartı koyuyoruz. Örüntü kurulmamış sentetik veride yanlış sinyal oranını testle ölçüyoruz. Sinyal kanıt değil; sebebi yönetici araştırıyor.
34. **"YZ güvenliğini nasıl kanıtlıyorsunuz?"** Kırk vakadan fazla bir saldırı ve hata setimiz var: istem enjeksiyonu, kişisel veri sızıntısı, teşhis dili, dil bazında anlam kayması, kırmızı bayrağın argoyla atlatılması. Set her LLM katmanında çalışıyor ve sonuç tablosunu gösteriyoruz; geçemediğimiz vakaları da saklamıyoruz.

35. **"Okul saldırılarını önceden tahmin eden bir modeliniz var mı?"** Bilerek yok. ABD Gizli Servisi 41 saldırıyı inceledi ve saldırganın bir profili olmadığını yazdı [K64]. Çok nadir bir olayı tahmin etmeye çalışan bir model, yüksek doğrulukla bile her okulda masum çocukları işaretler. Kanıtın gösterdiği yol başka: saldırganların hepsi önceden endişe verici davranış göstermiş, %77'si niyetini paylaşmış. Biz bu davranışın bildirilmesini kolaylaştırıyor ve insan ekibin yapılandırılmış değerlendirmesine bağlıyoruz; bu yaklaşım uzaklaştırmaları da azaltıyor [K67].
36. **"Çocuğu onun haberi olmadan mı izliyorsunuz?"** Hayır. Gizlenen etiket, izleme değil. Öğrenci kendisine "tehdit" veya "risk" dendiğini görmez; yalnızca olağan bir rehberlik görüşmesi görür. Mesaj, sosyal medya veya kamera taraması yok; olsaydı hem KVKK ve çocuk hakları açısından savunulamazdı hem de işe yaramazdı.
37. **"Sunumdaki sayılar gerçek mi, sentetik mi?"** İkisini ayırıyoruz. Sorunun gerçekliğini PISA 2022 Türkiye verisinde (196 okul, 7.250 öğrenci) önceden yazdığımız analiz planıyla, ağırlıklı lojistik regresyon ve güven aralıklarıyla sınadık [K72]. Model kalitesini gerçek UCI verisinde bootstrap güven aralıklarıyla raporluyoruz. Demo ekranındaki oranlar ise sentetik verinin kurulu mekanizmasından geliyor ve bunu ekranda yazıyoruz. Okuldaki gerçek etki ancak pilotla ölçülür; onu sonuç değil, ölçüm planı olarak sunuyoruz.

38. **"Öğrenci ankete yanlış cevap verirse ne olacak?"** Bunu bekliyoruz ve ölçüyoruz. Her yanıt setinin bir kalite durumu var: yönerge maddesi, düz çizgi, ters madde tutarlılığı ve dil grubuna göre ayarlanmış hız eşiği [K77][K78][K83]. Şüpheli veri karardaki ağırlığını kaybeder, ama öğrenci suçlanmaz. Tespit edicinin doğruluğunu bilinen oranda bozuk yanıt ekleyerek ölçüyor, PISA 2022 Türkiye verisinde taramanın sonuçları değiştirip değiştirmediğine bakıyoruz [K80].
39. **"Zorbalık verisi nasıl doğrulanıyor?"** Tek kaynağa güvenmiyoruz. ABD'de rehber görüşmesiyle takip edilen öz bildirimlerin yalnızca %56'sı doğrulandı [K79]. Bizde öz bildirim, endişe bildirimi, öğretmen gözlemi, devamsızlık örüntüsü ve rehber görüşmesi yan yana duruyor; rehber görüşme sonucunu kaydediyor ve okulun doğrulanma oranı izleniyor. Akran adlandırma anketi bilerek yok.

## 5. Puanlamada önemli olabilecek ek noktalar (tahmin)
- **Etik ve veri güvenliği:** çocuk verisi olduğu için jürinin hassas olması bekleniyor.
- **Demonun kesintisiz akması:** demo modu ve yedek video hazır.
- **Erişilebilirlik:** WCAG AA, mobil uyum, velinin dili.
- **Ölçülebilir etki metrikleri:** huni ve pilotta neyin ölçüleceği.
- **Hikâye:** tek bir persona (Deniz) üzerinden akan bir anlatım.
- **Ekip hakimiyeti:** her üye kendi katmanını 30 saniyede anlatabilmeli.
