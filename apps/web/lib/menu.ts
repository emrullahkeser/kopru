/**
 * Rol bazlı sol menü ve menüde yer almayan sayfalar (docs/04 2.1).
 *
 * Sahibi: urun-ux. Dosya bağımlılıksızdır: `ikon` alanı lucide ikon adıdır (metin),
 * ikon bileşenine çevirmek arayüzün işidir.
 * Öğrenci ve veli menüsüne sinyal, öncelik veya vaka maddesi eklenmez (ADR-040).
 */

export type Rol = "rehber" | "ogrenci" | "veli";

/** Maddenin yalnızca belirli bir durumda gösterilmesi. */
export type MenuKosulu = "olcek_atanmis";

export interface MenuOgesi {
  readonly id: string;
  readonly baslik: string;
  readonly yol: string;
  readonly aciklama: string;
  readonly ikon: string;
  /** Yoksa madde her zaman görünür. */
  readonly kosul?: MenuKosulu;
}

export interface MenuDisiSayfa {
  readonly id: string;
  readonly baslik: string;
  /** Next.js dinamik yol biçiminde, ör. `/rehber/ogrenciler/[ogrenciId]`. */
  readonly yol: string;
  readonly aciklama: string;
  /** Bu sayfadayken etkin görünecek menü maddesinin `id` değeri. */
  readonly ustMenuId: string;
}

export const GIRIS_YOLU = "/giris";

/** Girişten sonra açılan sayfa. */
export const BASLANGIC_YOLU: Readonly<Record<Rol, string>> = {
  rehber: "/rehber/bugun",
  ogrenci: "/ogrenci/gorusmelerim",
  veli: "/veli/mesajlar",
};

export const MENULER: Readonly<Record<Rol, readonly MenuOgesi[]>> = {
  rehber: [
    {
      id: "bugun",
      baslik: "Bugün",
      yol: "/rehber/bugun",
      aciklama: "Acil uyarılar, süresi dolan vakalar ve görüşme istekleri",
      ikon: "calendar-check",
    },
    {
      id: "ogrenciler",
      baslik: "Öğrenciler",
      yol: "/rehber/ogrenciler",
      aciklama: "Öğrenci listesi, üstlenme ve bırakma",
      ikon: "users",
    },
    {
      id: "gorusme-yukle",
      baslik: "Görüşme yükle",
      yol: "/rehber/gorusme-yukle",
      aciklama: "Ses kaydı yükleyin veya yazılı not ekleyin",
      ikon: "upload",
    },
    {
      id: "vakalar",
      baslik: "Vakalar",
      yol: "/rehber/vakalar",
      aciklama: "Takip ettiğiniz vakalar ve durumları",
      ikon: "clipboard-list",
    },
    {
      id: "veli-onay",
      baslik: "Veli onay kutusu",
      yol: "/rehber/veli-onay",
      aciklama: "Onayınızı bekleyen veli mesajları",
      ikon: "mail-check",
    },
    {
      id: "kasa-kayitlarim",
      baslik: "Kasa erişim kayıtlarım",
      yol: "/rehber/kasa-kayitlarim",
      aciklama: "Açtığınız gizli bilgiler ve yazdığınız gerekçeler",
      ikon: "key-round",
    },
    {
      id: "kalite-raporu",
      baslik: "Kalite raporu",
      yol: "/rehber/kalite-raporu",
      aciklama: "Ölçüm sonuçları, veri kaynakları ve bilinen sınırlar",
      ikon: "chart-column",
    },
    {
      id: "sistem-durumu",
      baslik: "Sistem durumu",
      yol: "/rehber/sistem-durumu",
      aciklama: "Çalışan bileşenler, sürümler ve iş kuyruğu",
      ikon: "activity",
    },
  ],
  ogrenci: [
    {
      id: "gorusmelerim",
      baslik: "Görüşmelerim",
      yol: "/ogrenci/gorusmelerim",
      aciklama: "Görüşme tarihlerin ve rehberinin paylaştığı özetler",
      ikon: "messages-square",
    },
    {
      id: "hedeflerim",
      baslik: "Hedeflerim",
      yol: "/ogrenci/hedeflerim",
      aciklama: "Rehberinle belirlediğiniz adımlar",
      ikon: "target",
    },
    {
      id: "gorusme-istegi",
      baslik: "Rehberimle görüşmek istiyorum",
      yol: "/ogrenci/gorusme-istegi",
      aciklama: "Görüşme iste, istersen kısa bir not bırak",
      ikon: "hand",
    },
    {
      id: "olceklerim",
      baslik: "Ölçeklerim",
      yol: "/ogrenci/olceklerim",
      aciklama: "Rehberinin doldurmanı istediği formlar",
      ikon: "list-checks",
      kosul: "olcek_atanmis",
    },
    {
      id: "gizlilik",
      baslik: "Gizlilik ve rıza",
      yol: "/ogrenci/gizlilik",
      aciklama: "Neye izin verdiğini gör, kararını değiştir",
      ikon: "shield-check",
    },
  ],
  veli: [
    {
      id: "mesajlar",
      baslik: "Mesajlar",
      yol: "/veli/mesajlar",
      aciklama: "Rehber öğretmenin size gönderdiği mesajlar",
      ikon: "mail",
    },
    {
      id: "geri-bildirim",
      baslik: "Geri bildirim",
      yol: "/veli/geri-bildirim",
      aciklama: "Mesajlara hazır yanıtlarla dönüş yapın",
      ikon: "message-square-reply",
    },
    {
      id: "riza",
      baslik: "Çocuğum için rıza",
      yol: "/veli/riza",
      aciklama: "Neye izin verdiğinizi görün, kararınızı değiştirin",
      ikon: "shield-check",
    },
  ],
};

/** Menüde görünmeyen, başka bir sayfadan açılan sayfalar. */
export const MENU_DISI_SAYFALAR: Readonly<Record<Rol, readonly MenuDisiSayfa[]>> = {
  rehber: [
    {
      id: "ogrenci-detay",
      baslik: "Öğrenci detayı",
      yol: "/rehber/ogrenciler/[ogrenciId]",
      aciklama: "Görüşmeler, zaman içindeki değişim, ölçekler ve hedefler",
      ustMenuId: "ogrenciler",
    },
    {
      id: "gorusme-detay",
      baslik: "Görüşme detayı",
      yol: "/rehber/gorusmeler/[gorusmeId]",
      aciklama: "İşleme durumu, döküm, karar destek kartı ve özet",
      ustMenuId: "ogrenciler",
    },
    {
      id: "ses-ornegim",
      baslik: "Ses örneğim",
      yol: "/rehber/ses-ornegim",
      aciklama: "Konuşmacıları ayırmaya yardım eden kısa ses örneğiniz",
      ustMenuId: "gorusme-yukle",
    },
  ],
  ogrenci: [
    {
      id: "olcek-doldur",
      baslik: "Form doldur",
      yol: "/ogrenci/olceklerim/[uygulamaId]",
      aciklama: "Formu madde madde yanıtla",
      ustMenuId: "olceklerim",
    },
  ],
  veli: [],
};
