import type { ReactNode } from "react";

import { BosSatir, Etiket, Panel } from "@/components/ortak/panel";
import type { Kanit, KartVerisi, Sinyal } from "@/lib/api-tipleri";
import { KONU_ADI, sureYaz, yuzdeYaz } from "@/lib/bicim";
import { METIN } from "@/lib/metinler";

const ONERI = {
  acil: {
    baslik: "Önce acil uyarıyı değerlendirin",
    metin: "Bu görüşmede acil uyarı var. Karttaki sinyaller bu uyarının yerine geçmez ve onu hafifletmez.",
  },
  oncelikli: {
    baslik: "Öncelikli destek görüşmesi önerilir",
    metin: "En az iki bağımsız kaynak belirgin ve güven değerleri yeterli.",
  },
  yetersiz: {
    baslik: "Yetersiz veri, takibe al",
    metin:
      "Dikkat çeken noktalar var, ancak güven düşük. Alarm oluşturulmadı. İşaretli bölümleri kontrol edin ve sonraki görüşmede yeniden bakın.",
  },
  olagan: {
    baslik: "Olağan takip",
    metin: "Öncelikli görüşme önerisi oluşmadı. Takip sürer; kendi gözleminiz her zaman önce gelir.",
  },
} as const;

const AYRINTI = {
  hiz_hece_sn: ["Konuşma hızı", "hece/sn"],
  enerji_db: ["Ses düzeyi", "dB"],
} as const;

function Kanitlar({ kanit }: { kanit: Kanit[] }) {
  if (kanit.length === 0) return null;
  return (
    <p className="flex flex-wrap gap-x-4 gap-y-1">
      <span className="text-muted-foreground">Kanıt:</span>
      {kanit.map((k) => (
        <a key={k.sira} href={`#bolum-${k.sira}`} className="font-semibold text-primary underline underline-offset-4">
          {sureYaz(k.baslangic)} - {sureYaz(k.bitis)}
        </a>
      ))}
    </p>
  );
}

function sinyalMetni(s: Sinyal): string {
  if (s.ad === "metin") return s.belirgin ? "Endişe ifadeleri belirgin" : "Belirgin endişe ifadesi yok";
  if (s.durum === "kapali") return "Ses tonu analizi yapılmadı: rıza yok veya modül kapalı.";
  if (s.durum === "yetersiz") return "Karşılaştırma yapılmadı: öğrencinin olağan konuşma örneği yetersiz.";
  return s.belirgin ? "Kendi olağan örüntüsünden belirgin sapma" : "Kendi olağan örüntüsüne göre belirgin sapma yok";
}

function SinyalSatiri({ s }: { s: Sinyal }) {
  return (
    <li className="flex flex-col gap-2 px-4 py-4">
      <div className="flex flex-wrap items-center gap-3">
        <h4 className="font-semibold">{s.ad === "akustik" ? "Ses tonu" : "Konular ve endişe ifadeleri"}</h4>
        <Etiket ton={s.belirgin ? "vurgu" : "notr"}>{s.belirgin ? "Belirgin" : "Belirgin değil"}</Etiket>
        <span className="text-sm text-muted-foreground">
          {s.etiket === "referans" ? "Kendi referansına göre" : "Doğrudan değer"}
          {s.guven !== null && ` · Güven: ${yuzdeYaz(s.guven)}`}
        </span>
      </div>
      <p>{sinyalMetni(s)}</p>
      {s.ayrintilar.map((a) => (
        <p key={a.ad} className="text-muted-foreground">
          {AYRINTI[a.ad][0]}: olağan {a.olagan.toLocaleString("tr-TR")}, bu görüşmede {a.simdi.toLocaleString("tr-TR")}{" "}
          {AYRINTI[a.ad][1]}
        </p>
      ))}
      {s.konular.length > 0 && <p>Geçen konular: {s.konular.map((k) => KONU_ADI[k.konu] ?? k.konu).join(", ")}</p>}
      <Kanitlar kanit={s.kanit} />
    </li>
  );
}

function Guven({ ad, children }: { ad: string; children: ReactNode }) {
  return (
    <div className="flex justify-between gap-4 px-4 py-2.5">
      <dt>{ad}</dt>
      <dd className="text-right font-semibold">{children}</dd>
    </div>
  );
}

export function DestekKarti({ kart, acil }: { kart: KartVerisi | null; acil: boolean }) {
  if (!kart) {
    return (
      <Panel baslik="Karar destek kartı">
        <BosSatir>Kart henüz hazır değil. Görüşme işlenince burada görünür.</BosSatir>
      </Panel>
    );
  }
  const { eksen1, eksen2, eksen3 } = kart;
  const oneri = ONERI[acil ? "acil" : eksen3.aksiyon];
  const sessiz = eksen1.sinyaller.every((s) => !s.belirgin && s.konular.length === 0);
  return (
    <Panel baslik="Karar destek kartı" yan={<span className="text-sm text-muted-foreground">Kriter seti: {kart.rubric_surumu}</span>}>
      <p className="border-b px-4 py-3 text-muted-foreground">{METIN.kartAltBaslik}</p>
      <div className="grid lg:grid-cols-[minmax(0,3fr)_minmax(0,2fr)] lg:divide-x">
        <div>
          <h3 className="border-b px-4 py-2.5 font-semibold text-primary-koyu">Alt sinyaller</h3>
          <ul className="divide-y">
            {eksen1.sinyaller.map((s) => (
              <SinyalSatiri key={s.ad} s={s} />
            ))}
          </ul>
          {sessiz && <BosSatir>{METIN.sinyalYok}</BosSatir>}
          {eksen1.uyumsuzluk && (
            <div className="border-t px-4 py-4">
              <h4 className="font-semibold">Farklı yönde iki kaynak</h4>
              <p>{METIN.uyumsuzluk}</p>
            </div>
          )}
        </div>
        <div className="border-t lg:border-t-0">
          <div className="border-b border-l-4 border-l-primary bg-secondary px-4 py-4">
            <h3 className="text-sm text-muted-foreground">Önerilen adım</h3>
            <p className="text-lg font-semibold">{oneri.baslik}</p>
            <p>{oneri.metin}</p>
          </div>
          <h3 className="border-b px-4 py-2.5 font-semibold text-primary-koyu">Bu sonuca ne kadar güvenebilirsiniz?</h3>
          <dl className="divide-y">
            <Guven ad="Düşük güvenle yazıya çevrilen bölümler">{yuzdeYaz(eksen2.stt_dusuk_oran)}</Guven>
            <Guven ad="Konuşmacı ayırma güveni">{yuzdeYaz(eksen2.konusmaci_guven)}</Guven>
            <Guven ad="Kalibrasyon">
              {{ hazir: "Hazır", yetersiz: "Yetersiz", kapali: "Kapalı" }[eksen2.kalibrasyon]} ({Math.round(eksen2.kalibrasyon_sn)} sn)
            </Guven>
            {eksen2.mecaz_sayisi > 0 && <Guven ad="Deyim veya mecaz sayılan ifadeler">{eksen2.mecaz_sayisi}</Guven>}
          </dl>
          <p className="border-t px-4 py-3 text-sm text-muted-foreground">{METIN.guvenSinir}</p>
        </div>
      </div>
    </Panel>
  );
}
