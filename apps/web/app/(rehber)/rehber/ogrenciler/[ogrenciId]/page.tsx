import Link from "next/link";

import { BosSatir, Etiket, Panel, SayfaBasligi, Tablo } from "@/components/ortak/panel";
import { Button } from "@/components/ui/button";
import type { GorusmeDurumu, OgrenciDetayi } from "@/lib/api-tipleri";
import { RIZA_ADI, tarihYaz } from "@/lib/bicim";
import { sayfaMeta } from "@/lib/sayfalar";
import { apiOku } from "@/lib/sunucu-api";

export const metadata = sayfaMeta("rehber", "ogrenci-detay");

const DURUM: Record<GorusmeDurumu, string> = {
  yuklendi: "Yüklendi",
  isleniyor: "İşleniyor",
  hazir: "Hazır",
  hata: "İşlenemedi",
};

export default async function Sayfa({ params }: { params: Promise<{ ogrenciId: string }> }) {
  const { ogrenciId } = await params;
  const o = await apiOku<OgrenciDetayi>(`/rehber/ogrenciler/${encodeURIComponent(ogrenciId)}`);
  const sesIzni = o.rizalar.find((r) => r.tur === "ses_kaydi")?.gecerli;
  return (
    <div className="flex flex-col gap-6">
      <SayfaBasligi
        baslik={o.ad}
        aciklama={o.sinif}
        yan={
          sesIzni && (
            <Button asChild>
              <Link href={`/rehber/gorusme-yukle?ogrenci=${o.id}`}>Görüşme yükle</Link>
            </Button>
          )
        }
      />
      <Panel baslik="Görüşmeler">
        {o.gorusmeler.length === 0 ? (
          <BosSatir>Bu öğrenciyle kayıtlı görüşme yok.</BosSatir>
        ) : (
          <Tablo basliklar={["Tarih", "Tür", "Durum", "İşlem"]}>
            {o.gorusmeler.map((g) => (
              <tr key={g.id}>
                <td>{tarihYaz(g.tarih)}</td>
                <td>{g.tur === "kalibrasyon" ? "Tanışma (referans)" : "Görüşme"}</td>
                <td>{DURUM[g.durum]}</td>
                <td>
                  <Link href={`/rehber/gorusmeler/${g.id}`} className="font-semibold text-primary underline underline-offset-4">
                    Aç
                  </Link>
                </td>
              </tr>
            ))}
          </Tablo>
        )}
      </Panel>
      <div className="grid gap-6 lg:grid-cols-2">
        <Panel baslik="İzinler">
          <ul className="divide-y">
            {o.rizalar.map((r) => (
              <li key={r.tur} className="flex flex-wrap items-center justify-between gap-2 px-4 py-3">
                <span>{RIZA_ADI[r.tur]}</span>
                {r.gecerli ? (
                  <Etiket ton="vurgu">Geçerli</Etiket>
                ) : (
                  <span className="text-muted-foreground">
                    Eksik onay: {r.eksik.map((e) => (e === "ogrenci" ? "öğrenci" : "veli")).join(" ve ")}
                  </span>
                )}
              </li>
            ))}
          </ul>
        </Panel>
        <Panel baslik="Ses referansı">
          <p className="px-4 py-4">
            {o.referans.durum === "hazir" ? "Kalibrasyon hazır" : "Kalibrasyon yetersiz"}:{" "}
            {Math.round(o.referans.toplam_saniye)} saniye olağan konuşma. Öğrencinin sesi yalnızca kendi olağan
            konuşmasıyla karşılaştırılır.
          </p>
        </Panel>
      </div>
    </div>
  );
}
