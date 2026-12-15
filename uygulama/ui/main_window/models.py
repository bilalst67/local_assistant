"""Model seçimi, silme ve geçiş davranışları."""

import subprocess

from PyQt6.QtWidgets import QApplication, QMessageBox

from ...backend.workers import ModelGecisWorker
from ...config import SISTEM_TALIMATI
from ...services.ollama_service import yuklu_modelleri_getir


class WindowModelsMixin:
    def menuyu_guncelle(self, modeller=None):
        if modeller is None:
            modeller = [m["ad"] for m in yuklu_modelleri_getir()]
        self.model_combo.blockSignals(True)
        onceki = self.aktif_model
        self.model_combo.clear()
        self.model_combo.addItems(modeller)
        if onceki in modeller:
            self.model_combo.setCurrentText(onceki)
        else:
            self.aktif_model = modeller[0]
            self.model_combo.setCurrentText(self.aktif_model)
        self.model_combo.blockSignals(False)
        self.hizli_sil_btn.setEnabled(len(modeller) > 1)

    def kilitleri_ac(self, durum):
        self.giris.setEnabled(durum)
        self.gonder_btn.setEnabled(durum)
        self.model_combo.setEnabled(durum)
        self.kutuphane_btn.setEnabled(durum)
        self.hizli_sil_btn.setEnabled(durum and self.model_combo.count() > 1)

    def aktif_modeli_sil(self):
        silinecek = self.aktif_model
        if self.model_combo.count() <= 1:
            QMessageBox.warning(self, "Uyarı", "Sistemde kalan tek modeli silemezsin. Önce yeni bir model indir.")
            return

        onay = QMessageBox.question(
            self, "Aktif Modeli Sil",
            f"'{silinecek}' modelini RAM'den boşaltıp diskten kalıcı olarak silmek istiyor musun?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if onay != QMessageBox.StandardButton.Yes:
            return

        self.kilitleri_ac(False)
        self.log_yaz(f"{silinecek} durduruluyor ve diskten siliniyor...")
        QApplication.processEvents()

        subprocess.run(["ollama", "stop", silinecek], capture_output=True)
        subprocess.run(["ollama", "rm", silinecek], capture_output=True)

        self.aktif_model = ""
        self.menuyu_guncelle()
        self.gecmis = [SISTEM_TALIMATI]

        self.gecis_worker = ModelGecisWorker("", self.aktif_model)
        self.gecis_worker.log_sinyal.connect(self.log_yaz)
        self.gecis_worker.bitti_sinyal.connect(self.gecis_tamamlandi)
        self.gecis_worker.start()

    def model_degistir(self, yeni_model):
        if not yeni_model or yeni_model == self.aktif_model:
            return
        eski_model = self.aktif_model
        self.aktif_model = yeni_model
        self.gecmis = [SISTEM_TALIMATI]
        self.kilitleri_ac(False)

        self.gecis_worker = ModelGecisWorker(eski_model, yeni_model)
        self.gecis_worker.log_sinyal.connect(self.log_yaz)
        self.gecis_worker.bitti_sinyal.connect(self.gecis_tamamlandi)
        self.gecis_worker.start()

    def gecis_tamamlandi(self, yeni_model):
        self.log_yaz(f"Geçiş tamamlandı • Aktif Model: {yeni_model}")
        self.kilitleri_ac(True)
        self.giris.setFocus()
