"""Tek biçimli hata yanıtları: sabit kod + kullanıcıya gösterilebilir Türkçe ileti."""

from enum import StrEnum

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from starlette.exceptions import HTTPException
from starlette.types import ASGIApp, Message, Receive, Scope, Send


class HataKodu(StrEnum):
    GIRIS_BASARISIZ = "giris_basarisiz"
    OTURUM_GEREKLI = "oturum_gerekli"
    YETKI_YOK = "yetki_yok"
    KAYNAK_REDDEDILDI = "kaynak_reddedildi"
    BULUNAMADI = "bulunamadi"
    YONTEM_DESTEKLENMIYOR = "yontem_desteklenmiyor"
    OGRENCI_USTLENILMIS = "ogrenci_ustlenilmis"
    ACIL_VAKA_ACIK = "acil_vaka_acik"
    ACIL_VAKA_VELI = "acil_vaka_veli"
    RIZA_YOK = "riza_yok"
    VELI_IZNI_YOK = "veli_izni_yok"
    TALEP_KAPANDI = "talep_kapandi"
    SES_OKUNAMADI = "ses_okunamadi"
    DEMO_SESI_DEGIL = "demo_sesi_degil"
    UYGUNSUZ_IFADE = "uygunsuz_ifade"
    MODEL_HAZIR_DEGIL = "model_hazir_degil"
    ISTEK_COK_BUYUK = "istek_cok_buyuk"
    GECERSIZ_ISTEK = "gecersiz_istek"
    COK_FAZLA_DENEME = "cok_fazla_deneme"
    SUNUCU_HATASI = "sunucu_hatasi"


_TANIMLAR: dict[HataKodu, tuple[int, str]] = {
    HataKodu.GIRIS_BASARISIZ: (
        401,
        "Kullanıcı adı veya parola uyuşmuyor. Art arda hatalı deneme olduysa bir süre sonra yeniden deneyin.",
    ),
    HataKodu.OTURUM_GEREKLI: (401, "Oturum açık değil veya süresi doldu. Yeniden giriş yapın."),
    HataKodu.YETKI_YOK: (403, "Bu işlem hesabınıza açık değil."),
    HataKodu.KAYNAK_REDDEDILDI: (403, "İstek KÖPRÜ ekranından gelmediği için reddedildi. Sayfayı yenileyin."),
    HataKodu.BULUNAMADI: (404, "Bu kayıt bulunamadı veya size açık değil."),
    HataKodu.YONTEM_DESTEKLENMIYOR: (405, "Bu işlem desteklenmiyor."),
    HataKodu.OGRENCI_USTLENILMIS: (409, "Bu öğrencinin bir rehber öğretmeni var. Listeyi yenileyin."),
    HataKodu.ACIL_VAKA_ACIK: (409, "Öğrencinin açık bir acil vakası var. Vaka kapanmadan öğrenciyi bırakamazsınız."),
    HataKodu.ACIL_VAKA_VELI: (
        409,
        "Öğrencinin açık bir acil vakası var. Bu ekrandan veliye mesaj hazırlanmaz ve gönderilmez; "
        "önce okulunuzun koruma sürecine danışın.",
    ),
    HataKodu.RIZA_YOK: (403, "Ses kaydı için gereken izinler tamamlanmamış. Kayıt yüklenmedi."),
    HataKodu.VELI_IZNI_YOK: (409, "Bu öğrencinin velisine mesaj gönderilemez: bağlı veli yok veya öğrenci 18 yaşından büyük."),
    HataKodu.TALEP_KAPANDI: (409, "Bu mesaj daha önce sonuçlandırılmış. Listeyi yenileyin."),
    HataKodu.SES_OKUNAMADI: (422, "Ses dosyası okunamadı. WAV, MP3 veya M4A biçiminde bir kayıt seçin."),
    HataKodu.DEMO_SESI_DEGIL: (
        422,
        "Demo modu yalnızca hazır demo seslerini tanır. Gerçek kayıt için yapay zekâ modellerini açın.",
    ),
    HataKodu.UYGUNSUZ_IFADE: (
        422,
        "Metinde veliye gönderilmemesi gereken bir ifade var (teşhis, suçlama veya risk dili). Düzenleyip yeniden deneyin.",
    ),
    HataKodu.MODEL_HAZIR_DEGIL: (503, "Yapay zekâ modelleri yüklenemedi. Sistem kurulumunu denetleyin."),
    HataKodu.ISTEK_COK_BUYUK: (413, "Gönderilen veri çok büyük."),
    HataKodu.GECERSIZ_ISTEK: (422, "Gönderilen bilgiler eksik veya geçersiz."),
    HataKodu.COK_FAZLA_DENEME: (429, "Çok fazla deneme yapıldı. Bir süre sonra yeniden deneyin."),
    HataKodu.SUNUCU_HATASI: (500, "İşlem tamamlanamadı. Yeniden deneyin."),
}
_DURUMDAN_KOD = {
    404: HataKodu.BULUNAMADI,
    405: HataKodu.YONTEM_DESTEKLENMIYOR,
    413: HataKodu.ISTEK_COK_BUYUK,
    429: HataKodu.COK_FAZLA_DENEME,
}


class AlanHatasi(BaseModel):
    alan: str
    tur: str


class HataYaniti(BaseModel):
    kod: HataKodu
    ileti: str
    # Yalnızca `gecersiz_istek` için dolu; gönderilen değeri içermez.
    alanlar: list[AlanHatasi] = []


class ApiHatasi(Exception):
    def __init__(self, kod: HataKodu) -> None:
        super().__init__(kod)
        self.kod = kod


def belge(*kodlar: HataKodu) -> dict[int | str, dict]:
    """Uç noktanın döndürebileceği hataları OpenAPI'ye yazar."""
    yanitlar: dict[int | str, dict] = {}
    for kod in kodlar:
        durum, ileti = _TANIMLAR[kod]
        yanit = yanitlar.setdefault(durum, {"model": HataYaniti, "description": ""})
        yanit["description"] = f"{yanit['description']}\n\n`{kod}`: {ileti}".strip()
    return yanitlar


def hata_yaniti(
    kod: HataKodu, *, durum: int | None = None, alanlar: list[AlanHatasi] | None = None, basliklar=None
) -> JSONResponse:
    varsayilan, ileti = _TANIMLAR[kod]
    govde = HataYaniti(kod=kod, ileti=ileti, alanlar=alanlar or [])
    return JSONResponse(govde.model_dump(mode="json"), status_code=durum or varsayilan, headers=basliklar)


async def _api_hatasi(_: Request, hata: ApiHatasi) -> JSONResponse:
    return hata_yaniti(hata.kod)


async def _http_hatasi(_: Request, hata: HTTPException) -> JSONResponse:
    yedek = HataKodu.SUNUCU_HATASI if hata.status_code >= 500 else HataKodu.GECERSIZ_ISTEK
    kod = _DURUMDAN_KOD.get(hata.status_code, yedek)
    return hata_yaniti(kod, durum=hata.status_code, basliklar=hata.headers)


async def _gecersiz_girdi(_: Request, hata: RequestValidationError) -> JSONResponse:
    # Çerçevenin varsayılan yanıtı gönderilen değeri (parola, not) geri yansıtır.
    alanlar = [AlanHatasi(alan=".".join(str(p) for p in h["loc"]), tur=h["type"]) for h in hata.errors()]
    return hata_yaniti(HataKodu.GECERSIZ_ISTEK, alanlar=alanlar)


async def _beklenmeyen_hata(_: Request, __: Exception) -> JSONResponse:
    return hata_yaniti(HataKodu.SUNUCU_HATASI)


class BuyukGovdeYaniti:
    """Çerçevenin düz metin 413 yanıtını ortak hata biçimine çevirir."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        cevrildi = False

        async def gonder(mesaj: Message) -> None:
            nonlocal cevrildi
            if mesaj["type"] == "http.response.start" and mesaj["status"] == 413:
                cevrildi = True
                await hata_yaniti(HataKodu.ISTEK_COK_BUYUK)(scope, receive, send)
            elif not cevrildi:
                await send(mesaj)

        await self.app(scope, receive, gonder)


def hatalari_bagla(uygulama: FastAPI) -> None:
    uygulama.add_exception_handler(ApiHatasi, _api_hatasi)
    uygulama.add_exception_handler(HTTPException, _http_hatasi)
    uygulama.add_exception_handler(RequestValidationError, _gecersiz_girdi)
    uygulama.add_exception_handler(Exception, _beklenmeyen_hata)
