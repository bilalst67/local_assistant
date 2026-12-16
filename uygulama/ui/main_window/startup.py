"""Uygulama, Ollama kurulumu ve başlangıç akışı."""

import shutil

from PyQt6.QtWidgets import QMessageBox

from ...backend.workers import BaslatWorker, OllamaKurulumWorker
from ..widgets import sistem_koyu_mu


class WindowStartupMixin:
    def baslangic_kontrolu(self):
        if not shutil.which("ollama"):
            cevap = QMessageBox.question(
                self, "Ollama Bulunamadı",
                "Sisteminizde Ollama kurulu değil. Şimdi otomatik olarak indirip kurmamı ister misiniz?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if cevap == QMessageBox.StandardButton.Yes:
                self.kurulum_worker = OllamaKurulumWorker()
                self.kurulum_worker.log_sinyal.connect(self.log_yaz)
                self.kurulum_worker.bitti_sinyal.connect(self.kurulum_sonucu)
                self.kurulum_worker.start()
            else:
                self.log_yaz("Kurulum iptal edildi.")
        else:
            self.servisi_baslat()

    def kurulum_sonucu(self, basarili):
        if basarili:
            self.servisi_baslat()
        else:
            self.log_yaz("Ollama kurulumu tamamlanamadı.")

    def servisi_baslat(self):
        self.baslat_worker = BaslatWorker()
        self.baslat_worker.log_sinyal.connect(self.log_yaz)
        self.baslat_worker.hazir_sinyal.connect(self.sistem_hazir)
        self.baslat_worker.hata_sinyal.connect(self.baslatma_hatasi)
        self.baslat_worker.servis_baslatma_onayi_gerekli_sinyal.connect(
            self.servis_baslatma_onayi_iste
        )
        self.baslat_worker.start()

    def servis_baslatma_onayi_iste(self):
        onay = QMessageBox.question(
            self, "Ollama Servisini Başlat",
            "Yerel Ollama API'sine erişilemiyor. Servisi yönetici yetkisiyle başlatmayı denemek ister misiniz?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        self.baslat_worker.servis_baslatma_onayi_ver(
            onay == QMessageBox.StandardButton.Yes
        )
        if onay != QMessageBox.StandardButton.Yes:
            self.log_yaz("Ollama servisini başlatma isteği iptal edildi.")

    def baslatma_hatasi(self, hata):
        self.log_yaz(hata)
        QMessageBox.warning(self, "Ollama Başlatılamadı", hata)

    def sistem_hazir(self, modeller):
        self.menuyu_guncelle(modeller)
        tema_adi = "Koyu Tema" if sistem_koyu_mu() else "Açık Tema"
        self.log_yaz(f"Hazır • Aktif Model: {self.aktif_model} • Sistem Teması: {tema_adi}")
        self.kilitleri_ac(True)
        self.giris.setFocus()
