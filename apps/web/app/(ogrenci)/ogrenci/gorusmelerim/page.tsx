import { BosSatir, Panel, SayfaBasligi } from "@/components/ortak/panel";
import { YardimNotu } from "@/components/ortak/yardim-notu";
import type { OgrenciGorusmesi } from "@/lib/api-tipleri";
import { tarihYaz } from "@/lib/bicim";
import { METIN } from "@/lib/metinler";
import { sayfaBilgisi, sayfaMeta } from "@/lib/sayfalar";
import { apiOku } from "@/lib/sunucu-api";

export const metadata = sayfaMeta("ogrenci", "gorusmelerim");

export default async function Sayfa() {
  const gorusmeler = await apiOku<OgrenciGorusmesi[]>("/ogrenci/gorusmelerim");
  return (
    <div className="flex flex-col gap-6">
      <SayfaBasligi {...sayfaBilgisi("ogrenci", "gorusmelerim")} />
      <Panel baslik="Görüşmelerin">
        {gorusmeler.length === 0 && <BosSatir>Henüz görüşmen yok.</BosSatir>}
        <ul className="divide-y">
          {gorusmeler.map((g) => (
            <li key={g.id} className="px-4 py-4">
              <p className="font-semibold">{tarihYaz(g.tarih)}</p>
              <p className="text-muted-foreground">{g.ozet ?? "Rehberin bu görüşme için henüz bir özet paylaşmadı."}</p>
            </li>
          ))}
        </ul>
      </Panel>
      <YardimNotu metin={METIN.ogrenciYardim} />
    </div>
  );
}
