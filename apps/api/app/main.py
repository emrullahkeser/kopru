"""API. Çalıştırma: `python -m app.main` (adres ve kapı .env'den, yalnızca 127.0.0.1)."""

import sys
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import AyarHatasi, ayarlar
from app.db import motor, tablolari_olustur
from app.routers import sistem


@asynccontextmanager
async def _yasam(_: FastAPI):
    tablolari_olustur()
    yield
    motor().dispose()


async def _gecersiz_girdi(_: Request, hata: RequestValidationError) -> JSONResponse:
    # Varsayılan yanıt gönderilen değeri (parola, not) geri yansıtır; yalnızca yer ve tür döner.
    detay = [{"loc": h["loc"], "msg": h["msg"], "type": h["type"]} for h in hata.errors()]
    return JSONResponse({"detail": detay}, status_code=422)


async def _beklenmeyen_hata(_: Request, __: Exception) -> JSONResponse:
    return JSONResponse({"detail": "Beklenmeyen bir hata oluştu."}, status_code=500)


def uygulama_olustur() -> FastAPI:
    ayar = ayarlar()
    uygulama = FastAPI(title="KÖPRÜ API", version="0.1.0", lifespan=_yasam, docs_url=None, redoc_url=None)
    uygulama.add_middleware(
        CORSMiddleware,
        allow_origins=ayar.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE"],
        allow_headers=["Content-Type"],
    )
    uygulama.add_exception_handler(RequestValidationError, _gecersiz_girdi)
    uygulama.add_exception_handler(Exception, _beklenmeyen_hata)
    uygulama.include_router(sistem.router)
    return uygulama


if __name__ == "__main__":
    try:
        ayar = ayarlar()
    except AyarHatasi as hata:
        sys.exit(str(hata))
    uvicorn.run("app.main:uygulama_olustur", factory=True, host=ayar.api_host, port=ayar.api_port)
