from fastapi import APIRouter, Request, Response

from app.config import ayarlar
from app.guvenlik import alan_coz
from app.hatalar import HataKodu, belge
from app.models import Kullanici
from app.schemas.auth import BenYaniti, GirisIstegi
from app.services import auth
from app.yetki import Girisli, Vt

router = APIRouter(prefix="/auth", tags=["kimlik"])


def _ben(kullanici: Kullanici, bitis: int) -> BenYaniti:
    return BenYaniti(
        ad=alan_coz(kullanici.gorunen_ad_sifreli, "kullanici.gorunen_ad"),
        rol=kullanici.rol,
        demo_modu=ayarlar().demo_mode,
        oturum_bitis=auth.zamana_cevir(bitis),
    )


@router.post(
    "/giris",
    responses=belge(HataKodu.GIRIS_BASARISIZ, HataKodu.KAYNAK_REDDEDILDI, HataKodu.COK_FAZLA_DENEME),
)
def giris(request: Request, response: Response, girdi: GirisIstegi, vt: Vt) -> BenYaniti:
    auth.ortak_siniri_uygula(request, vt, girdi.kullanici_adi)
    kullanici, bitis = auth.giris_yap(request, response, vt, girdi.kullanici_adi, girdi.parola.get_secret_value())
    return _ben(kullanici, bitis)


@router.post("/cikis", status_code=204, responses=belge(HataKodu.KAYNAK_REDDEDILDI))
def cikis(request: Request, response: Response, vt: Vt) -> None:
    """Kullanıcının bütün cihazlardaki oturumlarını kapatır. Oturum yoksa yalnızca çerezi siler."""
    if oturum := auth.oturum_oku(request, vt):
        auth.oturumlari_kapat(oturum.kullanici.id)
    auth.oturum_cerezini_sil(response)


@router.get("/ben", responses=belge(HataKodu.OTURUM_GEREKLI))
def ben(request: Request, kullanici: Girisli) -> BenYaniti:
    return _ben(kullanici, request.state.oturum_bitis)
