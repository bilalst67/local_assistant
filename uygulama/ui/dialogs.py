"""Model kataloğu ve model yönetimi diyalogları."""

import subprocess

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QComboBox, QDialog, QHBoxLayout, QHeaderView, QLabel, QLineEdit, QMessageBox, QPushButton, QTableWidget, QTableWidgetItem, QTextEdit, QVBoxLayout

from ..backend.workers import EtiketGetirWorker, OnlineKatalogWorker

class KutuphaneDialog(QDialog):
    def __init__(self, parent, aktif_model, menu_guncelle_cb):
        super().__init__(parent)
        self.aktif_model = aktif_model
        self.menu_guncelle_cb = menu_guncelle_cb
        self.tum_modeller = []
        self.secili_model_verisi = None
        self.indirilecek_hedef = None

        self.setWindowTitle("Model Yönetimi (İndir / Sil)")
        self.resize(720, 600)

        duzen = QVBoxLayout(self)
        duzen.setSpacing(10)

        self.arama_input = QLineEdit()
        self.arama_input.setPlaceholderText("Model ara veya özel etiket yaz (örn: qwen2.5-coder:3b, qwen3:1.7b)...")
        self.arama_input.setStyleSheet("padding: 8px; font-size: 13px;")
        self.arama_input.textChanged.connect(self.tabloyu_filtrele)
        duzen.addWidget(self.arama_input)

        self.durum_lbl = QLabel("Modeller yükleniyor, lütfen bekleyin...")
        self.durum_lbl.setStyleSheet("font-weight: bold;")
        duzen.addWidget(self.durum_lbl)

        self.tablo = QTableWidget(0, 3)
        self.tablo.setHorizontalHeaderLabels(["Model Adı", "Boyut", "Durum"])
        self.tablo.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.tablo.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tablo.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.tablo.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tablo.itemSelectionChanged.connect(self.satir_secildi)
        duzen.addWidget(self.tablo)

        detay_baslik = QLabel("Seçili Model Açıklaması:")
        detay_baslik.setStyleSheet("font-weight: bold; margin-top: 2px;")
        duzen.addWidget(detay_baslik)

        self.aciklama_kutusu = QTextEdit()
        self.aciklama_kutusu.setReadOnly(True)
        self.aciklama_kutusu.setMaximumHeight(85)
        self.aciklama_kutusu.setPlaceholderText("Açıklamasını tam okumak ve indirmek/silmek için yukarıdaki listeden bir modele tıklayın...")
        self.aciklama_kutusu.setStyleSheet("font-size: 13px; padding: 6px;")
        duzen.addWidget(self.aciklama_kutusu)

        # --- SÜRÜM / BOYUT ETİKETİ SEÇİCİ ---
        etiket_bar = QHBoxLayout()
        etiket_lbl = QLabel("Sürüm / Boyut Seç:")
        etiket_lbl.setStyleSheet("font-weight: bold;")
        etiket_bar.addWidget(etiket_lbl)

        self.etiket_combo = QComboBox()
        self.etiket_combo.setMinimumWidth(260)
        self.etiket_combo.setStyleSheet("padding: 6px 10px; font-weight: bold;")
        self.etiket_combo.setEnabled(False)
        self.etiket_combo.currentTextChanged.connect(self.etiket_degisti)
        etiket_bar.addWidget(self.etiket_combo)
        etiket_bar.addStretch()
        duzen.addLayout(etiket_bar)

        btn_duzen = QHBoxLayout()
        self.indir_btn = QPushButton("Seçili Modeli İndir")
        self.indir_btn.setStyleSheet("padding: 8px 16px; font-weight: bold;")
        self.indir_btn.setEnabled(False)
        self.indir_btn.clicked.connect(self.indirmeyi_sec_ve_kapat)
        btn_duzen.addWidget(self.indir_btn)

        btn_duzen.addStretch()

        self.sil_btn = QPushButton("Seçili Modeli Sil")
        self.sil_btn.setStyleSheet("padding: 8px 16px; background-color: #dc2626; color: white; font-weight: bold;")
        self.sil_btn.setEnabled(False)
        self.sil_btn.clicked.connect(self.model_sil)
        btn_duzen.addWidget(self.sil_btn)

        duzen.addLayout(btn_duzen)
        self.listeyi_yenile()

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
