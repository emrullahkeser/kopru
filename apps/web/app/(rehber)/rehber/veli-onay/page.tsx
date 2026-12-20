import { BosSatir, Panel, SayfaBasligi } from "@/components/ortak/panel";
import { TalepFormu, TalepOnayi } from "@/components/rehber/veli-talebi";
import type { OgrenciSatiri, VeliTalebi } from "@/lib/api-tipleri";
import { tarihYaz } from "@/lib/bicim";
import { sayfaBilgisi, sayfaMeta } from "@/lib/sayfalar";
import { apiOku } from "@/lib/sunucu-api";

export const metadata = sayfaMeta("rehber", "veli-onay");

export default async function Sayfa() {
  const [ogrenciler, talepler] = await Promise.all([
    apiOku<OgrenciSatiri[]>("/rehber/ogrenciler"),
    apiOku<VeliTalebi[]>("/rehber/veli-talepleri"),
  ]);
  const bekleyen = talepler.filter((t) => t.durum === "onay_bekliyor");
  const gonderilen = talepler.filter((t) => t.durum === "onaylandi");
  return (
    <div className="flex flex-col gap-6">
      <SayfaBasligi {...sayfaBilgisi("rehber", "veli-onay")} />
      <Panel baslik="Yeni mesaj">
        <TalepFormu ogrenciler={ogrenciler.filter((o) => o.durum === "benim")} />
      </Panel>
      <Panel baslik={`Onay bekleyen (${bekleyen.length})`}>
        {bekleyen.length === 0 && <BosSatir>Onay bekleyen mesaj yok.</BosSatir>}
        <div className="divide-y">
          {bekleyen.map((t) => (
            <TalepOnayi key={t.id} talep={t} />
          ))}
        </div>
      </Panel>
      <Panel baslik={`Gönderilen (${gonderilen.length})`}>
        {gonderilen.length === 0 && <BosSatir>Henüz gönderilen mesaj yok.</BosSatir>}
        <ul className="divide-y">
          {gonderilen.map((t) => (
            <li key={t.id} className="flex flex-col gap-2 px-4 py-4">
              <p className="font-semibold">
                {t.ogrenci_ad} <span className="font-normal text-muted-foreground">{tarihYaz(t.zaman)}</span>
              </p>
              <p className="max-w-prose whitespace-pre-line">{t.metin}</p>
            </li>
          ))}
        </ul>
      </Panel>
    </div>
  );
}
