"""Model seçimi ve etiket varyantlarının yönetimi."""

from PyQt6.QtCore import Qt
from ...backend.workers import EtiketGetirWorker


class ModelDialogSelectionMixin:
    def satir_secildi(self):
        secili = self.tablo.selectedItems()
        if not secili:
            return
        veri = secili[0].data(Qt.ItemDataRole.UserRole)
        self.secili_model_verisi = veri

        self.aciklama_kutusu.setHtml(
            f"<b>Model:</b> {veri['ad']} &nbsp;|&nbsp; <b>Boyut:</b> {veri['boyut']} &nbsp;|&nbsp; <b>Durum:</b> {veri['durum']}<br><br>"
            f"{veri['aciklama']}"
        )

        self.etiket_combo.blockSignals(True)
        self.etiket_combo.clear()
        self.etiket_combo.addItem(veri["ad"])
        self.etiket_combo.setEnabled(False)
        self.etiket_combo.blockSignals(False)

        if veri["durum"] == "Yüklü":
            self.indir_btn.setText("Zaten Yüklü (Güncelle)")
            self.indir_btn.setEnabled(True)
            self.sil_btn.setEnabled(True)
            self.sil_btn.setText(f"{veri['ad']} Sil")
        else:
            self.indir_btn.setText(f"{veri['ad']} İndir")
            self.indir_btn.setEnabled(True)
            self.sil_btn.setEnabled(False)
            self.sil_btn.setText("Seçili Modeli Sil")

        # Arka planda bu modelin :3b, :7b gibi diğer boyutlarını çek
        self.etiket_worker = EtiketGetirWorker(veri["ad"])
        self.etiket_worker.etiketler_sinyal.connect(self.etiketler_geldi)
        self.etiket_worker.start()

    def etiketler_geldi(self, kaynak_ad, etiketler):
        if not self.secili_model_verisi or self.secili_model_verisi["ad"] != kaynak_ad:
            return
        self.etiket_combo.blockSignals(True)
        self.etiket_combo.clear()
        self.etiket_combo.addItems(etiketler)
        self.etiket_combo.setEnabled(True)
        self.etiket_combo.blockSignals(False)
        self.etiket_degisti(self.etiket_combo.currentText())

    def etiket_degisti(self, secilen_etiket):
        if not secilen_etiket:
            return
        yuklu_mu = any(m["ad"] == secilen_etiket and m["durum"] == "Yüklü" for m in self.tum_modeller)
        if yuklu_mu:
            self.indir_btn.setText(f"{secilen_etiket} Güncelle")
        else:
            self.indir_btn.setText(f"{secilen_etiket} İndir")
