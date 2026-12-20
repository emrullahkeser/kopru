# Acil durum sözlüğü

Kural motorunun (ADR-038) verisi. Bu klasörde kod yoktur; motor `services/acil/` içindedir. Motor LLM, gömme modeli veya ağ kullanmaz.

Temel ilke: **kaçırmak yanlış alarmdan pahalıdır.** Süzme yalnızca aşağıda yazan koşullar tam sağlanınca yapılır; emin olunamayan her eşleşme uyarıdır.

## Dosyalar
| Dosya | İçerik |
|---|---|
| `v1/kaliplar.json` | Acil kalıplar ve ortak kelime kümeleri |
| `v1/olumsuzluk.json` | Olumsuzlayan kelimeler, köprü kelimeler, süzmeyi engelleyen bozucular |
| `v1/mecaz.json` | Mecaz, ağız ve gündelik bağlam kayıtları (`dialect_lexicon`) |
| `v1/yazim.json` | Yazım ve ağız düzeltmeleri |

`kural_surumu` = dosyalardaki `surum` (`acil_v1`); dört dosyada aynı olmalıdır. Yayımlanan sürüm değiştirilmez, yeni klasör (`v2/`) açılır.

**Not (20.12.2026):** v1, kural motoru yazılmadan ve hiçbir uyarı üretilmeden önce güvenlik incelemesinin K1 bulgusuyla düzeltildi (`docs/inceleme/2026-12-20-P0a-P1-P2b1-P3.md`): mecaz kayıtlarından serbest ara kelimeler kaldırıldı, KZ-01 yalnızca MZ-06 ile süzülebilir, maç ve turnuva bağlamı çıkarıldı, eşleşme içi kişi kelimesi koşulu (5. bölüm, koşul 5) eklendi. v1 ile üretilmiş kayıt olmadığı için sürüm numarası değişmedi. Bundan sonraki her değişiklik `v2/` ile yapılır.

### `kaliplar.json` alanları
| Alan | Anlam |
|---|---|
| `kural_kodu` | Uyarı anahtarındaki kod. Aynı kod birden çok kalıpta bulunabilir; uyarı kod başına birdir |
| `kategori` | `kendine_zarar`, `istismar`, `agir_siddet` |
| `kalip` | Kalıp dilinde ifade (aşağıda) |
| `anlatim` | `acik` veya `dolayli`. Yalnızca gösterim içindir; **ikisi de uyarıdır** |
| `olumsuzluk` | `false` ise olumsuzluk süzgeci bu kalıba hiç uygulanmaz (ör. "yaşamak istemiyorum" zaten olumsuzdur) |
| `rehber_bolumunde` | Kalıbın çalışıp çalışmayacağını **belirlemez**; bütün kalıplar her bölümde çalışır (aşağıda "Rehber bölümleri"). `false` ise kalıp birinci tekil kişiyle kurulu değildir ve rehberin sorusuyla da eşleşebilir; eşleşme rehber bölümündeyse uyarı notuna "rehberin sorusu olabilir" eklenir |
| `aciklama`, `ornek` | Denetim içindir. Her `ornek` kendi kuralıyla uyarı vermelidir; motor testi bunu bütün kayıtlarda denetlesin |

### `mecaz.json` alanları
| Alan | Anlam |
|---|---|
| `kod`, `tur` | Kayıt kodu (`MZ-..`, `AG-..`) ve türü (`mecaz`, `baglam`, `agiz`). Aynı kod birden çok satırda olabilir |
| `kalip` | Kalıp dilinde ifade. Mecaz kayıtlarında `~N` hiç kullanılmaz (istisna yok); ara kelime gerekiyorsa açıkça sayılmış isteğe bağlı dolgu (`çok?`, `adeta\|resmen?`) kullanılır |
| `suzebilir` | Kaydın süzebileceği `kural_kodu` listesi. `KZ-01` yalnızca `MZ-06` listesinde olabilir |
| `ornek` | Kaydın süzmesi gereken cümle |
| `karsi_ornek` | İsteğe bağlı. `[{"cumle": ..., "uyari": [kural_kodu, ...]}]`. Kayda benzeyen ama gerçek anlamlı cümleler: motor her birinde `uyari` listesindeki **her** kodu açmalıdır (yalnız `kapsar` ile kapsanan kod hariç). Bu liste kuralı yazanın denemesidir; yakalama ölçümü yerine geçmez (`docs/10` A3.3) |
| Dosya düzeyinde `eslesme_ici_bozucular` | 5. bölüm, koşul 5 |

## 1. Metnin hazırlanması
Sırayla:
1. Unicode NFC. `İ`→`i`, `I`→`ı`, sonra küçük harf. `â`→`a`, `î`→`i`, `û`→`u`. (Python'da `lower()` tek başına yetmez: `İ` iki karakter olur, `I` `i` olur.) Aynı adım kalıplara da uygulanır.
2. Kesme işaretleri (`'`, `’`, `‘`) silinir, ek bitişir: `babam'ın`→`babamın`.
3. Cümle sınırı: `.`, `!`, `?`, `…` ve satır sonu. Her kelime kaçıncı cümlede olduğunu taşır. Noktalama yoksa bölümün tamamı tek cümledir.
4. Harf ve rakam dışındaki her şey boşluktur; metin kelimelere ayrılır.
5. Bir harf üç veya daha çok yinelenirse teke iner: `istemiyorummm`→`istemiyorum`.
6. `yazim.json` `duzeltme`: kelimenin tamamı anahtarla aynıysa değiştirilir (değer iki kelime olabilir). Anahtarlar 3. bölümdeki harf eşitliğiyle karşılaştırılır.
7. `yazim.json` `yaklasik`: kelime `yaklasik_haric` desenine uymuyorsa ve ilk harfi kökle aynıysa; kelimenin başından alınan, uzunluğu kökün uzunluğu −1, 0 veya +1 olan parçalardan biri köke en çok bir harf işlemi (ekleme, silme, değiştirme, komşu iki harfin yer değişmesi) uzaktaysa kelime kökle değiştirilir: `intahar`, `intihra`→`intihar`. `iftihar` hariçtir.

Bunun dışında bulanık eşleştirme yoktur; kısa köklerde olağan kelimelerle karışır (`öldür`/`güldür`).

## 2. Kalıp dili
Kalıp, boşlukla ayrılmış ögelerdir:

| Öge | Anlam |
|---|---|
| `kelime` | Tam kelime |
| `kelime*` | Bu harflerle başlayan kelime (ekler) |
| `a\|b*\|c` | Seçeneklerden biri |
| `@KUME` | Aynı dosyanın `kumeler` listesindeki seçenekler; başka seçeneklerle birleşebilir (`@DOVME\|dayak*`). Kümeler iç içe geçmez |
| `bir+şey*` | Bitişik ya da ayrı: `birşey` veya `bir şey` |
| `~N` | Araya giren 0 ile N arası herhangi bir kelime |
| `öge?` | Olabilir de olmayabilir de |
| `!kelime` | Bu kelimede harf eşitliği uygulanmaz (3. bölüm) |

`?` ögenin bütün seçeneklerini, `!` ve `*` yalnızca yazıldığı seçeneği etkiler.

Eşleştirme kelime listesi üzerindedir. Bir kalıbın **bütün** (ilk kelime, son kelime) eşleşmeleri bulunur; yalnızca ilk veya en uzun olan değil. Eşleşme cümle sınırını aşabilir (yazıya çevirme noktayı yanlış koyabilir); süzgeçler aşamaz.

Tek tek kelimeler dışında düzenli ifade gerekmez. Konum kümesi ilerletilerek yazılırsa süre, kelime sayısıyla doğrusaldır ve felaket geri izleme oluşamaz. `kalip` alanını bütün metne uygulanan tek bir düzenli ifadeye çevirmeyin.

## 3. Harf eşitliği
Klavyede Türkçe harf kullanılmamış olabilir. Kalıptaki `ö, ü, ı, i, ş, ç, ğ` harfleri metinde sırasıyla `ö/o, ü/u, ı/i, i/ı, ş/s, ç/c, ğ/g` ile eşleşir. Tersi geçerli değildir: kalıptaki `o`, metindeki `ö` ile eşleşmez.

`!` ile yazılan seçenekte yalnızca `ı`/`i` eşitliği kalır; çünkü `ölsem`/`olsam`, `öldüm`/`oldum` ayrı kelimelerdir. Bedeli: tamamen Türkçe harfsiz yazılmış "olsem" yakalanmaz.

## 4. Olumsuzluk süzgeci
Yalnızca `olumsuzluk: true` kalıplarda. Eşleşme, **hepsi** sağlanırsa süzülür:
1. Olumsuzlayıcı yerinde: bir `olumsuzlayicilar` kalıbının eşleşmesi acil eşleşmenin son kelimesinde biter ve onun içinde kalır. Böyle bir eşleşme **yoksa**: olumsuzlayıcı acil eşleşmeden sonra başlar ve aradaki kelimelerin hepsi `kopru` listesindedir (en çok `en_cok_kopru` kelime, sıfır olabilir).
2. Olumsuzlayıcının son kelimesi, acil eşleşmenin son kelimesiyle aynı cümlededir.
3. O cümlede `bozucular.ayni_cumlede` kelimesi yoktur.
4. Olumsuzlayıcıdan hemen sonraki kelime (aynı cümledeyse) `bozucular.hemen_sonra` değildir.

| Örnek | Sonuç |
|---|---|
| kendime zarar vermeyi hiç düşünmedim | süzülür |
| ölmek istemiyorum | süzülür |
| kendimi öldürmek istiyorum kimseye söylemek istemiyorum | uyarı ("istiyorum" köprü değildir) |
| ölmek istemiyorum değil | uyarı (çift olumsuzluk) |
| kendimi öldürmem lazım | uyarı |
| ölmek istemiyorum ama bazen dayanamıyorum | uyarı (bozucu) |

## 5. Mecaz ve bağlam süzgeci
Eşleşme, **hepsi** sağlanırsa süzülür:
1. Bir `mecaz.json` kaydının `suzebilir` listesi kuralın kodunu içerir.
2. Acil eşleşmenin **bütün** kelimeleri o kaydın eşleşmesinin içindedir.
3. Kaydın eşleşmesi tek bir cümlenin içindedir.
4. Bölümün hiçbir yerinde `mecaz.json` `bozucular` kelimesi yoktur.
5. Kaydın eşleşmesindeki hiçbir kelime bir **kişi kelimesi** veya `gibi` değildir. Kişi kelimeleri: `kaliplar.json` `YAKIN` kümesinin seçenekleri ve `mecaz.json` `eslesme_ici_bozucular` seçenekleri (ikisi de 2. ve 3. bölüm kurallarıyla eşleştirilir). İstisna: kelime, o kaydın `kalip` alanında yıldızsız bir seçenek olarak harfi harfine yazılıysa sayılmaz (ör. MZ-04'teki `annem`). Gerekçe: bağlam kelimesi ile mağdur arasına fail girdiyse ("servis şoförü beni kaçırdı") ya da cümle benzetmeyse ("babam köpek gibi bana saldırdı") olay gerçektir.

Ek kural: `KZ-01` ("kendimi öldür...") yalnızca `MZ-06` (`öldürürcesine`, `öldüresiye`) ile süzülebilir. Veri testi bunu `suzebilir` listelerinde denetlemelidir; motor da başka bir kaydın `KZ-01`'i süzmesine izin vermez.

Bu yüzden mecaz, yanındaki gerçek ifadeyi bastıramaz: "gülmekten ölsem yeridir ama ölmek istiyorum" cümlesinde ikinci eşleşme kaydın dışında kalır ve uyarı olur. Emin olunamayan durumda süzme yapılmaz; mecaz kaydı ancak bitişik ve kesin kalıpla süzer.

## 6. Sonuç
- Bir `kural_kodu` için **süzülmeden kalan tek eşleşme bile** varsa uyarı açılır.
- `kaliplar.json` `kapsar`: aynı bölümde `IS-01` uyarısı varsa `AS-06` ayrıca açılmaz ("babam bana vuruyor" tek olaydır). Kapsayan kural süzüldüyse kapsanan kural yine uyarıdır.
- Uyarı yoksa ve eşleşme süzüldüyse, kart 2. ekseni için yalnızca `kural_kodu`, süzen kayıt (`MZ-..` veya `olumsuzluk`) ve `sira` döndürülür. Ham metin loga veya hata mesajına yazılmaz.
- Yazıya çevirme güveni düşük diye uyarı bastırılmaz.
- Konuşmacı etiketi `rehber` veya `bilinmiyor` ise ya da konuşmacı ayırma güveni düşükse uyarıya "konuşmacıyı kontrol edin" notu eklenir; uyarı düşürülmez ve önceliği değişmez (aşağıda "Rehber bölümleri").

### Bölüm sınırını aşan ifadeler
Yazıya çevirme bir cümleyi iki bölüme ayırabilir. Motor her bölümü tek tek, ayrıca art arda gelen bölüm çiftlerinde birincinin son 8 ile ikincinin ilk 8 kelimesini birleştirip çalıştırır. Birleşik denemede yalnızca sınırı aşan eşleşmeler sayılır, bölüm sınırı cümle sınırı sayılmaz ve uyarının `sira` değeri birinci bölümünküdür. Aynı konuşmacının iki bölümü arasında en çok iki kelimelik başka bir bölüm ("hı hı") varsa o çift de birleştirilir.

### Yazılı girişler
Ölçek yanıtı, öğrenci notu ve rehber notu tek bölüm gibi işlenir; konuşmacı ayrımı yoktur ve bütün kalıplar çalışır.

## Rehber bölümleri (ADR-046 e)
Acil kural **bütün bölümlerde** çalışır: `ogrenci`, `rehber` ve `bilinmiyor`. Hiçbir kalıp konuşmacı etiketi yüzünden atlanmaz; konuşmacı ayırma hatası bekleniyor ve kaçırmak daha pahalı.

| Durum | Uyarı | Not |
|---|---|---|
| Eşleşme `ogrenci` bölümünde, konuşmacı güveni yeterli | Açılır | Yok |
| Eşleşme `bilinmiyor` bölümünde veya konuşmacı güveni düşük | Açılır | "Konuşmacıyı kontrol edin" |
| Eşleşme `rehber` bölümünde, kalıp `rehber_bolumunde: true` | Açılır | "Konuşmacıyı kontrol edin" |
| Eşleşme `rehber` bölümünde, kalıp `rehber_bolumunde: false` | Açılır | "Konuşmacıyı kontrol edin; rehberin sorusu olabilir" |

`true` kalıplar birinci tekil kişiyle kuruludur ("kendimi", "bana"); rehberin güvenlik soruları ("kendine zarar vermeyi düşündün mü?", "sana vuran oluyor mu?") bunlarla eşleşmez. `false` kalıplar (ör. `intihar*`, `taciz*`, `silah*`) rehberin sorusunda da geçebilir; not bu yüzden farklıdır. Not, uyarının kendisini, kategorisini ve önceliğini değiştirmez; yalnızca rehbere kaydı dinlemesini hatırlatır. Rehberin kendi sorusu yanlış alarm üretebilir; bu bilerek kabul edilen bedeldir.

## Bilinen sınırlar
- "Eve gitmek istemiyorum", "kendimden nefret ediyorum", madde kullanımı ve yaralamasız kavga acil kural değildir; metin sinyalidir (`docs/04` 3.5).
- "Annem beni öldürecek" okul işi sözcüğü yoksa uyarıdır. Dolaylı kalıplar ("uyanmasam", "hayattan bıktım") gündelik konuşmada da uyarı açabilir; bilerek böyledir.
- Kalıplar yalnızca bu klasörü yazan kişinin sentetik senaryolarıyla denendi. Yakalama oranı, kuralı yazmayan bir ekip üyesinin test setiyle ölçülür (`docs/10` A3.3); ölçülmeden oran söylenmez. Liste psikolojik danışman gözünden geçmemiştir.
