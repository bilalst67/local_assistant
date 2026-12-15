"""Model katalog verisini yükleme, sıralama ve filtreleme."""

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QTableWidgetItem

from ...backend.workers import OnlineKatalogWorker


class ModelDialogCatalogMixin:
    def listeyi_yenile(self):
        self.katalog_worker = OnlineKatalogWorker()
        self.katalog_worker.liste_hazir_sinyal.connect(self.liste_geldi)
        self.katalog_worker.start()

    def liste_geldi(self, liste):
        yukluler = [m for m in liste if m["durum"] == "Yüklü"]
        digerleri = [m for m in liste if m["durum"] != "Yüklü"]
        self.tum_modeller = yukluler + digerleri

        self.durum_lbl.setText(f"{len(yukluler)} yüklü model en üstte listelendi (Toplam {len(self.tum_modeller)} model).")
        self.tabloyu_filtrele()

    def tabloyu_filtrele(self):
        filtre = self.arama_input.text().strip().lower()
        self.tablo.setRowCount(0)
        self.secili_model_verisi = None
        self.aciklama_kutusu.clear()
        self.etiket_combo.clear()
        self.etiket_combo.setEnabled(False)
        self.indir_btn.setEnabled(False)
        self.sil_btn.setEnabled(False)

        for m in self.tum_modeller:
            if filtre in m["ad"].lower() or filtre in m["aciklama"].lower():
                satir = self.tablo.rowCount()
                self.tablo.insertRow(satir)
                self.tablo.setItem(satir, 0, QTableWidgetItem(m["ad"]))
                self.tablo.setItem(satir, 1, QTableWidgetItem(m["boyut"]))
                self.tablo.setItem(satir, 2, QTableWidgetItem(m["durum"]))
                self.tablo.item(satir, 0).setData(Qt.ItemDataRole.UserRole, m)

        if filtre and self.tablo.rowCount() == 0:
            self.aciklama_kutusu.setPlainText(f"'{self.arama_input.text().strip()}' özel model etiketi olarak doğrudan Ollama sunucusundan indirilebilir.")
            self.indir_btn.setText(f"'{self.arama_input.text().strip()}' İndir")
            self.indir_btn.setEnabled(True)
        else:
            self.indir_btn.setText("Seçili Modeli İndir")
