"""İndirme terminali ilerleme ve çıktı güncellemeleri."""

from PyQt6.QtGui import QTextCursor

class TerminalUpdatesMixin:
    def guncelle(self, baslik, renk, yuzde, satir, ayni_satir):
        self.baslik_lbl.setText(baslik)
        self.baslik_lbl.setStyleSheet(f"color: {renk}; font-weight: bold; font-size: 13px; border: none;")
        if yuzde >= 0:
            self.bar.setValue(yuzde)
            self.yuzde_lbl.setText(f"%{yuzde}")

        imlec = self.term.textCursor()
        imlec.movePosition(QTextCursor.MoveOperation.End)
        if ayni_satir:
            imlec.movePosition(QTextCursor.MoveOperation.StartOfBlock, QTextCursor.MoveMode.KeepAnchor)
            imlec.removeSelectedText()
            imlec.insertText(satir)
        else:
            if self.term.toPlainText():
                imlec.insertText("\n" + satir)
            else:
                imlec.insertText(satir)
        self.term.setTextCursor(imlec)
        self.term.ensureCursorVisible()

    def temayi_guncelle(self):
        pass
