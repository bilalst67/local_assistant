"""Yönetici yetkisi gerektiren işçi akışlarının kontrolleri."""

import unittest
from unittest.mock import patch
from urllib.error import URLError

from uygulama.backend.workers.shutdown import OllamaKapatWorker
from uygulama.backend.workers.startup import BaslatWorker
from uygulama.services.ollama_service import yarim_kalan_dosyalari_temizle


class PrivilegedWorkerTests(unittest.TestCase):
    def test_declined_service_start_does_not_run_command(self):
        worker = BaslatWorker()
        worker.servis_baslatma_onayi_gerekli_sinyal.connect(
            lambda: worker.servis_baslatma_onayi_ver(False)
        )

        with patch(
            "uygulama.backend.workers.startup.urllib.request.urlopen",
            side_effect=URLError("offline")
        ), patch("uygulama.backend.workers.startup.subprocess.run") as run:
            worker.run()

        run.assert_not_called()
        self.assertFalse(hasattr(worker, "sifre"))

    def test_shutdown_worker_uses_argument_lists(self):
        worker = OllamaKapatWorker("demo:latest", True)

        with patch("uygulama.backend.workers.shutdown.subprocess.run") as run:
            run.return_value.returncode = 0
            run.return_value.stderr = ""
            worker.run()

        self.assertEqual(
            [call.args[0] for call in run.call_args_list],
            [
                ["ollama", "stop", "demo:latest"],
                ["pkexec", "systemctl", "stop", "ollama"]
            ]
        )
        self.assertTrue(all("shell" not in call.kwargs for call in run.call_args_list))
        self.assertEqual(worker.hata, "")

    def test_cleanup_reports_missing_pkexec_instead_of_succeeding_silently(self):
        with patch("uygulama.services.ollama_service.os.path.isdir", return_value=True), \
             patch("uygulama.services.ollama_service.glob.glob",
                   return_value=["/tmp/model-partial"]), \
             patch("uygulama.services.ollama_service.os.remove",
                   side_effect=PermissionError), \
             patch("uygulama.services.ollama_service.subprocess.run",
                   side_effect=FileNotFoundError("pkexec")):
            with self.assertRaisesRegex(RuntimeError, "temizliği başlatılamadı"):
                yarim_kalan_dosyalari_temizle("demo:latest")
