from typing import Literal

from pydantic import BaseModel


class SaglikYaniti(BaseModel):
    durum: Literal["tamam"] = "tamam"
