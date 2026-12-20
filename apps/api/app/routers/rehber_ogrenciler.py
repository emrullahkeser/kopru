from fastapi import APIRouter
from sqlmodel import select

from app.db import yazma_islemi
from app.guvenlik import alan_coz
from app.hatalar import HataKodu, belge
from app.models import (
    DenetimEylemi,
    Gorusme,
    Hedef,
    Kullanici,
    Olcek,
    OlcekUygulama,
    ReferansCizgisi,
    ReferansDurumu,
)
from app.schemas.rehber import (
    AtamaDurumu,
    GorusmeOzeti,
    HedefOzeti,
    OgrenciDetayi,
    OgrenciSatiri,
    OlcekUygulamaOzeti,
    ReferansOzeti,
    RizaDurumuOzeti,
)
from app.services import denetim, ogrenci_atama
from app.services.riza import riza_ozeti
from app.yetki import AtanmisOgrenci, Girisli, KayitNo, Vt

router = APIRouter(
    prefix="/rehber/ogrenciler",
    tags=["rehber: öğrenciler"],
    responses=belge(HataKodu.OTURUM_GEREKLI, HataKodu.YETKI_YOK, HataKodu.KAYNAK_REDDEDILDI),
)


def _ad(kullanici: Kullanici) -> str:
    return alan_coz(kullanici.gorunen_ad_sifreli, "kullanici.gorunen_ad")


@router.get("")
def ogrenci_listesi(kullanici: Girisli, vt: Vt) -> list[OgrenciSatiri]:
    def durum(rehber_id: int | None) -> AtamaDurumu:
        if rehber_id is None:
            return AtamaDurumu.BOS
        return AtamaDurumu.BENIM if rehber_id == kullanici.id else AtamaDurumu.KILITLI

    return [
        OgrenciSatiri(id=ogrenci.id, ad=_ad(hesap), sinif=ogrenci.sinif, durum=durum(ogrenci.rehber_id))
        for ogrenci, hesap in ogrenci_atama.ogrenciler(vt)
    ]


@router.post(
    "/{ogrenci_id}/ustlen", status_code=204, responses=belge(HataKodu.BULUNAMADI, HataKodu.OGRENCI_USTLENILMIS)
)
def ogrenci_ustlen(ogrenci_id: KayitNo, kullanici: Girisli) -> None:
    ogrenci_atama.ustlen(kullanici.id, ogrenci_id)


@router.post("/{ogrenci_id}/birak", status_code=204, responses=belge(HataKodu.BULUNAMADI, HataKodu.ACIL_VAKA_ACIK))
def ogrenci_birak(ogrenci: AtanmisOgrenci, kullanici: Girisli) -> None:
    ogrenci_atama.birak(kullanici.id, ogrenci.id)


@router.get("/{ogrenci_id}", responses=belge(HataKodu.BULUNAMADI))
def ogrenci_detayi(ogrenci: AtanmisOgrenci, kullanici: Girisli, vt: Vt) -> OgrenciDetayi:
    # Kayıt yazılamazsa veri de dönmez.
    with yazma_islemi() as yazma:
        denetim.kaydet(
            yazma, kisi_id=kullanici.id, eylem=DenetimEylemi.OGRENCI_GORUNTULEME, hedef=f"ogrenci:{ogrenci.id}"
        )
    referans = vt.exec(select(ReferansCizgisi).where(ReferansCizgisi.ogrenci_id == ogrenci.id)).first()
    gorusmeler = vt.exec(select(Gorusme).where(Gorusme.ogrenci_id == ogrenci.id).order_by(Gorusme.tarih.desc()))
    olcekler = vt.exec(
        select(OlcekUygulama, Olcek)
        .join(Olcek)
        .where(OlcekUygulama.ogrenci_id == ogrenci.id)
        .order_by(OlcekUygulama.zaman.desc())
    )
    hedefler = vt.exec(select(Hedef).where(Hedef.ogrenci_id == ogrenci.id).order_by(Hedef.id))
    return OgrenciDetayi(
        id=ogrenci.id,
        ad=_ad(vt.get(Kullanici, ogrenci.kullanici_id)),
        sinif=ogrenci.sinif,
        yas_grubu=ogrenci.yas_grubu,
        resit_degil=ogrenci.resit_degil,
        atama_zamani=ogrenci.atama_zamani,
        rizalar=[RizaDurumuOzeti(tur=r.tur, gecerli=r.gecerli, eksik=r.eksik) for r in riza_ozeti(vt, ogrenci)],
        referans=ReferansOzeti(
            durum=referans.durum if referans else ReferansDurumu.YETERSIZ,
            toplam_saniye=referans.toplam_saniye if referans else 0,
        ),
        gorusmeler=[
            GorusmeOzeti(id=g.id, tarih=g.tarih, tur=g.tur, durum=g.durum, ozet_onaylandi=g.ozet_onayli is not None)
            for g in gorusmeler
        ],
        olcekler=[
            OlcekUygulamaOzeti(id=u.id, ad=o.ad, durum=u.durum, kalite_durumu=u.kalite_durumu, zaman=u.zaman)
            for u, o in olcekler
        ],
        hedefler=[HedefOzeti(id=h.id, metin=h.metin, durum=h.durum) for h in hedefler],
    )
