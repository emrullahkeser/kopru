"""Acil uyarı ve vaka kayıtları: oluşturma, kime görüneceği, görüldü ve kapatma (ADR-038, 045, 046)."""

from __future__ import annotations

from collections.abc import Iterable
from datetime import timedelta
from enum import StrEnum

from sqlmodel import Session, select

from app.config import ayarlar
from app.models import AcilUyari, Gorusme, Ogrenci, Oncelik, UyariKaynagi, Vaka, VakaDurumu, VakaGecmisi
from app.models.ortak import simdi
from app.services.acil import SURUM, Uyari


class Gorunum(StrEnum):
    ATANMIS = "atanmis"
    YEDEK = "yedek"
    REHBERSIZ = "rehbersiz"


def acik_vaka(vt: Session, ogrenci_id: int) -> Vaka | None:
    return vt.exec(
        select(Vaka).where(Vaka.ogrenci_id == ogrenci_id, Vaka.oncelik == Oncelik.ACIL, Vaka.durum != VakaDurumu.KAPANDI)
    ).first()


def gorunum(ogrenci: Ogrenci, uyari: AcilUyari, rehber_id: int) -> Gorunum | None:
    """Uyarı bu rehbere hangi sıfatla görünür? Görünmüyorsa None."""
    if ogrenci.rehber_id == rehber_id:
        return Gorunum.ATANMIS
    if ogrenci.rehber_id is None:
        return Gorunum.REHBERSIZ
    suresi_doldu = simdi() > uyari.zaman + timedelta(minutes=ayarlar().sla_acil_dakika)
    if uyari.gorulme_zamani is None and suresi_doldu and ogrenci.yedek_rehber_id in (None, rehber_id):
        return Gorunum.YEDEK
    return None


def _gecir(vt: Session, vaka: Vaka, sonraki: VakaDurumu, gerekce: str, kisi_id: int | None) -> None:
    vt.add(VakaGecmisi(vaka_id=vaka.id, onceki=vaka.durum, sonraki=sonraki, gerekce=gerekce, kisi_id=kisi_id))
    vaka.durum = sonraki
    vt.add(vaka)


def uyarilari_yaz(vt: Session, gorusme: Gorusme, uyarilar: Iterable[Uyari]) -> None:
    uyarilar = list(uyarilar)
    if not uyarilar:
        return
    vaka = acik_vaka(vt, gorusme.ogrenci_id)
    if vaka is None:
        vaka = Vaka(
            ogrenci_id=gorusme.ogrenci_id,
            oncelik=Oncelik.ACIL,
            sla_bitis=simdi() + timedelta(minutes=ayarlar().sla_acil_dakika),
            sorumlu_rehber_id=gorusme.rehber_id,
            llm_kapali=True,
        )
        vt.add(vaka)
        vt.flush()
        vt.add(VakaGecmisi(vaka_id=vaka.id, sonraki=VakaDurumu.YENI, gerekce="Acil durum kuralı"))
    gorusme.llm_kapali = True
    vt.add(gorusme)
    for u in uyarilar:
        vt.add(
            AcilUyari(
                gorusme_id=gorusme.id, ogrenci_id=gorusme.ogrenci_id, vaka_id=vaka.id, kaynak=UyariKaynagi.SEGMENT,
                sira=u.sira, kural_kodu=u.kural_kodu, kural_surumu=SURUM,
            )
        )


def acik_uyarilar(vt: Session, rehber_id: int) -> list[tuple[AcilUyari, Ogrenci, Gorunum]]:
    sorgu = (
        select(AcilUyari, Ogrenci)
        .join(Ogrenci, AcilUyari.ogrenci_id == Ogrenci.id)
        .join(Vaka, AcilUyari.vaka_id == Vaka.id)
        .where(Vaka.durum != VakaDurumu.KAPANDI)
        .order_by(AcilUyari.zaman.desc(), AcilUyari.id)
    )
    return [(u, o, g) for u, o in vt.exec(sorgu) if (g := gorunum(o, u, rehber_id))]


def goruldu(vt: Session, uyari_id: int, rehber_id: int) -> None:
    uyari = vt.get(AcilUyari, uyari_id)
    if uyari.gorulme_zamani is None:
        uyari.gorulme_zamani = simdi()
        vt.add(uyari)
    vaka = vt.get(Vaka, uyari.vaka_id)
    if vaka.durum is VakaDurumu.YENI:
        _gecir(vt, vaka, VakaDurumu.GORULDU, "Uyarı görüldü", rehber_id)


def kapat(vt: Session, ogrenci_id: int, rehber_id: int, gerekce: str) -> bool:
    vaka = acik_vaka(vt, ogrenci_id)
    if vaka is None:
        return False
    _gecir(vt, vaka, VakaDurumu.KAPANDI, gerekce, rehber_id)
    return True
