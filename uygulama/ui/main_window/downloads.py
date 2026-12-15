"""Model kütüphanesi ve indirme akışı."""

from PyQt6.QtWidgets import QDialog, QHBoxLayout

from ...backend.workers import IndirmeWorker, ModelGecisWorker
from ..dialogs import KutuphaneDialog
from ..widgets import TerminalBalonu


class WindowDownloadsMixin:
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
