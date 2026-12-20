from fastapi import APIRouter

from app.db import yazma_islemi
from app.guvenlik import alan_coz
from app.hatalar import ApiHatasi, HataKodu, belge
from app.models import Kullanici
from app.schemas.gorusme import SesUyarisi
from app.services.sinyal import ses_uyarisi
from app.yetki import AtanmisGorusme, Girisli, Vt

router = APIRouter(
    prefix="/rehber",
    tags=["rehber: ses tonu uyarıları"],
    responses=belge(HataKodu.OTURUM_GEREKLI, HataKodu.YETKI_YOK, HataKodu.KAYNAK_REDDEDILDI),
)


@router.get("/ses-uyarilari")
def ses_uyarilari(kullanici: Girisli, vt: Vt) -> list[SesUyarisi]:
    return [
        SesUyarisi(
            gorusme_id=gorusme.id,
            ogrenci_ad=alan_coz(vt.get(Kullanici, ogrenci.kullanici_id).gorunen_ad_sifreli, "kullanici.gorunen_ad"),
            sinif=ogrenci.sinif,
            tarih=gorusme.tarih,
            guven=sinyal["guven"],
            ayrintilar=sinyal["ayrintilar"],
            kanit=sinyal["kanit"],
            metin_belirgin=any(s["ad"] == "metin" and s["belirgin"] for s in kart.eksen1_json["sinyaller"]),
        )
        for gorusme, ogrenci, kart, sinyal in ses_uyarisi.bekleyenler(vt, kullanici.id)
    ]


@router.post("/gorusmeler/{gorusme_id}/ses-uyarisi/goruldu", status_code=204, responses=belge(HataKodu.BULUNAMADI))
def ses_uyarisi_goruldu(kayit: AtanmisGorusme) -> None:
    with yazma_islemi() as yazma:
        if not ses_uyarisi.goruldu(yazma, kayit.id):
            raise ApiHatasi(HataKodu.BULUNAMADI)
