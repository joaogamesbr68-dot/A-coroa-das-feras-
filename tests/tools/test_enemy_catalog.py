"""Testes do enemy_catalog (G3): o catálogo real passa e cada regra reprova um negativo plantado."""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import enemy_catalog as ec  # noqa: E402

ENEMIES = ROOT / "data" / "enemies"
LEVELS = ROOT / "levels"
RULES = ROOT / "data" / "encounter_rules.json"
PARAMS = ROOT / "data" / "controller_params.json"


class EnemyCatalogTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.en = self.tmp / "enemies"
        shutil.copytree(ENEMIES, self.en)
        self.lv = self.tmp / "levels"
        (self.lv / "temple").mkdir(parents=True)
        for p in (LEVELS / "temple").glob("*.lvl.json"):
            shutil.copy(p, self.lv / "temple" / p.name)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def edit(self, path, fn):
        d = json.loads(path.read_text(encoding="utf-8"))
        fn(d)
        path.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")

    def run_lint(self):
        return ec.lint(self.en, self.lv, RULES, PARAMS)

    def assertFails(self, fragment):
        errors, _, _ = self.run_lint()
        self.assertTrue(any(fragment in e for e in errors), f"esperava '{fragment}' em {errors}")

    def test_real_catalog_passes(self):
        self.assertEqual(ec.main(["lint"]), 0)
        errors, _, report = ec.lint(ENEMIES, LEVELS, RULES, PARAMS)
        self.assertEqual(errors, [])
        self.assertEqual(set(report["enemies"]), {"boar", "sprout", "moth", "stone_guardian", "boar_core", "cerva"})

    def test_usage_error_exit_2(self):
        self.assertEqual(ec.main(["lint", "--enemies", str(self.tmp / "nada")]), 2)

    def test_short_telegraph_fails(self):
        self.edit(self.en / "boar.json", lambda d: d["attacks"][0].update(telegraph_frames=10))
        self.assertFails("fora da faixa")

    def test_unavoidable_stomp_fails(self):
        def f(d):
            for a in d["attacks"]:
                if a["id"] == "stomp":
                    a["avoid"] = ["retreat"]
        self.edit(self.en / "cerva.json", f)
        self.assertFails("ataque inevitável")

    def test_dodge_through_requires_short_active(self):
        self.edit(self.en / "stone_guardian.json", lambda d: d["attacks"][0].update(active_frames=20, avoid=["dodge_through"]))
        self.assertFails("ataque inevitável")

    def test_boss_needs_two_phases_and_liberation(self):
        self.edit(self.en / "cerva.json", lambda d: d.update(phases=d["phases"][:1], defeat="dissipa"))
        self.assertFails(">= 2 fases")
        self.assertFails("defeat=liberate")

    def test_fast_chase_fails(self):
        self.edit(self.en / "moth.json", lambda d: d["speeds_px_s"].update(chase=400))
        self.assertFails("velocidade do herói")

    def test_root_on_boss_fails(self):
        self.edit(self.en / "cerva.json", lambda d: d.update(rootable=True))
        self.assertFails("raiz não pode afetar")

    def test_unknown_kind_in_level_fails(self):
        def f(d):
            for e in d["entities"]:
                if e["id"] == "boar_a":
                    e["params"]["kind"] = "lobo"
        self.edit(self.lv / "temple" / "T03.lvl.json", f)
        self.assertFails("fora do catálogo")

    def test_enemy_near_entrance_fails(self):
        def f(d):
            for e in d["entities"]:
                if e["id"] == "boar_a":
                    e["x"], e["y"] = 14, 13  # 3 tiles da entrada S (14,16)
        self.edit(self.lv / "temple" / "T03.lvl.json", f)
        self.assertFails("Chebyshev")

    def test_used_in_must_be_reciprocal(self):
        self.edit(self.en / "moth.json", lambda d: d.update(used_in=[]))
        self.assertFails("used_in não declara")

    def test_schema_violation_fails(self):
        self.edit(self.en / "boar.json", lambda d: d.update(hp=0))
        self.assertFails("schema")


if __name__ == "__main__":
    unittest.main()
