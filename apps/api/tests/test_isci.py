"""İşçi süreci: açılış ve temiz kapanış."""

import logging
import signal
import sqlite3
import subprocess
import sys
import threading

from app import worker


def test_isci_acilir_ve_durdurulunca_kapanir(vt_yolu, caplog):
    caplog.set_level(logging.INFO, logger="kopru.isci")
    dur = threading.Event()
    parcacik = threading.Thread(target=worker.calistir, args=(dur,), daemon=True)
    parcacik.start()
    parcacik.join(timeout=0.5)
    assert parcacik.is_alive()
    dur.set()
    parcacik.join(timeout=5)
    assert not parcacik.is_alive()
    assert "İşçi kapandı." in caplog.messages
    assert vt_yolu.exists()


def test_isci_sureci_sinyalle_temiz_kapanir(alt_surec, vt_yolu):
    windows = sys.platform == "win32"
    surec = alt_surec("-m", "app.worker", creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if windows else 0)
    assert "İşçi başladı" in surec.stderr.readline()
    surec.send_signal(signal.CTRL_BREAK_EVENT if windows else signal.SIGTERM)
    _, hata = surec.communicate(timeout=10)
    assert surec.returncode == 0, hata
    assert "İşçi kapandı." in hata
    assert "Traceback" not in hata

    baglanti = sqlite3.connect(vt_yolu)
    assert baglanti.execute("PRAGMA integrity_check").fetchone() == ("ok",)
    baglanti.close()
