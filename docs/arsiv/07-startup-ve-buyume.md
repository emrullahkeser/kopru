# 07 — Startup ve Büyüme Potansiyeli

> **Not:** Bu belgedeki fiyat ve dönüşüm oranları **varsayımdır** ve öyle etiketlenmiştir. Kaynaklı rakamlar [K#] ile gösterilir. Jüri karşısında varsayımı gerçek veriymiş gibi sunmayacağız.

## 1. Müşteri segmentleri ve sıralama
| Sıra | Segment | Neden bu sırada | Satın alma birimi |
|---|---|---|---|
| 1 | **Özel okullar ve okul zincirleri** | 15.094 özel okul var [K3]. EUS kapsamı dışında. Veli memnuniyeti ve öğrencinin okulda kalması doğrudan gelir demek. Satış döngüsü kısa | Okul müdürü veya zincir genel müdürlüğü |
| 2 | **Belediyeler ve STK programları** | Okul terki ve göç odaklı fonlu programlar var (UNICEF destekli EKİP [K4]) | Program bütçesi |
| 3 | **MEB / il milli eğitim müdürlükleri** | EUS'u tamamlayan müdahale ve veli katmanı. Politika belgesi ve etik kılavuz zemini hazır [K7][K9] | Kamu ihalesi veya pilot protokolü |
| 4 | **Bölgesel genişleme** | Erken okul terki yüksek olan diğer ülkeler (AB'de Romanya %15,5 [K2]), Arapça dil desteği | Yerel ortaklıklar |

## 2. İş modeli (varsayım)
- **SaaS, öğrenci başına yıllık lisans:** Özel okullar için öğrenci başına yıllık **X TL** (fiyat, pilot görüşmelerinde test edilecek; şu an bir rakam iddia etmiyoruz).
- **Kademeler:**
  - **Temel:** triyaj, öğretmen destek önerileri ve veli mesajı.
  - **Profesyonel:** adalet paneli (yanlılık kaynağı teşhisi), müdahale kataloğu, rehber kapasite raporu (ek rehber ihtiyacını sayıyla gösteren veri), raporlama.
  - **Kurumsal:** zincir panosu ve SSO.
- **Kamu:** il bazında pilot, ardından ölçeklendirme sözleşmesi. Yerel barındırma seçeneği ek ücretli.
- **Birim maliyet:** LLM maliyeti 1.000 öğrencili okulda ayda yaklaşık 7 $ (hesabı 04 numaralı belgenin 8. bölümünde) [K38]. Gelirin küçük bir kısmı. Asıl maliyet satış ve destek.

## 3. Pazar büyüklüğü (yöntem şeffaf)
- **Toplam adreslenebilir pazar (TAM):** Türkiye'deki 75.012 okul ve 17,7 milyon öğrenci [K3]. Gerçekçi hedef ortaöğretim, çünkü okul terki riski bu kademede yoğunlaşıyor.
- **Hizmet verilebilir pazar (SAM, ilk 3 yıl):** Özel okullar (15.094 [K3]) ve fonlu program kapsamındaki devlet okulları.
- **Gerçekleştirilebilir pazar (SOM, varsayım):** İlk 18 ayda 3 pilot okul zinciri ve 1 il pilotu.
- **Formül:** `Gelir = okul sayısı × okul başına öğrenci × öğrenci başına yıllık fiyat`. Sunumda her parametre ayrı ayrı gösterilecek; tek bir büyük rakam yazılmayacak.

## 4. Neden büyümeye açık?
1. **Kanıtlanmış dış pazar:** ABD'de eyalet ölçeğinde satın alınıyor (Panorama/Utah [K34]), yükseköğretimde 850'den fazla kurum benzer bir ürün kullanıyor (EAB [K35]). Kategori gerçek; Türkiye'de yerel oyuncu yok.
2. **Veri ağı etkisi:** Her okulun hangi müdahalenin kimde işe yaradığını gösteren anonim sonuç verisi zamanla **müdahale öneri motorunu** iyileştiriyor. Bu, rakibin kopyalayamayacağı bir hendek.
3. **Modüler genişleme:** Aynı çekirdek (öğrenci, risk, müdahale, veli) üzerine mentor eşleştirme, MESEM, rehberlik notları ve özel eğitim takibi eklenebilir.
4. **Düzenleyici uyum bir giriş engeli:** KVKK ve MEB YZ etik uyumu yeni giren için maliyet, bizim için tasarımın baştan bir parçası [K9][K33].

## 5. Riskler (dürüst liste)
- **Kamu satış döngüsü uzun.** Özel okul segmentiyle nakit akışı sağlanacak.
- **MEB'in EUS'a müdahale katmanını kendisinin eklemesi.** Bu durumda konumlanma "entegre olan tedarikçi" olacak. Açık API ve CSV desteği baştan kuruluyor.
- **Veri erişimi.** Okul e-Okul verisini dışa aktaramazsa değer düşer. CSV/XLSX içe aktarma MVP'de var; doğrudan e-Okul/EUS entegrasyonu kurumsal izin gerektiriyor.
- **Etki kanıtı.** Ürünün terk oranını düşürdüğünü göstermek için okul içi kontrollü pilot gerekiyor. Bergman çalışmasındaki gibi bir RCT tasarımı pilot sözleşmesine yazılacak [K10].

## 6. İlk 12 ay yol haritası (varsayım)
| Çeyrek | Hedef |
|---|---|
| Ç1 | 2 özel okulla ücretsiz pilot; CSV içe aktarma; gerçek SMS kanalı |
| Ç2 | Kontrollü değerlendirme tasarımı; KVKK hukuk incelemesi; MEB YAZEK beyanı |
| Ç3 | İlk ücretli sözleşme; STK veya belediye programı başvurusu |
| Ç4 | İl pilotu teklifi; müdahale öneri motorunun ilk sürümü |
