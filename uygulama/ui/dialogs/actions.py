"""Model indirme isteği ve silme eylemleri."""

import subprocess

from PyQt6.QtWidgets import QMessageBox


class ModelDialogActionsMixin:
    def indirmeyi_sec_ve_kapat(self):
        if self.secili_model_verisi and self.etiket_combo.currentText():
            hedef = self.etiket_combo.currentText()
        elif self.secili_model_verisi:
            hedef = self.secili_model_verisi["ad"]
        else:
            hedef = self.arama_input.text().strip()

        if not hedef:
            return
        self.indirilecek_hedef = hedef
        self.accept()

    def model_sil(self):
        if not self.secili_model_verisi:
            return
        hedef = self.secili_model_verisi["ad"]
        if hedef == self.aktif_model:
            QMessageBox.warning(self, "Uyarı", "Şu an aktif olan modeli silemezsin! Önce ana ekrandan başka bir modele geç.")
            return

        onay = QMessageBox.question(
            self, "Model Silme Onayı",
            f"'{hedef}' modelini sistemden kalıcı olarak silmek istediğine emin misin?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if onay != QMessageBox.StandardButton.Yes:
            return

        subprocess.run(["ollama", "rm", hedef], capture_output=True)
        self.durum_lbl.setText(f"{hedef} sistemden silindi.")
        self.durum_lbl.setStyleSheet("color: #d97706; font-weight: bold;")
        self.listeyi_yenile()
        self.menu_guncelle_cb()
