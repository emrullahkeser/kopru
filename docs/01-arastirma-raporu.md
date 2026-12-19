# 01 — Araştırma Raporu: İki Tema, 12 Alan

> **Not (20.12.2026):** Ürün kapsamı değişti (ADR-032). Bu belge ilk araştırmadır; okul terki ve aile katılımı bulguları problem tanımında hâlâ geçerlidir. Geçerli mimari `docs/04`.

> **Bu belgenin amacı:** İki alt temadaki 12 alanı aynı ölçütlerle taramak. Her alan için dört soruya cevap arandı:
> 1. Türkiye'de ölçülebilir bir sorun var mı?
> 2. Çözüm yaklaşımının işe yaradığına dair kanıt var mı?
> 3. Sahada kim var (devlet, şirket, STK)?
> 4. 24 saatte, çok rollü ve web tabanlı bir MVP'ye dönüşebilir mi?
>
> Kaynaklar [K#] biçiminde [kaynakca.md](kaynakca.md) dosyasına bağlanıyor. Doğrulanamayan rakamlar ayrıca etiketlendi.

---

## 0. Genel tablo: Türkiye eğitim sistemi
- **Ölçek:** 2025-2026'da 17.704.308 öğrenci, 75.012 okul (15.094'ü özel) ve 1.211.799 öğretmen var [K3]. 14-17 yaş grubunda okullaşma %87,09 [K3]. Yani bu yaş grubunda her 100 gençten yaklaşık 13'ü örgün ortaöğretimin dışında.
- **Erken okul terki:** 18-24 yaşta Türkiye %17,9 (2025) ile Avrupa'da ilk sırada. AB ortalaması %9,1, AB'deki en yüksek oran Romanya'da %15,5 [K1][K2]. Gidişat iyi yönde: oran 2015'te %36,4'tü, on yılda yarıdan fazla düştü [K2]. Ama hâlâ AB ortalamasının iki katı.
- **Başarı:** PISA 2025'te Türkiye fen (494) ve okumada (472) OECD ortalamasını geçti, matematikte (462) ortalamaya yaklaştı [K23]. Bu iyileşme "akademik içerik" alanındaki boşluğun daraldığını gösteriyor. Asıl sorun giderek **sistemden kopan ve geride kalan öğrenciye** kayıyor. PISA 2022'de sosyoekonomik açıdan en üst ve en alt çeyrek arasında matematikte yaklaşık 82 puan fark olduğu aktarılıyor [K22, ikincil].
- **Politika zemini:** MEB'in 2025-2029 YZ Politika Belgesi (4 hedef, 15 politika, 40 eylem), YZ Etik Kurulu ve YZ Etik Kılavuzu yürürlükte [K7][K8][K9]. Bunun iki anlamı var: kamu YZ'ye açık, ve etik uyum bir sunum süsü değil, satın alma şartı.

---

## Alt Tema 2 — Her Öğrenciye Kendi Yolu

### 2.1 Kişiselleştirilmiş Eğitim
- **Sorun:** Sınıf içi seviye farkı ve öğretmenin bireysel takip kapasitesi sınırlı. Öğretmen başına öğrenci sayısı ortaöğretimde 12, ilkokulda 17 [K3].
- **Kanıt:**
  - Nijerya'da öğretmen gözetiminde 6 haftalık GPT-4 destekli programda bileşik skor yaklaşık 0,31 SS arttı [K28].
  - Türkiye'de bir lisede yapılan RCT'de korkuluksuz ChatGPT erişimi pratikte performansı %48 artırdı ama sınavda %17 düşüşe yol açtı. Öğretmen istemleriyle sınırlandırılmış "GPT Tutor" ise zararı ortadan kaldırdı [K17][K18].
  - **Çıkarım:** Kişiselleştirme ancak pedagojik korkuluklarla işe yarıyor.
- **Sahada kim var:** MEB'in MEBİ platformu öğrenme izine göre plan çıkarıyor ve KANKA asistanını sunuyor [K6]. Devletin ücretsiz, güçlü ve yaygın bir ürünü var.
- **Hackathon değerlendirmesi:** Teknik olarak kolay, ama özgünlük zor. Jüri büyük ihtimalle "MEBİ'den farkı ne?" diye soracak.

### 2.2 Ücretsiz Sınav Hazırlığı
- **Sorun:** Özel kurs ve dershane maliyeti fırsat eşitsizliği yaratıyor.
- **Sahada kim var:** MEBİ'de TYT/AYT/YDT ve LGS denemeleri, tarama testleri, video çözümler ve hedef sıralama raporları var [K6]. Ayrıca Destekleme ve Yetiştirme Kursları (DYK) 469.140 öğrenciye ulaşmış (habere göre) [K4].
- **Hackathon değerlendirmesi:** Pazarın en kalabalık köşesi. Ayırt edici bir katman bulmak 24 saatte çok zor. **Elendi** (gerekçe 02 numaralı belgede).

### 2.3 Görünmeyen Yetenekler (öğrenme güçlüğü, üstün yetenek, keşfedilmemiş beceri)
- **Sorun:** Türkiye'de disleksi yaygınlığına dair ulusal bir çalışma bulunamadı. "Çocukların yaklaşık %10'u" rakamı bir dernek başkanının görüşü [K39, **doğrulanmadı**]. Tanı RAM süreciyle ve geç konuyor.
- **Kanıt:** Rello ve arkadaşlarının (2020) oyunlaştırılmış çevrimiçi testi 3.644 katılımcıda disleksililerin %80'inden fazlasını saptadı. Tablet replikasyonunda 12 yaş ve üstü için duyarlılık %78 [K27]. Yani kavram kanıtlanmış durumda.
- **Engel:** Türkçe için normlanmış veri yok. Tanı algısı yaratma riski var. Sağlık verisi KVKK'da özel nitelikli veri [K33].
- **Hackathon değerlendirmesi:** Çok anlamlı bir alan. Ama geçerli bir model 24 saatte kurulamaz ve gerçek veri olmadan demo "oyuncak" görünür.

### 2.4 Herkese Bir Mentor
- **Kanıt:** DuBois ve arkadaşlarının 73 değerlendirmelik incelemesinde mentorluğun etkisi pozitif ama mütevazı. Etki, risk altındaki gençlerde daha yüksek [K26]. MEB'in ODAP projesi de mentorluk modelini okul terkine karşı bir araç olarak paketledi [K5].
- **Engel:** Yetişkin ile çocuğun eşleştirilmesi ciddi bir çocuk güvenliği yükümlülüğü getiriyor. Pazaryerinde "soğuk başlangıç" sorunu var (ilk mentorlar nereden gelecek?).
- **Hackathon değerlendirmesi:** Tek başına orta güçte. **Okul terkini önleme çözümüne müdahale seçeneği olarak** bağlanırsa değer kazanıyor.

### 2.5 Okul Terkini Önleme ⭐
- **Sorun:** Erken okul terkinde Avrupa'da ilk sıradayız (%17,9) [K2]. 14-17 yaşta okullaşma %87,09 [K3].
- **Göstergeler:** ABC göstergeleri (devamsızlık, davranış, ders başarısı) terkin en güçlü öncülleri. Devam ve not için kanıt güçlü, davranış için karışık [K14].
- **Kritik bulgu: tespit tek başına yetmiyor.** Oregon'da erken uyarı sistemini benimseyen 65 bölgede ilk yıl kronik devamsızlık 3,9 puan azaldı. Ama kredi birikimi, disiplin ve test sonuçlarında **etki görülmedi** [K13]. Asıl farkı tespitten sonra ne yapıldığı belirliyor.
- **Ölçeklenebilirlik kanıtı:** Erken uyarı sistemleri Guatemala'da yaklaşık 4.000 okulluk bir RCT ile ülke ölçeğinde denendi [K15]. Yani yaklaşım tek okulla sınırlı değil.
- **Sahada kim var:**
  - MEB'in Erken Uyarı Sistemi (EUS) 9. sınıfta 15 ilde 75 okulda pilot aşamada [K4]. Önceki ODAP projesi 14 ilde 50 okulda EUS, mentorluk, ev ziyareti ve telafi rehberleri üretti ama sonuç verisi yayımlamadı [K5].
  - ABD'de Panorama Student Success, erken uyarıyı müdahale takibiyle birleştiriyor ve Utah'ın eyalet erken uyarı sistemi tedarikçisi [K34].
- **Hackathon değerlendirmesi:** Sorun büyük ve kanıtlı. Devlet tespit tarafına yatırım yapıyor. **Tespitten sonraki müdahale döngüsü** (kim, ne zaman, hangi adımı atacak; veli nasıl dahil olacak; işe yaradı mı) Türkiye'de boş duran bir alan.

### 2.6 Duygusal ve Sosyal Destek
- **Sorun:** OECD genelinde PISA 2022'de okula aidiyet duygusu 2018'e göre geriledi. Zorbalık aidiyeti zayıflatıyor, öğretmen desteği kaygıyı azaltıyor [K40]. Türkiye'de rehber öğretmen normu her 100 öğrencisi olan okula 1 kişi [K24]. Sahada "450 öğrenciye 1 rehber" iddiası var [K25, **doğrulanmadı**].
- **Engel:** Ruh sağlığı verisi hassas, klinik sınır çok net çizilmeli. YZ'nin "terapist" rolüne girmesi etik açıdan kabul edilemez.
- **Hackathon değerlendirmesi:** Tek başına riskli. Okul terkini önlemenin **erken sinyali** olarak (haftalık kısa check-in ve rehbere yönlendirme) güçlü bir katman.

### 2.7 Mesleki ve Teknik Eğitim
- **Sorun:** Mesleki ve teknik ortaöğretimde 1.736.473 öğrenci var [K3]. MESEM öğrencilerinde iş güvenliği ciddi bir sorun: bakan açıklamasına göre 9.950 iş kazası ve 37 ölüm [K32].
- **Fırsat:** Usta öğretici, koordinatör öğretmen ve işletme arasında dijital bir beceri ve güvenlik takip defteri.
- **Engel:** İşletme tarafı dijitalleşmeye dirençli. Kanıt tabanı (hangi aracın neyi değiştirdiği) zayıf.
- **Hackathon değerlendirmesi:** Özgünlüğü en yüksek alan. Ama demo için gereken veri, kullanıcı ve hikâye 24 saatte zor kurulur.

### 2.8 Hayat Boyu Öğrenme
- **Sorun:** 18 yaş üstünde örgün veya yaygın eğitime katılım %22,9 (2022) [K29].
- **Hackathon değerlendirmesi:** Hedef kitle okul ekosisteminden kopuk. Rol çeşitliliği (öğretmen/veli/yönetici) doğal olarak oluşmuyor. Düşük öncelik.

---

## Alt Tema 3 — Adil ve Güçlü Eğitim Ekosistemi

### 3.1 Öğretmeni Güçlendiren YZ
- **Kanıt:** EEF/NFER denemesinde ChatGPT ve bir kullanım rehberiyle ders hazırlığı süresi %31 kısaldı (haftada 81,5 dakikadan 56,2 dakikaya). Kaynak kalitesinde fark çıkmadı [K16].
- **Çıkarım:** YZ'nin öğretmen için en güvenli değeri, **öğretmenin onayına sunulan taslak** üretmek.
- **Hackathon değerlendirmesi:** Tek başına "ders planı üreticisi" sıradan kaçar. Ama "rehber öğretmene müdahale planı ve veli mesajı taslağı" belirli bir iş yükünü hedeflediği için güçlü.

### 3.2 Ailenin Eğitime Katılımı ⭐
- **Kanıt:**
  - Bergman ve Chan'ın RCT'sinde veliye otomatik mesaj (kaçırılan ödev, not, devamsızlık) ders başarısızlığını %27 azalttı, devamı %12 artırdı. Standart testlerde anlamlı etki yok [K10][K11].
  - Maliyet 32.000'den fazla mesaj için yaklaşık 63 dolar [K10].
  - Mekanizma: veliler çocuklarının notlarını olduğundan iyi, kaçırdığı ödevleri olduğundan az sanıyor.
  - Şili'de benzer bir müdahale not ve devamı iyileştirdi [K12].
- **Türkiye bağlamı:** e-Okul ve MEB randevu sistemi var [K36], ama bilgi ham veri olarak sunuluyor ("devamsızlık: 6 gün"). Velinin ne yapacağını söyleyen bir **eylem mesajı** yok.
- **Dil:** Geçici koruma altındaki Suriyeli öğrenci sayısının 800 bin civarında olduğu aktarılıyor [K37, **doğrulanmadı**]. Daha güncel ve kaynağı belli veriler: geçici koruma altındaki Suriyeli sayısı yaklaşık 2,26 milyon (Haziran 2026) [K48]; 2023-2024'te kayıt yaptıran yabancı uyruklu öğrencilerin büyük çoğunluğu Suriye, ikinci büyük grubu Afganistan uyruklu [K49]. Velinin dilinde mesaj bir erişim meselesi. Dil engeli yalnızca göçmen ailelerde değil; okuma güçlüğü yaşayan Türkçe konuşan veliler için "kolay okunur Türkçe" de aynı derecede önemli (`04` 8.3).
- **Hackathon değerlendirmesi:** Kanıt en güçlü, maliyeti en düşük alanlardan biri. Okul terkini önlemeyle doğal bir çift oluşturuyor.

### 3.3 Dijital Okuryazarlık
- **Karşı-sezgisel bulgu:** PISA 2018'de olgu/görüş ayırt etme maddesinde Türkiye'nin doğru oranı %63, OECD ortalaması %47. Türkiye bu maddede en iyi ülkeler arasında [K30]. Tek bir maddeye dayandığı için genellenemez, ama "Türk öğrencileri dezenformasyona karşı savunmasız" önermesini otomatik kabul etmemek gerekiyor.
- **Hackathon değerlendirmesi:** Sorunun Türkiye'deki ölçüsü belirsiz, rakip içerik bol. Düşük öncelik.

### 3.4 Adil Yapay Zekâ ⭐ (katman olarak)
- **Kanıt:**
  - Eğitimde algoritmik yanlılık belgelenmiş durumda. Literatür ağırlıkla ABD'deki ırk/etnik köken ve cinsiyet ekseninde [K19]. Türkiye bağlamında (bölge, göç geçmişi, sosyoekonomik durum) neredeyse hiç çalışma yok.
  - Gardner ve arkadaşları dilimleme analizi ve ABROCA metriğiyle adaletin performanstan ödün vermeden ölçülebileceğini gösteriyor [K20].
- **Hackathon değerlendirmesi:** Tek başına soyut kalıyor. Ama bir risk modelinin içine **ölçülen ve gösterilen** bir adalet paneli olarak konunca hem özgünlük hem sorgulama puanı getiriyor.

---

## Sentez: araştırmanın gösterdiği beş şey
1. **Akademik içerik açığı daralıyor, kopuş açığı sürüyor.** PISA'da hızlı iyileşme var [K23], ama erken terkte Avrupa'da ilk sıradayız [K2].
2. **Devlet tespite yatırım yapıyor** (EUS [K4]). Kanıtlar ise tespitin tek başına sınırlı etkili olduğunu söylüyor [K13]. Boşluk müdahale döngüsünde.
3. **Veli kanalı en ucuz ve en kanıtlı kaldıraç** [K10][K11][K12]. Türkiye'de ham veri var, eylem mesajı yok.
4. **YZ'nin değeri korkulukla geliyor:** Doğrudan cevap veren YZ öğrenmeyi zayıflatabiliyor [K17]. Taslak üretip insan onayına sunan YZ zaman kazandırıyor [K16]. Bu yüzden çözümde LLM yalnızca taslak üretecek, kararı insan verecek.
5. **Adalet ölçülmezse iddia olarak kalır.** Risk modelinin hangi gruplarda yanıldığı gösterilmeli [K19][K20].

Bu beş bulgu doğrudan 02 numaralı belgedeki seçimi besliyor: **Okul Terkini Önleme ve Ailenin Eğitime Katılımı çekirdekte; Öğretmeni Güçlendiren YZ, Adil YZ ve Duygusal/Sosyal Destek entegre katmanlarda.**
