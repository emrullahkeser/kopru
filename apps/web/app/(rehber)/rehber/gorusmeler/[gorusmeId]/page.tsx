import { TriangleAlert } from "lucide-react";
import Link from "next/link";

import { EylemDugmesi } from "@/components/ortak/eylem-dugmesi";
import { BosSatir, Etiket, HataKutusu, Panel, SayfaBasligi } from "@/components/ortak/panel";
import { YardimNotu } from "@/components/ortak/yardim-notu";
import { DestekKarti } from "@/components/rehber/destek-karti";
import { VakaKapatma } from "@/components/rehber/vaka-kapatma";
import type { GorusmeDetayi } from "@/lib/api-tipleri";
import { ACIL_TURU, sureYaz, tarihYaz, yuzdeYaz } from "@/lib/bicim";
import { METIN } from "@/lib/metinler";
import { sayfaMeta } from "@/lib/sayfalar";
import { apiOku } from "@/lib/sunucu-api";
import { cn } from "@/lib/utils";

export const metadata = sayfaMeta("rehber", "gorusme-detay");

const KONUSMACI = { rehber: "Rehber", ogrenci: "Öğrenci", bilinmiyor: "Bilinmiyor" } as const;

function AcilSerit({ g }: { g: GorusmeDetayi }) {
  return (
    <section className="border-2 border-destructive bg-card">
      <h2 className="flex items-center gap-2 bg-destructive px-4 py-2.5 font-semibold text-destructive-foreground">
        <TriangleAlert aria-hidden className="size-5" />
        Acil uyarı: önce ilgili bölüme bakın, sonra öğrenciyle en kısa sürede yüz yüze görüşün
      </h2>
      <div className="flex flex-col gap-4 p-4">
        <ul className="divide-y border">
          {g.acil.map((u) => (
            <li key={u.id} className="flex flex-wrap items-center gap-x-4 gap-y-2 px-4 py-3">
              <span className="font-semibold">{ACIL_TURU[u.kategori]}</span>
              {u.notu && <span className="text-muted-foreground">{u.notu}</span>}
              <a href={`#bolum-${u.bolum_sira}`} className="font-semibold text-primary underline underline-offset-4">
                İlgili bölümü aç
              </a>
              {u.goruldu ? (
                <Etiket>Görüldü</Etiket>
              ) : (
                <EylemDugmesi yol={`/rehber/acil/${u.id}/goruldu`}>Gördüm</EylemDugmesi>
              )}
            </li>
          ))}
        </ul>
        <YardimNotu metin={METIN.acilAdim1} />
        <YardimNotu metin={METIN.acilAdim2} />
        <YardimNotu metin={METIN.acilAdim3} />
        <p className="font-semibold">{METIN.acilYz}</p>
        <p className="text-sm text-muted-foreground">{METIN.acilNeden}</p>
        {g.acil_vaka_acik ? <VakaKapatma ogrenciId={g.ogrenci_id} /> : <p>Bu öğrencinin acil vakası kapatıldı.</p>}
      </div>
    </section>
  );
}

export default async function Sayfa({ params }: { params: Promise<{ gorusmeId: string }> }) {
  const { gorusmeId } = await params;
  const g = await apiOku<GorusmeDetayi>(`/rehber/gorusmeler/${encodeURIComponent(gorusmeId)}`);
  const acilBolumler = new Set(g.acil.map((u) => u.bolum_sira));
  return (
    <div className="flex flex-col gap-6">
      <SayfaBasligi
        baslik={`${g.ogrenci_ad}: görüşme`}
        aciklama={`${tarihYaz(g.tarih)}${g.sure_sn ? ` · ${sureYaz(g.sure_sn)}` : ""}`}
        yan={
          <Link href={`/rehber/ogrenciler/${g.ogrenci_id}`} className="font-semibold text-primary underline underline-offset-4">
            Öğrenci sayfası
          </Link>
        }
      />
      {g.durum === "hata" && <HataKutusu metin={METIN.acilHataAdimi} />}
      {g.acil.length > 0 && <AcilSerit g={g} />}
      {g.ses_uyarisi !== "yok" && (
        <section className="flex flex-wrap items-center justify-between gap-4 border border-l-4 border-l-primary bg-card p-4">
          <div className="flex max-w-prose flex-col gap-1">
            <h2 className="font-semibold text-primary-koyu">Ses tonu uyarısı: {METIN.sesUyarisi.toLocaleLowerCase("tr")}</h2>
            {g.acil.length === 0 && <p>{METIN.sesUyarisiAdim}</p>}
            <p className="text-sm text-muted-foreground">{METIN.sesUyarisiAciklama}</p>
          </div>
          {g.ses_uyarisi === "yeni" ? (
            <EylemDugmesi yol={`/rehber/gorusmeler/${g.id}/ses-uyarisi/goruldu`}>Gördüm</EylemDugmesi>
          ) : (
            <Etiket>Görüldü</Etiket>
          )}
        </section>
      )}
      <DestekKarti kart={g.kart} acil={g.acil.length > 0} />
      <Panel baslik="Görüşme dökümü">
        <p className="border-b px-4 py-3 text-muted-foreground">
          Adlar ve yerler [AKRAN_1], [YER_1] gibi etiketlerle gizlenir. Otomatik gizleme bazı adları kaçırabilir.
        </p>
        {g.bolumler.length === 0 && <BosSatir>Döküm yok.</BosSatir>}
        <ol className="divide-y">
          {g.bolumler.map((b) => (
            <li
              key={b.sira}
              id={`bolum-${b.sira}`}
              className={cn(
                "grid scroll-mt-4 gap-x-4 gap-y-1 border-l-4 border-l-transparent px-4 py-3 target:bg-secondary sm:grid-cols-[8rem_minmax(0,1fr)]",
                b.konusmaci === "rehber" && "bg-background",
                acilBolumler.has(b.sira) && "border-l-destructive",
              )}
            >
              <div>
                <span className="font-semibold">{KONUSMACI[b.konusmaci]}</span>
                <span className="block text-sm text-muted-foreground tabular-nums">
                  {sureYaz(b.baslangic)} - {sureYaz(b.bitis)}
                </span>
              </div>
              <div className="flex flex-col items-start gap-1">
                <p>{b.metin_maskeli || "(yazıya çevrilemedi)"}</p>
                {acilBolumler.has(b.sira) && <Etiket ton="acil">Acil uyarı</Etiket>}
                {b.manuel_dogrulama && (
                  <Etiket>{`Manuel doğrulama önerilir · güven ${yuzdeYaz(b.stt_guven ?? 0)}`}</Etiket>
                )}
              </div>
            </li>
          ))}
        </ol>
      </Panel>
    </div>
  );
}
