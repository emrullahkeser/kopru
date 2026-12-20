from fastapi import APIRouter

from app.db import yazma_islemi
from app.guvenlik import alan_coz
from app.hatalar import ApiHatasi, HataKodu, belge
from app.models import Kullanici, Ogrenci
from app.schemas.gorusme import AcilSatiri, VakaKapatmaIstegi
from app.services import acil
from app.services.acil import vaka
from app.yetki import AtanmisOgrenci, Girisli, GorunenUyari, Vt

router = APIRouter(
    prefix="/rehber",
    tags=["rehber: acil uyarılar"],
    responses=belge(HataKodu.OTURUM_GEREKLI, HataKodu.YETKI_YOK, HataKodu.KAYNAK_REDDEDILDI),
)


@router.get("/acil")
def acil_uyarilar(kullanici: Girisli, vt: Vt) -> list[AcilSatiri]:
    def satir(uyari, ogrenci: Ogrenci, gorunum: vaka.Gorunum) -> AcilSatiri:
        atanmis = gorunum is vaka.Gorunum.ATANMIS
        return AcilSatiri(
            id=uyari.id,
            ogrenci_id=ogrenci.id,
            ogrenci_ad=alan_coz(vt.get(Kullanici, ogrenci.kullanici_id).gorunen_ad_sifreli, "kullanici.gorunen_ad"),
            sinif=ogrenci.sinif,
            kategori=acil.kategori_bul(uyari.kural_kodu),
            zaman=uyari.zaman,
            gorulme_zamani=uyari.gorulme_zamani,
            gorunum=gorunum,
            gorusme_id=uyari.gorusme_id if atanmis else None,
            bolum_sira=uyari.sira if atanmis else None,
        )

    return [satir(*u) for u in vaka.acik_uyarilar(vt, kullanici.id)]


@router.post("/acil/{uyari_id}/goruldu", status_code=204, responses=belge(HataKodu.BULUNAMADI))
def acil_goruldu(uyari: GorunenUyari, kullanici: Girisli) -> None:
    with yazma_islemi() as yazma:
        vaka.goruldu(yazma, uyari.id, kullanici.id)


@router.post("/ogrenciler/{ogrenci_id}/acil-vaka/kapat", status_code=204, responses=belge(HataKodu.BULUNAMADI))
def acil_vaka_kapat(ogrenci: AtanmisOgrenci, kullanici: Girisli, girdi: VakaKapatmaIstegi) -> None:
    with yazma_islemi() as yazma:
        if not vaka.kapat(yazma, ogrenci.id, kullanici.id, girdi.gerekce):
            raise ApiHatasi(HataKodu.BULUNAMADI)
