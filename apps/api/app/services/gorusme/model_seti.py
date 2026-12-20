"""Ayarlardan adaptörleri kurar. Modeller ilk kullanımda bir kez yüklenir ve süreç boyunca kalır."""

from dataclasses import dataclass
from functools import lru_cache

from app.ai.diarization import KonusmaciAyirici, konusmaci_ayirici_olustur
from app.ai.duygu import DuyguAnalizi, duygu_olustur
from app.ai.gomme import Gomme, gomme_olustur
from app.ai.ner import Ner, ner_olustur
from app.ai.ortak import AdaptorAyari
from app.ai.stt import Stt, stt_olustur
from app.ai.vad import Vad, vad_olustur
from app.config import ayarlar


@dataclass(frozen=True, slots=True)
class Modeller:
    vad: Vad
    ayirici: KonusmaciAyirici
    stt: Stt
    ner: Ner
    duygu: DuyguAnalizi
    gomme: Gomme
    mock: bool  # ses çözen adaptörlerden biri bile mock ise True


@lru_cache(maxsize=2)
def _kur(anahtar: tuple[str, ...]) -> Modeller:
    a = ayarlar()

    def ayar(kip: str, model: str = "", **ek: str) -> AdaptorAyari:
        return AdaptorAyari(kip, model, cihaz=a.whisper_device, model_dizini=str(a.model_dizini), **ek)

    kipler = (a.vad_adaptor, a.diarization_adaptor, a.stt_adaptor, a.duygu_adaptor)
    return Modeller(
        stt=stt_olustur(ayar(a.stt_adaptor, a.whisper_model, hesap_turu=a.whisper_compute_type)),
        vad=vad_olustur(ayar(a.vad_adaptor)),
        ayirici=konusmaci_ayirici_olustur(ayar(a.diarization_adaptor)),
        ner=ner_olustur(ayar(a.ner_adaptor, a.ner_model or "")),
        duygu=duygu_olustur(ayar(a.duygu_adaptor, a.duygu_model)),
        gomme=gomme_olustur(ayar(a.gomme_adaptor, a.gomme_model, revizyon=a.gomme_revizyon or "")),
        mock="mock" in kipler,
    )


def modeller() -> Modeller:
    a = ayarlar()
    return _kur((a.vad_adaptor, a.diarization_adaptor, a.stt_adaptor, a.ner_adaptor, a.duygu_adaptor, a.gomme_adaptor))
