"""BaslatWorker arka plan işçisi."""

import subprocess
import time
import urllib.request

import ollama
from PyQt6.QtCore import QThread, pyqtSignal

from ...services.ollama_service import yuklu_modelleri_getir

class BaslatWorker(QThread):
    log_sinyal = pyqtSignal(str)
    hazir_sinyal = pyqtSignal(list)

    def __init__(self, sifre):
        super().__init__()
        self.sifre = sifre

    def run(self):
        self.log_sinyal.emit("Ollama servisi başlatılıyor...")
        komut = f'echo "{self.sifre}" | sudo -S systemctl start ollama'
        islem = subprocess.run(komut, shell=True, capture_output=True, text=True)
        if islem.returncode != 0:
            self.log_sinyal.emit(f"Servis başlatma hatası: {islem.stderr.strip()}")
            return

        self.log_sinyal.emit("API bağlantısı bekleniyor (127.0.0.1:11434)...")
        while True:
            try:
                urllib.request.urlopen("http://127.0.0.1:11434", timeout=1)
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
