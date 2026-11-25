import unittest

import retheme


class ConvertTests(unittest.TestCase):
    def test_previous_azure_tokens_map_to_new_tokens(self):
        self.assertEqual(retheme.convert("RGBA(27, 110, 194, 1)"), "RGBA(15, 118, 110, 1)")
        self.assertEqual(retheme.convert("RGBA(13, 74, 140, 1)"), "RGBA(11, 79, 74, 1)")

    def test_alpha_is_preserved(self):
        self.assertEqual(retheme.convert("RGBA(27, 110, 194, .4)"), "RGBA(15, 118, 110, .4)")

    def test_white_and_transparent_black_are_untouched(self):
        for literal in ("RGBA(255, 255, 255, 1)", "RGBA(0, 0, 0, 0)", "RGBA(0, 0, 0, .2)"):
            self.assertEqual(retheme.convert(literal), literal)

    def test_opaque_black_becomes_ink(self):
        self.assertEqual(retheme.convert("RGBA(0, 0, 0, 1)"), "RGBA(31, 41, 51, 1)")

    def test_convert_is_idempotent_for_every_token(self):
        for name in retheme.TOKENS:
            r, g, b = retheme.rgb(name)
            literal = f"RGBA({r}, {g}, {b}, 1)"
            self.assertEqual(retheme.convert(literal), literal, name)

    def test_named_red_and_fonts(self):
        self.assertEqual(retheme.convert("Color.Red"), "RGBA(198, 40, 40, 1)")
        self.assertEqual(retheme.convert("Font: =Font.Georgia"), "Font: =Font.'Open Sans'")
        self.assertEqual(retheme.convert("Font: =Font.Georgia", rtl=True), "Font: =Font.'Segoe UI'")

    def test_strict_mode_only_replaces_exact_tokens(self):
        legacy = "RGBA(131, 24, 75, 1)"  # exact legacy maroon token
        self.assertEqual(retheme.convert(legacy, strict=True), "RGBA(11, 79, 74, 1)")
        unknown = "RGBA(250, 100, 30, 1)"
        self.assertEqual(retheme.convert(unknown, strict=True), unknown)
        self.assertNotEqual(retheme.convert(unknown), unknown)

    def test_hue_classification(self):
        self.assertEqual(retheme.classify(255, 0, 0), retheme.rgb("danger"))
        self.assertEqual(retheme.classify(0, 160, 40), retheme.rgb("success"))
        self.assertEqual(retheme.classify(250, 170, 20), retheme.rgb("warning"))
        self.assertEqual(retheme.classify(128, 128, 128), retheme.rgb("slate"))


if __name__ == "__main__":
    unittest.main()
