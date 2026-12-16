"""BaslatWorker arka plan işçisi."""

import subprocess
import threading
import time
import urllib.error
import urllib.request

import ollama
from PyQt6.QtCore import QThread, pyqtSignal

from ...services.ollama_service import yuklu_modelleri_getir


class BaslatWorker(QThread):
    log_sinyal = pyqtSignal(str)
    hazir_sinyal = pyqtSignal(list)
    hata_sinyal = pyqtSignal(str)
    servis_baslatma_onayi_gerekli_sinyal = pyqtSignal()

    def __init__(self):
        super().__init__()
        self._onay_olayi = threading.Event()
        self._servis_baslatma_onaylandi = False

    def servis_baslatma_onayi_ver(self, onaylandi):
        self._servis_baslatma_onaylandi = onaylandi
        self._onay_olayi.set()

    @staticmethod
    def _api_erisebilir():
        try:
            with urllib.request.urlopen("http://127.0.0.1:11434", timeout=1):
                return True
        except urllib.error.HTTPError:
            return True
        except (urllib.error.URLError, TimeoutError, OSError):
            return False

    def run(self):
        if self._api_erisebilir():
            self.log_sinyal.emit("Ollama API'si zaten erişilebilir.")
        else:
            self.servis_baslatma_onayi_gerekli_sinyal.emit()
            self._onay_olayi.wait()
            if not self._servis_baslatma_onaylandi:
                return

            self.log_sinyal.emit("Ollama servisi başlatılıyor...")
            try:
                islem = subprocess.run(
                    ["pkexec", "systemctl", "start", "ollama"],
                    capture_output=True, text=True
                )
            except OSError as hata:
                self.hata_sinyal.emit(
                    f"Yönetici yetkisiyle servis başlatılamadı: {hata}"
                )
                return
            if islem.returncode != 0:
                detay = islem.stderr.strip() or f"Çıkış kodu: {islem.returncode}"
                self.hata_sinyal.emit(f"Ollama servisi başlatılamadı: {detay}")
                return

        self.log_sinyal.emit("API bağlantısı bekleniyor (127.0.0.1:11434)...")
        while True:
            try:
                with urllib.request.urlopen("http://127.0.0.1:11434", timeout=1):
                    pass
                break
            except Exception:
                time.sleep(0.5)

        modeller = [m["ad"] for m in yuklu_modelleri_getir()]
        ilk_model = modeller[0]
        self.log_sinyal.emit(f"{ilk_model} belleğe yükleniyor...")
        try:
            ollama.generate(model=ilk_model, prompt="", keep_alive="5m")
        except Exception:
            pass
        self.hazir_sinyal.emit(modeller)
