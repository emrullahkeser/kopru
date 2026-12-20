"""API. Çalıştırma: `python -m app.main` (adres ve kapı .env'den, yalnızca 127.0.0.1)."""

import logging
import sys
from contextlib import asynccontextmanager

import uvicorn
from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.ai.ortak import AdaptorYuklenemedi
from app.config import AyarHatasi, ayarlar
from app.db import motor, tablolari_olustur
from app.hatalar import BuyukGovdeYaniti, HataKodu, belge, hatalari_bagla
from app.routers import auth, ogrenci, rehber_acil, rehber_gorusmeler, rehber_ogrenciler
from app.routers import rehber_ses_uyarilari, sistem, veli_mesajlari
from app.services.gorusme.model_seti import modeller
from app.yetki import kapi, rotalari_denetle

ROUTERLAR = (
    auth.router,
    rehber_ogrenciler.router,
    rehber_acil.router,
    rehber_ses_uyarilari.router,
    rehber_gorusmeler.router,
    veli_mesajlari.rehber_router,
    veli_mesajlari.veli_router,
    ogrenci.router,
    sistem.router,
)
# Router başına uygulanır; ses yükleyen router'ın sınırı SES_MAKS_MB'dir.
GOVDE_SINIRI = 1024 * 1024


@asynccontextmanager
async def _yasam(_: FastAPI):
    tablolari_olustur()
    ayar = ayarlar()
    if ayar.model_sicak_tut and "gercek" in (ayar.stt_adaptor, ayar.duygu_adaptor, ayar.gomme_adaptor):
        try:
            modeller()  # ilk görüşme, modellerin yüklenmesini beklemesin
        except AdaptorYuklenemedi as hata:
            # Uygulama yine açılır; yükleme isteği "modeller hazır değil" yanıtı alır.
            logging.getLogger("kopru").error("Model yüklenemedi: %s", hata)
    yield
    motor().dispose()


def uygulama_olustur() -> FastAPI:
    ayar = ayarlar()
    uygulama = FastAPI(
        title="KÖPRÜ API",
        version="0.1.0",
        lifespan=_yasam,
        docs_url=None,
        redoc_url=None,
        dependencies=[Depends(kapi)],
        responses=belge(HataKodu.GECERSIZ_ISTEK, HataKodu.SUNUCU_HATASI),
        # operationId = işlev adı; arayüz tipleri bu ada bağlıdır.
        generate_unique_id_function=lambda rota: rota.name,
    )
    uygulama.add_middleware(BuyukGovdeYaniti)
    uygulama.add_middleware(
        CORSMiddleware,
        allow_origins=ayar.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE"],
        allow_headers=["Content-Type"],
    )
    hatalari_bagla(uygulama)
    for router in ROUTERLAR:
        rotalari_denetle(router)
        # Çok parçalı gövdenin kendi payı için 1 MB eklenir.
        sinir = (ayar.ses_maks_mb + 1) * GOVDE_SINIRI if router is rehber_gorusmeler.router else GOVDE_SINIRI
        uygulama.include_router(router, max_body_size=sinir)
    return uygulama


if __name__ == "__main__":
    try:
        ayar = ayarlar()
    except AyarHatasi as hata:
        sys.exit(str(hata))
    uvicorn.run(
        "app.main:uygulama_olustur",
        factory=True,
        host=ayar.api_host,
        port=ayar.api_port,
        # Next.js, X-Forwarded-For üretmez ama istemcinin yazdığını aynen geçirir: gelen değer hep sahtedir.
        proxy_headers=False,
    )
