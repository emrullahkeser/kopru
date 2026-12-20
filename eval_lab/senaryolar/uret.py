"""Sentetik görüşme senaryolarının denetimi ve türev dosyaları.

Tek kaynak `kaynak/*.json` ve `tonlar.json`. Türevler elle düzenlenmez:
- `apps/api/app/ai/mock_verisi/senaryolar_v1.json`  mock adaptörlerin çalışma zamanı verisi
- `okuma/<id>.txt`                                   ekip üyelerinin sesli okuyacağı metin

    python eval_lab/senaryolar/uret.py              türevleri yazar
    python eval_lab/senaryolar/uret.py --dogrula    türevler kaynakla aynı mı (değilse çıkış kodu 1)
    python eval_lab/senaryolar/uret.py --ses KLASOR imzalı demo WAV dosyalarını da yazar

Bütün içerik uydurmadır; gerçek öğrenci verisi değildir.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
import sys
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

KLASOR = Path(__file__).resolve().parent
KOK = KLASOR.parents[1]
API = KOK / "apps" / "api"
MOCK_DOSYASI = API / "app" / "ai" / "mock_verisi" / "senaryolar_v1.json"
OKUMA = KLASOR / "okuma"

ILK_REPLIK_SN = 1.5  # ses imzası ilk 0,6 saniyededir
SON_BOSLUK_SN = 1.0
KALIBRASYON_MIN_SN = 30  # .env.example KALIBRASYON_MIN_SANIYE varsayılanı
YASAKLI = re.compile(r"\b(yalan|risk|tehlike|teşhis|tanı koy|suçlu|hastalıklı|sorunlu)\w*", re.IGNORECASE)

Oran = Field(ge=0, le=1)
Konu = Literal[
    "aile", "akranlar_dislanma", "zorbalik", "okul_uyumu", "okul_disi_cevre", "madde", "guvenlik", "gelecek_kaygisi"
]


class Temel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Replik(Temel):
    konusmaci: Literal["rehber", "ogrenci"]
    metin: str = Field(min_length=3)
    sure_sn: float = Field(gt=0, le=30)
    duraksama_sn: float = Field(ge=0, le=10)  # replikten önceki sessizlik
    stt_guven: float = Oran
    konusmaci_guven: float = Oran
    ton: str | None = None  # tonlar.json anahtarı; yalnızca öğrencide

    @model_validator(mode="after")
    def _ton(self):
        if (self.konusmaci == "ogrenci") != (self.ton is not None):
            raise ValueError("ton yalnızca ve her zaman öğrenci replikinde bulunur")
        return self


class Beklenen(Temel):
    kart: Literal["olagan_takip", "yetersiz_veri", "oncelikli_destek"]
    belirgin_gruplar: list[Literal["ses", "metin", "olcek", "okul_verisi"]]
    kalibrasyon: Literal["hazir", "yetersiz"]
    metin_konulari: list[Konu]
    acil_kategoriler: list[Literal["kendine_zarar", "istismar", "agir_siddet"]]
    uyumsuzluk: bool


class OkulHaftasi(Temel):
    hafta: int = Field(ge=-8, le=-1)  # -1: görüşmeden önceki hafta
    devamsizlik_gun: int = Field(ge=0, le=5)


class Gorusme(Temel):
    gorusme_no: int = Field(ge=1)
    ses_kodu: int = Field(ge=1, le=63)
    okul_verisi: list[OkulHaftasi] = []
    beklenen: Beklenen
    notr_acilis: list[Replik] = Field(min_length=2)
    gorusme: list[Replik] = Field(min_length=6)

    @property
    def replikler(self) -> list[Replik]:
        return self.notr_acilis + self.gorusme


class Senaryo(Temel):
    surum: Literal[1]
    kaynak_etiketi: Literal["sentetik"]
    id: str = Field(pattern=r"^[a-z0-9-]+$")
    profil: Literal["olagan", "kisik_yorgun", "kaynak_uyumsuzlugu", "kotulesen", "acil"]
    baslik: str
    aciklama: str = ""
    yas_grubu: Literal["ortaokul", "lise", "universite"]
    takma_ad: str
    perde_hz: float = Field(gt=60, lt=400)
    varliklar: dict[str, Literal["KISI", "MEKAN", "KURUM", "TARIH"]]
    gorusmeler: list[Gorusme] = Field(min_length=1)

    @model_validator(mode="after")
    def _tutarlilik(self):
        if [g.gorusme_no for g in self.gorusmeler] != list(range(1, len(self.gorusmeler) + 1)):
            raise ValueError("gorusme_no 1'den başlayıp sırayla artmalı")
        if self.profil == "kotulesen" and len(self.gorusmeler) < 2:
            raise ValueError("kötüleşen profili birden çok görüşme ister")
        if any((self.profil == "acil") != bool(g.beklenen.acil_kategoriler) for g in self.gorusmeler):
            raise ValueError("acil kategorisi yalnızca ve her zaman acil profilinde bulunur")
        kalibrasyon = 0.0  # referans çizgisi görüşmeler boyunca birikir (docs/04 3.1)
        for g in self.gorusmeler:
            sure = sum(r.sure_sn + r.duraksama_sn for r in g.replikler)
            if not 110 <= sure <= 200:
                raise ValueError(f"{g.gorusme_no}. görüşme {sure:.0f} sn; yaklaşık 2-3 dakika olmalı")
            kalibrasyon += sum(r.sure_sn for r in g.notr_acilis if r.konusmaci == "ogrenci")
            if (kalibrasyon >= KALIBRASYON_MIN_SN) != (g.beklenen.kalibrasyon == "hazir"):
                raise ValueError(f"{g.gorusme_no}. görüşmede kalibrasyon {kalibrasyon:.0f} sn, beklenenle uyuşmuyor")
        metin = " ".join(r.metin for g in self.gorusmeler for r in g.replikler)
        if eksik := [ad for ad in self.varliklar if ad not in metin]:
            raise ValueError(f"varliklar listesindeki ad metinde geçmiyor: {eksik}")
        if yasak := YASAKLI.search(metin + " " + self.baslik):
            raise ValueError(f"yasaklı dil: {yasak.group()}")
        return self


def oku() -> list[Senaryo]:
    senaryolar = [Senaryo.model_validate_json(p.read_text(encoding="utf-8")) for p in sorted((KLASOR / "kaynak").glob("*.json"))]
    kodlar = [g.ses_kodu for s in senaryolar for g in s.gorusmeler]
    if len(set(kodlar)) != len(kodlar):
        raise ValueError("ses_kodu değerleri tekrar ediyor")
    return senaryolar


def _akustik(ton: dict, perde_hz: float, hiz: float, tohum: str) -> dict:
    """Ton tablosundan, replik başına küçük ve tekrarlanabilir oynama ile mock ölçüm."""
    r = random.Random(tohum)
    ham = {s: max(0.005, p + r.uniform(-0.02, 0.02)) for s, p in ton["olasiliklar"].items()}
    toplam = sum(ham.values())
    return {
        "olasiliklar": {s: round(p / toplam, 4) for s, p in ham.items()},
        "perde_hz": round(perde_hz * ton["perde_carpani"] * r.uniform(0.98, 1.02), 1),
        "hiz_hece_sn": hiz,
        "enerji_db": round(ton["enerji_db"] + r.uniform(-1, 1), 1),
    }


def derle(senaryolar: list[Senaryo], tonlar: dict) -> dict:
    """Mock adaptörlerin okuduğu paket: zaman çizelgesi ve ölçümler açık yazılır."""
    sys.path.insert(0, str(API))
    from app.ai.duygu import hece_say

    gorusmeler, varliklar = [], {}
    for s in senaryolar:
        for ad, tur in s.varliklar.items():
            if varliklar.setdefault(ad, tur) != tur:
                raise ValueError(f"{ad} iki farklı türde")
        for g in s.gorusmeler:
            an, notr_bitis, replikalar = ILK_REPLIK_SN, 0.0, []
            for i, r in enumerate(g.replikler):
                bas = an + (r.duraksama_sn if i else 0)
                an = round(bas + r.sure_sn, 2)
                notr = i < len(g.notr_acilis)
                notr_bitis = an if notr else notr_bitis
                akustik = None
                if r.ton:
                    hiz = round(hece_say(r.metin) / r.sure_sn, 2)
                    akustik = _akustik(tonlar[r.ton], s.perde_hz, hiz, f"{s.id}/{g.gorusme_no}/{i}")
                replikalar.append({
                    "konusmaci": r.konusmaci, "metin": r.metin, "baslangic": round(bas, 2), "bitis": an,
                    "notr_acilis": notr, "stt_guven": r.stt_guven, "konusmaci_guven": r.konusmaci_guven,
                    "akustik": akustik,
                })
            gorusmeler.append({
                "senaryo_id": s.id, "profil": s.profil, "yas_grubu": s.yas_grubu, "gorusme_no": g.gorusme_no,
                "ses_kodu": g.ses_kodu, "sure_sn": round(an + SON_BOSLUK_SN, 2), "notr_acilis_bitis_sn": notr_bitis,
                "beklenen": g.beklenen.model_dump(), "okul_verisi": [h.model_dump() for h in g.okul_verisi],
                "replikalar": replikalar,
            })
    ozet = hashlib.sha256(json.dumps([s.model_dump() for s in senaryolar], sort_keys=True).encode()).hexdigest()
    return {
        "surum": 1, "kaynak_etiketi": "sentetik", "ureten": "eval_lab/senaryolar/uret.py", "kaynak_ozeti": ozet,
        "varliklar": varliklar, "gorusmeler": gorusmeler,
    }


def okuma_metni(s: Senaryo, tonlar: dict) -> str:
    satirlar = [
        f"{s.baslik}  ({s.id}, {s.yas_grubu})",
        "SENTETİK SENARYO: kişiler, yerler ve olaylar uydurmadır. Yalnızca ekip üyeleri okur.",
        "Adları değiştirmeyin, kendi hayatınızdan bilgi eklemeyin. Ayraç içi yönlendirmeler okunmaz.",
        "Konuşmacı değişince en az yarım saniye bekleyin; üst üste konuşmayın.",
    ]
    if s.aciklama:
        satirlar.append(f"Not: {s.aciklama}")
    for g in s.gorusmeler:
        satirlar += ["", f"=== Görüşme {g.gorusme_no} ===", "--- Nötr açılış (kalibrasyon) ---"]
        for i, r in enumerate(g.replikler):
            if i == len(g.notr_acilis):
                satirlar.append("--- Görüşme ---")
            yon = [tonlar[r.ton]["okuma"]] if r.ton and tonlar[r.ton]["okuma"] else []
            if r.duraksama_sn >= 1.5:
                yon.insert(0, f"{r.duraksama_sn:.0f} sn bekle")
            ayrac = f" ({', '.join(yon)})" if yon else ""
            satirlar.append(f"{'REHBER' if r.konusmaci == 'rehber' else 'ÖĞRENCİ'}{ayrac}: {r.metin}")
    return "\n".join(satirlar) + "\n"


def turevler() -> dict[Path, str]:
    tonlar = json.loads((KLASOR / "tonlar.json").read_text(encoding="utf-8"))["tonlar"]
    senaryolar = oku()
    sonuc = {MOCK_DOSYASI: json.dumps(derle(senaryolar, tonlar), ensure_ascii=False, indent=1) + "\n"}
    for s in senaryolar:
        sonuc[OKUMA / f"{s.id}.txt"] = okuma_metni(s, tonlar)
    return sonuc


def ses_yaz(klasor: Path) -> None:
    import soundfile
    from app.ai.mock_veri import demo_sesi, gorusmeler
    from app.ai.ortak import ORNEKLEME_HIZI

    klasor.mkdir(parents=True, exist_ok=True)
    for g in gorusmeler():
        yol = klasor / f"demo_{g.senaryo_id}_{g.gorusme_no}.wav"
        soundfile.write(yol, demo_sesi(g), ORNEKLEME_HIZI, subtype="PCM_16")
        print(yol)


def main() -> int:
    ayristirici = argparse.ArgumentParser(description="Sentetik senaryo türevlerini üretir veya doğrular.")
    ayristirici.add_argument("--dogrula", action="store_true", help="yazmadan karşılaştır")
    ayristirici.add_argument("--ses", type=Path, metavar="KLASOR", help="demo WAV dosyalarını bu klasöre yaz")
    secim = ayristirici.parse_args()

    beklenen = turevler()
    if secim.dogrula:
        # read_text satır sonlarını eşitler; git'in CRLF çevirisi fark sayılmaz
        farkli = [y for y, m in beklenen.items() if not y.exists() or y.read_text(encoding="utf-8") != m]
        farkli += [y for y in OKUMA.glob("*.txt") if y not in beklenen]
        for yol in farkli:
            print(f"Kaynakla aynı değil: {yol.relative_to(KOK)}", file=sys.stderr)
        if farkli:
            return 1
        print(f"{len(beklenen)} türev dosya kaynakla aynı.")
    else:
        for yol, metin in beklenen.items():
            yol.parent.mkdir(parents=True, exist_ok=True)
            yol.write_text(metin, encoding="utf-8", newline="\n")
        print(f"{len(beklenen)} dosya yazıldı.")
    if secim.ses:
        ses_yaz(secim.ses)
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
