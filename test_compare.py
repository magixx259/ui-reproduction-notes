"""Offline replay with synthetic cases. AI implementation by OpenAI Codex."""
import json
import unittest
from pathlib import Path
from pydantic import ValidationError
from compare import Cells, reconcile

def read(name):
    return json.loads(Path(__file__).with_name(name + ".json").read_bytes())

class Replay(unittest.TestCase):
    def test_scans(self):
        for name, reasons, delta in [
            ("match", [], 0),
            ("conflict", ["cargo.net_mismatch", "weighing.net_mismatch"], 20),
            ("blank", ["net.missing"], None),
            ("wrong-load", ["load.mismatch"], 0),
        ]:
            with self.subTest(name=name):
                data = read(name)
                result = reconcile(Cells.model_validate(data))
                self.assertEqual(result.original.model_dump(), data)
                self.assertEqual(result.status, "review" if reasons else "consistent")
                self.assertEqual(result.reasons, reasons)
                self.assertEqual(result.computed_net_kg, 12480)
                self.assertEqual(result.computed_minus_printed_kg, delta)

    def test_review(self):
        for key, value, reason in [
            ("gross", ["28100","28100"], "gross.multiple"),
            ("net", ["12,480"], "net.format"),
            ("tare", ["28100"], "weighing.order"),
            ("gross", ["13000"], "weighing.order"),
            ("cmr_ref", ["07824"], "load.mismatch"),
            ("cases", ["0"], "cases.range"),
            ("net", ["1248O"], "net.format"),
            ("ticket_ref", [], "ticket_ref.missing"),
            ("gross", ["28000"], "weighing.net_mismatch"),
            ("cargo", ["12481"], "cargo.net_mismatch"),
        ]:
            with self.subTest(key=key, value=value):
                data = read("match") | {key: value}
                result = reconcile(Cells.model_validate(data))
                self.assertEqual(result.status, "review")
                self.assertEqual(result.reasons, [reason])

    def test_invalid_shape(self):
        for change in [{"extra":[]},{"gross":[28100]},{"gross":"28100"},{"net":None}]:
            with self.subTest(change=change), self.assertRaises(ValidationError):
                Cells.model_validate(read("match") | change)

if __name__ == "__main__":
    unittest.main()
