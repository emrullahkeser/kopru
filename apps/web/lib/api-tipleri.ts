/** API yanıtları (apps/api/app/schemas). Şema değişince burası da değişir. */
import type { Rol } from "./menu";

export interface Ben {
  ad: string;
  rol: Rol;
  demo_modu: boolean;
  oturum_bitis: string;
}

export interface OgrenciSatiri {
  id: number;
  ad: string;
  sinif: string;
  durum: "benim" | "bos" | "kilitli";
}

export type GorusmeDurumu = "yuklendi" | "isleniyor" | "hazir" | "hata";
export type RizaTuru = "ses_kaydi" | "akustik_analiz" | "olcek";

export interface OgrenciDetayi {
  id: number;
  ad: string;
  sinif: string;
  resit_degil: boolean;
  rizalar: { tur: RizaTuru; gecerli: boolean; eksik: ("ogrenci" | "veli")[] }[];
  referans: { durum: "yetersiz" | "hazir"; toplam_saniye: number };
  gorusmeler: { id: number; tarih: string; tur: "kalibrasyon" | "normal"; durum: GorusmeDurumu }[];
  hedefler: { id: number; metin: string; durum: "aktif" | "tamam" }[];
}

export interface Kanit {
  sira: number;
  baslangic: number;
  bitis: number;
}

export interface Sinyal {
  ad: "akustik" | "metin";
  etiket: "referans" | "mutlak";
  durum: "hazir" | "yetersiz" | "kapali";
  belirgin: boolean;
  guven: number | null;
  ayrintilar: { ad: "hiz_hece_sn" | "enerji_db"; olagan: number; simdi: number }[];
  konular: { konu: string; benzerlik: number; kanit: Kanit[] }[];
  kanit: Kanit[];
}

export interface KartVerisi {
  rubric_surumu: string;
  eksen1: { sinyaller: Sinyal[]; uyumsuzluk: boolean };
  eksen2: {
    stt_dusuk_oran: number;
    konusmaci_guven: number;
    kalibrasyon: "hazir" | "yetersiz" | "kapali";
    kalibrasyon_sn: number;
    manuel_dogrulama: boolean;
    mecaz_sayisi: number;
  };
  eksen3: { aksiyon: "oncelikli" | "yetersiz" | "olagan" };
}

export type AcilKategori = "kendine_zarar" | "istismar" | "agir_siddet";

export interface GorusmeDetayi {
  id: number;
  ogrenci_id: number;
  ogrenci_ad: string;
  tarih: string;
  sure_sn: number | null;
  durum: GorusmeDurumu;
  acil_vaka_acik: boolean;
  bolumler: {
    sira: number;
    baslangic: number;
    bitis: number;
    konusmaci: "rehber" | "ogrenci" | "bilinmiyor";
    metin_maskeli: string | null;
    stt_guven: number | null;
    manuel_dogrulama: boolean;
  }[];
  acil: {
    id: number;
    kural_kodu: string;
    kategori: AcilKategori;
    bolum_sira: number;
    notu: string | null;
    goruldu: boolean;
  }[];
  kart: KartVerisi | null;
  ses_uyarisi: "yok" | "yeni" | "goruldu";
}

export interface SesUyarisi {
  gorusme_id: number;
  ogrenci_ad: string;
  sinif: string;
  tarih: string;
  guven: number;
  ayrintilar: Sinyal["ayrintilar"];
  kanit: Kanit[];
  metin_belirgin: boolean;
}

export interface AcilSatiri {
  id: number;
  ogrenci_id: number;
  ogrenci_ad: string;
  sinif: string;
  kategori: AcilKategori;
  zaman: string;
  gorulme_zamani: string | null;
  gorunum: "atanmis" | "yedek" | "rehbersiz";
  gorusme_id: number | null;
  bolum_sira: number | null;
}

export interface VeliTalebi {
  id: number;
  ogrenci_ad: string;
  durum: "onay_bekliyor" | "onaylandi" | "reddedildi";
  metin: string;
  uretici: "claude" | "yerel" | "sablon" | null;
  zaman: string;
  acil_vaka_acik: boolean;
}

export interface VeliMesaji {
  id: number;
  ogrenci_ad: string;
  gonderen: string;
  metin: string;
  zaman: string;
}

export interface OgrenciGorusmesi {
  id: number;
  tarih: string;
  ozet: string | null;
}
