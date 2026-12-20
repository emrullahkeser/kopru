import { BosSatir, Panel, SayfaBasligi } from "@/components/ortak/panel";
import { YuklemeFormu } from "@/components/rehber/yukleme-formu";
import type { OgrenciSatiri } from "@/lib/api-tipleri";
import { sayfaBilgisi, sayfaMeta } from "@/lib/sayfalar";
import { apiOku, benOku } from "@/lib/sunucu-api";

export const metadata = sayfaMeta("rehber", "gorusme-yukle");

export default async function Sayfa({ searchParams }: { searchParams: Promise<{ ogrenci?: string | string[] }> }) {
  const [{ ogrenci }, ogrenciler, ben] = await Promise.all([
    searchParams,
    apiOku<OgrenciSatiri[]>("/rehber/ogrenciler"),
    benOku(),
  ]);
  const benim = ogrenciler.filter((o) => o.durum === "benim");
  return (
    <div className="flex flex-col gap-6">
      <SayfaBasligi
        baslik={sayfaBilgisi("rehber", "gorusme-yukle").baslik}
        aciklama="Yalnızca öğrencinin bildiği ve izin verdiği kayıtları yükleyin."
      />
      <Panel baslik="Yeni kayıt">
        {benim.length === 0 ? (
          <BosSatir>Önce Öğrenciler sayfasından bir öğrenci üstlenin.</BosSatir>
        ) : (
          <YuklemeFormu ogrenciler={benim} secili={typeof ogrenci === "string" ? ogrenci : ""} demo={ben.demo_modu} />
        )}
      </Panel>
    </div>
  );
}
