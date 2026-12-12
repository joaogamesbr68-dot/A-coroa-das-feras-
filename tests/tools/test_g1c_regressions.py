"""G1c: regressões das divergências D1–D9 registradas pela re-revisão QA-G1b (docs/pcm/achados_G1b_parciais.md).

Lado solver (aqui) + lado engine (game/tests/test_runner.gd: test_g1c_* e tools/g1c_engine_proof.sh)."""
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import acf_common  # noqa: E402
import level_lab  # noqa: E402

PY = sys.executable
LV = ROOT / "tests/fixtures/levels"


def solve(name, budget="20"):
    p = subprocess.run([PY, "tools/level_lab.py", "solve", str(LV / f"{name}.lvl.json"), "--budget", budget],
                       cwd=ROOT, capture_output=True, text=True, timeout=180)
    return p.returncode, p.stdout + p.stderr


class G1cSolver(unittest.TestCase):
    def test_D6_single_socket_is_not_vacuous(self):
        code, out = solve("NEG_QC_SOCKET_SINGLE")
        self.assertEqual(code, 1, out)
        self.assertIn("S->S (volta)", out)
        self.assertIn("softlock", out)
        code, out = solve("POS_QC_SOCKET_SINGLE")
        self.assertEqual(code, 0, out)
        self.assertIn("S->S (volta): PASS", out)

    def test_D6_no_verifiable_pair_fails(self):
        lv = acf_common.Level.load(LV / "POS_QC_SOCKET_SINGLE.lvl.json")
        res = level_lab.solve_level(lv, 10)
        self.assertEqual(res["status"], "PASS")
        self.assertTrue(res["pairs"], "deve haver ao menos uma verificação")

    def test_D5_walled_flyer_cannot_be_assumed(self):
        self.assertEqual(solve("NEG_QC_FLYER_WALLED")[0], 1)
        self.assertEqual(solve("POS_QC_FLYER_OVER_WATER")[0], 0)

    def test_D5_flyer_from_enemy_catalog(self):
        lv = acf_common.Level.load(LV / "POS_QC_FLYER_OVER_WATER.lvl.json")
        m = level_lab.Model(lv)
        self.assertTrue(m.is_flyer({"params": {"kind": "moth"}}))
        self.assertFalse(m.is_flyer({"params": {"kind": "boar"}}))

    def test_D7_key_door_two_cells(self):
        self.assertEqual(solve("POS_QC_KEY_DOOR2")[0], 0)
        code, out = solve("NEG_QC_KEY_DOOR2_BEHIND")
        self.assertEqual(code, 1, out)

    def test_D1_to_D4_solver_agrees_with_fixed_engine(self):
        for name in ("POS_QC_PLATE_ADJ_DOOR", "POS_QC_EXIT_ROOMCLEAR_FLAG", "POS_QC_BRIDGE_ROOMCLEAR_NONE",
                     "POS_QC_PORTAL_FLAG_NOLATCH"):
            with self.subTest(name=name):
                self.assertEqual(solve(name)[0], 0)

    def test_engine_semantics_present(self):
        """Guarda estática: as correções de engine (D1–D4, D7) não podem ser removidas em silêncio."""
        wo = (ROOT / "game/systems/world_object.gd").read_text(encoding="utf-8")
        wd = (ROOT / "game/systems/world.gd").read_text(encoding="utf-8")
        self.assertIn('params.has("requires_item")', wo)
        self.assertIn("_player_overlaps_cells()", wo)
        self.assertIn('room.clear_type == "none" and not room.has_flag("room_clear")', wd)
        self.assertIn('room.clear_type == "flag" and not room.has_flag("room_clear")', wd)


class G1cGuard(unittest.TestCase):
    """D8/D9: a guarda perceptual pega simetrias, recortes e colagem em atlas, sem falso positivo no projeto."""

    @classmethod
    def setUpClass(cls):
        from PIL import Image
        cls.Image = Image
        cls.ca = Image.open(ROOT / "references/CA/CA05.png").convert("RGBA")

    def variants(self):
        Image, ca = self.Image, self.ca
        w, h = ca.size
        T = Image.Transpose
        yield "D8 espelho vertical", ca.transpose(T.FLIP_TOP_BOTTOM)
        yield "D9 rot90", ca.transpose(T.ROTATE_90)
        yield "D9 rot270 + espelho", ca.transpose(T.ROTATE_270).transpose(T.FLIP_LEFT_RIGHT)
        yield "D9 recorte 90%", ca.crop((int(w * .05), int(h * .05), int(w * .95), int(h * .95)))
        yield "D9 recorte 75%", ca.crop((int(w * .125), int(h * .125), int(w * .875), int(h * .875)))
        yield "D9 recorte 50% canto", ca.crop((w // 2, h // 2, w, h))
        atlas = Image.new("RGBA", (512, 512), (40, 40, 40, 255))
        atlas.paste(ca.resize((256, 256)), (0, 256))
        yield "D9 atlas 2x2 sem sidecar", atlas
        atlas3 = Image.new("RGBA", (768, 768), (210, 190, 150, 255))
        atlas3.paste(ca.resize((256, 256)).transpose(T.FLIP_LEFT_RIGHT), (512, 256))
        yield "D9 atlas 3x3 espelhado", atlas3

    def test_variants_detected(self):
        for name, im in self.variants():
            with self.subTest(name=name):
                self.assertIsNotNone(acf_common.reference_match(im), name)

    def test_no_false_positive(self):
        import random
        Image = self.Image
        rnd = random.Random(7)
        noise = Image.frombytes("L", (256, 256), bytes(rnd.randrange(256) for _ in range(256 * 256)))
        grad = Image.linear_gradient("L").resize((300, 200))
        flat = Image.new("RGBA", (300, 300), (120, 160, 90, 255))
        for name, im in (("ruído", noise), ("gradiente", grad), ("chapado", flat)):
            with self.subTest(name=name):
                self.assertIsNone(acf_common.reference_match(im))
        for p in list((ROOT / "game/assets").rglob("*.png")) + list((ROOT / "art").rglob("*.png")):
            with self.subTest(path=str(p.relative_to(ROOT))):
                with Image.open(p) as im:
                    self.assertIsNone(acf_common.reference_match(im))


if __name__ == "__main__":
    unittest.main()
