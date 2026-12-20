"""İşçi süreci. Çalıştırma: `python -m app.worker`.

İskelet: açılır, bekler ve temiz kapanır; `is` tablosuna dokunmaz. İş adımları P4b'de bağlanır.
"""

import logging
import signal
import sys
import threading

from app.config import AyarHatasi, ayarlar
from app.db import motor, tablolari_olustur

log = logging.getLogger("kopru.isci")

BEKLEME_SN = 1.0


def calistir(dur: threading.Event) -> None:
    tablolari_olustur()
    log.info("İşçi başladı (iş adımları henüz bağlı değil).")
    try:
        # Süreli bekleme: Windows'ta süresiz bekleyen ana iş parçacığına Ctrl+C ulaşmaz.
        while not dur.wait(BEKLEME_SN):
            pass
    finally:
        motor().dispose()
        log.info("İşçi kapandı.")


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    try:
        ayarlar()
    except AyarHatasi as hata:
        sys.exit(str(hata))
    dur = threading.Event()
    for ad in ("SIGINT", "SIGTERM", "SIGBREAK"):  # SIGBREAK yalnızca Windows'ta var
        if hasattr(signal, ad):
            signal.signal(getattr(signal, ad), lambda *_: dur.set())
    calistir(dur)


if __name__ == "__main__":
    main()
