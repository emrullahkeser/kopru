"""Veli mesajının iki ucu: rehberin onay kutusu ve velinin mesajları."""

from fastapi import APIRouter

from app.guvenlik import alan_coz
from app.hatalar import HataKodu, belge
from app.models import Kullanici
from app.schemas.gorusme import OnayIstegi, VeliMesaji, VeliTalebiIstegi, VeliTalebiYaniti
from app.services import veli
from app.services.acil import vaka
from app.yetki import AtanmisTalep, Girisli, Vt, atanmis_ogrenciyi_bul

_ORTAK = belge(HataKodu.OTURUM_GEREKLI, HataKodu.YETKI_YOK, HataKodu.KAYNAK_REDDEDILDI)
rehber_router = APIRouter(prefix="/rehber/veli-talepleri", tags=["rehber: veli onay kutusu"], responses=_ORTAK)
veli_router = APIRouter(prefix="/veli", tags=["veli"], responses=_ORTAK)


@rehber_router.get("")
def veli_talepleri(kullanici: Girisli, vt: Vt) -> list[VeliTalebiYaniti]:
    return [
        VeliTalebiYaniti(
            id=t.id, ogrenci_ad=(ad := veli.ilk_ad(vt, o)), durum=t.durum,
            metin=(t.onaylanan_metin or t.taslak or "").replace(veli.AD_ETIKETI, ad), uretici=t.uretici, zaman=t.zaman,
            acil_vaka_acik=vaka.acik_vaka(vt, o.id) is not None,
        )
        for t, o in veli.rehberin_talepleri(vt, kullanici.id)
    ]


@rehber_router.post(
    "", status_code=201, responses=belge(HataKodu.BULUNAMADI, HataKodu.ACIL_VAKA_VELI, HataKodu.VELI_IZNI_YOK)
)
def veli_talebi_ac(girdi: VeliTalebiIstegi, kullanici: Girisli, vt: Vt) -> dict[str, int]:
    ogrenci = atanmis_ogrenciyi_bul(vt, kullanici, girdi.ogrenci_id)
    return {"talep_id": veli.talep_ac(ogrenci.id, girdi.destek_turu, girdi.onerilen_adim)}


@rehber_router.post(
    "/{talep_id}/onayla",
    status_code=204,
    responses=belge(HataKodu.BULUNAMADI, HataKodu.ACIL_VAKA_VELI, HataKodu.TALEP_KAPANDI, HataKodu.UYGUNSUZ_IFADE),
)
def veli_talebi_onayla(talep: AtanmisTalep, kullanici: Girisli, girdi: OnayIstegi) -> None:
    veli.onayla(talep.id, kullanici.id, girdi.metin)


@veli_router.get("/mesajlar")
def veli_mesajlari(kullanici: Girisli, vt: Vt) -> list[VeliMesaji]:
    return [
        VeliMesaji(
            id=t.id, ogrenci_ad=(ad := veli.ilk_ad(vt, o)),
            gonderen=alan_coz(vt.get(Kullanici, t.onaylayan_id).gorunen_ad_sifreli, "kullanici.gorunen_ad"),
            metin=t.onaylanan_metin.replace(veli.AD_ETIKETI, ad), zaman=t.zaman,
        )
        for t, o in veli.velinin_mesajlari(vt, kullanici.id)
    ]
