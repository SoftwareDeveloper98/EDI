import unittest

import modernize as M

MODERN = """\
Screens:
  Home:
    Children:
      - Save:
          Control: Classic/Button@2.2.0
          Properties:
            Fill: =RGBA(15, 118, 110, 1)
            Height: =40
            OnSelect: =Navigate(Next)
            RadiusBottomLeft: =0
            RadiusBottomRight: =0
            RadiusTopLeft: =0
            RadiusTopRight: =0
            Text: ="Save"
"""

LEGACY = """\
App As appinfo:
    BackEnabled: =false

Home As screen:
    Name As text:
        Fill: =RGBA(255, 255, 255, 1)
        Height: =40
"""


class PlanTests(unittest.TestCase):
    def test_square_button_is_rounded_and_gets_states_and_label(self):
        props = {"RadiusTopLeft": "0", "RadiusTopRight": "0", "RadiusBottomLeft": "0", "RadiusBottomRight": "0",
                 "Text": '"Save"', "Fill": "RGBA(15, 118, 110, 1)"}
        out = M.plan("button", props)
        self.assertEqual(out["RadiusTopLeft"], "8")
        self.assertEqual(out["HoverFill"], "ColorFade(Self.Fill, -10%)")
        self.assertEqual(out["PressedFill"], "ColorFade(Self.Fill, -20%)")
        self.assertEqual(out["AccessibleLabel"], "Self.Text")

    def test_pill_and_default_radius_buttons_are_left_alone(self):
        pill = dict.fromkeys(M.RADIUS, "100")
        self.assertNotIn("RadiusTopLeft", M.plan("button", pill))
        self.assertNotIn("RadiusTopLeft", M.plan("button", {}))  # absent means the template default (10)

    def test_disabled_banner_buttons_are_skipped(self):
        self.assertEqual(M.plan("button", {"DisplayMode": "DisplayMode.Disabled", "Text": '"x"'}), {})

    def test_transparent_buttons_keep_their_states(self):
        out = M.plan("button", {"Fill": "RGBA(0, 0, 0, 0)", "Text": '"x"'})
        self.assertNotIn("HoverFill", out)

    def test_text_input_default_radius_becomes_8_with_focus_ring(self):
        out = M.plan("textinput", {})
        self.assertEqual(out["RadiusTopLeft"], "8")
        self.assertEqual(out["FocusedBorderColor"], M.PRIMARY)
        self.assertEqual(out["FocusedBorderThickness"], M.FOCUS_THICKNESS)

    def test_heavy_borders_are_reduced(self):
        self.assertEqual(M.plan("button", {"BorderThickness": "10", "Text": '"x"'})["BorderThickness"], "2")
        self.assertNotIn("BorderThickness", M.plan("button", {"BorderThickness": "1", "Text": '"x"'}))

    def test_icons_need_a_handler_to_be_labelled(self):
        self.assertEqual(M.plan("icon", {}, "BackArrow"), {})
        out = M.plan("icon", {"OnSelect": "Back()"}, "BackArrow")
        self.assertEqual(out["AccessibleLabel"], '"Back"')
        self.assertEqual(out["Tooltip"], '"Back"')

    def test_app_gets_global_error_handler_once(self):
        self.assertIn("OnError", M.plan("app", {}))
        self.assertNotIn("OnError", M.plan("app", {"OnError": M.MULTI}))

    def test_multiline_values_are_never_rewritten(self):
        self.assertNotIn("HoverFill", M.plan("button", {"HoverFill": M.MULTI, "Text": '"x"'}))


class RewriteTests(unittest.TestCase):
    def test_modern_rewrite_is_sorted_and_idempotent(self):
        once = M.rewrite_yaml(MODERN, legacy=False)
        self.assertIn("AccessibleLabel: =Self.Text", once)
        self.assertIn("RadiusTopLeft: =8", once)
        keys = [ln.split(":")[0].strip() for ln in once.splitlines() if ln.startswith(" " * 12)]
        self.assertEqual(keys, sorted(keys))
        self.assertEqual(M.rewrite_yaml(once, legacy=False), once)

    def test_legacy_rewrite_adds_on_error_and_input_styling(self):
        once = M.rewrite_yaml(LEGACY, legacy=True)
        self.assertIn("OnError: |-", once)
        self.assertIn("Notify(", once)
        self.assertIn("FocusedBorderColor: =RGBA(15, 118, 110, 1)", once)
        self.assertEqual(M.rewrite_yaml(once, legacy=True), once)

    def test_bom_and_crlf_are_preserved(self):
        text = "\ufeff" + LEGACY.replace("\n", "\r\n")
        out = M.rewrite_yaml(text, legacy=True)
        self.assertTrue(out.startswith("\ufeff"))
        self.assertIn("\r\n", out)
        self.assertNotIn("\r\r", out)


class StyleRuleTests(unittest.TestCase):
    def test_low_contrast_text_is_repaired(self):
        graphite, ink = "RGBA(62, 76, 89, 1)", M.INK
        out = M.plan("button", {"Fill": graphite, "Color": ink, "Text": '"Save"'})
        self.assertEqual(out["Color"], M.WHITE)
        out = M.plan("label", {"Fill": "RGBA(255, 255, 255, 1)", "Color": M.WHITE})
        self.assertEqual(out["Color"], M.INK)

    def test_readable_text_is_left_alone(self):
        out = M.plan("button", {"Fill": M.PRIMARY, "Color": M.WHITE, "Text": '"Save"'})
        self.assertNotIn("Color", out)

    def test_expression_colours_are_never_touched(self):
        out = M.plan("label", {"Fill": "RGBA(62, 76, 89, 1)", "Color": "If(a, RED, BLUE)"})
        self.assertNotIn("Color", out)

    def test_buttons_get_soft_disabled_state_and_default_fill(self):
        out = M.plan("button", {"Text": '"Save"'})
        self.assertEqual(out["DisabledFill"], M.DISABLED_FILL)
        self.assertEqual(out["DisabledColor"], M.DISABLED_TEXT)
        self.assertEqual(out["Fill"], M.PRIMARY)  # an omitted Fill would fall back to Studio's blue

    def test_text_input_padding_only_when_wide_enough(self):
        self.assertEqual(M.plan("textinput", {})["PaddingLeft"], "12")
        self.assertNotIn("PaddingLeft", M.plan("textinput", {"Width": "80"}))
        self.assertNotIn("PaddingLeft", M.plan("textinput", {"PaddingLeft": "50"}))

    def test_bold_labels_become_semibold(self):
        self.assertEqual(M.plan("label", {"FontWeight": "FontWeight.Bold"})["FontWeight"], "FontWeight.Semibold")
        self.assertNotIn("FontWeight", M.plan("label", {"FontWeight": "FontWeight.Normal"}))

    def test_pickers_toggles_and_radios_use_brand_colours(self):
        self.assertEqual(M.plan("dropdown", {})["SelectionFill"], M.PRIMARY)
        self.assertEqual(M.plan("combobox", {})["ChevronBackground"], M.PRIMARY)
        self.assertEqual(M.plan("datepicker", {})["SelectedDateFill"], M.PRIMARY)
        self.assertEqual(M.plan("toggle", {})["TrueFill"], M.PRIMARY)
        self.assertEqual(M.plan("radio", {})["RadioSelectionFill"], M.PRIMARY)


if __name__ == "__main__":
    unittest.main()
