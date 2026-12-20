import type { AcilKategori, RizaTuru } from "./api-tipleri";

const TARIH = new Intl.DateTimeFormat("tr-TR", { dateStyle: "medium", timeStyle: "short", timeZone: "Europe/Istanbul" });

export const tarihYaz = (deger: string) => TARIH.format(new Date(deger));

/** 75.4 -> "1:15" */
export const sureYaz = (sn: number) => `${Math.floor(sn / 60)}:${String(Math.floor(sn % 60)).padStart(2, "0")}`;

export const yuzdeYaz = (oran: number) => `%${Math.round(oran * 100)}`;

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
