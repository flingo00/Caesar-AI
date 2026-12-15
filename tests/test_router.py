import unittest
from unittest.mock import patch
from caesar.config import Config
from caesar.router import Router
from caesar.providers import ProviderError

class RouterTests(unittest.TestCase):
    def test_local_mode(self):
        router = Router(Config(mode="local"))
        with patch.object(router.local, "chat", return_value="local") as call:
            self.assertEqual(router.chat([]), "local")
            call.assert_called_once()

    def test_auto_fallback(self):
        router = Router(Config(mode="auto", cloud_api_key="test-key"))
        with patch.object(router.local, "chat", side_effect=ProviderError("offline")), patch.object(router.cloud, "chat", return_value="cloud"):
            self.assertEqual(router.chat([]), "cloud")

if __name__ == "__main__":
    unittest.main()
