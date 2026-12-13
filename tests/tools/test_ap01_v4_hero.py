"""AP01 V4.0 — o atlas do herói usado pela engine bate com os tempos do combate e cobre todas as direções."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
META = ROOT / "game/assets/hero/hero_v4.json"
PARAMS = ROOT / "data/controller_params.json"


class HeroAtlas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.meta = json.loads(META.read_text())
        cls.P = json.loads(PARAMS.read_text())

    def test_all_states_and_views(self):
        for anim in ("idle", "run", "attack1", "attack2", "hurt", "dodge", "cast"):
            for view in ("side", "front", "back"):
                self.assertIn(f"{anim}_{view}", self.meta["anims"])
        self.assertIn("dead_side", self.meta["anims"])

    def test_frame_counts_order(self):
        A = self.meta["anims"]
        self.assertGreaterEqual(A["idle_side"]["frames"] - 1, 6)       # 8 + 1 piscada
        for v in ("side", "front", "back"):
            self.assertTrue(8 <= A[f"run_{v}"]["frames"] <= 12)
            self.assertTrue(8 <= A[f"attack1_{v}"]["frames"] <= 12)
            self.assertTrue(8 <= A[f"attack2_{v}"]["frames"] <= 12)

    def test_attack_ticks_match_combat(self):
        """preparação = startup, golpe (transição, impacto, continuação) = ativo, resto = recuperação."""
        for i, key in enumerate(("attack1", "attack2")):
            a = self.P["attacks"][i]
            su, ac, rc = int(a["startup"]), int(a["active"]), int(a["recovery"])
            for v in ("side", "front", "back"):
                t = self.meta["anims"][f"{key}_{v}"]["ticks"]
                self.assertEqual(sum(t), su + ac + rc, f"{key}_{v}")
                self.assertEqual(sum(t[:2]), su, f"{key}_{v}: preparação")
                self.assertEqual(sum(t[2:5]), ac, f"{key}_{v}: janela ativa")

    def test_reaction_ticks(self):
        A = self.meta["anims"]
        for v in ("side", "front", "back"):
            self.assertEqual(sum(A[f"dodge_{v}"]["ticks"]), int(self.P.get("dodge_frames", 24)))
            self.assertEqual(sum(A[f"hurt_{v}"]["ticks"]), 14)
            self.assertEqual(sum(A[f"cast_{v}"]["ticks"]), 18)
        self.assertEqual(sum(A["dead_side"]["ticks"]), 90)

    def test_atlas_size(self):
        from PIL import Image
        im = Image.open(ROOT / "game/assets/hero/hero_v4.png")
        cw, ch = self.meta["cell"]
        rows = max(v["row"] for v in self.meta["anims"].values()) + 1
        cols = max(v["frames"] for v in self.meta["anims"].values())
        self.assertEqual(im.size, (cw * cols, ch * rows))
        self.assertEqual(im.mode, "RGBA")


if __name__ == "__main__":
    unittest.main()
