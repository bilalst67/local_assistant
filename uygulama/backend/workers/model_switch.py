"""ModelGecisWorker arka plan işçisi."""

import subprocess

import ollama
from PyQt6.QtCore import QThread, pyqtSignal

class ModelGecisWorker(QThread):
    log_sinyal = pyqtSignal(str)
    bitti_sinyal = pyqtSignal(str)

    def __init__(self, eski_model, yeni_model):
        super().__init__()
        self.eski_model = eski_model
        self.yeni_model = yeni_model

    def run(self):
        if self.eski_model:
            self.log_sinyal.emit(f"{self.eski_model} kapatılıyor ve RAM'den boşaltılıyor...")
            subprocess.run(["ollama", "stop", self.eski_model], capture_output=True)
        self.log_sinyal.emit(f"{self.yeni_model} belleğe yükleniyor...")
        ollama.generate(model=self.yeni_model, prompt="", keep_alive="5m")
        self.bitti_sinyal.emit(self.yeni_model)
