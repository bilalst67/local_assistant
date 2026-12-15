"""Ana pencere kapanış davranışı."""

import subprocess

from PyQt6.QtWidgets import QApplication


class WindowLifecycleMixin:
    def closeEvent(self, event):
        self.kilitleri_ac(False)
        self.log_yaz(f"{self.aktif_model} boşaltılıyor ve Ollama servisi kapatılıyor...")
        QApplication.processEvents()
        if self.aktif_model:
            subprocess.run(["ollama", "stop", self.aktif_model], capture_output=True)
        if self.kullanici_sifresi:
            komut = f'echo "{self.kullanici_sifresi}" | sudo -S systemctl stop ollama'
            subprocess.run(komut, shell=True, capture_output=True)
        event.accept()
