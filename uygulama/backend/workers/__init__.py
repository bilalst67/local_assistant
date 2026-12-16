"""Arka plan işçileri."""

from .installation import OllamaKurulumWorker
from .startup import BaslatWorker
from .catalog import OnlineKatalogWorker
from .tags import EtiketGetirWorker
from .model_switch import ModelGecisWorker
from .chat import SohbetWorker
from .download import IndirmeWorker
from .shutdown import OllamaKapatWorker

__all__ = [
    "OllamaKurulumWorker",
    "BaslatWorker",
    "OnlineKatalogWorker",
    "EtiketGetirWorker",
    "ModelGecisWorker",
    "SohbetWorker",
    "IndirmeWorker",
    "OllamaKapatWorker",
]
