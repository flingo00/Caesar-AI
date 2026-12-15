import tempfile
import unittest
from pathlib import Path
from caesar.memory import Memory

class MemoryTests(unittest.TestCase):
    def test_persists_messages(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "history.json"
            Memory(path).append("user", "hello")
            self.assertEqual(Memory(path).messages(), [{"role": "user", "content": "hello"}])

if __name__ == "__main__":
    unittest.main()
