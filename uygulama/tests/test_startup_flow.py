"""Uygulama modülleri ve başlangıç işçisi için entegrasyon kontrolleri."""

import importlib
import pkgutil
import unittest
from contextlib import ExitStack
from unittest.mock import MagicMock, patch
from urllib.error import URLError

import uygulama
from uygulama.backend.workers.installation import OllamaKurulumWorker
from uygulama.backend.workers.startup import BaslatWorker


class StartupFlowTests(unittest.TestCase):
    def test_application_modules_and_legacy_launcher_import(self):
        importlib.import_module("ollama_asistan")
        for module in pkgutil.walk_packages(uygulama.__path__, "uygulama."):
            importlib.import_module(module.name)

    def test_startup_worker_skips_privileged_command_when_api_is_ready(self):
        ready_models = []
        worker = BaslatWorker()
        worker.hazir_sinyal.connect(ready_models.append)

        with ExitStack() as stack:
            run = stack.enter_context(
                patch("uygulama.backend.workers.startup.subprocess.run")
            )
            urlopen = stack.enter_context(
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
            urlopen.return_value.__enter__.return_value = object()
            worker.run()

        run.assert_not_called()
        self.assertEqual(ready_models, [["demo:latest"]])

    def test_startup_worker_uses_pkexec_after_user_approval(self):
        worker = BaslatWorker()
        worker.servis_baslatma_onayi_gerekli_sinyal.connect(
            lambda: worker.servis_baslatma_onayi_ver(True)
        )

        with ExitStack() as stack:
            run = stack.enter_context(
                patch("uygulama.backend.workers.startup.subprocess.run")
            )
            urlopen = stack.enter_context(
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
            urlopen.side_effect = [URLError("offline"), MagicMock()]
            run.return_value.returncode = 0
            run.return_value.stderr = ""
            worker.run()

        self.assertEqual(
            run.call_args.args[0], ["pkexec", "systemctl", "start", "ollama"]
        )
        self.assertNotIn("shell", run.call_args.kwargs)

    def test_installation_worker_uses_argument_list_without_password(self):
        worker = OllamaKurulumWorker()

        with patch("uygulama.backend.workers.installation.shutil.which",
                   side_effect=lambda command: "/usr/bin/" + command), \
             patch("uygulama.backend.workers.installation.subprocess.run") as run:
            run.return_value.returncode = 0
            run.return_value.stderr = ""
            worker.run()

        self.assertEqual(
            run.call_args.args[0],
            ["pkexec", "pacman", "-S", "--noconfirm", "ollama"]
        )
        self.assertNotIn("shell", run.call_args.kwargs)
