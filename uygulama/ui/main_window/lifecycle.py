"""Ana pencere kapanış davranışı."""

from PyQt6.QtWidgets import QMessageBox

from ...backend.workers import OllamaKapatWorker


class WindowLifecycleMixin:
    def closeEvent(self, event):
        if self._kapanis_islemi_bitti:
            event.accept()
            return
        if self._kapanis_islemi_basladi:
            event.ignore()
            return

        onay = QMessageBox.question(
            self, "Ollama Servisini Durdur",
            "Uygulama kapanırken Ollama servisini de durdurmak ister misiniz?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        self._kapanis_islemi_basladi = True
        event.ignore()
        self.kilitleri_ac(False)
        self.kapanis_worker = OllamaKapatWorker(
            self.aktif_model, onay == QMessageBox.StandardButton.Yes
        )
        self.kapanis_worker.finished.connect(self._kapanis_tamamlandi)
        self.kapanis_worker.start()

    def _kapanis_tamamlandi(self):
        if self.kapanis_worker.hata:
            QMessageBox.warning(
                self, "Kapanış İşlemi Tamamlanamadı", self.kapanis_worker.hata
            )
        self._kapanis_islemi_bitti = True
        self.close()
