# Design system

![Palette](assets/design-system.png)

All eight apps share one visual language, defined once in [`design/tokens.json`](../design/tokens.json).
The palette pairs a deep teal brand colour with a cool graphite neutral ramp and conventional, high-contrast
status colours.

## Colour tokens

| Token | Hex | Power Fx | Role |
|---|---|---|---|
| `primary` | `#0F766E` | `RGBA(15, 118, 110, 1)` | Primary actions, active navigation, selected tabs, key badges |
| `primaryDark` | `#0B4F4A` | `RGBA(11, 79, 74, 1)` | App headers, title banners, pressed states |
| `primaryLight` | `#0D8478` | `RGBA(13, 132, 120, 1)` | Hover / focus emphasis on primary surfaces |
| `primaryTint` | `#DDF3F0` | `RGBA(221, 243, 240, 1)` | Highlighted cards, selected rows, soft accent surfaces |
| `primaryTintStrong` | `#B7E0DA` | `RGBA(183, 224, 218, 1)` | Stronger accent wash, progress tracks, chips |
| `graphite` | `#3E4C59` | `RGBA(62, 76, 89, 1)` | Structural frames, secondary headers, neutral badges |
| `success` | `#2E7D32` | `RGBA(46, 125, 50, 1)` | Approved / completed states, confirmation call-to-action |
| `successTint` | `#E3F3E4` | `RGBA(227, 243, 228, 1)` | Success banners and chips |
| `warning` | `#E39A12` | `RGBA(227, 154, 18, 1)` | Pending / in-progress indicators, caution banners |
| `warningDark` | `#B45309` | `RGBA(180, 83, 9, 1)` | Warning text and icons on light surfaces |
| `warningTint` | `#FFF3D6` | `RGBA(255, 243, 214, 1)` | Warning banners and chips |
| `danger` | `#C62828` | `RGBA(198, 40, 40, 1)` | Rejections, validation errors, critical hazards, overdue |
| `dangerTint` | `#FDE8E6` | `RGBA(253, 232, 230, 1)` | Error banners and chips |
| `ink` | `#1F2933` | `RGBA(31, 41, 51, 1)` | Primary text, table entries |
| `muted` | `#5F6B76` | `RGBA(95, 107, 118, 1)` | Captions, timestamps, helper text |
| `slate` | `#7B8794` | `RGBA(123, 135, 148, 1)` | Secondary icons, subtle dividers on dark surfaces |
| `disabled` | `#9AA5B1` | `RGBA(154, 165, 177, 1)` | Disabled controls, placeholder text |
| `border` | `#CBD2D9` | `RGBA(203, 210, 217, 1)` | Input and card borders |
| `borderLight` | `#E4E7EB` | `RGBA(228, 231, 235, 1)` | Hairlines, table row separators |
| `background` | `#F4F7F8` | `RGBA(244, 247, 248, 1)` | Screen background, content canvas |
| `surface` | `#FFFFFF` | `RGBA(255, 255, 255, 1)` | Cards, forms, dialogs |

## Contrast

Ratios are computed from the token values (WCAG 2.1 relative luminance). They describe the *pairings the
tokens are intended for*; they do not certify every screen.

| Pairing | Ratio | Meets |
|---|---|---|
| White text on `primary` | 5.47:1 | AA |
| White text on `primaryDark` | 9.41:1 | AA |
| White text on `primaryLight` | 4.58:1 | AA |
| White text on `graphite` | 8.81:1 | AA |
| White text on `success` | 5.13:1 | AA |
| White text on `danger` | 5.62:1 | AA |
| White text on `warningDark` | 5.02:1 | AA |
| `ink` text on `surface` | 14.76:1 | AA |
| `muted` text on `background` | 5.06:1 | AA |
| `ink` text on `warning` | 6.25:1 | AA |
| `ink` text on `primaryTint` | 12.75:1 | AA |
| `primary` text on `primaryTint` | 4.73:1 | AA |
| `danger` text on `dangerTint` | 4.78:1 | AA |

`slate` and `disabled` are intentionally low-contrast: use them for icons, dividers and disabled controls only,
never for body text.

## Typography

* **Open Sans** for all apps (built into Power Apps).
* **Segoe UI** for the Arabic edition, for complete Arabic glyph coverage and right-to-left rendering.
* Weight and size are set per control; headings use `FontWeight.Semibold`.

## Usage rules

1. **Primary actions** (Submit, Create, Save): `primary` fill, white text, `primaryDark` pressed state.
2. **Headers and app bars**: `primaryDark` fill with white text. Secondary frames use `graphite`.
3. **Status chips**: tint background (`successTint`, `warningTint`, `dangerTint`, `primaryTint`) with the matching
   solid colour for text; use `warningDark` for warning *text* because `warning` is too light on white.
4. **Hover / pressed states** are derived with `ColorFade` from the control's own fill (see
   [Shape and interaction](#shape-and-interaction)) rather than introducing new colours.
5. **Errors**: `danger` for borders and messages. The apps no longer use the named `Color.Red`.
6. **Text** is `ink` on light surfaces and white on `primary`, `primaryDark`, `graphite`, `success` and `danger`.
   Use `muted` for captions and helper text.

## Shape and interaction

Version 1.2 adds a shared set of shape, state and accessibility rules. They are applied and enforced by
[`scripts/modernize.py`](../scripts/modernize.py), so new screens inherit them automatically.

| Element | Standard |
|---|---|
| **Text inputs** | 8 px corners, border no thicker than 2 px, 3 px `primary` focus ring |
| **Drop-downs, combo boxes, date pickers** | 3 px `primary` focus ring |
| **Buttons** | Existing pill buttons keep their radius; square buttons get 8 px corners; borders are never thicker than 2 px |
| **Hover / pressed** | Fill darkens by 10 % on hover and 20 % on press, derived from the button's own `Fill`; text keeps its colour |
| **Decorative banners** | Disabled, text-less buttons used as banner strips are left untouched |
| **Icons and arrows** | Clickable icons get an `AccessibleLabel` and a matching `Tooltip` (Back, Next, Refresh, Search...) |
| **Buttons with text** | `AccessibleLabel = Self.Text`, so screen readers announce the visible label |
| **Text contrast** | Any text-on-fill pair below 4.5:1 is switched to white or ink, whichever reads better |
| **Disabled buttons** | Soft grey fill (`borderLight`) with `disabled` text, instead of a heavy dark grey |
| **Input comfort** | 12 px left/right padding on inputs at least 120 px wide; teal hover border |
| **Headings** | Bold labels are semibold |
| **Pickers, toggles, radios** | Chevrons, selection, hover, selected dates, the "on" state and the radio dot use the brand colours instead of Studio's defaults |
| **Errors** | Every app has an `App.OnError` handler that traces the technical message and shows a friendly notification |

Corner radius scale: **8 px** for inputs and small buttons, **pill** (radius greater than half the height) for primary
call-to-action buttons.

> **Known limitation.** Classic drop-downs, combo boxes and date pickers have no corner-radius property, so they keep
> square corners next to the rounded text inputs. Their colours, borders and focus rings match. Replacing them with the
> modern controls in Studio removes the difference (see [`CODE_REVIEW.md`](CODE_REVIEW.md#9-replace-classic-pickers-with-modern-controls)).

### Imagery

All artwork is generated and brand-neutral:

* **Brand mark**: a gradient squircle holding an open ring and a check, which suits inspection, approval and
  compliance workflows.
* **Backgrounds**: soft mesh gradients with a fine grain; light variants for content screens and deep teal-to-ink
  variants for hero and mobile screens.
* **Platform mark**: three overlapping discs in `graphite`, `success` and `primary`.

### Adopting named formulas (optional)

Colours are still literal `RGBA(...)` values in the Power Fx so that each app stays self-contained. To manage
the palette from one place inside Studio, define the tokens once as named formulas in `App.Formulas` and refer to
them by name:

```powerfx
clrPrimary = RGBA(15, 118, 110, 1);
clrPrimaryDark = RGBA(11, 79, 74, 1);
clrDanger = RGBA(198, 40, 40, 1);
```

See [`CODE_REVIEW.md`](CODE_REVIEW.md#1-replace-hard-coded-colours-with-named-formulas) for the migration plan.

## Applying or changing the palette

```bash
# edit design/tokens.json, then rewrite every colour literal in src/ to the nearest token
python scripts/retheme.py --src src

# check only (this is what CI runs); exits 1 if any source file drifts from the tokens
python scripts/retheme.py --src src --check

# apply or verify the shape, state and accessibility standards
python scripts/modernize.py --src src
python scripts/modernize.py --src src --check

# refresh the preview image above
python scripts/generate_palette_preview.py
```

`retheme.py` rewrites `RGBA(r, g, b, a)` literals in `*.yaml`, `CanvasManifest.json` and `Themes.json`, keeping
the alpha value. Pure white and fully transparent values are left alone. In `Themes.json` only the exact app
tokens are replaced, so the built-in Studio theme presets stay available in the theme picker.
