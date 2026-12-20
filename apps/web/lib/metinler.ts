/** Ortak ekran metinleri. Kaynak: docs/ux/metinler.md (anahtarlar yanda). */
export const METIN = {
  icerigeGec: "İçeriğe geç", // ortak.icerige_gec
  kapat: "Kapat", // ortak.kapat
  yenidenDene: "Yeniden dene", // ortak.yeniden_dene
  hataGenel: "İşlem tamamlanamadı. Yeniden deneyin.", // hata.genel
  hataGenelOgrenci: "İşlem tamamlanamadı. Yeniden dene.", // hata.genel.ogrenci
  hataBulunamadi: "Bu sayfa bulunamadı veya size açık değil.", // hata.bulunamadi
  girisBaslik: "KÖPRÜ'ye giriş", // giris.baslik
  girisAciklama: "Okulunuzun verdiği kullanıcı adı ve parolayla girin.", // giris.aciklama
  ogrenciYardim:
    "Hemen yardıma ihtiyacın varsa isteğinin görülmesini bekleme: 112'yi ara ya da yanındaki güvendiğin bir yetişkine söyle. ALO 183'ü de arayabilirsin.", // ogrenci.yardim
  veliYardim: "Acil bir durumda 112'yi arayın. ALO 183'ten de destek alabilirsiniz.", // veli.yardim

  demoSeridi: "Demo modu: analiz sonuçları sentetiktir, gerçek bir kişiye ait değildir.",
  kartAltBaslik: "Bu kart tanı koymaz, öğrenciyi puanlamaz. Değerlendirme ve karar sizindir.", // kart.alt_baslik
  sinyalYok: "Bu görüşmede öne çıkan bir sinyal yok. Bu, her şeyin yolunda olduğu anlamına gelmez.", // sinyal.yok
  uyumsuzluk:
    "Söyledikleri ile ses örüntüsü farklı yönde. Bunun birçok nedeni olabilir (yorgunluk, utangaçlık, ikinci dil). Görüşmede açık uçlu sormak isteyebilirsiniz.", // uyumsuzluk.metin
  guvenSinir: "Modeller şimdilik yalnızca sentetik seslerle denendi. Gerçek çocuk konuşmasındaki doğruluk bilinmiyor.", // guven.sinir
  acilNeden:
    "Bu uyarı ifade listesine göre çalışan bir kuraldan geldi. Emin olunamayan ifadeler de uyarı olarak düşer; değerlendirme sizindir.", // acil.neden
  acilYz: "Bu vakada yapay zekâ metin üretmez. Veliye otomatik bir şey gönderilmedi.", // acil.yz, acil.veli
  acilAdim1: "Hemen yardım gerekiyorsa 112'yi arayın ve öğrencinin yanında kalın.", // acil.atanmis.adim1
  acilAdim2:
    "Aileyi aramadan önce ilgili bölümü okuyun. İstismar veya ev içi şiddet şüphesi varsa ya da bundan emin değilseniz, okulunuzun koruma sürecine danışmadan aileye haber vermeyin.", // acil.atanmis.adim2
  acilAdim3:
    "İhmal, istismar veya şiddet şüphesinde emin olmayı beklemeden okulunuzun koruma sürecini başlatın. ALO 183'e danışabilir ve bildirim yapabilirsiniz. Öğrenciye olayı ayrıntılarıyla anlattırmayın.", // acil.atanmis.adim3
  acilSinir: "Yalnızca bu uyarıyı görüyorsunuz. Öğrencinin görüşmeleri ve diğer bilgileri size kapalı.", // acil.yedek.sinir
  acilHataAdimi:
    "Bu kaydın işlenmesi tamamlanmadı. Uyarı çıkmaması, acil bir durum olmadığı anlamına gelmez. Sizi endişelendiren bir şey varsa beklemeden harekete geçin.", // adim.hata.dokum_kural_maske
  sesUyarisi: "Kendi olağan örüntüsünden belirgin sapma", // sinyal.akustik.belirgin
  sesUyarisiAciklama:
    "Ses tonu öğrencinin kendi olağan konuşmasıyla karşılaştırılır. Nedenini söylemez, tanı değildir ve tek başına öncelikli görüşme önermez.", // bugun.ses.aciklama
  sesUyarisiAdim: "İşaretli bölümleri okuyun, sonra öğrenciyle kısa bir görüşme yapmayı düşünün.", // ses_uyarisi.adim
  sesUyarisiBos: "Görülmeyi bekleyen ses tonu uyarısı yok. Bu, her şeyin yolunda olduğu anlamına gelmez.", // bugun.ses.bos

  // metinler.md'de henüz karşılığı yok; urun-ux onayı bekliyor.
  menu: "Menü",
  bolumHazirDegil: "Bu bölüm henüz hazır değil.",
  hataBaslik: "Bir sorun oluştu",
  bulunamadiBaslik: "Sayfa bulunamadı",
  baslangicaDon: "Başlangıç sayfasına dön",
} as const;
