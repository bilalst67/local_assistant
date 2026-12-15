"""Model kataloğu penceresi."""

from PyQt6.QtWidgets import QComboBox, QDialog, QHBoxLayout, QHeaderView, QLabel, QLineEdit, QPushButton, QTableWidget, QTextEdit, QVBoxLayout

from .actions import ModelDialogActionsMixin
from .catalog import ModelDialogCatalogMixin
from .selection import ModelDialogSelectionMixin


class KutuphaneDialog(ModelDialogCatalogMixin, ModelDialogSelectionMixin, ModelDialogActionsMixin, QDialog):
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
