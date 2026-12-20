"""Rıza durumu. Verme, geri çekme ve silme işleri P4a'da eklenir."""

from dataclasses import dataclass

from sqlmodel import Session, select

from app.models import Ogrenci, Riza, RizaDurumu, RizaTuru, RizaVeren, VeliOgrenci


@dataclass(frozen=True)
class RizaOzeti:
    tur: RizaTuru
    eksik: list[RizaVeren]

    @property
    def gecerli(self) -> bool:
        return not self.eksik


def riza_ozeti(vt: Session, ogrenci: Ogrenci) -> list[RizaOzeti]:
    """18 yaş altında öğrencinin yanında bağlı velilerden en az birinin rızası da gerekir."""
    veliler = set(vt.exec(select(VeliOgrenci.veli_id).where(VeliOgrenci.ogrenci_id == ogrenci.id)))
    verilen = set()
    for riza in vt.exec(select(Riza).where(Riza.ogrenci_id == ogrenci.id, Riza.durum == RizaDurumu.VERILDI)):
        if riza.veren_id in ({ogrenci.kullanici_id} if riza.veren is RizaVeren.OGRENCI else veliler):
            verilen.add((riza.tur, riza.veren))
    gereken = [RizaVeren.OGRENCI, RizaVeren.VELI] if ogrenci.resit_degil else [RizaVeren.OGRENCI]
    return [RizaOzeti(tur, [veren for veren in gereken if (tur, veren) not in verilen]) for tur in RizaTuru]
