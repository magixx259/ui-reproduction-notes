"""Run with 'python -m unittest test_catalogue' in this folder."""
from types import SimpleNamespace as Obj
from unittest import TestCase
from catalogue import CheckError, compare, select_local, summaries, read_values, NAMES
import json

ITEM = {"ticker": "tExample", "name": "Test Example", "reference_value": 12.25}
DETAIL = {"ticker": "tExample", "stock": "Test Example", "reference_value": 12.25}


def tool(index):
    return Obj(name=NAMES[index], inputSchema={"type": "object", "required": ["ticker"] if index else []},
               annotations=Obj(readOnlyHint=True, openWorldHint=False, destructiveHint=False))


def reply(value=None, *texts):
    return Obj(structuredContent=value, isError=False, content=[Obj(type="text", text=json.dumps(x)) for x in texts])


class Consistency(TestCase):
    def test_accepts_mock(self):
        summaries([ITEM])
        self.assertEqual(compare(ITEM, DETAIL), [])

    def test_flags_difference_in_each_field(self):
        for key, field in (("ticker", "ticker"), ("stock", "name"), ("reference_value", "reference_value")):
            with self.subTest(key=key):
                self.assertEqual(compare(ITEM, dict(DETAIL, **{key: 3})), [field])

    def test_case_collisions(self):
        with self.assertRaises(CheckError):
            summaries([ITEM, dict(ITEM, ticker="texample")])

    def test_bad_number(self):
        for value in (None, True, float("nan"), float("inf"), "12.25"):
            with self.assertRaises(CheckError):
                summaries([dict(ITEM, reference_value=value)])

    def test_discovery(self):
        select_local([tool(1), Obj(name="other"), tool(0)])
        with self.assertRaises(CheckError):
            select_local([tool(0), tool(0), tool(1)])

    def test_unsupported_tool(self):
        for change in ("openWorldHint", "destructiveHint", "readOnlyHint"):
            one = tool(1)
            setattr(one.annotations, change, change != "readOnlyHint")
            with self.assertRaises(CheckError):
                select_local([tool(0), one])

    def test_schema(self):
        one = tool(1)
        one.inputSchema["required"].append("other")
        with self.assertRaises(CheckError):
            select_local([tool(0), one])

    def test_structured(self):
        self.assertEqual(read_values(reply({"result": [ITEM]})), [ITEM])
        self.assertEqual(read_values(reply(DETAIL)), [DETAIL])

    def test_text_records(self):
        self.assertEqual(read_values(reply(None, ITEM, ITEM)), [ITEM, ITEM])
        self.assertEqual(read_values(reply(None, [ITEM])), [ITEM])

    def test_errors(self):
        for message in (reply({"error": "unknown ticker"}), Obj(isError=True)):
            with self.assertRaises(CheckError):
                read_values(message)
