from typing import Annotated

from fastapi import APIRouter, File, Form, UploadFile
from sqlmodel import select

from app.config import ayarlar
from app.db import yazma_islemi
from app.guvenlik import alan_coz
from app.hatalar import HataKodu, belge
from app.models import AcilUyari, DenetimEylemi, Kart, Kullanici, Ogrenci, Segment
from app.schemas.gorusme import BolumYaniti, GorusmeDetayi, GorusmeNo, GorusmeUyarisi, KartYaniti
from app.services import acil, denetim, gorusme
from app.services.acil import vaka
from app.services.sinyal.ses_uyarisi import uyaran_sinyal
from app.yetki import AtanmisGorusme, Girisli, Vt, atanmis_ogrenciyi_bul

router = APIRouter(
    prefix="/rehber/gorusmeler",
    tags=["rehber: görüşmeler"],
    responses=belge(HataKodu.OTURUM_GEREKLI, HataKodu.YETKI_YOK, HataKodu.KAYNAK_REDDEDILDI, HataKodu.BULUNAMADI),
)


@router.post(
    "",
    status_code=201,
    responses=belge(
        HataKodu.RIZA_YOK, HataKodu.ISTEK_COK_BUYUK, HataKodu.SES_OKUNAMADI, HataKodu.DEMO_SESI_DEGIL,
        HataKodu.MODEL_HAZIR_DEGIL,
    ),
)
def gorusme_yukle(
    ogrenci_id: Annotated[int, Form(ge=1, le=2**63 - 1)],
    ses: Annotated[UploadFile, File()],
    kullanici: Girisli,
    vt: Vt,
    notr_acilis_sn: Annotated[float, Form(ge=0, le=600)] = 60,
) -> GorusmeNo:
    """Yanıt, kayıt işlenince döner. `notr_acilis_sn`: günlük sohbetle geçen ilk bölümün süresi."""
    ogrenci = atanmis_ogrenciyi_bul(vt, kullanici, ogrenci_id)
    return GorusmeNo(gorusme_id=gorusme.yukle(vt, kullanici, ogrenci, ses.file.read(), notr_acilis_sn))


@router.get("/{gorusme_id}")
def gorusme_detayi(kayit: AtanmisGorusme, kullanici: Girisli, vt: Vt) -> GorusmeDetayi:
    with yazma_islemi() as yazma:
        denetim.kaydet(
            yazma, kisi_id=kullanici.id, eylem=DenetimEylemi.OGRENCI_GORUNTULEME, hedef=f"gorusme:{kayit.id}"
        )
    segmentler = list(vt.exec(select(Segment).where(Segment.gorusme_id == kayit.id).order_by(Segment.sira)))
    kart = vt.exec(select(Kart).where(Kart.gorusme_id == kayit.id).order_by(Kart.id.desc())).first()
    uyarilar = vt.exec(select(AcilUyari).where(AcilUyari.gorusme_id == kayit.id).order_by(AcilUyari.sira, AcilUyari.id))
    konusmaci = {s.sira: s.konusmaci for s in segmentler}
    ogrenci = vt.get(Ogrenci, kayit.ogrenci_id)
    esik = ayarlar().stt_guven_esigi
    return GorusmeDetayi(
        id=kayit.id,
        ogrenci_id=ogrenci.id,
        ogrenci_ad=alan_coz(vt.get(Kullanici, ogrenci.kullanici_id).gorunen_ad_sifreli, "kullanici.gorunen_ad"),
        tarih=kayit.tarih,
        sure_sn=kayit.sure_sn,
        durum=kayit.durum,
        acil_vaka_acik=vaka.acik_vaka(vt, ogrenci.id) is not None,
        bolumler=[
            BolumYaniti(
                sira=s.sira, baslangic=s.baslangic, bitis=s.bitis, konusmaci=s.konusmaci, metin_maskeli=s.metin_maskeli,
                stt_guven=s.stt_guven, manuel_dogrulama=s.stt_guven is not None and s.stt_guven < esik,
            )
            for s in segmentler
        ],
        acil=[
            GorusmeUyarisi(
                id=u.id, kural_kodu=u.kural_kodu, kategori=acil.kategori_bul(u.kural_kodu), bolum_sira=u.sira,
                notu=None if konusmaci.get(u.sira) == "ogrenci" else acil.KONUSMACI_NOTU,
                goruldu=u.gorulme_zamani is not None,
            )
            for u in uyarilar
        ],
        kart=KartYaniti(
            rubric_surumu=kart.rubric_surumu, eksen1=kart.eksen1_json, eksen2=kart.eksen2_json, eksen3=kart.eksen3_json
        )
        if kart
        else None,
        ses_uyarisi="yok" if not uyaran_sinyal(kart) else "goruldu" if kart.ses_uyari_gorulme else "yeni",
    )
