"""Yetki: varsayılan kapalı.

`kapi` bütün uç noktalara uygulanır. Açık uçlar ve yol başına roller yalnızca
aşağıdaki iki tabloda yazar; tabloda olmayan yol kimseye açılmaz. Yolunda
`{...}` bulunan her uç nokta ayrıca bir sahiplik bağımlılığı ister; unutulursa
uygulama başlamaz (`rotalari_denetle`). Kimliği gövdeden veya sorgudan alan uç
noktalar bu denetime görünmez: orada `*_bul` işlevleri elle çağrılır.
"""

from typing import Annotated
from urllib.parse import urlsplit

from fastapi import APIRouter, Depends, Path, Request, Response
from fastapi.dependencies.models import Dependant
from fastapi.routing import APIRoute
from sqlmodel import Session, select

from app.config import ayarlar
from app.db import oturum_al
from app.hatalar import ApiHatasi, HataKodu
from app.models import AcilUyari, Gorusme, Kullanici, Ogrenci, Rol, VeliOgrenci, VeliTalebi
from app.services import auth

ACIK_UCLAR = {("POST", "/auth/giris"), ("POST", "/auth/cikis"), ("GET", "/sistem/saglik")}
ROLLER = {
    "auth": frozenset(Rol),
    "rehber": frozenset({Rol.REHBER}),
    "olcekler": frozenset({Rol.REHBER}),
    "sistem": frozenset({Rol.REHBER}),
    "ogrenci": frozenset({Rol.OGRENCI}),
    "veli": frozenset({Rol.VELI}),
}
# Henüz kimsenin olmayan öğrenci üstlenilir; sahiplik yerine koşullu güncelleme korur.
SAHIPLIKSIZ_UCLAR = {("POST", "/rehber/ogrenciler/{ogrenci_id}/ustlen")}

Vt = Annotated[Session, Depends(oturum_al)]
KayitNo = Annotated[int, Path(ge=1, le=2**63 - 1)]


def _ayni_kaynaktan(istek: Request) -> bool:
    """CSRF: isteği gönderen sayfa, istenen adresle aynı sunucudan mı açılmış?

    Next.js özgün adresi X-Forwarded-Host ile iletir; telefon http://<ip>:3000
    üzerinden girdiğinde ek ayar gerekmez. Başka bir site tarayıcıya bu başlığı
    ekletemez (CORS ön denetimi izin vermez).
    """
    kaynak = istek.headers.get("origin")
    if kaynak is None:
        return istek.headers.get("sec-fetch-site") == "same-origin"
    if kaynak in ayarlar().cors_origins:
        return True
    try:
        sunucu = urlsplit(kaynak).netloc
    except ValueError:
        return False
    hedef = istek.headers.get("x-forwarded-host") or istek.headers.get("host", "")
    return bool(sunucu) and sunucu.lower() == hedef.lower()


def kapi(request: Request, response: Response, vt: Vt) -> Kullanici | None:
    """Kaynak, oturum ve rol denetimi. Açık uçlarda None döner."""
    if request.method not in ("GET", "HEAD", "OPTIONS") and not _ayni_kaynaktan(request):
        raise ApiHatasi(HataKodu.KAYNAK_REDDEDILDI)
    yol = request.scope["path"]
    if (request.method, yol) in ACIK_UCLAR:
        return None
    oturum = auth.oturum_oku(request, vt)
    if oturum is None:
        raise ApiHatasi(HataKodu.OTURUM_GEREKLI)
    if oturum.kullanici.rol not in ROLLER.get(yol.split("/")[1], ()):
        raise ApiHatasi(HataKodu.YETKI_YOK)
    request.state.oturum_bitis = auth.oturumu_uzat(request, response, oturum)
    return oturum.kullanici


# Yalnızca kimlik isteyen uçlarda kullanılır; `kapi` istek başına bir kez çalışır.
Girisli = Annotated[Kullanici, Depends(kapi)]


def atanmis_ogrenciyi_bul(vt: Session, rehber: Kullanici, ogrenci_id: int) -> Ogrenci:
    ogrenci = vt.exec(select(Ogrenci).where(Ogrenci.id == ogrenci_id, Ogrenci.rehber_id == rehber.id)).first()
    if rehber.rol is not Rol.REHBER or ogrenci is None:
        raise ApiHatasi(HataKodu.BULUNAMADI)
    return ogrenci


def cocugu_bul(vt: Session, veli: Kullanici, ogrenci_id: int) -> Ogrenci:
    ogrenci = vt.exec(
        select(Ogrenci).join(VeliOgrenci).where(Ogrenci.id == ogrenci_id, VeliOgrenci.veli_id == veli.id)
    ).first()
    if veli.rol is not Rol.VELI or ogrenci is None:
        raise ApiHatasi(HataKodu.BULUNAMADI)
    return ogrenci


def _atanmis_ogrenci(ogrenci_id: KayitNo, kullanici: Girisli, vt: Vt) -> Ogrenci:
    return atanmis_ogrenciyi_bul(vt, kullanici, ogrenci_id)


def _cocuk(ogrenci_id: KayitNo, kullanici: Girisli, vt: Vt) -> Ogrenci:
    return cocugu_bul(vt, kullanici, ogrenci_id)


def _atanmis_gorusme(gorusme_id: KayitNo, kullanici: Girisli, vt: Vt) -> Gorusme:
    gorusme = vt.get(Gorusme, gorusme_id)
    if gorusme is None:
        raise ApiHatasi(HataKodu.BULUNAMADI)
    atanmis_ogrenciyi_bul(vt, kullanici, gorusme.ogrenci_id)
    return gorusme


def _atanmis_talep(talep_id: KayitNo, kullanici: Girisli, vt: Vt) -> VeliTalebi:
    talep = vt.get(VeliTalebi, talep_id)
    if talep is None:
        raise ApiHatasi(HataKodu.BULUNAMADI)
    atanmis_ogrenciyi_bul(vt, kullanici, talep.ogrenci_id)
    return talep


def _gorunen_uyari(uyari_id: KayitNo, kullanici: Girisli, vt: Vt) -> AcilUyari:
    # Döngüsel içe aktarma olmasın diye burada.
    from app.services.acil import vaka

    uyari = vt.get(AcilUyari, uyari_id)
    if uyari is None or vaka.gorunum(vt.get(Ogrenci, uyari.ogrenci_id), uyari, kullanici.id) is None:
        raise ApiHatasi(HataKodu.BULUNAMADI)
    return uyari


def _kendi_kaydi(kullanici: Girisli, vt: Vt) -> Ogrenci:
    ogrenci = vt.exec(select(Ogrenci).where(Ogrenci.kullanici_id == kullanici.id)).first()
    if kullanici.rol is not Rol.OGRENCI or ogrenci is None:
        raise ApiHatasi(HataKodu.BULUNAMADI)
    return ogrenci


AtanmisOgrenci = Annotated[Ogrenci, Depends(_atanmis_ogrenci)]
Cocugum = Annotated[Ogrenci, Depends(_cocuk)]
AtanmisGorusme = Annotated[Gorusme, Depends(_atanmis_gorusme)]
AtanmisTalep = Annotated[VeliTalebi, Depends(_atanmis_talep)]
GorunenUyari = Annotated[AcilUyari, Depends(_gorunen_uyari)]
KendiKaydim = Annotated[Ogrenci, Depends(_kendi_kaydi)]

# Yeni sahiplik bağımlılıkları (görüşme, vaka, veli talebi...) buraya eklenir.
SAHIPLIK = {_atanmis_ogrenci, _cocuk, _kendi_kaydi, _atanmis_gorusme, _atanmis_talep, _gorunen_uyari}


def _sahiplik_var(bagimlilik: Dependant) -> bool:
    return any(alt.call in SAHIPLIK or _sahiplik_var(alt) for alt in bagimlilik.dependencies)


def rotalari_denetle(router: APIRouter) -> None:
    for rota in router.routes:
        if not isinstance(rota, APIRoute):
            raise RuntimeError(f"{rota}: yalnızca APIRouter ile tanımlanan uç noktalar yetki denetiminden geçer.")
        uclar = {(yontem, rota.path) for yontem in rota.methods}
        if not uclar <= ACIK_UCLAR and rota.path.split("/")[1] not in ROLLER:
            raise RuntimeError(f"{rota.path}: rolü tanımlı değil (yetki.ROLLER).")
        if "{" in rota.path and not uclar <= SAHIPLIKSIZ_UCLAR and not _sahiplik_var(rota.dependant):
            raise RuntimeError(f"{rota.path}: sahiplik bağımlılığı yok (yetki.SAHIPLIK).")
