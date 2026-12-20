import type { AcilKategori, RizaTuru, Sinyal } from "./api-tipleri";

const TARIH = new Intl.DateTimeFormat("tr-TR", { dateStyle: "medium", timeStyle: "short", timeZone: "Europe/Istanbul" });

export const tarihYaz = (deger: string) => TARIH.format(new Date(deger));

/** 75.4 -> "1:15" */
export const sureYaz = (sn: number) => `${Math.floor(sn / 60)}:${String(Math.floor(sn % 60)).padStart(2, "0")}`;

export const yuzdeYaz = (oran: number) => `%${Math.round(oran * 100)}`;

/** Ses ölçümünün öğrencinin olağanına göre değişimi. */
export function degisimYaz({ ad, olagan, simdi }: Sinyal["ayrintilar"][number]): string {
  const sayi = (n: number) => n.toLocaleString("tr-TR");
  return ad === "hiz_hece_sn"
    ? `Konuşma hızı ${sayi(olagan)} → ${sayi(simdi)} hece/sn`
    : `Ses düzeyi ${sayi(olagan)} → ${sayi(simdi)} dB`;
}

export const ACIL_TURU: Record<AcilKategori, string> = {
  kendine_zarar: "Kendine zarar ifadesi olabilir",
  istismar: "İstismar ifadesi olabilir",
  agir_siddet: "Ağır şiddet ifadesi olabilir",
};

export const RIZA_ADI: Record<RizaTuru, string> = {
  ses_kaydi: "Ses kaydı",
  akustik_analiz: "Ses tonu analizi",
  olcek: "Ölçek doldurma",
};

export const KONU_ADI: Record<string, string> = {
  aile: "Aile",
  akranlar_dislanma: "Akranlar ve dışlanma",
  zorbalik: "Zorbalık",
  okul_uyumu: "Okul uyumu",
  okul_disi_cevre: "Okul dışı çevre",
  madde: "Madde",
  guvenlik: "Güvenlik",
  gelecek_kaygisi: "Gelecek kaygısı",
};
