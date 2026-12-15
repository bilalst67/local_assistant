"""Yerel Asistan ana penceresi ve kullanıcı akışları."""

import re
import shutil
import subprocess

from PyQt6.QtCore import QEvent, QTimer, Qt
from PyQt6.QtWidgets import QApplication, QComboBox, QDialog, QHBoxLayout, QLabel, QLineEdit, QMainWindow, QMessageBox, QPushButton, QScrollArea, QVBoxLayout, QWidget, QInputDialog

from ..backend.workers import BaslatWorker, IndirmeWorker, ModelGecisWorker, OllamaKurulumWorker, SohbetWorker
from ..config import SISTEM_TALIMATI, SIFRE
from ..services.ollama_service import yuklu_modelleri_getir
from .dialogs import KutuphaneDialog
from .widgets import MesajBalonu, TerminalBalonu, sistem_koyu_mu, tema_renkleri_getir

class AnaPencere(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Ollama Yerel Asistan")
        self.resize(880, 680)
        self.aktif_model = ""
        self.onceki_aktif_model = ""
        self.gecmis = [SISTEM_TALIMATI]
        self.balonlar = []
        self.aktif_bot_balonu = None
        self.aktif_terminal_karti = None
        self.kullanici_sifresi = SIFRE

        merkez = QWidget()
        self.setCentralWidget(merkez)
        ana_duzen = QVBoxLayout(merkez)
        ana_duzen.setContentsMargins(14, 14, 14, 14)
        ana_duzen.setSpacing(10)

        ust_bar = QHBoxLayout()
        model_lbl = QLabel("Aktif Model:")
        model_lbl.setStyleSheet("font-weight: bold;")
        ust_bar.addWidget(model_lbl)

        self.model_combo = QComboBox()
        self.model_combo.setMinimumWidth(200)
        self.model_combo.setStyleSheet("padding: 5px 10px; font-weight: bold;")
        self.model_combo.setEnabled(False)
        self.model_combo.currentTextChanged.connect(self.model_degistir)
        ust_bar.addWidget(self.model_combo)

        self.hizli_sil_btn = QPushButton("Aktif Modeli Sil")
        self.hizli_sil_btn.setStyleSheet("padding: 5px 10px; color: #dc2626;")
        self.hizli_sil_btn.setEnabled(False)
        self.hizli_sil_btn.clicked.connect(self.aktif_modeli_sil)
        ust_bar.addWidget(self.hizli_sil_btn)

        ust_bar.addStretch()

        self.temizle_btn = QPushButton("Sohbeti Temizle")
        self.temizle_btn.setStyleSheet("padding: 6px 12px;")
        self.temizle_btn.clicked.connect(self.sohbeti_temizle)
        ust_bar.addWidget(self.temizle_btn)

        self.kutuphane_btn = QPushButton("+ Model İndir / Yönet")
        self.kutuphane_btn.setStyleSheet("padding: 6px 14px; font-weight: bold;")
        self.kutuphane_btn.setEnabled(False)
        self.kutuphane_btn.clicked.connect(self.kutuphane_ac)
        ust_bar.addWidget(self.kutuphane_btn)

        ana_duzen.addLayout(ust_bar)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self.sohbet_konteyner = QWidget()
        self.sohbet_duzen = QVBoxLayout(self.sohbet_konteyner)
        self.sohbet_duzen.setContentsMargins(16, 16, 16, 16)
        self.sohbet_duzen.setSpacing(12)
        self.sohbet_duzen.addStretch()

        self.scroll.setWidget(self.sohbet_konteyner)
        ana_duzen.addWidget(self.scroll)

        alt_bar = QHBoxLayout()
        self.giris = QLineEdit()
        self.giris.setPlaceholderText("Mesajını yaz ve Enter'a bas...")
        self.giris.setStyleSheet("padding: 10px 14px; font-size: 14px; border-radius: 8px;")
        self.giris.setEnabled(False)
        self.giris.returnPressed.connect(self.mesaj_gonder)
        alt_bar.addWidget(self.giris)

        self.gonder_btn = QPushButton("Gönder")
        self.gonder_btn.setStyleSheet(
            "QPushButton { padding: 10px 22px; font-size: 14px; font-weight: bold; "
            "border-radius: 8px; background-color: #2563eb; color: white; }"
            "QPushButton:disabled { background-color: #64748b; color: #cbd5e1; }"
        )
        self.gonder_btn.setEnabled(False)
        self.gonder_btn.clicked.connect(self.mesaj_gonder)
        alt_bar.addWidget(self.gonder_btn)

        ana_duzen.addLayout(alt_bar)

        self.temayi_uygula()
        self.baslangic_kontrolu()

    def changeEvent(self, event):
        if event.type() in (QEvent.Type.ApplicationPaletteChange, QEvent.Type.PaletteChange):
            self.temayi_uygula()
        super().changeEvent(event)

    def temayi_uygula(self):
        t = tema_renkleri_getir()
        self.scroll.setStyleSheet(
            f"QScrollArea {{ background-color: {t['alan_bg']}; border: 1px solid {t['alan_border']}; border-radius: 10px; }}"
        )
        self.sohbet_konteyner.setStyleSheet(f"background-color: {t['alan_bg']};")
        for balon in self.balonlar:
            balon.temayi_guncelle()

    def en_alta_kaydir(self):
        QTimer.singleShot(20, lambda: self.scroll.verticalScrollBar().setValue(
            self.scroll.verticalScrollBar().maximum()
        ))

    def balon_ekle(self, tur, baslik, metin, bekleme=False):
        balon = MesajBalonu(tur, baslik, metin)
        if bekleme:
            balon.icerik_guncelle("", bekleme=True)

        satir = QHBoxLayout()
        satir.setContentsMargins(0, 0, 0, 0)

        if tur == "log":
            satir.addStretch()
            satir.addWidget(balon)
            satir.addStretch()
        elif tur == "user":
            balon.setMaximumWidth(560)
            satir.addStretch()
            satir.addWidget(balon)
        elif tur == "bot":
            balon.setMaximumWidth(640)
            satir.addWidget(balon)
            satir.addStretch()

        self.sohbet_duzen.insertLayout(self.sohbet_duzen.count() - 1, satir)
        self.balonlar.append(balon)
        self.en_alta_kaydir()
        return balon

    def log_yaz(self, metin):
        self.balon_ekle("log", "", metin)

    def baslangic_kontrolu(self):
        if not self.kullanici_sifresi:
            sifre, ok = QInputDialog.getText(
                self, "Yönetici Parolası",
                "Ollama servisini yönetmek için sistem parolanızı girin:",
                QLineEdit.EchoMode.Password
            )
            if ok and sifre:
                self.kullanici_sifresi = sifre
            else:
                self.log_yaz("Parola girilmediği için servis başlatılamadı.")
                return

        if not shutil.which("ollama"):
            cevap = QMessageBox.question(
                self, "Ollama Bulunamadı",
                "Sisteminizde Ollama kurulu değil. Şimdi otomatik olarak indirip kurmamı ister misiniz?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if cevap == QMessageBox.StandardButton.Yes:
                self.kurulum_worker = OllamaKurulumWorker(self.kullanici_sifresi)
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
        self.baslat_worker = BaslatWorker(self.kullanici_sifresi)
        self.baslat_worker.log_sinyal.connect(self.log_yaz)
        self.baslat_worker.hazir_sinyal.connect(self.sistem_hazir)
        self.baslat_worker.start()

    def sistem_hazir(self, modeller):
        self.menuyu_guncelle(modeller)
        tema_adi = "Koyu Tema" if sistem_koyu_mu() else "Açık Tema"
        self.log_yaz(f"Hazır • Aktif Model: {self.aktif_model} • Sistem Teması: {tema_adi}")
        self.kilitleri_ac(True)
        self.giris.setFocus()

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

    def sohbeti_temizle(self):
        self.gecmis = [SISTEM_TALIMATI]
        while self.sohbet_duzen.count() > 1:
            oge = self.sohbet_duzen.takeAt(0)
            if oge.layout():
                while oge.layout().count():
                    alt = oge.layout().takeAt(0)
                    if alt.widget():
                        alt.widget().deleteLater()
        self.balonlar.clear()
        self.log_yaz(f"Sohbet temizlendi • Aktif Model: {self.aktif_model}")

    def mesaj_gonder(self):
        soru = self.giris.text().strip()
        if not soru or not self.giris.isEnabled():
            return

        self.giris.clear()
        self.kilitleri_ac(False)

        self.balon_ekle("user", "Sen", soru)
        self.aktif_bot_balonu = self.balon_ekle("bot", f"AI • {self.aktif_model}", "", bekleme=True)

        self.gecmis.append({'role': 'user', 'content': soru})
        self.sohbet_worker = SohbetWorker(self.aktif_model, self.gecmis)
        self.sohbet_worker.parca_sinyal.connect(self.canli_yanit_guncelle)
        self.sohbet_worker.bitti_sinyal.connect(self.yanit_bitti)
        self.sohbet_worker.hata_sinyal.connect(self.yanit_hatasi)
        self.sohbet_worker.start()

    def canli_yanit_guncelle(self, birikmis_metin):
        if self.aktif_bot_balonu:
            self.aktif_bot_balonu.icerik_guncelle(birikmis_metin, bekleme=False)
            self.en_alta_kaydir()

    def yanit_bitti(self, tam_cevap):
        if self.aktif_bot_balonu:
            self.aktif_bot_balonu.icerik_guncelle(tam_cevap, bekleme=False)
            self.aktif_bot_balonu = None
        temiz_gecmis_metni = re.sub(r'<think>.*?</think>\n?', '', tam_cevap, flags=re.DOTALL).strip()
        self.gecmis.append({'role': 'assistant', 'content': temiz_gecmis_metni})
        self.kilitleri_ac(True)
        self.giris.setFocus()
        self.en_alta_kaydir()

    def yanit_hatasi(self, hata):
        self.log_yaz(f"Bağlantı hatası: {hata}")
        self.kilitleri_ac(True)

    # --- KÜTÜPHANE AÇILIŞI VE SOHBET İÇİ İNDİRME / İPTAL ---
    def kutuphane_ac(self):
        dlg = KutuphaneDialog(self, self.aktif_model, self.menuyu_guncelle)
        if dlg.exec() == QDialog.DialogCode.Accepted and dlg.indirilecek_hedef:
            self.sohbette_model_indir(dlg.indirilecek_hedef)

    def sohbette_model_indir(self, model_adi):
        self.kilitleri_ac(False)
        self.onceki_aktif_model = self.aktif_model

        terminal_karti = TerminalBalonu(model_adi)
        terminal_karti.setMaximumWidth(660)
        self.aktif_terminal_karti = terminal_karti

        satir = QHBoxLayout()
        satir.setContentsMargins(0, 0, 0, 0)
        satir.addStretch()
        satir.addWidget(terminal_karti)
        satir.addStretch()

        self.sohbet_duzen.insertLayout(self.sohbet_duzen.count() - 1, satir)
        self.balonlar.append(terminal_karti)
        self.en_alta_kaydir()

        self.indirme_worker = IndirmeWorker(model_adi, self.onceki_aktif_model, self.kullanici_sifresi)
        terminal_karti.iptal_onaylandi_sinyal.connect(self.indirme_worker.iptal_et)
        self.indirme_worker.ilerleme_sinyal.connect(
            lambda b, r, y, s, a: (terminal_karti.guncelle(b, r, y, s, a), self.en_alta_kaydir())
        )
        self.indirme_worker.bitti_sinyal.connect(self.sohbet_indirme_bitti)
        self.indirme_worker.start()

    def sohbet_indirme_bitti(self, model_adi, basarili, iptal_edildi):
        if self.aktif_terminal_karti:
            self.aktif_terminal_karti.islem_kapandi_ui()
            self.aktif_terminal_karti = None

        self.menuyu_guncelle()

        if basarili:
            self.kilitleri_ac(True)
            yukluler = [self.model_combo.itemText(i) for i in range(self.model_combo.count())]
            eslesen = next((m for m in yukluler if m == model_adi or m.startswith(model_adi + ":")), None)
            if eslesen:
                self.aktif_model = ""
                self.model_combo.setCurrentText(eslesen)
            else:
                self.giris.setFocus()
        else:
            if self.onceki_aktif_model:
                self.gecis_worker = ModelGecisWorker("", self.onceki_aktif_model)
                self.gecis_worker.log_sinyal.connect(self.log_yaz)
                self.gecis_worker.bitti_sinyal.connect(self.gecis_tamamlandi)
                self.gecis_worker.start()
            else:
                self.kilitleri_ac(True)
                self.giris.setFocus()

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
