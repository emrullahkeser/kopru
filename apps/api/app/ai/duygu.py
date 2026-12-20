"""Akustik sinyal arayüzü ve mock'u (ADR-033).

Yalnızca öğrencinin konuştuğu bölümlerde çalışır; başka konuşmacı verilirse hata verir.
Rıza ve `AKUSTIK_ANALIZ` denetimi çağıranındır. Değerler ham ölçümdür: ekranda duygu adı
gösterilmez, yalnızca "kendi olağan örüntüsünden sapma" anlatılır.
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from typing import Any, Protocol

from .mock_veri import gorusme_coz
from .ortak import Adaptor, AdaptorAyari, Konusmaci, MockTemeli, Ses, mock_mu, ortusme, ses_dogrula

# emotion2vec+ sınıflarının sırası
DUYGU_SINIFLARI = ("kizgin", "igrenmis", "korkmus", "mutlu", "notr", "diger", "uzgun", "saskin", "bilinmiyor")


@dataclass(frozen=True, slots=True)
class AkustikBolum:
    """Analiz edilecek bölüm. `hece_sayisi` konuşma hızı içindir (bkz. `hece_say`)."""

    baslangic: float
    bitis: float
    konusmaci: Konusmaci
    hece_sayisi: int | None = None


@dataclass(frozen=True, slots=True)
class AkustikSinyal:
    baslangic: float
    bitis: float
    olasiliklar: dict[str, float]  # DUYGU_SINIFLARI, toplamı 1
    guven: float  # en yüksek sınıf olasılığı
    perde_hz: float | None  # ortanca temel frekans; ölçülemezse None
    hiz_hece_sn: float | None
    enerji_db: float  # dBFS
    model_surumu: str

    def sozluge(self) -> dict[str, Any]:
        """Öğrencinin `akustik` anahtarıyla şifrelenecek JSON uyumlu değer."""
        return asdict(self)


class DuyguAnalizi(Adaptor, Protocol):
    def cozumle(self, ses: Ses, bolumler: Sequence[AkustikBolum]) -> tuple[AkustikSinyal, ...]:
        """Her girdi bölümü için aynı sırada bir sinyal döndürür."""
        ...


def hece_say(metin: str) -> int:
    """Yaklaşık hece sayısı (ünlü sayısı). `[AKRAN_1]` gibi etiketler iki hece sayılır."""
    etiketsiz, etiket = re.subn(r"\[[A-ZÇĞİÖŞÜ]+(?:_\d+)?\]", " ", metin)
    return len(re.findall(r"[aeıioöuüâîûAEIİOÖUÜÂÎÛ]", etiketsiz)) + 2 * etiket


def bolumleri_dogrula(bolumler: Sequence[AkustikBolum]) -> None:
    for b in bolumler:
        if b.konusmaci != "ogrenci":
            raise ValueError("Akustik analiz yalnızca öğrenci bölümlerinde çalışır (ADR-033).")
        if b.bitis <= b.baslangic:
            raise ValueError("Bölümün bitişi başlangıcından sonra olmalı.")


class MockDuygu(MockTemeli):
    bilesen = "duygu"

    def cozumle(self, ses: Ses, bolumler: Sequence[AkustikBolum]) -> tuple[AkustikSinyal, ...]:
        sure = ses_dogrula(ses)
        bolumleri_dogrula(bolumler)
        kaynak = [r for r in gorusme_coz(ses).kirp(sure) if r.akustik is not None]
        return tuple(self._tek(b, kaynak) for b in bolumler)

    def _tek(self, b: AkustikBolum, kaynak: list) -> AkustikSinyal:
        hiz = None if b.hece_sayisi is None else round(b.hece_sayisi / (b.bitis - b.baslangic), 2)
        ortusen = [r for r in kaynak if ortusme(b.baslangic, b.bitis, r.baslangic, r.bitis) > 0]
        if not ortusen:
            # Senaryoda karşılığı yok (ör. rehber konuşmacıyı elle düzeltti): düşük güvenli düz sonuç.
            esit = {s: 1 / len(DUYGU_SINIFLARI) for s in DUYGU_SINIFLARI}
            return AkustikSinyal(b.baslangic, b.bitis, esit, esit["notr"], None, hiz, -60.0, self.model_surumu)
        a = max(ortusen, key=lambda r: ortusme(b.baslangic, b.bitis, r.baslangic, r.bitis)).akustik
        return AkustikSinyal(
            baslangic=b.baslangic,
            bitis=b.bitis,
            olasiliklar=dict(a["olasiliklar"]),
            guven=max(a["olasiliklar"].values()),
            perde_hz=a["perde_hz"],
            hiz_hece_sn=hiz if hiz is not None else a["hiz_hece_sn"],
            enerji_db=a["enerji_db"],
            model_surumu=self.model_surumu,
        )


def duygu_olustur(ayar: AdaptorAyari) -> DuyguAnalizi:
    if mock_mu("duygu", ayar):
        return MockDuygu()
    from .gercek import Emotion2Vec  # ağır kitaplıklar yalnızca gerçek kipte

    return Emotion2Vec(ayar)
