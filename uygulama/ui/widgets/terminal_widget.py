"""Sohbet akışındaki indirme terminal kartı."""

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QFrame

from .terminal_confirmation import TerminalConfirmationMixin
from .terminal_setup import TerminalSetupMixin
from .terminal_updates import TerminalUpdatesMixin


class TerminalBalonu(TerminalSetupMixin, TerminalConfirmationMixin, TerminalUpdatesMixin, QFrame):
    iptal_onaylandi_sinyal = pyqtSignal()
