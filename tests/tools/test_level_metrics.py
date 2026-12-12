"""Testes do level_metrics (G3): medição determinística e catálogo de desafios preso aos templates."""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import level_metrics as lm  # noqa: E402


class LevelMetricsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.ch = self.tmp / "challenges"
        shutil.copytree(ROOT / "data" / "challenges", self.ch)
        self.lv = self.tmp / "levels" / "temple"
        self.lv.mkdir(parents=True)
        for p in (ROOT / "levels" / "temple").glob("*.lvl.json"):
            shutil.copy(p, self.lv / p.name)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def edit(self, path, fn):
        d = json.loads(path.read_text(encoding="utf-8"))
        fn(d)
        path.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")

    def errors(self):
        return lm.check_challenges(self.tmp / "levels", self.ch)[0]

    def test_real_catalog_passes(self):
        self.assertEqual(lm.main(["challenges"]), 0)
        self.assertEqual(self.errors(), [])

    def test_measure_is_deterministic_and_known(self):
        a = lm.measure(ROOT / "levels/temple/T04.lvl.json")
        b = lm.measure(ROOT / "levels/temple/T04.lvl.json")
        self.assertEqual(a, b)
        # selo na ilha: inalcançável com a ponte baixada, alcançável com ela erguida
        self.assertIsNone(a["steps_from_entry"]["seal_santuario"]["bridges_down"])
        self.assertIsNotNone(a["steps_from_entry"]["seal_santuario"]["bridges_up"])

    def test_template_drift_is_caught(self):
        # mover a alavanca do T01 muda a distância medida -> catálogo diverge
        self.edit(self.lv / "T01.lvl.json", lambda d: [e.update(y=e["y"] + 3) for e in d["entities"] if e["id"] == "lever_vestibulo"])
        self.assertTrue(any("divergente" in e for e in self.errors()))

    def test_rooms_must_be_reciprocal(self):
        self.edit(self.ch / "block_plate.json", lambda d: d.update(rooms=[]))
        self.assertTrue(any("não a declara" in e for e in self.errors()))

    def test_unknown_challenge_in_level(self):
        self.edit(self.lv / "T05.lvl.json", lambda d: d.update(challenges=["inexistente"]))
        self.assertTrue(any("fora do catálogo" in e for e in self.errors()))

    def test_future_room_only_when_planned(self):
        self.edit(self.ch / "root_gate.json", lambda d: d.update(status="TEMPLATE_VALIDADO"))
        self.assertTrue(any("só PLANEJADO" in e for e in self.errors()))

    def test_usage_error(self):
        self.assertEqual(lm.main(["challenges", "--levels", str(self.tmp / "nada")]), 2)


if __name__ == "__main__":
    unittest.main()
