from fastapi import APIRouter
from sqlmodel import select

from app.hatalar import HataKodu, belge
from app.models import Gorusme, GorusmeDurumu
from app.schemas.ogrenci import OgrenciGorusmesi
from app.yetki import KendiKaydim, Vt

router = APIRouter(
    prefix="/ogrenci", tags=["öğrenci"], responses=belge(HataKodu.OTURUM_GEREKLI, HataKodu.YETKI_YOK)
)


@router.get("/gorusmelerim")
def gorusmelerim(ogrenci: KendiKaydim, vt: Vt) -> list[OgrenciGorusmesi]:
    sorgu = (
        select(Gorusme)
        .where(Gorusme.ogrenci_id == ogrenci.id, Gorusme.durum == GorusmeDurumu.HAZIR)
        .order_by(Gorusme.tarih.desc())
    )
    return [OgrenciGorusmesi(id=g.id, tarih=g.tarih, ozet=g.ozet_onayli) for g in vt.exec(sorgu)]
