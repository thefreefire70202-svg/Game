import tempfile, unittest
from pathlib import Path
from engine.store import Store
from engine.simulation import simulate
from engine.orchestrator import Orchestrator
import asyncio

class EngineTests(unittest.TestCase):
    def test_simulation_is_reproducible(self):
        self.assertEqual(simulate(4, 2, seed=7), simulate(4, 2, seed=7))
    def test_simulation_limits(self):
        with self.assertRaises(ValueError): simulate(0, 1)
    def test_store_does_not_require_credentials(self):
        with tempfile.TemporaryDirectory() as d:
            s = Store(Path(d) / "test.db")
            s.add_account("test profile")
            self.assertEqual(s.accounts()[0]["label"], "test profile")
    def test_orchestration(self):
        out = asyncio.run(Orchestrator(2).run_many(5))
        self.assertEqual(len(out), 5)
        self.assertTrue(all(x["state"] == "completed" for x in out))

if __name__ == "__main__":
    unittest.main()
