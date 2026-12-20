# Ölçek Ekranları ve Veli Mesajları

> Kaynak: `docs/04` 3.9, 3.10; ADR-030, 037, 041, 045. Sahibi: urun-ux. Şablon dosyalarını backend yazar (`apps/api/app/templates/`).

## 1. Ölçeklerin öğrenciye görünen adı (`ogrenci_ekran_adi`)
| Ölçek (yalnızca rehber ekranı ve kaynakça) | `ogrenci_ekran_adi` |
|---|---|
| Riskli Davranışlar Ölçeği, lise formu (36 madde) | Kendim hakkında |
| Riskli Davranışlar Ölçeği, üniversite formu (60 madde) | Kendim hakkında |
| Ortaokul ölçeği (henüz seçilmedi) | Okulum ve ben (ayrılmış ad; ölçek seçilince içeriğine göre gözden geçirilir) |

Nötr ad öğrenciyi etiketten korur ama içeriği gizlemez: hassas konular yönergede önceden söylenir. Özgün ad öğrenciye giden API yanıtında da bulunmamalıdır.

## 2. Öğrenci ekranı
| Anahtar | Metin |
|---|---|
| `olcek.sure` | {madde_sayisi} soru var. Acele etmene gerek yok. |
| `olcek.yonerge` | Bu bir sınav değil, doğru ya da yanlış yanıt yok. Her soruda sana en yakın seçeneği işaretle. |
| `olcek.konular` | Bazı sorular sigara, alkol, madde kullanımı, okulu bırakma veya kendine zarar verme düşüncesi gibi hassas konularda olabilir. Zorlanırsan durup rehber öğretmeninle konuşabilirsin. |
| `olcek.kim_gorur` | Yanıtlarını rehber öğretmenin görür. Kendine zarar verme düşüncesiyle ilgili bazı yanıtlar acil uyarı oluşturabilir. Uyarı hemen görülmeyebilir. |
| `olcek.kaydetme` | Yanıtların formu gönderdiğinde kaydedilir. Yarıda çıkarsan baştan başlaman gerekir. |
| `olcek.basla` | Başla |
| `olcek.ilerleme` | Soru {sira} / {toplam} |
| `olcek.geri` / `olcek.ileri` | Önceki / Sonraki |
| `olcek.secim_yok` | Devam etmek için bir seçenek işaretle. |
| `olcek.gonder` | Yanıtlarımı gönder |
| `olcek.tesekkur` | Teşekkürler. Yanıtların rehber öğretmenine iletildi. Konuşmak istersen görüşme isteyebilirsin. |
| `olcek.izin_bekleniyor` | İzin bekleniyor: bu formdaki sorular örnek metindir. |
| `olcek.yonerge_maddesi` | Bu satırda "{secenek}" seçeneğini işaretle. |

- `olcek.konular` yalnızca ölçek bu konuları içeriyorsa gösterilir (Riskli Davranışlar Ölçeği'nde gösterilir).
- `olcek.tesekkur` ve `ogrenci.yardim` (`metinler.md` 13) her gönderimde aynıdır. Öğrenciye puan, kalite durumu veya uyarı oluştuğu bilgisi yanıta göre değişen bir ekranla gösterilmez; uyarı olasılığı zaten önceden söylenir.

## 3. Tekrar doldurma daveti
Rehber karar verirse gönderilir. Nedenin hız veya tek tip yanıt olduğu öğrenciye söylenmez.

| Anahtar | Metin |
|---|---|
| `olcek.tekrar.baslik` | Bu formu tekrar doldurmak ister misin? |
| `olcek.tekrar.metin` | Bazen yoğun ya da yorgun bir ana denk gelebilir. İstersen rahat bir zamanda yeniden doldurabilirsin. İstemezsen sorun değil. |
| `olcek.tekrar.evet` | Yeniden doldur |
| `olcek.tekrar.hayir` | Şimdi değil |

Rehber ekranı: `olcek.kalite.guvenilir` "Yanıtlar tutarlı" · `olcek.kalite.supheli` "Yanıtlar hızlı veya tek tip görünüyor; sonucu öğrenciyle birlikte değerlendirin" · `olcek.kalite.gecersiz` "Bu doldurma değerlendirmeye uygun değil; nedenini öğrenciye suçlamadan sorabilirsiniz" · `olcek.uzmana` "Yanıtlarda kendine zarar düşüncesine işaret eden maddeler var. Öğrenciyle hemen görüşün ve uzmana yönlendirmeyi değerlendirin."

## 4. Veli mesajı yazım rehberi
1. **Kısa:** 3-5 cümle, telefonda tek ekrana sığar.
2. **Olumlu başla:** İlk cümle iş birliğini anlatır, eksiği değil.
3. **Tek somut adım:** Bir mesajda yalnızca bir istek.
4. **Suçlama yok:** "Siz ilgilenmiyorsunuz", "çocuğunuz uyumsuz" gibi ifadeler yazılmaz. Karşılaştırma ve kesin yargı da yazılmaz.
5. **Öğrencinin sözünü taşıma:** Görüşmede anlatılanlar, ses tonu, form sonucu ve vaka bilgisi yazılmaz. Olanak varsa öğrenciye mesajdan önceden söz edilir.
6. **Tanı ve etiket yok.** Ortak doğrulayıcının yasakladığı sözcükler ("risk", "tehlike" ve tanı adları dahil) kullanılmaz.
7. **Ek sorunu:** `{takma_ad}` sonra gerçek adla değişir; ek getirilmez. "{takma_ad} için", "{takma_ad} ile" gibi yapılar kullanılır.
8. Açık acil vakada yapay zekâ taslağı yoktur. Veliyle iletişimden önce okulun koruma sürecine danışılır; istismar şüphesinde portaldan mesaj gönderilmez (`acil.llm_kapali.veli`).
9. **Önce öğrencinin evdeki güvenliği:** Öğrenci evle ilgili bir zorluk anlattıysa mesajdan önce onunla konuşulur; mesajın ona zarar vermeyeceğinden emin olunmazsa gönderilmez.

## 5. Velinin hazır yanıtları
Metinler `docs/04` 3.10 ile aynıdır; kodlar öneridir.

| `yanit_kodu` | Metin |
|---|---|
| `gorusmeye_gelebilirim` | Teşekkürler, görüşmeye gelebilirim |
| `aksam_arayin` | Akşam saatlerinde arayabilir misiniz? |
| `konusmak_istiyorum` | Bu konuyu konuşmak istiyorum |

## 6. Şablon önerileri (`destek_turu` x `onerilen_adim_turu`)
Her mesaj: selam + gövde + `{gorusme_cumlesi}` + kapanış.

- **Selam:** Merhaba,
- **Kapanış:** İlginiz için teşekkür ederim.
- **İmza:** Şablona yazılmaz; gönderen adı ekranda `veli.mesajlar.gonderen` ile görünür.

| `destek_turu` | `gorusmeye_davet` | `evde_konusma` | `okul_etkinligi` |
|---|---|---|---|
| `okula_uyum` | {takma_ad} için okulda kendini daha rahat hissedeceği bir düzen kurmak istiyoruz. Siz onu en iyi tanıyanlardansınız. Birlikte küçük bir plan yapmak için sizi kısa bir görüşmeye davet ediyorum. | {takma_ad} için okul günlerini kolaylaştıracak küçük adımlar üzerinde çalışıyoruz. Bu hafta uygun bir akşam, gününün nasıl geçtiğini sorup yalnızca dinlemeniz iyi bir başlangıç olur. | {takma_ad} için okulda kendini rahat hissedeceği yeni ortamlar açmak istiyoruz. Okuldaki etkinliklerden hangisinin ilgisini çekebileceğini birlikte konuşup seçimi ona bırakabilirsiniz. |
| `akran_iliskileri` | {takma_ad} için okulda arkadaşlıklarını destekleyecek adımlar planlıyoruz. Sizin gözlemleriniz bize yol gösterir. Birlikte konuşmak için sizi kısa bir görüşmeye davet ediyorum. | {takma_ad} için okulda arkadaşlıklarını destekleyecek adımlar planlıyoruz. Bu hafta birlikte vakit geçirirken neler yapmaktan hoşlandığını sorabilirsiniz. Öğüt vermeden dinlemeniz yeterli. | {takma_ad} için yaşıtlarıyla ortak ilgi alanlarında buluşabileceği ortamlar arıyoruz. Katılmak isteyebileceği bir okul etkinliğini birlikte seçmeniz güzel bir adım olur. |
| `ders_motivasyonu` | {takma_ad} için derslere ilgisini destekleyecek bir çalışma düzeni planlıyoruz. Ona nasıl bir çalışma düzeninin iyi geldiğini sizden dinlemek bize yardımcı olur. Bunun için sizi kısa bir görüşmeye davet ediyorum. | {takma_ad} için derslere ilgisini destekleyecek küçük hedefler belirliyoruz. Bu hafta hangi konuyu öğrenmekten keyif aldığını sorabilir, gösterdiği çabayı fark ettiğinizi söyleyebilirsiniz. | {takma_ad} için öğrendiklerini kullanabileceği etkinlikler arıyoruz. Okuldaki kulüp ve etkinliklerden ilgisini çekeni birlikte konuşup seçimi ona bırakabilirsiniz. |

**`{gorusme_cumlesi}`** yalnızca `gorusmeye_davet` satırında kullanılır. `gorusme_tercihi` değerleri planda tanımlı değil; öneri:

| `gorusme_tercihi` | Cümle |
|---|---|
| `yuz_yuze` | Okulda görüşebiliriz; size uygun zamanı birlikte belirleyelim. |
| `telefon` | Telefonla da görüşebiliriz; size uygun zamanı birlikte belirleyelim. |
| `farketmez` | Okulda veya telefonla, size nasıl uygunsa öyle görüşebiliriz. |

Diğer iki adımda yerine şu cümle gelir: "Konuşmak isterseniz aşağıdaki yanıtlardan birini seçebilirsiniz."

## 7. Şablon kontrolü (backend ve qa-test için)
- 9 şablonun hepsi ortak doğrulayıcıdan geçer; hiçbirinde `{takma_ad}` ardından ek veya kesme işareti yoktur.
- Çıktıda doldurulmamış süslü parantez kalmaz.
- Şablon görüşme içeriğine, sinyale veya vakaya değinmez.
