"""Small source-shaped fixtures for the filters that prevent false merges."""

import unittest
from automatic import Lexicon, chain, trace, key
from collections import Counter


def row(language, word, gloss, templates=(), text=""):
    return [language, word, "Language", 0, "noun", [(gloss, [])], templates, text]


def template(language, w, tag="der"):
    return tag, {"1": "en", "2": language, "3": w}


class FilterTests(unittest.TestCase):
    def test_uncertain_or_alternate_origin(self):
        for phrase in (
            "Possibly from",
            "From either",
            "Probably from",
            "Of uncertain origin",
        ):
            self.assertFalse(
                chain(
                    row(
                        "en",
                        "sample",
                        "word",
                        [template("la", "forma")],
                        phrase + " Latin forma.",
                    )
                )
            )

    def test_gloss_conflict(self):
        lex = Lexicon.__new__(Lexicon)
        lex.counts = Counter()
        lex.entries = lambda k: [row("ine-pro", "gel-", "to freeze")]
        self.assertIsNone(lex.resolve(("ine-pro", "gel-"), "to ball up, clench", None))

    def test_two_homographs(self):
        lex = Lexicon.__new__(Lexicon)
        lex.entries = lambda k: [
            row("ine-pro", "same-", "to hide", [("ety", {"id": "hide"})]),
            row("ine-pro", "same-", "to throw", [("ety", {"id": "throw"})]),
        ]
        self.assertIsNone(lex.resolve(("ine-pro", "same-"), "", None))
        self.assertEqual(
            lex.resolve(("ine-pro", "same-"), "", "throw")[5][0][0], "to throw"
        )

    def test_alternate_reconstructed_form(self):
        self.assertFalse(
            chain(
                row(
                    "en",
                    "example",
                    "test",
                    [("der", {"1": "en", "2": "ine-pro", "3": "*a-", "4": "*b-"})],
                )
            )
        )

    def test_compound_does_not_imply_direct_descent(self):
        v = row(
            "en",
            "example",
            "sample",
            [template("la", "example")],
            "From Latin example, from cor (“heart”) + manus (“hand”).",
        )
        self.assertEqual(len(chain(v)), 1)

    def test_exclude_cognates(self):
        self.assertFalse(
            chain(row("en", "sample", "word", [template("de", "Test", "cog")]))
        )

    def test_cycles_stop(self):
        a = row("la", "alpha", "first", [("der", {"1": "la", "2": "grc", "3": "beta"})])
        b = row(
            "grc", "beta", "second", [("der", {"1": "grc", "2": "la", "3": "alpha"})]
        )
        lex = Lexicon.__new__(Lexicon)
        lex.entries = lambda k: [a if k == key("la", "alpha") else b]
        self.assertEqual(len(trace(lex, a)), 1)


if __name__ == "__main__":
    unittest.main()
