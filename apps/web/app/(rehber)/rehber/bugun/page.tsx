import Link from "next/link";

import { EylemDugmesi } from "@/components/ortak/eylem-dugmesi";
import { BosSatir, Etiket, Panel, SayfaBasligi, Tablo } from "@/components/ortak/panel";
import { YardimNotu } from "@/components/ortak/yardim-notu";
import type { AcilSatiri, SesUyarisi, VeliTalebi } from "@/lib/api-tipleri";
import { ACIL_TURU, degisimYaz, sureYaz, tarihYaz, yuzdeYaz } from "@/lib/bicim";
import { METIN } from "@/lib/metinler";
import { sayfaBilgisi, sayfaMeta } from "@/lib/sayfalar";
import { apiOku } from "@/lib/sunucu-api";

export const metadata = sayfaMeta("rehber", "bugun");

const HIZLI = [
  { yol: "/rehber/gorusme-yukle", ad: "Görüşme yükle", aciklama: "Ses kaydını seçin, kartı görün" },
  { yol: "/rehber/ogrenciler", ad: "Öğrenciler", aciklama: "Listenizi açın, öğrenci üstlenin" },
  { yol: "/rehber/veli-onay", ad: "Veli onay kutusu", aciklama: "Mesaj hazırlayın ve onaylayın" },
];

export default async function Sayfa() {
  const [uyarilar, sesUyarilari, talepler] = await Promise.all([
    apiOku<AcilSatiri[]>("/rehber/acil"),
    apiOku<SesUyarisi[]>("/rehber/ses-uyarilari"),
    apiOku<VeliTalebi[]>("/rehber/veli-talepleri"),
  ]);
  const bekleyen = talepler.filter((t) => t.durum === "onay_bekliyor").length;
  return (
    <div className="flex flex-col gap-6">
      <SayfaBasligi baslik={sayfaBilgisi("rehber", "bugun").baslik} />
      <Panel baslik={`Acil uyarılar (${uyarilar.length})`}>
        {uyarilar.length === 0 ? (
          <BosSatir>Açık acil uyarı yok.</BosSatir>
        ) : (
          <>
            <Tablo basliklar={["Öğrenci", "Uyarı", "Zaman", "Durum", "İşlem"]}>
              {uyarilar.map((u) => (
                <tr key={u.id}>
                  <td className="font-semibold">
                    {u.ogrenci_ad} <span className="font-normal text-muted-foreground">{u.sinif}</span>
                  </td>
                  <td>
                    <Etiket ton="acil">Acil uyarı</Etiket> {ACIL_TURU[u.kategori]}
                    {u.gorunum !== "atanmis" && <p className="text-sm text-muted-foreground">{METIN.acilSinir}</p>}
                  </td>
                  <td className="whitespace-nowrap">{tarihYaz(u.zaman)}</td>
                  <td className="whitespace-nowrap">{u.gorulme_zamani ? `Görüldü: ${tarihYaz(u.gorulme_zamani)}` : "Yeni"}</td>
                  <td>
                    <div className="flex flex-wrap items-center gap-3">
                      {u.gorusme_id && (
                        <Link
                          className="font-semibold text-primary underline underline-offset-4"
                          href={`/rehber/gorusmeler/${u.gorusme_id}#bolum-${u.bolum_sira}`}
                        >
                          Bölümü aç
                        </Link>
                      )}
                      {!u.gorulme_zamani && <EylemDugmesi yol={`/rehber/acil/${u.id}/goruldu`}>Gördüm</EylemDugmesi>}
                      {u.gorunum === "rehbersiz" && (
                        <EylemDugmesi yol={`/rehber/ogrenciler/${u.ogrenci_id}/ustlen`}>Öğrenciyi üstlen</EylemDugmesi>
                      )}
                    </div>
                  </td>
                </tr>
              ))}
            </Tablo>
            <div className="border-t p-4">
              <YardimNotu metin={METIN.acilAdim1} />
            </div>
          </>
        )}
      </Panel>
      <Panel baslik={`Ses tonu uyarıları (${sesUyarilari.length})`}>
        {sesUyarilari.length === 0 ? (
          <BosSatir>{METIN.sesUyarisiBos}</BosSatir>
        ) : (
          <>
            <Tablo basliklar={["Öğrenci", "Ses tonu", "Sözleri", "Görüşme", "İşlem"]}>
              {sesUyarilari.map((u) => (
                <tr key={u.gorusme_id}>
                  <td className="font-semibold">
                    {u.ogrenci_ad} <span className="font-normal text-muted-foreground">{u.sinif}</span>
                  </td>
                  <td>
                    {METIN.sesUyarisi}
                    <p className="text-sm text-muted-foreground">
                      {[...u.ayrintilar.map(degisimYaz), `Güven: ${yuzdeYaz(u.guven)}`].join(" · ")}
                    </p>
                  </td>
                  <td>{u.metin_belirgin ? "Endişe ifadeleri de var" : "Belirgin endişe ifadesi yok"}</td>
                  <td className="whitespace-nowrap">{tarihYaz(u.tarih)}</td>
                  <td>
                    <div className="flex flex-wrap items-center gap-3">
                      <Link
                        className="font-semibold text-primary underline underline-offset-4"
                        href={`/rehber/gorusmeler/${u.gorusme_id}${u.kanit[0] ? `#bolum-${u.kanit[0].sira}` : ""}`}
                      >
                        {u.kanit[0] ? `Bölümü aç (${sureYaz(u.kanit[0].baslangic)})` : "Görüşmeyi aç"}
                      </Link>
                      <EylemDugmesi yol={`/rehber/gorusmeler/${u.gorusme_id}/ses-uyarisi/goruldu`}>Gördüm</EylemDugmesi>
                    </div>
                  </td>
                </tr>
              ))}
            </Tablo>
            <p className="border-t px-4 py-3 text-sm text-muted-foreground">{METIN.sesUyarisiAciklama}</p>
          </>
        )}
      </Panel>
      <Panel baslik="Sık kullanılan işlemler">
        <ul className="grid sm:grid-cols-3 sm:divide-x">
          {HIZLI.map((h) => (
            <li key={h.yol} className="border-t sm:border-t-0">
              <Link href={h.yol} className="block h-full px-4 py-4 hover:bg-secondary">
                <span className="font-semibold text-primary">{h.ad}</span>
                <span className="block text-muted-foreground">{h.aciklama}</span>
                {h.yol.endsWith("veli-onay") && bekleyen > 0 && <Etiket ton="vurgu">{`${bekleyen} mesaj onay bekliyor`}</Etiket>}
              </Link>
            </li>
          ))}
        </ul>
      </Panel>
    </div>
  );
}
