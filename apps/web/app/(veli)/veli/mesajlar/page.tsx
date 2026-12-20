import { BosSatir, Panel, SayfaBasligi } from "@/components/ortak/panel";
import type { VeliMesaji } from "@/lib/api-tipleri";
import { tarihYaz } from "@/lib/bicim";
import { sayfaBilgisi, sayfaMeta } from "@/lib/sayfalar";
import { apiOku } from "@/lib/sunucu-api";

export const metadata = sayfaMeta("veli", "mesajlar");

export default async function Sayfa() {
  const mesajlar = await apiOku<VeliMesaji[]>("/veli/mesajlar");
  return (
    <div className="flex flex-col gap-6">
      <SayfaBasligi {...sayfaBilgisi("veli", "mesajlar")} />
      {mesajlar.length === 0 && (
        <Panel baslik="Gelen mesajlar">
          <BosSatir>Henüz mesajınız yok.</BosSatir>
        </Panel>
      )}
      {mesajlar.map((m) => (
        <Panel
          key={m.id}
          baslik={`${m.ogrenci_ad} hakkında`}
          yan={<span className="text-muted-foreground">{tarihYaz(m.zaman)}</span>}
        >
          <p className="max-w-prose px-4 pt-4 whitespace-pre-line">{m.metin}</p>
          <p className="px-4 py-4 font-semibold">{m.gonderen}, rehber öğretmen</p>
        </Panel>
      ))}
    </div>
  );
}
