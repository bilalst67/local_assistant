"""İndirme iptal onayı davranışı."""

class TerminalConfirmationMixin:
    def onay_alanini_goster(self):
        self.iptal_btn.setEnabled(False)
        self.onay_kutusu.setVisible(True)

    def hayir_tiklandi(self):
        self.onay_kutusu.setVisible(False)
        self.iptal_btn.setEnabled(True)

    def evet_tiklandi(self):
        self.onay_kutusu.setVisible(False)
        self.iptal_btn.setVisible(False)
        self.iptal_onaylandi_sinyal.emit()

    def islem_kapandi_ui(self):
        self.onay_kutusu.setVisible(False)
        self.iptal_btn.setVisible(False)
