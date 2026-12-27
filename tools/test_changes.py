"""Tests for annotation scope, evidence, and refusal to fill gaps."""

import unittest
from changes import rule, from_row, prose, PIE, apply


def form(lang, word, meaning="test", **kw):
    return {"l": lang, "w": word, "m": meaning, "c": [], **kw}


class Changes(unittest.TestCase):
    def test_grimm(self):
        a = form(PIE, "*ph₂tḗr")
        b = form("Proto-Germanic", "*fadēr")
        self.assertIn("Grimm", rule(a, b)["text"])
        self.assertIsNone(rule(a, {**b, "via": "root"}))
        self.assertIsNone(rule(a, form("Ancient Greek", "πατήρ")))
        self.assertIsNone(rule(form(PIE, "*gʷem-"), form("Proto-Germanic", "*kem")))

    def test_whole_segments(self):
        match = rule(form(PIE, "*gʷelH-"), form("Proto-Germanic", "*kwelaną"))
        self.assertIn("gʷ", match["text"])
        self.assertIn("kw", match["text"])
        self.assertIsNone(rule(form(PIE, "*gel-"), form("Proto-Germanic", "*kwelaną")))
        self.assertIn(
            "wh-",
            rule(form("Old English", "hwīl"), form("Middle English", "whyle"))["text"],
        )

    def test_greek(self):
        a = form(PIE, "*wéydtōr")
        b = form("Proto-Hellenic", "*wístōr")
        self.assertIn("dental", rule(a, b)["text"])
        self.assertIn("Attic", rule(b, form("Ancient Greek", "ἵστωρ"))["text"])
        self.assertIsNone(rule(b, form("Ancient Greek", "ϝίστωρ")))

    def test_semantics(self):
        v = [
            "en",
            "defy",
            "English",
            0,
            "verb",
            [],
            [],
            'Meaning shifted in the 14th century from "be disloyal" to "challenge".',
        ]
        self.assertEqual(
            prose(v, form("English", "defy", "To challenge"))["kind"], "Meaning"
        )
        self.assertIsNone(prose(v, form("English", "defy", "To resist")))
        v[7] = "The spelling was perhaps influenced by an analogy."
        self.assertIsNone(prose(v, form("English", "defy")))

    def test_only_aligned_paths(self):
        a = form("Old French", "envie")
        b = form("English", "envy")
        v = [
            "en",
            "envy",
            "English",
            0,
            "noun",
            [],
            [("inh", {"2": "enm", "3": "envie"}), ("der", {"2": "fro", "3": "envie"})],
            "From Middle English envie, from Old French envie.",
        ]
        self.assertEqual(from_row(a, b, v, "fro")["kind"], "Intermediate form")
        v[7] = "From Middle English envie. Cognate with Old French envie."
        self.assertIsNone(from_row(a, b, v, "fro"))
        v[7] = "Possibly from Middle English envie, from Old French envie."
        self.assertIsNone(from_row(a, b, v, "fro"))

    def test_keep_specific_notes(self):
        a = form("Old English", "niht")
        b = form("English", "night", note="Existing note.")
        a["c"] = [b]
        apply([a], [])
        self.assertEqual(b["note"], "Existing note.")
        self.assertEqual(b["changes"][0]["kind"], "Sound pattern")


if __name__ == "__main__":
    unittest.main()
