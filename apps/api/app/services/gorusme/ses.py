"""Yüklenen kaydı bellekte 16 kHz mono float32 diziye çevirir; diske yazmaz."""

import io

import av
import numpy as np

from app.ai.ortak import ORNEKLEME_HIZI, Ses
from app.hatalar import ApiHatasi, HataKodu

EN_UZUN_SN = 2 * 3600


def coz(veri: bytes) -> Ses:
    parcalar, ornek = [], 0
    try:
        with av.open(io.BytesIO(veri)) as dosya:
            cevirici = av.AudioResampler(format="flt", layout="mono", rate=ORNEKLEME_HIZI)
            for kare in dosya.decode(audio=0):
                for c in cevirici.resample(kare):
                    parcalar.append(c.to_ndarray().reshape(-1))
                    ornek += parcalar[-1].size
                if ornek > EN_UZUN_SN * ORNEKLEME_HIZI:
                    raise ApiHatasi(HataKodu.ISTEK_COK_BUYUK)
            for c in cevirici.resample(None):
                parcalar.append(c.to_ndarray().reshape(-1))
    except (av.FFmpegError, IndexError, ValueError, EOFError):
        raise ApiHatasi(HataKodu.SES_OKUNAMADI) from None
    ses = np.concatenate(parcalar).astype(np.float32) if parcalar else np.zeros(0, np.float32)
    if ses.size < ORNEKLEME_HIZI or not np.isfinite(ses).all():
        raise ApiHatasi(HataKodu.SES_OKUNAMADI)
    return np.clip(ses, -1.0, 1.0)
