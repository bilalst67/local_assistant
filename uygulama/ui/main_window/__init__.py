"""Ana pencere ve kullanıcı akışları."""

from PyQt6.QtWidgets import QMainWindow

from .chat import WindowChatMixin
from .display import WindowDisplayMixin
from .downloads import WindowDownloadsMixin
from .lifecycle import WindowLifecycleMixin
from .models import WindowModelsMixin
from .setup import WindowSetupMixin
from .startup import WindowStartupMixin


class AnaPencere(
    WindowSetupMixin,
    WindowDisplayMixin,
    WindowStartupMixin,
    WindowModelsMixin,
    WindowChatMixin,
    WindowDownloadsMixin,
    WindowLifecycleMixin,
    QMainWindow,
):
    pass
