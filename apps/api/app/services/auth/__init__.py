"""Giriş, oturum çerezi ve deneme sınırları.

Oturum jetonu `oturum_izi` taşır: parola özeti veya `oturum_surumu` değişince
bütün eski jetonlar geçersizleşir. Çıkış sürümü artırır, yani kullanıcının
bütün cihazlardaki oturumlarını kapatır.
"""

import hashlib
import hmac
import secrets
import time
from dataclasses import dataclass
from datetime import UTC, datetime

import jwt
from fastapi import Request, Response
from limits import RateLimitItemPerMinute
from limits.storage import MemoryStorage
from limits.strategies import MovingWindowRateLimiter
from sqlalchemy import update
from sqlmodel import Session, select

from app.config import ayarlar
from app.db import yazma_islemi
from app.guvenlik import parola_dogrula, parola_ozetle
from app.hatalar import ApiHatasi, HataKodu
from app.models import Kullanici

OTURUM_CEREZI = "kopru_oturum"
CIHAZ_CEREZI = "kopru_cihaz"
CIHAZ_OMRU_SN = 90 * 24 * 3600
KILIT_DAKIKA = 15
# Yeni cihazlardan gelen bütün girişlerin ortak sınırı. İstemci adresine bölünemez: istekler
# Next.js'ten 127.0.0.1 olarak gelir, X-Forwarded-For ise istemcinin uydurabildiği bir değerdir.
YENI_CIHAZ_SINIRI = RateLimitItemPerMinute(60)
# Arka planda yoklama yapan ekran bu başlığı gönderir; öyle istek oturumu uzatmaz.
YOKLAMA_BASLIGI = "x-kopru-yoklama"

_ALGORITMA = "HS256"
_OTURUM, _CIHAZ = "oturum", "cihaz"

# Sayaçlar bellektedir: API tek süreçtir, yeniden başlayınca sıfırlanır.
# slowapi kullanılmaz: kurulurken çalışma klasöründeki .env dosyasını ve RATELIMIT_* ortam
# değişkenlerini okur; ayarların tek kaynağı app.config'tir.
_denemeler = MovingWindowRateLimiter(MemoryStorage())

# Olmayan kullanıcıda da aynı süre harcansın.
_SAHTE_OZET = parola_ozetle(secrets.token_hex(16))


@dataclass(frozen=True)
class Oturum:
    kullanici: Kullanici
    ilk_giris: int
    verilis: int
    bitis: int


def _imzala(amac: str, bitis: int, **iddialar: str | int) -> str:
    govde = {"aud": amac, "iat": int(time.time()), "exp": bitis, **iddialar}
    return jwt.encode(govde, ayarlar().jwt_secret.get_secret_value(), algorithm=_ALGORITMA)


def _coz(amac: str, jeton: str | None, *zorunlu: str) -> dict | None:
    if not jeton:
        return None
    try:
        return jwt.decode(
            jeton,
            ayarlar().jwt_secret.get_secret_value(),
            algorithms=[_ALGORITMA],
            audience=amac,
            options={"require": ["exp", "iat", "aud", "sub", *zorunlu]},
        )
    except jwt.InvalidTokenError:
        return None


def _oturum_izi(kullanici: Kullanici) -> str:
    metin = f"{kullanici.id}|{kullanici.oturum_surumu}|{kullanici.parola_ozeti}"
    anahtar = ayarlar().jwt_secret.get_secret_value().encode()
    return hmac.new(anahtar, metin.encode(), hashlib.sha256).hexdigest()


def _cerez_yaz(yanit: Response, ad: str, deger: str, omur_sn: int) -> None:
    yanit.set_cookie(
        ad, deger, max_age=omur_sn, path="/", httponly=True, samesite="lax", secure=ayarlar().cerez_guvenli
    )


def oturum_cerezini_sil(yanit: Response) -> None:
    yanit.delete_cookie(OTURUM_CEREZI, path="/", httponly=True, samesite="lax", secure=ayarlar().cerez_guvenli)


def oturum_yaz(yanit: Response, kullanici: Kullanici, ilk_giris: int | None = None) -> int:
    """Oturum çerezini yazar ve bitiş zamanını döndürür. `ilk_giris` yenilemede korunur."""
    ayar, simdi = ayarlar(), int(time.time())
    ilk_giris = ilk_giris or simdi
    bitis = min(simdi + ayar.jwt_expire_minutes * 60, ilk_giris + ayar.oturum_maks_saat * 3600)
    jeton = _imzala(_OTURUM, bitis, sub=str(kullanici.id), ilk=ilk_giris, izi=_oturum_izi(kullanici))
    _cerez_yaz(yanit, OTURUM_CEREZI, jeton, bitis - simdi)
    return bitis


def oturum_oku(istek: Request, vt: Session) -> Oturum | None:
    iddialar = _coz(_OTURUM, istek.cookies.get(OTURUM_CEREZI), "ilk", "izi")
    if not iddialar:
        return None
    kullanici = vt.get(Kullanici, int(iddialar["sub"]))
    if not kullanici or not kullanici.aktif or not hmac.compare_digest(iddialar["izi"], _oturum_izi(kullanici)):
        return None
    return Oturum(kullanici, iddialar["ilk"], iddialar["iat"], iddialar["exp"])


def oturumu_uzat(istek: Request, yanit: Response, oturum: Oturum) -> int:
    """Etkin kullanımda çerezi yeniler; ömrünün dörtte biri geçmeden yazmaz."""
    gecen = time.time() - oturum.verilis
    if YOKLAMA_BASLIGI in istek.headers or gecen < ayarlar().jwt_expire_minutes * 60 / 4:
        return oturum.bitis
    return oturum_yaz(yanit, oturum.kullanici, oturum.ilk_giris)


def oturumlari_kapat(kullanici_id: int) -> None:
    with yazma_islemi() as vt:
        vt.execute(
            update(Kullanici).where(Kullanici.id == kullanici_id).values(oturum_surumu=Kullanici.oturum_surumu + 1)
        )


def tanidik_cihaz(istek: Request) -> dict | None:
    return _coz(_CIHAZ, istek.cookies.get(CIHAZ_CEREZI), "jti")


def _kullanici_bul(vt: Session, kullanici_adi: str) -> Kullanici | None:
    return vt.exec(select(Kullanici).where(Kullanici.kullanici_adi == kullanici_adi.strip().lower())).first()


def _cihazin_sahibi(cihaz: dict | None, kullanici: Kullanici | None) -> bool:
    return bool(cihaz and kullanici and cihaz["sub"] == str(kullanici.id))


def ortak_siniri_uygula(istek: Request, vt: Session, kullanici_adi: str) -> None:
    """Yeni cihazlardan gelen girişleri sayar. Cihaz yalnızca daha önce girdiği hesap için muaftır;
    yoksa tek geçerli çerezle bütün hesaplara sınırsız deneme yapılabilirdi."""
    bilinen = _cihazin_sahibi(tanidik_cihaz(istek), _kullanici_bul(vt, kullanici_adi))
    if not bilinen and not _denemeler.hit(YENI_CIHAZ_SINIRI, "yeni-cihaz"):
        raise ApiHatasi(HataKodu.COK_FAZLA_DENEME)


def giris_yap(istek: Request, yanit: Response, vt: Session, kullanici_adi: str, parola: str) -> tuple[Kullanici, int]:
    """Başarısızlığın nedeni (yok, yanlış, pasif, kilitli) yanıttan anlaşılmaz."""
    kullanici_adi = kullanici_adi.strip().lower()
    kullanici = _kullanici_bul(vt, kullanici_adi)
    cihaz = tanidik_cihaz(istek)
    bilinen = _cihazin_sahibi(cihaz, kullanici)
    # Kullanıcının daha önce girdiği cihazın sayacı ayrıdır: başkasının hatalı
    # denemeleri hesabı yalnızca yeni cihazlara kapatır.
    sayac = (_CIHAZ, cihaz["jti"]) if bilinen else ("hesap", kullanici_adi)
    sinir = RateLimitItemPerMinute(ayarlar().giris_maks_hatali_deneme, KILIT_DAKIKA)
    # Doğrulamadan önce sayılır; eşzamanlı denemeler sınırı aşamaz. Kilitliyken de özet hesaplanır.
    izinli = _denemeler.hit(sinir, *sayac)
    dogru = parola_dogrula(kullanici.parola_ozeti if kullanici else _SAHTE_OZET, parola)
    if not (izinli and dogru and kullanici and kullanici.aktif):
        raise ApiHatasi(HataKodu.GIRIS_BASARISIZ)
    _denemeler.clear(sinir, *sayac)

    cihaz_no = cihaz["jti"] if bilinen else secrets.token_urlsafe(16)
    bitis = int(time.time()) + CIHAZ_OMRU_SN
    _cerez_yaz(yanit, CIHAZ_CEREZI, _imzala(_CIHAZ, bitis, sub=str(kullanici.id), jti=cihaz_no), CIHAZ_OMRU_SN)
    return kullanici, oturum_yaz(yanit, kullanici)


def zamana_cevir(saniye: int) -> datetime:
    return datetime.fromtimestamp(saniye, UTC)
