"""G1b: regressões dos achados da revisão independente QA-G1 (reports/qa/independent/G1_review.md).

Cada teste fixa um falso PASS/lacuna reportado: se voltar, o teste falha."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import acf_common  # noqa: E402
import level_lab  # noqa: E402

PY = sys.executable
LV = ROOT / "tests/fixtures/levels"


def run(*args, timeout=180):
    p = subprocess.run([PY, *map(str, args)], cwd=ROOT, capture_output=True, text=True, timeout=timeout)
    return p.returncode, p.stdout + p.stderr


class SolverSemantics(unittest.TestCase):
    """B1–B3 e R1: o solver não pode aprovar sala impossível."""

    def solve(self, name, budget="20"):
        return run("tools/level_lab.py", "solve", LV / f"{name}.lvl.json", "--budget", budget)

    def test_B1_exit_requires(self):
        code, out = self.solve("NEG_QA_EXIT_REQUIRES")
        self.assertEqual(code, 1, out)
        self.assertIn("selo_quebrado", out)
        # o solver por si só (sem o check) também reprova
        lv = acf_common.Level.load(LV / "NEG_QA_EXIT_REQUIRES.lvl.json")
        self.assertEqual(level_lab.solve(lv, 10)["status"], "FAIL")
        self.assertEqual(self.solve("POS_EXIT_REQUIRES")[0], 0)

    def test_B2_door_cells(self):
        code, out = self.solve("NEG_QA_DOOR_CELLS")
        self.assertEqual(code, 1, out)
        self.assertIn("inalcançável", out)

    def test_B3_plate_without_latch(self):
        code, out = self.solve("NEG_QA_PLATE_NOLATCH")
        self.assertEqual(code, 1, out)
        code, out = self.solve("POS_PLATE_BLOCK")
        self.assertEqual(code, 0, out)

    def test_flag_typo(self):
        code, out = self.solve("NEG_QA_FLAG_TYPO")
        self.assertEqual(code, 1, out)
        self.assertIn("ponte_ativa", out)

    def test_R1_combat_guard_and_stdout(self):
        code, out = self.solve("NEG_QA_ENEMY_WALLED")
        self.assertEqual(code, 1, out)
        code, out = self.solve("POS_ENEMY_REACHABLE")
        self.assertEqual(code, 0, out)
        self.assertIn("SUPOSIÇÕES", out)

    def test_route_is_verified_in_concrete_model(self):
        lv = acf_common.Level.load(LV / "POS_POCKET_2BLOCKS.lvl.json")
        r = level_lab.solve(lv, 60)
        self.assertEqual(r["status"], "PASS", r.get("reason"))
        self.assertTrue(r["route_verified"])
        self.assertEqual(level_lab.replay(lv, r["route"])["status"], "PASS")

    def test_R3_scale_bounded_and_honest(self):
        # campo aberto com 3 blocos livres: espaço combinatório; nunca vira PASS sem prova, nunca estoura memória
        code, out = run("tools/level_lab.py", "solve", LV / "POS_SCALE_3BLOCKS.lvl.json", "--budget", "8")
        self.assertEqual(code, 1, out)
        self.assertIn("INCONCLUSIVE", out)
        self.assertIn("rota encontrada antes do limite: sim", out)

    def test_old_regressions_unchanged(self):
        for name, expect in [("NEG_BLOCK_SOFTLOCK", 1), ("NEG_KEY_BEHIND_DOOR", 1), ("POS_BLOCK_RESET", 0)]:
            self.assertEqual(self.solve(name)[0], expect, name)


class EmptyAndMalformed(unittest.TestCase):
    """R6 e R10: 0 itens não é PASS; entrada malformada é FAIL com mensagem."""

    def test_replay_all_empty_is_not_pass(self):
        with tempfile.TemporaryDirectory() as d:
            code, out = run("tools/level_lab.py", "replay-all", "--dir", d)
            self.assertEqual(code, 1, out)
            self.assertIn("NOT_RUN", out)

    def test_dungeon_count_zero(self):
        self.assertEqual(run("tools/dungeon_forge.py", "validate", "--count", "0", "--no-rooms")[0], 2)

    def test_dungeon_output_is_explicit_about_scope(self):
        code, out = run("tools/dungeon_forge.py", "validate", "--count", "5", "--no-rooms")
        self.assertEqual(code, 0, out)
        self.assertIn("estrutural", out)
        self.assertIn("aprovadas", out)

    def test_level_missing_fields_is_fail_not_usage(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "x.lvl.json"
            p.write_text('{"id": "X"}')
            code, out = run("tools/level_lab.py", "check", p)
            self.assertEqual(code, 1, out)
            self.assertIn("schema", out)

    def test_world_malformed(self):
        code, out = run("tools/world_validator.py", "check", "tests/fixtures/world/NEG_malformed.json")
        self.assertEqual(code, 1, out)
        self.assertIn("malformado", out)

    def test_verify_missing_and_empty_dir(self):
        self.assertEqual(run("tools/asset_forge.py", "verify", "/nao/existe")[0], 2)
        with tempfile.TemporaryDirectory() as d:
            code, out = run("tools/asset_forge.py", "verify", d)
            self.assertEqual(code, 1, out)
            self.assertIn("NOT_RUN", out)

    def test_svg_malformed_and_empty_render(self):
        with tempfile.TemporaryDirectory() as d:
            bad = Path(d) / "bad.svg"
            bad.write_text("<svg><g></svg")
            code, out = run("tools/asset_forge.py", "render", bad, "--out", Path(d) / "b.png")
            self.assertEqual(code, 1, out)
            self.assertIn("SVG inválido", out)
            empty = Path(d) / "empty.svg"
            empty.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32"></svg>')
            code, out = run("tools/asset_forge.py", "render", empty, "--out", Path(d) / "e.png")
            self.assertEqual(code, 1, out)
            self.assertIn("vazio", out)


class WorldRules(unittest.TestCase):
    def test_insignia_only_at_liberation(self):
        code, out = run("tools/world_validator.py", "check", "tests/fixtures/world/NEG_QA_insignia_at_start.json")
        self.assertEqual(code, 1, out)
        self.assertIn("FAIL reward_only_at_liberation", out)
        self.assertEqual(run("tools/world_validator.py", "check", "data/world_graph.json")[0], 0)


class ReferenceGuard(unittest.TestCase):
    """R5: concept art re-encodada, convertida, reduzida ou em atlas é detectada."""

    @classmethod
    def setUpClass(cls):
        from PIL import Image
        cls.tmp = tempfile.mkdtemp()
        im = Image.open(ROOT / "references/CA/CA01.png")
        cls.variants = {
            "rgba": im.convert("RGBA"),
            "half": im.resize((im.width // 2, im.height // 2)),
            "mirror": im.transpose(Image.FLIP_LEFT_RIGHT).convert("RGBA"),
        }

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_variants_match(self):
        for name, im in self.variants.items():
            m = acf_common.reference_match(im)
            self.assertIsNotNone(m, name)
            self.assertIn("CA01", m[0])

    def test_distinct_images_do_not_match(self):
        from PIL import Image
        for p in ["reports/mechanics/captures/g2_lab01_layers.png", "art/boards/G0_paleta_escala.png"]:
            if (ROOT / p).exists():
                self.assertIsNone(acf_common.reference_match(Image.open(ROOT / p)), p)

    def test_verify_and_atlas_reject(self):
        d = Path(self.tmp) / "v"
        d.mkdir()
        self.variants["rgba"].save(d / "a.png")
        code, out = run("tools/asset_forge.py", "verify", d)
        self.assertEqual(code, 1, out)
        self.assertIn("perceptualmente", out)
        at = Path(self.tmp) / "atl"
        at.mkdir()
        self.variants["half"].save(at / "half.png")
        (at / "m.json").write_text(json.dumps({"name": "lav", "frames": [{"id": "f0", "file": "half.png"}]}))
        code, out = run("tools/asset_forge.py", "atlas", at / "m.json", "--out", Path(self.tmp) / "out")
        self.assertEqual(code, 1, out)


class SyncOrphans(unittest.TestCase):
    """R13: órfãos no runtime e referência re-encodada são detectados pelo asset_sync verify."""

    def test_orphan_and_reencoded_reference(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(run("tools/asset_sync.py", "sync", "--target", d)[0], 0)
            self.assertEqual(run("tools/asset_sync.py", "verify", "--target", d)[0], 0)
            orphan = Path(d) / "levels/lab/ORFAO99.lvl.json"
            orphan.write_text("{}")
            code, out = run("tools/asset_sync.py", "verify", "--target", d)
            self.assertEqual(code, 1, out)
            self.assertIn("órfão", out)
            orphan.unlink()
            from PIL import Image
            (Path(d) / "assets").mkdir(exist_ok=True)
            Image.open(ROOT / "references/CA/CA02.png").convert("RGBA").save(Path(d) / "assets/x.png")
            code, out = run("tools/asset_sync.py", "verify", "--target", d)
            self.assertEqual(code, 1, out)
            self.assertIn("perceptual", out)


if __name__ == "__main__":
    unittest.main()
