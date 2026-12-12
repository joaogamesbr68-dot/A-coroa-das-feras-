"""Testes rápidos do PCM01 (tools/pcm.py) e dos templates do templo (G3)."""
import sys
import unittest
from datetime import timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import pcm  # noqa: E402
from acf_common import Level, read_json  # noqa: E402
from level_lab import check_level  # noqa: E402


class PcmLock(unittest.TestCase):
    def test_lock_semantics(self):
        t = pcm.now()
        held = {"state": "em_uso", "holder": "instancia-A", "expires_at": pcm.iso(t + timedelta(hours=1))}
        expired = dict(held, expires_at=pcm.iso(t - timedelta(minutes=1)))
        free = {"state": "livre", "holder": None, "expires_at": None}
        self.assertTrue(pcm.lock_is_held(held))
        self.assertFalse(pcm.lock_is_held(expired))
        self.assertFalse(pcm.lock_is_held(free))

    def test_verify_detects_leaks(self):
        tmp = ROOT / "docs/pcm/_tmp_leak_test.md"
        # literais montados em tempo de execução para que o próprio arquivo de teste não acione o verify
        fake = "token " + "ghp" + "_" + "a" * 36 + "\ncaminho " + "/ho" + "me/fulano/projeto" + "\ncontato x.y" + "@" + "gm" + "ail.com\n"
        tmp.write_text(fake, encoding="utf-8")
        try:
            errs = pcm.verify(quick=True, files=["docs/pcm/_tmp_leak_test.md"])
        finally:
            tmp.unlink()
        joined = " ".join(errs)
        self.assertIn("possível segredo", joined)
        self.assertIn("caminho absoluto", joined)
        self.assertIn("e-mail pessoal", joined)

    def test_state_and_lock_files(self):
        st = read_json(ROOT / "docs/pcm/state.json")
        self.assertEqual(st["dev_branch"], "desenvolvimento")
        self.assertTrue(st["next_steps"] and st["next_steps"][0]["commands"])
        lk = read_json(ROOT / "docs/pcm/lock.json")
        self.assertIn(lk["state"], ("livre", "em_uso"))


class TempleTemplates(unittest.TestCase):
    def test_eight_templates_check_and_sockets(self):
        files = sorted((ROOT / "levels/temple").glob("T0*.lvl.json"))
        self.assertEqual([p.stem.split(".")[0] for p in files], [f"T0{i}" for i in range(1, 9)])
        for p in files:
            d = read_json(p)
            self.assertEqual(check_level(Level(d, str(p))), [], p.name)
            sk = d["sockets"]
            w = d["size_tiles"]["w"]
            for side, (x, y) in sk.items():
                cells = [(x, y), (x + 1, y)] if side in "NS" else [(x, y - 1), (x, y), (x, y + 1)]
                for cx, cy in cells:
                    self.assertEqual(d["grid"][cy][cx], ".", f"{p.name} socket {side} bloqueado em {cx},{cy}")
                if side in "NS":
                    self.assertEqual(w - 2 - x, x, f"{p.name}: socket {side} não simétrico ao espelho")

    def test_enemies_far_from_entries(self):
        for p in sorted((ROOT / "levels/temple").glob("T0*.lvl.json")):
            d = read_json(p)
            entries = []
            for side, (x, y) in d["sockets"].items():
                entries += {"N": [(x, 1), (x + 1, 1)], "S": [(x, 15), (x + 1, 15)], "W": [(1, y)], "E": [(28, y)]}[side]
            for e in d["entities"]:
                if e["type"] == "enemy":
                    dmin = min(max(abs(e["x"] - a), abs(e["y"] - b)) for a, b in entries)
                    self.assertGreaterEqual(dmin, 5, f"{p.name}:{e['id']} a {dmin} tiles de uma entrada")


if __name__ == "__main__":
    unittest.main()
