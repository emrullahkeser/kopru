# Arayüz Metinleri

> Sahibi: urun-ux. Frontend metni buradan kopyalar. Davranış kaynağı: `docs/04`, `docs/05`, ADR-033 - ADR-045.
> Rıza metinleri: `riza-metinleri.md`. Ölçek ve veli mesajı: `olcek-ve-veli.md`. Kalibrasyon: `kalibrasyon.md`.

## Kullanım
- Süslü parantez yer tutucudur. **Yer tutucuya ek getirilmez** (`{ogrenci_ad}'ın` yazılmaz); cümleler buna göre kuruldu.
- Rehber ve veliye "siz", öğrenciye "sen" denir.
- `{SES_SAKLAMA_GUN}`, `{SLA_ACIL_DAKIKA}`, `{SES_MAKS_MB}`, `{KASA_GEREKCE_MIN_KARAKTER}`, `{KALIBRASYON_MIN_SANIYE}` sunucu ayarından gelir; arayüze sabit sayı yazılmaz.
- Metnin sonundaki "(Koşul: ...)" ve "(Yer: ...)" açıklamaları frontend içindir, **ekrana kopyalanmaz**. Koşul varsa metin yalnızca o durumda gösterilir.
- "Karar bekliyor" notu, metnin bugünkü plana göre yazıldığını ve kullanıcı kararıyla değişebileceğini gösterir; harfler `docs/PROGRESS.md` "Engeller" listesindendir. Not ekrana kopyalanmaz.

## 1. Ortak
| Anahtar | Metin |
|---|---|
| `ortak.vazgec` | Vazgeç |
| `ortak.kaydet` | Kaydet |
| `ortak.kapat` | Kapat |
| `ortak.yeniden_dene` | Yeniden dene |
| `ortak.yukleniyor` | Yükleniyor |
| `ortak.cikis` | Çıkış yap |
| `ortak.icerige_gec` | İçeriğe geç |
| `ortak.zorunlu` | Zorunlu |
| `ortak.kaydedildi` | Kaydedildi. |
| `hata.baglanti` | Sunucuya ulaşılamadı. Bağlantınızı kontrol edip yeniden deneyin. |
| `hata.genel` | İşlem tamamlanamadı. Yeniden deneyin. |
| `hata.bulunamadi` | Bu sayfa bulunamadı veya size açık değil. |
| `hata.oturum` | Oturumunuzun süresi doldu. Devam etmek için yeniden giriş yapın. |
| `demo.etiket` | Demo modu: ekrandaki kişiler ve görüşmeler sentetiktir. |

Öğrenci sürümleri: `hata.baglanti.ogrenci` "Sunucuya ulaşılamadı. Bağlantını kontrol edip yeniden dene." · `hata.genel.ogrenci` "İşlem tamamlanamadı. Yeniden dene." · `hata.oturum.ogrenci` "Oturumunun süresi doldu. Devam etmek için yeniden giriş yap."

## 2. Giriş
| Anahtar | Metin |
|---|---|
| `giris.baslik` | KÖPRÜ'ye giriş |
| `giris.aciklama` | Okulunuzun verdiği kullanıcı adı ve parolayla girin. |
| `giris.kullanici_adi` | Kullanıcı adı |
| `giris.kullanici_adi_yardim` | Kimlik numaranızı yazmayın. |
| `giris.parola` | Parola |
| `giris.parola_goster` / `giris.parola_gizle` | Parolayı göster / Parolayı gizle |
| `giris.dugme` | Giriş yap |
| `giris.hata` | Kullanıcı adı veya parola uyuşmuyor. |
| `giris.gecici_kilit` | Art arda hatalı deneme oldu. Bir süre sonra yeniden deneyin. |

## 3. Bugün (rehber)
| Anahtar | Metin |
|---|---|
| `bugun.baslik` | Bugün |
| `bugun.acil.baslik` | Acil uyarılar |
| `bugun.acil.bos` | Şu anda bekleyen acil uyarı yok. Kural bazı ifadeleri kaçırabilir. |
| `bugun.acil.denetim_eksik` | Acil durum denetimi tamamlanmayan {sayi} görüşme var. Uyarı çıkmaması, acil bir durum olmadığı anlamına gelmez. (Koşul: sayı 0'dan büyük; uyarı listesi boş olsa da olmasa da gösterilir. Sayıyı API döndürür: P7a; tanımı tablonun altında) |
| `bugun.ses.baslik` | Ses tonu uyarıları |
| `bugun.ses.bos` | Görülmeyi bekleyen ses tonu uyarısı yok. Bu, her şeyin yolunda olduğu anlamına gelmez. |
| `bugun.ses.aciklama` | Ses tonu öğrencinin kendi olağan konuşmasıyla karşılaştırılır. Nedenini söylemez, tanı değildir ve tek başına öncelikli görüşme önermez. |
| `ses_uyarisi.adim` | İşaretli bölümleri okuyun, sonra öğrenciyle kısa bir görüşme yapmayı düşünün. |
| `bugun.sure.baslik` | Süresi dolan vakalar |
| `bugun.sure.bos` | Süresi dolan vaka yok. |
| `bugun.istek.baslik` | Görüşme istekleri |
| `bugun.istek.bos` | Bekleyen görüşme isteği yok. |
| `bugun.istek.satir` | {ogrenci_ad} ({sinif}) görüşmek istiyor. |
| `bugun.istek.rehbersiz` | Bu öğrencinin rehber öğretmeni yok. Notu varsa, öğrenciyi üstlenince açılır. |
| `bugun.istek.goruldu` | Gördüm |
| `bugun.istek.planlandi` | Görüşme planlandı |
| `bugun.istek.kapat` | İsteği kapat |

> `bugun.acil.denetim_eksik` için `{sayi}` tanımı (inceleme N4, P7a): Rehberin kendi öğrencilerinde `dokum_kural_maske` adımı veya öncesi `hata` durumunda olan görüşmeler. Rehber o görüşmeye yazılı not ekleyince veya yeniden işleme başarılı olunca düşer. Kuyrukta bekleyenler ve rıza nedeniyle duranlar sayılmaz; duranlarda `adim.riza_geri` gösterilir.

## 4. Öğrenci listesi, üstlenme, bırakma
| Anahtar | Metin |
|---|---|
| `ogrenciler.baslik` | Öğrenciler |
| `ogrenciler.ara` | Ad veya sınıf ara |
| `ogrenciler.filtre` | Tümü · Benim öğrencilerim · Rehberi olmayanlar |
| `ogrenciler.durum.benim` | Benim öğrencim |
| `ogrenciler.durum.bos` | Rehberi yok |
| `ogrenciler.durum.kilitli` | Kilitli |
| `ogrenciler.kilitli.aciklama` | Bu öğrenciyle başka bir rehber öğretmen ilgileniyor. Bilgileri size kapalı. |
| `ogrenciler.bos_liste` | Listede öğrenci yok. |
| `ogrenciler.bos_arama` | Aramanıza uyan öğrenci bulunamadı. |
| `ogrenciler.bos_benim` | Henüz öğrenci üstlenmediniz. Rehberi olmayan bir öğrenciyi listeden üstlenebilirsiniz. |
| `ustlen.dugme` | Üstlen |
| `ustlen.onay.baslik` | Öğrenciyi üstlenin |
| `ustlen.onay.metin` | {ogrenci_ad} ({sinif}) sizin öğrenciniz olacak. Görüşmelerini, ölçeklerini ve hedeflerini görebileceksiniz. Öğrenci ve velisi adınızı görür; diğer rehberler yalnızca "kilitli" görür. |
| `ustlen.basarili` | Öğrenciyi üstlendiniz. |
| `ustlen.cakisma` | Bu öğrenciyi az önce başka bir rehber öğretmen üstlendi. Liste yenilendi. |
| `birak.dugme` | Öğrenciyi bırak |
| `birak.onay.baslik` | Öğrenciyi bırakıyorsunuz |
| `birak.onay.metin` | Bıraktıktan sonra bu öğrencinin bilgilerini göremezsiniz. Öğrenci "Rehberi yok" olarak listelenir ve başka bir rehber öğretmen üstlenebilir. Bu sırada bir acil uyarı oluşursa okuldaki bütün rehber öğretmenlere düşer. |
| `birak.onay.dugme` | Bırak |
| `birak.basarili` | Öğrenciyi bıraktınız. |

> Karar bekliyor (c): Açık acil vakası olan öğrencinin bırakılması bugünkü planda engellenmiyor; engellenirse `birak.onay.metin` değişir.

## 5. Görüşme yükleme ve yazılı not
| Anahtar | Metin |
|---|---|
| `yukle.baslik` | Görüşme yükle |
| `yukle.ogrenci` | Öğrenci |
| `yukle.tarih` | Görüşme tarihi |
| `yukle.tur` | Kayıt türü |
| `yukle.tur.kalibrasyon` | Kalibrasyon (kısa, nötr sorular) |
| `yukle.tur.normal` | Görüşme |
| `yukle.dosya` | Ses dosyası |
| `yukle.dosya_sec` | Dosya seç |
| `yukle.dosya_yardim` | WAV, MP3, M4A veya WEBM. En fazla {SES_MAKS_MB} MB. |
| `yukle.ozgun_kopya` | Kaydı, bulut yedeği kapalı bir cihazla yapın. Sistem yalnızca yüklediğiniz kopyayı şifreler ve siler. |
| `yukle.saklama` | Yüklediğiniz kopya bu bilgisayarda şifreli saklanır. {SES_SAKLAMA_GUN} gün dolduktan sonra günlük silme işleminde silinir. |
| `yukle.saklama_sifir` | Yüklediğiniz kopya bu bilgisayarda şifreli saklanır ve analiz bittikten sonra silinir. (Koşul: `SES_SAKLAMA_GUN=0`) |
| `yukle.dugme` | Yükle |
| `yukle.basarili` | Kayıt yüklendi. İşlenirken bu sayfadan ayrılabilirsiniz. İşleme bitince kayıt cihazındaki ve bu bilgisayardaki özgün dosyayı silin; sistem onları silemez. |
| `yukle.riza_yok` | Ses kaydı için gerekli rıza yok. Kayıt yükleyemezsiniz; görüşmeyi yapıp yazılı not ekleyebilirsiniz. |
| `yukle.riza_yok.dugme` | Yazılı not ekle |
| `yukle.akustik_riza_yok` | Ses tonu analizi için rıza yok. Kayıt ses tonu ve duraksama analizi olmadan işlenir. |
| `yukle.hata.tur` | Bu dosya türü desteklenmiyor. WAV, MP3, M4A veya WEBM seçin. |
| `yukle.hata.boyut` | Dosya {SES_MAKS_MB} MB sınırını aşıyor. Daha kısa bir kayıt seçin. |
| `yukle.hata.icerik` | Dosya okunamadı. Kaydı açıp dinleyebildiğinizi kontrol edin, sonra yeniden seçin. |
| `not.baslik` | Yazılı görüşme notu |
| `not.yardim` | Not, acil durum kuralından ve ad gizlemeden geçer. Yalnızca adları gizlenmiş hâli saklanır. |
| `not.kaydet` | Notu kaydet |
| `ses_ornegi.baslik` | Ses örneğim |
| `ses_ornegi.aciklama` | 10 saniyelik ses örneğiniz, kayıtta sizi öğrenciden ayırmaya yardım eder. Örnek ses hemen silinir; yalnızca şifreli sayısal karşılığı saklanır. |
| `ses_ornegi.sil` | Ses örneğimi sil |

### 5.1 Adım ilerlemesi
Adım kodlarını backend belirler; yalnızca `dokum_kural_maske` sabittir (ADR-045).

| Anahtar | Metin |
|---|---|
| `adim.baslik` | İşleme durumu |
| `adim.on_isleme` | Konuşma bölümleri bulunuyor |
| `adim.konusmaci` | Konuşmacılar ayrılıyor |
| `adim.dokum_kural_maske` | Yazıya çevriliyor, acil durum kuralı çalışıyor, adlar gizleniyor |
| `adim.akustik` | Ses tonu inceleniyor |
| `adim.metin` | Konuşulan konular bulunuyor |
| `adim.referans` | Öğrencinin kendi olağan örüntüsüyle karşılaştırılıyor |
| `adim.kart` | Karar destek kartı hazırlanıyor |
| `adim.ozet` | Özet taslağı hazırlanıyor |
| `adim.durum` | Bekliyor · Sürüyor · Bitti · İşlenemedi · Atlandı |
| `adim.atlandi.akustik` | Ses tonu analizi atlandı: rıza yok veya modül kapalı. |
| `adim.atlandi.ozet` | Özet taslağı hazırlanmadı: açık bir acil vaka var. Özeti kendiniz yazabilirsiniz. |
| `adim.hepsi_bitti` | Görüşme hazır. Kayıt cihazındaki ve bu bilgisayardaki özgün ses dosyasını henüz silmediyseniz şimdi silin. |
| `adim.hata` | Bu adım işlenemedi. |
| `adim.hata.dokum_kural_maske` | Bu kaydın yazıya çevrilmesi ve acil durum denetimi tamamlanmadı. Uyarı çıkmaması, acil bir durum olmadığı anlamına gelmez. Görüşmede sizi endişelendiren bir şey varsa beklemeden harekete geçin ve yazılı not ekleyin. (Koşul: hata `dokum_kural_maske` adımında veya daha önceki bir adımdaysa; `adim.hata` ile birlikte) |
| `adim.hata.yardim` | Yeniden denediğinizde yalnızca işlenemeyen adımlar kuyruğa girer. Sorun sürerse yazılı not ekleyebilirsiniz. Kaydı yeniden işlemeyecekseniz kayıt cihazındaki ve bu bilgisayardaki özgün ses dosyasını silin. |
| `adim.riza_geri` | Rıza geri çekildiği için işleme durdu. Acil durum denetimi tamamlanmamış olabilir; kendi gözleminize göre hareket edin. Kayıt cihazındaki ve bu bilgisayardaki özgün ses dosyasını şimdi silin. |
| `riza.rehber.ses_geri` | Ses kaydı izni artık geçerli değil. Kayıt cihazınızda veya bu bilgisayarda bu öğrencinin ses dosyası kaldıysa silin. (Yer: öğrenci detayı, yalnızca atanmış rehber. Koşul: ses kaydı izni daha önce geçerliydi, artık değil; işleme bitmiş olsa da gösterilir. İzni kimin geri çektiği yazılmaz) |
| `adim.yeniden_dene.cakisma` | Yeniden denenecek bir adım yok. |

## 6. Döküm
| Anahtar | Metin |
|---|---|
| `dokum.baslik` | Görüşme dökümü |
| `dokum.maske_yardim` | Adlar ve yerler [AKRAN_1], [OKUL] gibi etiketlerle gizlenir. Otomatik gizleme bazı adları kaçırabilir. |
| `dokum.konusmaci` | Rehber · Öğrenci · Bilinmiyor |
| `dokum.bilinmiyor.yardim` | Konuşan kişiden emin olunamadı. Bu bölüm ses tonu analizine girmedi. |
| `dokum.manuel` | Manuel doğrulama önerilir |
| `dokum.manuel.yardim` | Bu bölüm yazıya düşük güvenle çevrildi. Dinleyip metni düzeltmek isteyebilirsiniz. |
| `dokum.dinle` | Bu bölümü dinle ({baslangic} - {bitis}) |
| `dokum.ses_doldu` | Ses süresi doldu |
| `dokum.ses_doldu.yardim` | Kayıt, saklama süresi bittiği için silindi. Döküm duruyor. |
| `dokum.duzelt` | Düzelt |
| `dokum.duzelt.yardim` | Kaydettiğinizde acil durum kuralı yeniden çalışır, adlar yeniden gizlenir ve kart yeniden hesaplanır. Var olan bir acil uyarı silinmez. |
| `dokum.duzelt.basarili` | Düzeltme kaydedildi. Kart yeniden hesaplanıyor. |
| `dokum.kim_sensin.baslik` | Hangi ses size ait? |
| `dokum.kim_sensin.metin` | Kayıtta iki ses bulundu. Örnekleri dinleyip kendi sesinizi seçin. |
| `dokum.kim_sensin.dugme` | Bu benim |

## 7. Karar destek kartı
| Anahtar | Metin |
|---|---|
| `kart.baslik` | Karar destek kartı |
| `kart.alt_baslik` | Bu kart tanı koymaz, öğrenciyi puanlamaz. Değerlendirme ve karar sizindir. |
| `kart.surum` | Kriter seti: {rubric_surumu} |
| `kart.bos` | Kart henüz hazır değil. Görüşme işlenince burada görünür. |
| `kart.ne_demek` | Bu ne demek? |

### 7.1 Eksen 1: Alt sinyaller
| Anahtar | Metin |
|---|---|
| `kart.eksen1.baslik` | Alt sinyaller |
| `kart.eksen1.aciklama` | Görüşmede dikkat çeken noktaları ayrı ayrı, güven değeri ve kanıtıyla gösterir; hiçbiri tek başına sonuç değildir. |
| `kart.etiket.referans` | Kendi referansına göre |
| `kart.etiket.mutlak` | Doğrudan değer |
| `kart.guven` | Güven: {guven} |
| `kart.kanit` | Kanıtı göster ({baslangic} - {bitis}) |
| `sinyal.akustik.ad` | Ses tonu |
| `sinyal.akustik.belirgin` | Kendi olağan örüntüsünden belirgin sapma |
| `sinyal.akustik.belirgin_degil` | Kendi olağan örüntüsüne göre belirgin sapma yok |
| `sinyal.akustik.aciklama` | Öğrencinin sesini kendi önceki kayıtlarıyla karşılaştırır; nedenini söylemez ve tek başına öneri başlatmaz. |
| `sinyal.akustik.yok` | Ses tonu analizi yapılmadı: rıza yok veya modül kapalı. |
| `sinyal.duraksama.ad` | Duraksamalar |
| `sinyal.duraksama.aciklama` | Konuşmadaki duraksamaların öğrencinin olağan örüntüsüne göre değişimini gösterir; düşünmek, yorgunluk veya utangaçlık da duraksatabilir. |
| `sinyal.metin.ad` | Konular ve endişe ifadeleri |
| `sinyal.metin.aciklama` | Öğrencinin sözlerinde geçen konuları gösterir; bağlamı dökümden okuyun. |
| `sinyal.olcek.ad` | Ölçek sonucu |
| `sinyal.olcek.aciklama` | Öğrencinin doldurduğu formun puanıdır; görüşmedeki sözlerden çıkarılmaz. |
| `sinyal.olcek.kesme_yok` | Bu ölçeğin kaynağında kesme puanı yok. Yalnızca puan gösterilir. |
| `sinyal.olcek.supheli` | Yanıtlar hızlı veya tek tip görünüyor. Sonuç düşük ağırlıkla gösterilir; öğrenciyle birlikte bakmak isteyebilirsiniz. |
| `sinyal.okul.ad` | Devam ve not değişimi |
| `sinyal.okul.aciklama` | Son 4 haftayı önceki 4 haftayla karşılaştırır. |
| `sinyal.yok` | Bu görüşmede öne çıkan bir sinyal yok. Bu, her şeyin yolunda olduğu anlamına gelmez. |

Konu adları: Aile · Akranlar ve dışlanma · Zorbalık · Okul uyumu · Okul dışı çevre · Madde · Güvenlik · Gelecek kaygısı.

### 7.2 Kaynak uyumsuzluğu (sabit metin, değiştirilmez: ADR-035)
| Anahtar | Metin |
|---|---|
| `uyumsuzluk.baslik` | Farklı yönde iki kaynak |
| `uyumsuzluk.metin` | Söyledikleri ile ses örüntüsü farklı yönde. Bunun birçok nedeni olabilir (yorgunluk, utangaçlık, ikinci dil). Görüşmede açık uçlu sormak isteyebilirsiniz. |

### 7.3 Eksen 2: Güven ve yanlılık
| Anahtar | Metin |
|---|---|
| `kart.eksen2.baslik` | Bu sonuca ne kadar güvenebilirsiniz? |
| `kart.eksen2.aciklama` | Kaydın, dökümün ve karşılaştırmanın ne kadar sağlam olduğunu gösterir. |
| `guven.stt` | Düşük güvenle yazıya çevrilen bölümler: {oran} |
| `guven.konusmaci` | Konuşmacı ayırma güveni: {guven} |
| `guven.manuel` | Manuel doğrulama önerilir |
| `guven.manuel.aciklama` | Konuşma hızı, yöresel söyleyiş veya ses kalitesi sonucu etkilemiş olabilir. İlgili bölümleri dinleyip dökümü kontrol edin. |
| `guven.kalibrasyon.hazir` | Kalibrasyon hazır |
| `guven.kalibrasyon.yetersiz` | Kalibrasyon yetersiz |
| `guven.kalibrasyon.yetersiz.aciklama` | Öğrencinin nötr konuşması {KALIBRASYON_MIN_SANIYE} saniyeden kısa. Bu yüzden ses tonu karşılaştırması yapılmadı. Sonraki görüşmenin başında birkaç nötr soru sorabilirsiniz. |
| `guven.mecaz` | Deyim veya mecaz sayılıp uyarı dışında bırakılan ifadeler: {sayi}. Bağlamını dökümden kontrol edin. |
| `guven.sinir` | Modeller şimdilik yalnızca sentetik seslerle denendi. Gerçek çocuk konuşmasındaki doğruluk bilinmiyor. |

### 7.4 Eksen 3: Önerilen adım
| Anahtar | Metin |
|---|---|
| `kart.eksen3.baslik` | Önerilen adım |
| `kart.eksen3.aciklama` | Birbirinden bağımsız en az iki kaynak belirgin ve güven yüksekse öncelikli görüşme önerir; kararı siz verirsiniz. |
| `oneri.oncelikli` | Öncelikli destek görüşmesi önerilir |
| `oneri.oncelikli.aciklama` | En az iki bağımsız kaynak belirgin ve güven değerleri yeterli. |
| `oneri.yetersiz` | Yetersiz veri, takibe al |
| `oneri.yetersiz.aciklama` | Dikkat çeken noktalar var, ancak güven düşük. Alarm oluşturulmadı. İşaretli bölümleri kontrol edin ve sonraki görüşmede yeniden bakın. |
| `oneri.olagan` | Olağan takip |
| `oneri.olagan.aciklama` | Öncelikli görüşme önerisi oluşmadı. Takip sürer; kendi gözleminiz her zaman önce gelir. |

### 7.5 Geri bildirim
| Anahtar | Metin |
|---|---|
| `gb.baslik` | Bu öneri yerinde miydi? |
| `gb.gerekli` | Gerekli |
| `gb.gereksiz` | Gereksiz |
| `gb.istisna` | İstisnaydı (referansa ekleme) |
| `gb.istisna.yardim` | O güne özel bir durum varsa seçin (ör. öğrenci hastaydı). Bu görüşme öğrencinin referansına eklenmez. |
| `gb.not` | Not (isteğe bağlı) |
| `gb.not.yardim` | Öğrencinin sözlerini veya kişi adlarını yazmayın. |
| `gb.tesekkur` | Geri bildiriminiz kaydedildi. |

### 7.6 Zaman içindeki değişim
| Anahtar | Metin |
|---|---|
| `trend.baslik` | Zaman içindeki değişim |
| `trend.aciklama` | Her nokta bir görüşmedir ve öğrencinin kendi referansına göre farkı gösterir. |
| `trend.yetersiz_nokta` | Kalibrasyon yetersiz |
| `trend.tablo` | Tablo olarak göster |
| `trend.bos` | Karşılaştırma için yeterli görüşme yok. |

## 8. Acil uyarı
Renk tek başına kullanılmaz: ikon, "Acil uyarı" sözcüğü ve metin birlikte görünür. Yönlendirme maddeleri gerçek alanda psikolojik danışman tarafından gözden geçirilir. Adımlar tablodaki sırayla gösterilir; **aileyle iletişim uyarısı üç sürümde de ikinci adımdır ve uyarının türüne göre gizlenmez.** Hemen ardından, yine üç sürümde ve bütün türlerde, `acil.ulasilamiyor` (8.1) gösterilir: atanmış rehberde `acil.atanmis.adim2`, diğerlerinde `acil.yedek.aile` ve `acil.rehbersiz.aile` sonrasında.

> Uzman incelemesi gerekir: `acil.ulasilamiyor` metnini gerçek alandan önce psikolojik danışman gözden geçirecek (inceleme N1).

Bildirimin yasal yükümlülük olup olmadığı metinde söylenmez; analist kaynağı doğrulayınca eklenir (inceleme O8). ALO 183 tanımının kaynağı: [K51].

### 8.1 Ortak parçalar
| Anahtar | Metin |
|---|---|
| `acil.etiket` | Acil uyarı |
| `acil.duyuru` | Yeni bir acil uyarı var. Açmak için seçin. (Yer: sayfalar üstü duyuru; öğrencinin adı ve uyarının türü burada yazmaz) |
| `acil.tur.kendine_zarar` | Kendine zarar ifadesi olabilir |
| `acil.tur.istismar` | İstismar ifadesi olabilir |
| `acil.tur.siddet` | Ağır şiddet ifadesi olabilir |
| `acil.neden` | Bu uyarı ifade listesine göre çalışan bir kuraldan geldi. Emin olunamayan ifadeler de uyarı olarak düşer; değerlendirme sizindir. |
| `acil.yz` | Bu vakada yapay zekâ metin üretmez |
| `acil.veli` | Veliye otomatik bir şey gönderilmedi. |
| `acil.hat.112` | 112 Acil Çağrı Merkezi: hemen yardım gerekiyorsa |
| `acil.hat.183` | ALO 183 Sosyal Destek Hattı: ihmal, istismar ve şiddet bildirimi, danışma |
| `acil.ara` | {numara} numarasını ara |
| `acil.ulasilamiyor` | Okul kapalıysa veya koruma sürecinden hemen kimseye ulaşamıyorsanız ertesi günü beklemeyin. Kendine zarar veya şiddet uyarısında 112'yi arayın. İstismar uyarısında ALO 183'ü, o anda can güvenliği söz konusuysa 112'yi arayın. Hangisini arayacağınızdan emin değilseniz 112'yi arayın. Sorunun evden kaynaklanabileceğini de söyleyin. (Yer: üç sürümde de aile uyarısından hemen sonra) |
| `acil.goruldu` | Gördüm |
| `acil.goruldu.yardim` | Uyarıyı gördüğünüzü kaydeder. Tek başına yeterli değildir: öğrenciyle kimin ilgilendiğinden emin olun. |
| `acil.goruldu.basarili` | Uyarı görüldü olarak işaretlendi. |
| `acil.goruldu_bilgi` | Görüldü: {zaman} |

> Karar bekliyor (b ve inceleme Y1): "Gördüm" sonrasında uyarının kimde açık kalacağı ve yedek rehberin ne yapabileceği planda tanımsız. Metin bu yüzden uyarının açık kaldığını da kapandığını da söylemez.

### 8.2 Atanmış rehber
| Anahtar | Metin |
|---|---|
| `acil.atanmis.baslik` | {ogrenci_ad} için acil uyarı |
| `acil.atanmis.metin` | {tur}. Önce ilgili bölüme bakın, sonra öğrenciyle mümkün olan en kısa sürede yüz yüze görüşün. |
| `acil.atanmis.adim1` | Hemen yardım gerekiyorsa 112'yi arayın ve öğrencinin yanında kalın. |
| `acil.atanmis.adim2` | Aileyi aramadan önce ilgili bölümü okuyun. İstismar veya ev içi şiddet şüphesi varsa ya da bundan emin değilseniz, okulunuzun koruma sürecine danışmadan aileye haber vermeyin. |
| `acil.atanmis.adim3` | İhmal, istismar veya şiddet şüphesinde emin olmayı beklemeden okulunuzun koruma sürecini başlatın. ALO 183'e danışabilir ve bildirim yapabilirsiniz. Öğrenciye olayı ayrıntılarıyla anlattırmayın. |
| `acil.atanmis.adim4` | Yaptıklarınızı vaka kaydına yazın; öğrencinin sözlerini aktarmayın. |
| `acil.kaynak` | Kaynak: Görüşme · Form yanıtı · Öğrencinin notu · Rehber notu (Koşul: yalnızca atanmış rehber; yedek ve diğer rehberlerin API yanıtında da bulunmaz) |
| `acil.atanmis.kanit` | İlgili bölümü aç |
| `acil.atanmis.vaka` | Vakayı aç |
| `acil.atanmis.sure` | {SLA_ACIL_DAKIKA} dakika içinde görüldü olarak işaretlenmezse uyarı yedek rehber öğretmene, o yoksa okuldaki bütün rehber öğretmenlere de düşer. |

### 8.3 Yedek rehber veya süre aşımında diğer rehberler
| Anahtar | Metin |
|---|---|
| `acil.yedek.baslik` | {ogrenci_ad} ({sinif}) için acil uyarı |
| `acil.yedek.metin` | {tur}. Uyarı {zaman} saatinde oluştu ve süresi içinde görülmediği için size de düştü. |
| `acil.yedek.sinir` | Yalnızca bu uyarıyı görüyorsunuz. Öğrencinin görüşmeleri ve diğer bilgileri size kapalı. |
| `acil.yedek.adim1` | Öğrencinin nerede olduğunu okul içinden, uyarıdan söz etmeden öğrenin (yoklama veya nöbetçi öğretmen). Okuldaysa yanına gidin ve yalnız bırakmayın. Okulda değilse evi aramadan okulunuzun koruma sürecine danışın. |
| `acil.yedek.aile` | Evi aramadan önce durun: sorunun kaynağı ev olabilir ve bunu bu uyarıdan anlayamazsınız. Okulunuzun koruma sürecine danışmadan aileye haber vermeyin. Can güvenliğinden endişe ediyorsanız beklemeden 112'yi arayın. |
| `acil.yedek.adim2` | Hemen yardım gerekiyorsa 112'yi arayın. İhmal, istismar veya şiddet şüphesinde ALO 183'e danışabilir ve bildirim yapabilirsiniz. |
| `acil.yedek.adim3` | Emin olmayı beklemeden okulunuzun koruma sürecini başlatın. Öğrenciye olayı ayrıntılarıyla anlattırmayın. |

### 8.4 Rehberi olmayan öğrenci
| Anahtar | Metin |
|---|---|
| `acil.rehbersiz.baslik` | {ogrenci_ad} ({sinif}) için acil uyarı |
| `acil.rehbersiz.metin` | {tur}. Bu öğrencinin rehber öğretmeni yok; uyarı okuldaki bütün rehber öğretmenlere düştü. |
| `acil.rehbersiz.sinir` | Yalnızca bu uyarıyı görüyorsunuz. Ayrıntılar, öğrenciyi üstlenince açılır. |
| `acil.rehbersiz.dugme` | Öğrenciyi üstlen |
| `acil.rehbersiz.adim1` | Öğrenciyle şimdi ilgilenebilecekseniz üstlenin. İlgilenemeyecekseniz kimin ilgilendiğini öğrenin; kimse yoksa okul yönetimine hemen haber verin. |
| `acil.rehbersiz.aile` | Evi aramadan önce durun: sorunun kaynağı ev olabilir ve bunu bu uyarıdan anlayamazsınız. Okulunuzun koruma sürecine danışmadan aileye haber vermeyin. Can güvenliğinden endişe ediyorsanız beklemeden 112'yi arayın. |
| `acil.rehbersiz.adim2` | Hemen yardım gerekiyorsa 112'yi arayın. İhmal, istismar veya şiddet şüphesinde emin olmayı beklemeden okulunuzun koruma sürecini başlatın; ALO 183'e danışabilir ve bildirim yapabilirsiniz. Öğrenciye olayı ayrıntılarıyla anlattırmayın. |

### 8.5 Yapay zekâ kapalıyken
| Anahtar | Metin |
|---|---|
| `acil.llm_kapali.ozet` | Bu öğrencinin açık bir acil vakası var. Yapay zekâ taslak hazırlamaz; özeti kendiniz yazabilirsiniz. (Yer: görüşme özeti) |
| `acil.llm_kapali.veli` | Bu öğrencinin açık bir acil vakası var. Yapay zekâ taslak hazırlamaz. Veliye mesaj göndermeden önce okulunuzun koruma sürecine danışın; istismar şüphesinde bu ekrandan mesaj göndermeyin. (Yer: veli onay kutusu. Yeni mesajda ve vaka açılmadan önce oluşmuş olanlar dahil bekleyen her mesajda "Onayla" düğmesinin üstünde) |
| `acil.llm_kapali.gorusme` | Bu görüşmede acil uyarı oluştuğu için vaka kapansa da yapay zekâ taslağı açılmaz. |

## 9. Kasa
| Anahtar | Metin |
|---|---|
| `kasa.baslik` | Gizli bilgiyi aç |
| `kasa.metin` | {etiket} etiketinin gerçek değerini göreceksiniz. Yalnızca bu bilgi açılır. |
| `kasa.kayit` | Adınız, açtığınız bilgi, gerekçeniz ve zaman denetim kaydına eklenir. Bu kayıt uygulamadan değiştirilemez ve silinemez. |
| `kasa.gerekce` | Neden açmanız gerekiyor? |
| `kasa.gerekce.yardim` | En az {KASA_GEREKCE_MIN_KARAKTER} karakter. Öğrencinin sözlerini veya kişi adlarını yazmayın. |
| `kasa.gerekce.hata` | Gerekçe en az {KASA_GEREKCE_MIN_KARAKTER} karakter olmalı. |
| `kasa.ac` | Gerekçeyi kaydet ve aç |
| `kasa.sonuc` | Gerçek değer: {deger} |
| `kasa.silinmis` | Bu bilgi rıza geri çekildiği için silindi. Açılamaz. |
| `kasa.kayitlarim.baslik` | Kasa erişim kayıtlarım |
| `kasa.kayitlarim.bos` | Henüz gizli bilgi açmadınız. |
| `kasa.zincir.dugme` | Kayıt zincirini doğrula |
| `kasa.zincir.tamam` | Kayıt zinciri tutarlı. |
| `kasa.zincir.bozuk` | Kayıt zincirinde tutarsızlık var. Sistem sorumlusuna haber verin. |

## 10. Vakalar
| Anahtar | Metin | Açıklama metni |
|---|---|---|
| `vaka.durum.yeni` | Yeni | Henüz bakılmadı. |
| `vaka.durum.goruldu` | Görüldü | Gördünüz, adım planlıyorsunuz. |
| `vaka.durum.aktif_mudahale` | Aktif Müdahale | Destek adımları sürüyor. |
| `vaka.durum.yonlendirildi` | Yönlendirildi | İlgili uzman veya kuruma yönlendirildi. |
| `vaka.durum.izlemede` | İzlemede | Adımlar atıldı, gelişmeyi izliyorsunuz. |
| `vaka.durum.kapandi` | Kapandı | Takip tamamlandı. |

| Anahtar | Metin |
|---|---|
| `vaka.oncelik` | Acil · Öncelikli · Olağan |
| `vaka.sure_kalan` | Kalan süre: {sure} |
| `vaka.sure_asildi` | Süresi doldu |
| `vaka.gecis.baslik` | Durumu değiştir |
| `vaka.gecis.gerekce` | Gerekçe |
| `vaka.gecis.gerekce.yardim` | Ne yaptığınızı kısaca yazın. Öğrencinin sözlerini veya kişi adlarını yazmayın; bu kayıt rıza geri çekilse de kalır. |
| `vaka.gecis.gerekce.hata` | Durumu değiştirmek için gerekçe yazın. |
| `vaka.kapat.acil` | Acil vakayı kapatıyorsunuz. Atılan adımları ve öğrencinin şu anki durumunu kendi cümlelerinizle gerekçeye yazın; öğrencinin sözlerini aktarmayın. |
| `vaka.gecmis` | Geçmiş |
| `vaka.bos` | Açık vakanız yok. |

## 11. Veli onay kutusu (rehber)
| Anahtar | Metin |
|---|---|
| `velionay.baslik` | Veli onay kutusu |
| `velionay.aciklama` | Siz onaylayana kadar mesaj veli portalında görünmez. |
| `velionay.bos` | Onay bekleyen mesaj yok. |
| `velionay.durum` | Onayınızı bekliyor · Onaylandı · Reddedildi |
| `velionay.yeni` | Yeni mesaj hazırla |
| `velionay.otomatik` | Bu talebi sistem, karttaki öneriye göre açtı. Göndermek zorunda değilsiniz. Öğrenci evle ilgili bir zorluk anlattıysa önce onunla konuşun; mesajın evde ona zarar vermeyeceğinden emin değilseniz reddedin. |
| `velionay.girdi` | Taslak için yalnızca takma ad, destek türü, önerilen adım ve görüşme tercihi kullanılır. |
| `velionay.uretici.claude` | Taslağı hazırlayan: Claude (çevrimiçi hizmet) |
| `velionay.uretici.yerel` | Taslağı hazırlayan: bu bilgisayardaki yapay zekâ |
| `velionay.uretici.sablon` | Taslağı hazırlayan: hazır şablon |
| `velionay.duzenle` | Mesajı düzenleyin |
| `velionay.kontrol` | Göndermeden önce: Öğrencinin size özel anlattığı bir şey mesajda var mı? Mesaj evde onu zor durumda bırakabilir mi? Mümkünse öğrenciye bu mesajdan önceden söz edin. |
| `velionay.onayla` | Onayla ve veliye göster |
| `velionay.onayla.basarili` | Mesaj onaylandı. Veli portalında görünür. |
| `velionay.reddet` | Reddet |
| `velionay.reddet.basarili` | Mesaj reddedildi. Veliye gösterilmez. |
| `velionay.dogrulayici` | Mesajda uygun olmayan bir ifade var: "{ifade}". Daha sade ve destekleyici bir ifadeyle değiştirin. |
| `velionay.yanit` | Velinin yanıtı: {yanit} |
| `velionay.yanit_yok` | Veli henüz yanıt vermedi. |

> Karar bekliyor (g, inceleme Y3): Bugünkü planda aile konusu otomatik talep açıyor. Otomatik talep kaldırılırsa `velionay.otomatik` silinir.
> Karar bekliyor (d): 18 yaşını doldurmuş öğrencinin velisine mesaj bugünkü planda ayrıca sınırlanmıyor; karar çıkarsa burada ve `riza-metinleri.md` B.0'da koşul yazılır.

## 12. Özet ve hedefler (rehber)
| Anahtar | Metin |
|---|---|
| `ozet.baslik` | Görüşme özeti |
| `ozet.taslak` | Taslak: öğrenci henüz görmüyor. |
| `ozet.yardim` | Öğrenci onayladığınız özeti okur. Onun okuyacağını düşünerek, "sen" diliyle yazın. |
| `ozet.onayla` | Onayla ve öğrenciyle paylaş |
| `ozet.onayli` | Öğrenciyle paylaşıldı. |
| `hedef.ekle` | Hedef ekle |
| `hedef.yardim` | Küçük, somut ve öğrenciyle birlikte seçilmiş bir adım yazın. |
| `hedef.durum` | Sürüyor · Tamamlandı |
| `hedef.bos` | Henüz hedef yok. |

## 13. Öğrenci portalı
| Anahtar | Metin |
|---|---|
| `ogrenci.karsilama` | Merhaba {ad} |
| `ogrenci.rehberin` | Rehber öğretmenin: {rehber_ad} |
| `ogrenci.rehber_yok` | Şu anda sana atanmış bir rehber öğretmen yok. Yine de görüşme isteyebilirsin; isteğin okuldaki rehber öğretmenlere gider. |
| `ogrenci.gorusmeler.baslik` | Görüşmelerim |
| `ogrenci.gorusmeler.ozet_yok` | Bu görüşmenin özeti henüz paylaşılmadı. |
| `ogrenci.gorusmeler.bos` | Henüz görüşmen yok. Konuşmak istersen rehberinden görüşme isteyebilirsin. |
| `ogrenci.hedefler.baslik` | Hedeflerim |
| `ogrenci.hedefler.aciklama` | Rehberinle birlikte seçtiğiniz adımlar. Zor gelen bir şey olursa birlikte değiştirebilirsiniz. |
| `ogrenci.hedefler.bos` | Henüz hedefin yok. İlk görüşmede birlikte bir adım seçebilirsiniz. |
| `ogrenci.istek.baslik` | Rehberimle görüşmek istiyorum |
| `ogrenci.istek.aciklama` | Bir neden yazman gerekmez. İstersen kısa bir not bırakabilirsin. |
| `ogrenci.istek.not` | Notun (isteğe bağlı) |
| `ogrenci.istek.not.yardim` | Notunu rehber öğretmenin okur. Senin ya da bir başkasının zarar görebileceğini düşündüren bir şey yazarsan acil uyarı oluşabilir. Uyarı hemen görülmeyebilir, özellikle okul saatleri dışında. |
| `ogrenci.istek.not.yardim_rehbersiz` | İsteğini okuldaki bütün rehber öğretmenler adınla görür. Notunu ise seni üstlenen rehber öğretmen okur. Senin ya da bir başkasının zarar görebileceğini düşündüren bir şey yazarsan hepsine acil uyarı gidebilir; uyarıda notun yazmaz. Uyarı hemen görülmeyebilir, özellikle okul saatleri dışında. |
| `ogrenci.istek.gonder` | İsteği gönder |
| `ogrenci.istek.basarili` | İsteğin iletildi. |
| `ogrenci.istek.durum` | Gönderildi · Görüldü · Görüşme planlandı · Tamamlandı |
| `ogrenci.istek.tamamlandi.yardim` | Yeniden konuşmak istersen her zaman yeni istek gönderebilirsin. (Koşul: durum "Tamamlandı", API değeri `kapandi`) |
| `ogrenci.olcek.baslik` | Ölçeklerim |
| `ogrenci.olcek.bos` | Şu anda doldurman istenen bir form yok. |
| `ogrenci.gizlilik.baslik` | Gizlilik ve rıza |
| `ogrenci.gizlilik.aciklama` | Neye izin verdiğini burada görür, kararını istediğin zaman değiştirebilirsin. |
| `ogrenci.yardim` | Hemen yardıma ihtiyacın varsa isteğinin görülmesini bekleme: 112'yi ara ya da yanındaki güvendiğin bir yetişkine söyle. ALO 183'ü de arayabilirsin. |

`ogrenci.yardim` istek ve form sayfalarında **herkese her zaman** görünür; yazılan içeriğe göre açılıp kapanmaz.

## 14. Veli portalı
| Anahtar | Metin |
|---|---|
| `veli.mesajlar.baslik` | Mesajlar |
| `veli.mesajlar.aciklama` | Rehber öğretmenin onaylayıp size gönderdiği mesajlar. |
| `veli.mesajlar.bos` | Henüz mesajınız yok. |
| `veli.mesajlar.gonderen` | Gönderen: {rehber_ad}, rehber öğretmen |
| `veli.yanit.baslik` | Yanıtınızı seçin |
| `veli.yanit.basarili` | Yanıtınız rehber öğretmene iletildi. |
| `veli.geribildirim.baslik` | Geri bildirim |
| `veli.geribildirim.aciklama` | Yanıt bekleyen mesajlar ve verdiğiniz yanıtlar. |
| `veli.geribildirim.bos` | Yanıt bekleyen mesaj yok. |
| `veli.riza.baslik` | Çocuğum için rıza |
| `veli.riza.aciklama` | Üç ayrı izin vardır. Her birine ayrı karar verir, kararınızı istediğiniz zaman değiştirebilirsiniz. |
| `veli.riza.yetiskin` | Öğrenci 18 yaşından büyük. Rıza kararını kendisi verir. |
| `veli.yardim` | Acil bir durumda 112'yi arayın. ALO 183'ten de destek alabilirsiniz. |

Üç hazır yanıtın metni ve kodları: `olcek-ve-veli.md` 5. bölüm.

## 15. Rıza durumu ve geri çekme onayı
Silinen ve kalan veriler `docs/04` 3.4 tablosuyla aynıdır. O tablo değişirse bu bölüm de değişir.

| Anahtar | Öğrenci | Veli |
|---|---|---|
| `riza.tur.ses_kaydi` | Ses kaydı | Ses kaydı |
| `riza.tur.akustik_analiz` | Ses tonu analizi | Ses tonu analizi |
| `riza.tur.olcek` | Formlar (ölçekler) | Formlar (ölçekler) |
| `riza.durum.verildi` | İzin verdin: {tarih} | İzin verdiniz: {tarih} |
| `riza.durum.yok` | İzin vermedin | İzin vermediniz |
| `riza.durum.geri` | İznini geri çektin: {tarih} | İzninizi geri çektiniz: {tarih} |
| `riza.bekleyen` | Kararın kaydedildi. Bu araç yalnızca velin de izin verirse kullanılır. | Kararınız kaydedildi. Bu araç yalnızca çocuğunuz da izin verirse kullanılır. |
| `riza.akustik.kosul` | Bu izni vermek için önce kendi ses kaydı iznini vermen gerekir. | Bu izni vermek için önce kendi ses kaydı izninizi vermeniz gerekir. |
| `riza.ver` / `riza.verme` | İzin veriyorum / İzin vermiyorum | İzin veriyorum / İzin vermiyorum |
| `riza.geri.dugme` | İznimi geri çek | İznimi geri çek |
| `riza.geri.hizmet` | İznini geri çekmen rehberinle görüşmeni ve alacağın desteği azaltmaz. | İzninizi geri çekmeniz çocuğunuzun alacağı desteği azaltmaz. |
| `riza.geri.kalici` | Silinen veriler geri getirilemez. Sonra yeniden izin verirsen yalnızca yeni kayıtlar kullanılır. | Silinen veriler geri getirilemez. Sonra yeniden izin verirseniz yalnızca yeni kayıtlar kullanılır. |
| `riza.geri.korunan` | Daha önce bir acil uyarı oluştuysa adına kayıtlı olarak uyarının türü ve zamanı, vaka (takip) kaydı ve işlem kayıtları kalır. Görüşmenin yazısı bunlara kopyalanmaz; rehberinin yazdığı kısa açıklamalar bulunabilir. Bu kayıtların ne kadar saklanacağı henüz belirlenmedi. | Daha önce bir acil uyarı oluştuysa çocuğunuzun adına kayıtlı olarak uyarının türü ve zamanı, vaka (takip) kaydı ve işlem kayıtları kalır. Görüşmenin yazısı bunlara kopyalanmaz; rehber öğretmenin yazdığı kısa açıklamalar bulunabilir. Bu kayıtların ne kadar saklanacağı henüz belirlenmedi. |
| `riza.geri.onay` | Geri çek ve sil | Geri çek ve sil |
| `riza.geri.basarili` | İznin geri çekildi. Silme işlemi başladı. | İzniniz geri çekildi. Silme işlemi başladı. |

**Sızıntıyı önleyen üç kural**
- `riza.akustik.kosul` yalnızca kişinin **kendi** ses kaydı kararına bakar. Karşı taraf izin vermediği için kart kapatılmaz ve bu metin gösterilmez (P4a).
- `riza.geri.korunan` her öğrenci ve veliye **her zaman aynı biçimde** gösterilir; uyarı veya vaka bulunup bulunmadığına göre değişmez. API bu ekrana uyarı veya vaka bilgisi göndermez.
- `riza.bekleyen` 18 yaş altında, karşı taraf izin vermiş olsa da olmasa da, karar kaydedildikten sonra hep aynı görünür. Her taraf yalnızca **kendi** kararını görür; API karşı tarafın kararını döndürmez.

> Karar bekliyor (f, inceleme Y7): Bugünkü planda silme, açık acil vaka olsa da hemen başlar. Silmenin ertelenmesi kabul edilirse `riza.geri.korunan` ve `riza.geri.basarili` **herkes için** değişir; kişiye özel erteleme iletisi gösterilmez.
> Karar bekliyor (a, inceleme O1): Döküm, kart, akustik değer ve form yanıtlarının üst saklama süresi yok; belirlenirse bu bölüm ve `riza-metinleri.md` değişir.

Onay penceresi sırası: başlık → ne silinir → ne kalır → `riza.geri.korunan` → `riza.geri.kalici` → `riza.geri.hizmet` → düğmeler (Vazgeç, Geri çek ve sil). Aşağıdaki listeler iki rolde ortaktır.

| Anahtar | Başlık | Ne silinir | Ne kalır |
|---|---|---|---|
| `riza.geri.akustik_analiz` | Ses tonu analizi iznini geri çek | Ses tonu sonuçları, sesin olağan hâline ait karşılaştırma bilgisi ve duraksama ölçümleri. Rehber öğretmenin ekranındaki kartlar bu bilgiler olmadan yeniden hesaplanır. | Ses kayıtları (saklama süresi bitene kadar), adları gizlenmiş görüşme yazısı ve form yanıtları. |
| `riza.geri.ses_kaydi` | Ses kaydı iznini geri çek | Ses kayıtları, gizlenen adların gerçek karşılıkları, ses tonu sonuçları, karşılaştırma bilgisi ve duraksama ölçümleri. Adları gizlenmiş görüşme yazısı ve ondan hazırlanan kartlar da silinir. Ses tonu analizi izni de sona erer. | Form yanıtları, hedefler, rehber öğretmenin onayladığı özetler ve yazılı notları. |
| `riza.geri.olcek` | Form iznini geri çek | Form yanıtları ve puanları. | Görüşme verileri. |

Üç türde de "Ne kalır" metninden sonra şu cümle gösterilir:

| Anahtar | Öğrenci | Veli |
|---|---|---|
| `riza.geri.kalan_ortak` | Görüşme tarihlerin, görüşme isteklerin ve veline gönderilmiş mesajlar. | Görüşme tarihleri, size gönderilmiş mesajlar ve çocuğunuzun diğer kayıtları. |

Onaylanmamış özet taslağının silinip silinmediği `docs/04` 3.4 tablosunda yazmıyor (inceleme O3). Tabloya eklenince `ses_kaydi` satırının silinenlerine "onaylanmamış özet taslakları" yazılır.

`RIZA_SONRASI_METIN_SIL=false` ise `ses_kaydi` satırında "Adları gizlenmiş görüşme yazısı ve ondan hazırlanan kartlar da silinir." cümlesi yerine şu yazılır: "Adları gizlenmiş görüşme yazısı ve ondan hazırlanan kartlar analizden çıkarılır, ancak silinmez."

## 16. Kalite raporu ve sistem durumu
| Anahtar | Metin |
|---|---|
| `kalite.baslik` | Kalite raporu |
| `kalite.etiket` | Sentetik veri · Oyuncu verisi |
| `kalite.sinir` | Bu sonuçlar sentetik veriden veya oyuncu seslerinden gelir. Gerçek çocuk konuşmasındaki doğruluk bilinmiyor. |
| `kalite.bos` | Henüz rapor yok. Ölçümler çalıştırılınca burada görünür. |
| `sistem.baslik` | Sistem durumu |
| `sistem.mod` | Gerçek · Demo |
| `sistem.kuyruk_bos` | Kuyrukta iş yok. |
