"""Testes G1: level_lab, dungeon_forge, world_validator, asset_forge (exit codes e fixtures)."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import acf_common  # noqa: E402
import dungeon_forge  # noqa: E402
import level_lab  # noqa: E402
import world_validator  # noqa: E402

PY = sys.executable
FIX = ROOT / "tests/fixtures"


def run(*args):
    p = subprocess.run([PY, *map(str, args)], cwd=ROOT, capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


class LevelLab(unittest.TestCase):
    def test_help_and_usage(self):
        self.assertEqual(run("tools/level_lab.py", "--help")[0], 0)
        self.assertEqual(run("tools/level_lab.py", "nope")[0], 2)

    def test_fix01_pass(self):
        code, out = run("tools/level_lab.py", "solve", "examples/FIX01.lvl.json", "--budget", "10")
        self.assertEqual(code, 0, out)

    def test_negatives_fail(self):
        for name, needle in [("NEG_NO_EXIT", "nenhuma saída"), ("NEG_SPAWN_DANGER", "spawn perigoso"),
                             ("NEG_KEY_BEHIND_DOOR", "inalcançável"), ("NEG_BLOCK_SOFTLOCK", "softlock")]:
            code, out = run("tools/level_lab.py", "solve", FIX / f"levels/{name}.lvl.json", "--budget", "20")
            self.assertEqual(code, 1, f"{name}: {out}")
            self.assertIn(needle, out, name)

    def test_reset_makes_block_safe(self):
        code, out = run("tools/level_lab.py", "solve", FIX / "levels/POS_BLOCK_RESET.lvl.json", "--budget", "20")
        self.assertEqual(code, 0, out)

    def test_budget_inconclusive(self):
        lv = acf_common.Level.load(FIX / "levels/POS_BLOCK_RESET.lvl.json")
        res = level_lab.solve(lv, budget_s=0.0)
        self.assertEqual(res["status"], "INCONCLUSIVE")

    def test_replay_route(self):
        lv = acf_common.Level.load(ROOT / "examples/FIX01.lvl.json")
        r = level_lab.solve(lv, 10)
        self.assertEqual(level_lab.replay(lv, r["route"])["status"], "PASS")
        self.assertEqual(level_lab.replay(lv, r["route"][1:])["status"], "FAIL")  # sem alavanca

    def test_preview_png(self):
        with tempfile.TemporaryDirectory() as d:
            code, out = run("tools/level_lab.py", "preview", "examples/FIX01.lvl.json", "--out", f"{d}/p.png")
            self.assertEqual(code, 0, out)
            self.assertTrue(Path(d, "p.png").stat().st_size > 100)


class DungeonForge(unittest.TestCase):
    bp = acf_common.read_json(ROOT / "data/dungeon_blueprint.json")

    def test_same_seed_same_output(self):
        self.assertEqual(dungeon_forge.generate(42, self.bp), dungeon_forge.generate(42, self.bp))
        self.assertNotEqual(dungeon_forge.generate(42, self.bp)["hash"], dungeon_forge.generate(43, self.bp)["hash"])

    def test_constraints_200(self):
        for s in range(200):
            lay = dungeon_forge.generate(s, self.bp)
            self.assertEqual(dungeon_forge.validate_layout(lay, self.bp, check_rooms=False), [], s)
            o = lay["order"]
            self.assertEqual(o.index("T05") + 1, o.index("T06"))
            self.assertEqual(o[-1], "T06")

    def test_bad_blueprint_detected(self):
        code, out = run("tools/dungeon_forge.py", "validate", "--count", "50", "--no-rooms",
                        "--blueprint", "tests/fixtures/dungeon/BAD_shuffle_T05.json")
        self.assertEqual(code, 1, out)

    def test_non_reciprocal_detected(self):
        lay = dungeon_forge.generate(3, self.bp)
        r = lay["order"][1]
        side = next(iter(lay["rooms"][r]["doors"]))
        lay["rooms"][r]["doors"][side] = "T06"
        self.assertTrue(dungeon_forge.validate_layout(lay, self.bp, check_rooms=False))

    def test_prng_reference_values(self):
        # valores de referência fixados para paridade com game/systems/rng.gd
        r = acf_common.XorShift32(0)
        self.assertEqual([r.next_u32() for _ in range(3)], REF_PRNG)


REF_PRNG = None


def setUpModule():
    global REF_PRNG
    p = ROOT / "tests/routes/prng_reference.json"
    REF_PRNG = acf_common.read_json(p)["seed0_first3"]


class WorldValidator(unittest.TestCase):
    def test_real_graph(self):
        self.assertEqual(run("tools/world_validator.py", "check", "data/world_graph.json")[0], 0)

    def test_negatives(self):
        for f in ("NEG_circular.json", "NEG_goal_open.json"):
            self.assertEqual(run("tools/world_validator.py", "check", FIX / f"world/{f}")[0], 1, f)


class AssetForge(unittest.TestCase):
    def test_render_deterministic(self):
        svg = (FIX / "art/blob.svg").read_bytes()
        import asset_forge
        self.assertEqual(asset_forge.svg_to_png_bytes(svg), asset_forge.svg_to_png_bytes(svg))

    def test_reject_reference(self):
        with tempfile.TemporaryDirectory() as d:
            code, out = run("tools/asset_forge.py", "render", "references/CA/README.md", "--out", f"{d}/x.png")
            self.assertEqual(code, 1, out)
            import shutil
            shutil.copy(ROOT / "references/CA/CA03.png", Path(d) / "x.png")
            self.assertEqual(run("tools/asset_forge.py", "verify", d)[0], 1)


if __name__ == "__main__":
    unittest.main()
