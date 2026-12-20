"""Hash zincirli denetim kayıtları: yalnızca ekleme ve doğrulama."""

import hashlib
import json
from dataclasses import dataclass
from datetime import UTC, datetime

from sqlalchemy import select, text
from sqlmodel import Session

from app.db import yazma_islemi_mi
from app.models import DenetimEylemi, DenetimLog, KasaDenetim

ILK_OZET = "0" * 64


@dataclass(frozen=True)
class ZincirDurumu:
    gecerli: bool
    adet: int
    # Sondan silme zincirin içinden anlaşılamaz; dışarıda saklanan adet ve son özetle karşılaştırılır.
    son_ozet: str
    bozuk_id: int | None = None


def _ozet(tablo: str, degerler: dict) -> str:
    govde = {
        ad: deger.astimezone(UTC).isoformat(timespec="microseconds") if isinstance(deger, datetime) else deger
        for ad, deger in degerler.items()
        if ad != "ozet"
    }
    metin = json.dumps({"tablo": tablo, **govde}, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(metin.encode()).hexdigest()


def zincire_ekle(oturum: Session, kayit: DenetimLog | KasaDenetim) -> None:
    """Kaydı çağıranın işlemine ekler; işlem geri alınırsa kayıt da geri alınır.

    Oturum `db.yazma_islemi()` ile açılmış olmalıdır: son kaydı okumak ve yenisini
    yazmak tek kilit altında yapılmazsa eşzamanlı eklemeler çakışır.
    """
    if not yazma_islemi_mi(oturum):
        raise RuntimeError("Denetim kaydı yalnızca yazma_islemi() içinde eklenebilir.")
    tablo = type(kayit).__table__
    if oturum.get_bind().dialect.name == "postgresql":
        oturum.execute(text("SELECT pg_advisory_xact_lock(hashtext(:ad))"), {"ad": tablo.name})
    son = oturum.execute(select(tablo.c.id, tablo.c.ozet).order_by(tablo.c.id.desc()).limit(1)).first()
    kayit.id = son.id + 1 if son else 1
    kayit.onceki_ozet = son.ozet if son else ILK_OZET
    kayit.ozet = _ozet(tablo.name, {sutun.name: getattr(kayit, sutun.name) for sutun in tablo.columns})
    oturum.add(kayit)
    oturum.flush()


def kaydet(oturum: Session, *, kisi_id: int | None, eylem: DenetimEylemi, hedef: str) -> None:
    zincire_ekle(oturum, DenetimLog(kisi_id=kisi_id, eylem=eylem, hedef=hedef))


def dogrula(oturum: Session, zincir: type[DenetimLog] | type[KasaDenetim]) -> ZincirDurumu:
    tablo = zincir.__table__
    adet, son_ozet = 0, ILK_OZET
    try:
        for satir in oturum.execute(select(tablo).order_by(tablo.c.id)).mappings():
            if (
                satir["id"] != adet + 1
                or satir["onceki_ozet"] != son_ozet
                or satir["ozet"] != _ozet(tablo.name, dict(satir))
            ):
                return ZincirDurumu(False, adet, son_ozet, satir["id"])
            adet, son_ozet = adet + 1, satir["ozet"]
    except (LookupError, TypeError, ValueError):
        # Elle değiştirilmiş değer sütun türüne bile uymuyor (ör. bozuk tarih).
        return ZincirDurumu(False, adet, son_ozet, adet + 1)
    return ZincirDurumu(True, adet, son_ozet)
