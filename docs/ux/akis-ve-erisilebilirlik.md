# Ekran Akışları ve Erişilebilirlik

> Kaynak: `docs/04` 2, 3, 5; `docs/05` 2; NFR-9. Yollar: `apps/web/lib/menu.ts`. Sahibi: urun-ux.

## 1. Akışlar
| Ekran | Akış | Dikkat |
|---|---|---|
| Giriş | Kullanıcı adı, parola → rolün başlangıç sayfası | Hata hangi alanın yanlış olduğunu söylemez |
| Bugün (rehber) | Acil uyarılar → süresi dolan vakalar → görüşme istekleri | Sıra sabittir; acil bölümü boşken de görünür |
| Öğrenciler | Ara veya süz → Üstlen → onay → öğrenci detayı | Kilitli satır tıklanmaz; ad, sınıf ve "Kilitli" görünür, rehber adı görünmez |
| Öğrenci detayı | Görüşmeler · Zaman içindeki değişim · Ölçekler · Hedefler sekmeleri | "Görüşme yükle" öğrenci seçili açılır; "Öğrenciyi bırak" sayfanın sonundadır |
| Görüşme yükle | Öğrenci → tür → dosya → yükle → adım ilerlemesi | Rıza yoksa dosya alanı yerine açıklama ve "Yazılı not ekle" |
| Görüşme detayı | Acil uyarı (varsa) → önerilen adım → alt sinyaller → güven → döküm → özet | Öneri ile güven aynı ekranda görünür; uyumsuzluk notu yalnızca alt sinyallerde |
| Acil uyarı | Uyarı → destek hatları → adımlar (ikincisi aileyle iletişim uyarısı) → Gördüm → vaka | Yedek ve diğer rehberde yalnızca uyarı: kaynak ve vaka bağlantısı yok; rehbersiz öğrencide "Öğrenciyi üstlen" |
| Kasa | Dökümde etikete bas → gerekçe → tek değer | Değer pencere kapanınca ekrandan kalkar |
| Vakalar | Liste → durumu değiştir → gerekçe → geçmiş | Öncelik sözcükle yazılır |
| Veli onay kutusu | Talep → taslak → düzenle → onayla veya reddet | Taslağı hangi katmanın hazırladığı görünür; toplu onay yok |
| Öğrenci portalı | Görüşmelerim; üstte "Rehberimle görüşmek istiyorum" düğmesi, altında hedefler kısayolu | Sinyal, öncelik ve vaka yok; kırmızı ve uyarı dili yok |
| Form doldurma | Yönerge → tek tek madde → gönder → teşekkür | Geri dönülebilir; süre sayacı gösterilmez |
| Veli portalı | Mesaj → hazır yanıt | Tek sütun; yanıt düğmeleri mesajın hemen altında |
| Rıza (öğrenci, veli) | Ortak bölüm → üç kart → her birine ayrı karar | Önceden seçim yok; geri çekme, izin vermek kadar kolay |

## 2. Erişilebilirlik kararları (hedef: WCAG 2.2 AA)
**Klavye ve odak**
- Bütün işlemler klavyeyle yapılır. İlk odak durağı "İçeriğe geç" bağlantısıdır.
- Odak çerçevesi en az 2 px ve çevresine göre en az 3:1 kontrastlıdır; yapışkan üst çubuk odaktaki öğeyi kapatmaz.
- Pencere açılınca odak başlığa gider, pencere içinde kalır, Esc ile kapanır ve açan düğmeye döner. Silme ve bırakma pencerelerinde ilk düğme "Vazgeç"tir.
- Dosya yükleme sürükle-bırak olmadan da yapılır.

**Renk ve metin**
- Metin kontrastı en az 4.5:1, büyük metin ve arayüz sınırları en az 3:1.
- Durum, öncelik, güven ve konuşmacı bilgisi renkle birlikte ikon veya sözcükle verilir. Grafikte seriler çizgi biçimi ve işaretle de ayrılır.
- Kırmızı yalnızca acil uyarı ve hatada kullanılır; öneriler kırmızı gösterilmez.
- Gövde metni en az 16 px; %200 büyütmede içerik kaybolmaz.

**Duyurular**
- Yeni acil uyarı `role="alert"` ile duyurulur; odağı çalmaz, kendiliğinden kapanmaz, ses çalmaz ve yanıp sönmez. Sayfalar üstü duyuru adsızdır (`acil.duyuru`), çünkü odada başka bir öğrenci veya veli olabilir. Ad ve tür yalnızca Bugün sayfasında veya uyarı açılınca görünür.
- Adım ilerlemesi `aria-live="polite"` ile yalnızca adım değişince duyurulur.
- Form hatası alanın yanında yazar ve `aria-describedby` ile bağlanır; girilen metin silinmez.

**Grafik ve ses**
- Trend grafiğinin yanında "Tablo olarak göster" seçeneği vardır.
- Bölüm sesi kendiliğinden başlamaz; oynat ve duraklat klavyeyle çalışır. Metin karşılığı dökümdür.

**Giriş ve oturum**
- Parola yapıştırılabilir, parola yöneticisi engellenmez, bilmece türü doğrulama yoktur.
- Oturum süresi dolunca `hata.oturum` metni gösterilir. Yazılı not ve veli mesajı gibi gönderilmemiş metin giriş penceresinin arkasında gizlenir; yalnızca aynı kullanıcı yeniden girerse gösterilir, başka kullanıcı girerse silinir. Tarayıcı deposuna yazılmaz.

**Sade dil**
- Cümleler kısa, düğmeler eylem bildirir ("Onayla ve veliye göster"). Kısaltma ilk geçtiği yerde açıklanır.

## 3. 375 px mobil (öğrenci ve veli öncelikli)
- Tek sütun; yatay kaydırma yok (320 px genişlikte de). Yalnızca tablo kendi içinde kayabilir.
- Dokunma alanı en az 44 x 44 px, düğmeler arası en az 8 px.
- Sol menü, adı yazılı bir "Menü" düğmesiyle açılır; yalnızca ikonlu gezinme yok.
- 112 ve ALO 183 `tel:` bağlantısıdır; numara metin olarak da okunur.
- Rıza kartında iki düğme alt alta ve aynı görsel ağırlıktadır.
- Rehber ekranları 1280 px için tasarlanır, 375 px'te de okunur; liste tablosu kart görünümüne döner.

## 4. Test için kabul listesi (qa-test)
1. Fare olmadan: giriş, üstlenme, yükleme, kasa açma, veli onayı, rıza geri çekme.
2. 375 px: öğrenci ve veli sayfalarında yatay kaydırma yok.
3. Gri tonlamada durum, öncelik ve konuşmacı ayırt edilir.
4. Öğrenci ve veli sayfalarında sinyal, öncelik ve vaka **durumu** görünmez. Rıza metnindeki "vaka (takip) kaydı" açıklaması bunun dışındadır.
5. `{` ile başlayan doldurulmamış yer tutucu ekranda görünmez.
6. Rıza geri çekme penceresi, acil uyarısı olan ve olmayan öğrencide (ve velisinde) birebir aynıdır; API yanıtında uyarı veya vaka bilgisi yoktur.
7. Öğrencinin rıza ekranı velinin kararını, velininki öğrencinin kararını göstermez; API yanıtında da yoktur.
8. Aileyle iletişim uyarısı atanmış, yedek ve rehbersiz sürümlerin üçünde de ve bütün uyarı türlerinde görünür.
9. Yedek ve diğer rehberlerin uyarısında kaynak yazmaz; sayfalar üstü duyuruda öğrencinin adı yoktur.
10. Yazıya çevirme hata verince hem görüşmede hem Bugün sayfasında acil denetimin tamamlanmadığı yazar.
11. `acil.ulasilamiyor` üç acil sürümün hepsinde ve bütün uyarı türlerinde, aile uyarısından hemen sonra görünür.
12. Ses tonu analizi kartı, karşı tarafın ses kaydı kararı ne olursa olsun aynı görünür.
