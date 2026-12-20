import Link from "next/link";

import { EylemDugmesi } from "@/components/ortak/eylem-dugmesi";
import { Etiket, Panel, SayfaBasligi, Tablo } from "@/components/ortak/panel";
import type { OgrenciSatiri } from "@/lib/api-tipleri";
import { sayfaBilgisi, sayfaMeta } from "@/lib/sayfalar";
import { apiOku } from "@/lib/sunucu-api";

export const metadata = sayfaMeta("rehber", "ogrenciler");

export default async function Sayfa() {
  const ogrenciler = await apiOku<OgrenciSatiri[]>("/rehber/ogrenciler");
  return (
    <div className="flex flex-col gap-6">
      <SayfaBasligi {...sayfaBilgisi("rehber", "ogrenciler")} />
      <Panel baslik="Öğrenci kayıtları" yan={<span className="text-muted-foreground">{ogrenciler.length} kayıt</span>}>
        <Tablo basliklar={["Adı soyadı", "Sınıfı", "Durum", "İşlem"]}>
          {ogrenciler.map((o) => (
            <tr key={o.id}>
              <td className="font-semibold">
                {o.durum === "benim" ? (
                  <Link href={`/rehber/ogrenciler/${o.id}`} className="text-primary underline underline-offset-4">
                    {o.ad}
                  </Link>
                ) : (
                  o.ad
                )}
              </td>
              <td>{o.sinif}</td>
              <td>
                {o.durum === "benim" && <Etiket ton="vurgu">Sizin öğrenciniz</Etiket>}
                {o.durum === "bos" && <Etiket>Rehberi yok</Etiket>}
                {o.durum === "kilitli" && <Etiket>Kilitli</Etiket>}
              </td>
              <td>
                {o.durum === "benim" && <EylemDugmesi yol={`/rehber/ogrenciler/${o.id}/birak`}>Bırak</EylemDugmesi>}
                {o.durum === "bos" && (
                  <EylemDugmesi yol={`/rehber/ogrenciler/${o.id}/ustlen`} variant="default">
                    Üstlen
                  </EylemDugmesi>
                )}
                {o.durum === "kilitli" && <span className="text-muted-foreground">Başka bir rehber öğretmende</span>}
              </td>
            </tr>
          ))}
        </Tablo>
      </Panel>
    </div>
  );
}
