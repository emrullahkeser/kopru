"""Ses tonu uyarısı: belirgin ve güveni yeterli sapma rehberin ana ekranına düşer (ADR-050).

Öneriyi ve önceliği değiştirmez (ADR-033, 5. koşul). Güven düşükse uyarı oluşmaz.
"""

from __future__ import annotations

from sqlmodel import Session, select

from app.models import Gorusme, Kart, Ogrenci
from app.models.ortak import simdi


def uyaran_sinyal(kart: Kart | None) -> dict | None:
    sinyaller = kart.eksen1_json["sinyaller"] if kart else []
    return next((s for s in sinyaller if s["ad"] == "akustik" and s["belirgin"] and s.get("guvenilir")), None)


def _son_kart(vt: Session, gorusme_id: int) -> Kart | None:
    return vt.exec(select(Kart).where(Kart.gorusme_id == gorusme_id).order_by(Kart.id.desc())).first()


def bekleyenler(vt: Session, rehber_id: int) -> list[tuple[Gorusme, Ogrenci, Kart, dict]]:
    """Rehberin kendi öğrencilerinde henüz görmediği uyarılar; en yenisi önce."""
    satirlar = vt.exec(
        select(Gorusme, Ogrenci)
        .join(Ogrenci, Ogrenci.id == Gorusme.ogrenci_id)
        .where(Ogrenci.rehber_id == rehber_id)
        .order_by(Gorusme.id.desc())
    )
    sonuc = []
    for gorusme, ogrenci in satirlar.all():
        kart = _son_kart(vt, gorusme.id)
        sinyal = uyaran_sinyal(kart)
        if sinyal and kart.ses_uyari_gorulme is None:
            sonuc.append((gorusme, ogrenci, kart, sinyal))
    return sonuc


def goruldu(vt: Session, gorusme_id: int) -> bool:
    kart = _son_kart(vt, gorusme_id)
    if uyaran_sinyal(kart) is None:
        return False
    kart.ses_uyari_gorulme = kart.ses_uyari_gorulme or simdi()
    vt.add(kart)
    return True
