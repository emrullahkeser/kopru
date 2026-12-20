"""Öğrenci listesi, üstlenme ve bırakma (ADR-040)."""

from sqlalchemy import func, update
from sqlmodel import Session, select

from app.db import yazma_islemi
from app.hatalar import ApiHatasi, HataKodu
from app.models import DenetimEylemi, Kullanici, Ogrenci, Oncelik, Vaka, VakaDurumu
from app.models.ortak import simdi
from app.services import denetim


def ogrenciler(vt: Session) -> list[tuple[Ogrenci, Kullanici]]:
    sorgu = select(Ogrenci, Kullanici).join(Kullanici, Ogrenci.kullanici_id == Kullanici.id).order_by(Ogrenci.id)
    return list(vt.exec(sorgu).all())


def _birakma_engeli(vt: Session, ogrenci_id: int) -> HataKodu | None:
    """Bırakmayı engelleyen durum. Açık acil vaka kuralı kullanıcı kararı bekliyor; yalnızca burada değişir."""
    acik_acil = select(Vaka.id).where(
        Vaka.ogrenci_id == ogrenci_id, Vaka.oncelik == Oncelik.ACIL, Vaka.durum != VakaDurumu.KAPANDI
    )
    return HataKodu.ACIL_VAKA_ACIK if vt.exec(acik_acil).first() else None


def ustlen(rehber_id: int, ogrenci_id: int) -> None:
    with yazma_islemi() as vt:
        sonuc = vt.execute(
            update(Ogrenci)
            .where(Ogrenci.id == ogrenci_id, Ogrenci.rehber_id.is_(None))
            .values(
                rehber_id=rehber_id,
                atama_zamani=simdi(),
                # Kişi kendi yedeği olamaz; yoksa süresi aşan acil uyarı kimseye yükselmez.
                yedek_rehber_id=func.nullif(Ogrenci.yedek_rehber_id, rehber_id),
            )
        )
        if sonuc.rowcount == 0:
            var = vt.exec(select(Ogrenci.id).where(Ogrenci.id == ogrenci_id)).first()
            raise ApiHatasi(HataKodu.OGRENCI_USTLENILMIS if var else HataKodu.BULUNAMADI)
        denetim.kaydet(
            vt, kisi_id=rehber_id, eylem=DenetimEylemi.OGRENCI_USTLENME, hedef=f"ogrenci:{ogrenci_id}"
        )


def birak(rehber_id: int, ogrenci_id: int) -> None:
    with yazma_islemi() as vt:
        sonuc = vt.execute(
            update(Ogrenci)
            .where(Ogrenci.id == ogrenci_id, Ogrenci.rehber_id == rehber_id)
            .values(rehber_id=None, atama_zamani=None)
        )
        if sonuc.rowcount == 0:
            raise ApiHatasi(HataKodu.BULUNAMADI)
        if engel := _birakma_engeli(vt, ogrenci_id):
            raise ApiHatasi(engel)  # işlem geri alınır
        denetim.kaydet(
            vt, kisi_id=rehber_id, eylem=DenetimEylemi.OGRENCI_BIRAKMA, hedef=f"ogrenci:{ogrenci_id}"
        )
