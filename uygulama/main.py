"""Yerel Asistan uygulamasının çalıştırılabilir giriş noktası."""

import sys
from pathlib import Path

from PyQt6.QtWidgets import QApplication

if __package__:
    from .ui.main_window import AnaPencere
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from uygulama.ui.main_window import AnaPencere


def main() -> int:
    app = QApplication(sys.argv)
    pencere = AnaPencere()
    pencere.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
