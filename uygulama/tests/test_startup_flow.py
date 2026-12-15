"""Uygulama modülleri ve başlangıç işçisi için entegrasyon kontrolleri."""

import importlib
import pkgutil
import unittest
from contextlib import ExitStack
from unittest.mock import patch

import uygulama
from uygulama.backend.workers.startup import BaslatWorker


class StartupFlowTests(unittest.TestCase):
    def test_application_modules_and_legacy_launcher_import(self):
        importlib.import_module("ollama_asistan")
        for module in pkgutil.walk_packages(uygulama.__path__, "uygulama."):
            importlib.import_module(module.name)

    def test_startup_worker_emits_ready_models(self):
        ready_models = []
        worker = BaslatWorker("test-password")
        worker.hazir_sinyal.connect(ready_models.append)

        with ExitStack() as stack:
            run = stack.enter_context(
                patch("uygulama.backend.workers.startup.subprocess.run")
            )
            stack.enter_context(
                patch("uygulama.backend.workers.startup.urllib.request.urlopen")
            )
            stack.enter_context(
                patch(
                    "uygulama.backend.workers.startup.yuklu_modelleri_getir",
                    return_value=[{"ad": "demo:latest", "boyut": "1 GB"}],
                )
            )
            stack.enter_context(
                patch("uygulama.backend.workers.startup.ollama.generate")
            )
            run.return_value.returncode = 0
            run.return_value.stderr = ""
            worker.run()

        self.assertIn("systemctl start ollama", run.call_args[0][0])
        self.assertEqual(ready_models, [["demo:latest"]])
