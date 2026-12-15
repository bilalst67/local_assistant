"""Sistem temasını algılama ve renk paleti."""

from PyQt6.QtGui import QPalette
from PyQt6.QtWidgets import QApplication

def sistem_koyu_mu():
    palet = QApplication.palette()
    return palet.color(QPalette.ColorRole.Window).lightness() < 128

def tema_renkleri_getir():
    if sistem_koyu_mu():
        return {
            "alan_bg": "#14161a",
            "alan_border": "#2a2e37",
            "sistem_bg": "#22262e",
            "sistem_fg": "#9ca3af",
            "user_bg": "#2563eb",
            "user_fg": "#ffffff",
            "user_sub": "#bfdbfe",
            "bot_bg": "#1e222a",
            "bot_border": "#303642",
            "bot_fg": "#e5e7eb",
            "bot_sub": "#34d399",
            "kod_bg": "#0f1115",
            "kod_border": "#2d333f",
            "kod_fg": "#e2e8f0",
            "inline_bg": "#2c323d",
            "inline_fg": "#fca5a5",
            "think_bg": "#181b22",
            "think_border": "#6366f1",
            "think_fg": "#9ca3af"
        }
    else:
        return {
            "alan_bg": "#f1f5f9",
            "alan_border": "#cbd5e1",
            "sistem_bg": "#e2e8f0",
            "sistem_fg": "#475569",
            "user_bg": "#2563eb",
            "user_fg": "#ffffff",
            "user_sub": "#dbeafe",
            "bot_bg": "#ffffff",
            "bot_border": "#cbd5e1",
            "bot_fg": "#1e293b",
            "bot_sub": "#059669",
            "kod_bg": "#f8fafc",
            "kod_border": "#cbd5e1",
            "kod_fg": "#0f172a",
            "inline_bg": "#e2e8f0",
            "inline_fg": "#be123c",
            "think_bg": "#f8fafc",
            "think_border": "#6366f1",
            "think_fg": "#64748b"
        }
