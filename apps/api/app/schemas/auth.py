from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, SecretStr

from app.models import Rol


class GirisIstegi(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kullanici_adi: str = Field(min_length=1, max_length=64)
    parola: SecretStr = Field(min_length=1, max_length=128)


class BenYaniti(BaseModel):
    ad: str
    rol: Rol
    # Etkin kullanımda uzar; ekran bu zamandan önce uyarabilir.
    oturum_bitis: datetime
