# Code review

A static review of the Power Fx in `src/`, generated with [`scripts/audit.py`](../scripts/audit.py). The numbers
below describe release 1.4.0.0; run the script to refresh them.

```bash
python scripts/audit.py
```

| App | Files | Lines | Default-named controls | Hard-coded colours | `Set()` globals | Collections | `Concurrent` | `IfError` | `OnError` | Notify after `SubmitForm` | Delegation candidates | Formulas > 40 lines | Accessible labels |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `EmployeeLoanRequest` | 12 | 14920 | 163 | 2239 | 19 | 21 | 3 | 0 | 1 | 1 | 8 | 1 | 34 |
| `HRLetter_SelfService` | 8 | 13100 | 126 | 1779 | 34 | 16 | 2 | 0 | 1 | 3 | 2 | 3 | 27 |
| `MaintenanceTraceability_ArabicEdition` | 7 | 2964 | 92 | 229 | 15 | 0 | 0 | 0 | 1 | 0 | 2 | 0 | 15 |
| `MaintenanceTraceability_MobileApp` | 8 | 2407 | 127 | 270 | 10 | 9 | 0 | 0 | 1 | 0 | 0 | 0 | 12 |
| `MaintenanceTraceability_WebPortal` | 7 | 4431 | 208 | 496 | 17 | 11 | 0 | 0 | 1 | 0 | 10 | 2 | 14 |
| `SafetyBarriers_AdminPortal` | 8 | 5253 | 140 | 313 | 83 | 140 | 7 | 0 | 1 | 0 | 37 | 11 | 25 |
| `SafetyBarriers_InspectionApp` | 7 | 2286 | 79 | 370 | 33 | 64 | 1 | 0 | 1 | 0 | 12 | 0 | 22 |
| `SafetyInspection_MobileApp` | 9 | 5410 | 164 | 352 | 66 | 83 | 1 | 0 | 1 | 0 | 6 | 10 | 40 |
| **Total** | **66** | **50771** | **1099** | **6048** | **277** | **344** | **14** | **0** | **8** | **4** | **77** | **27** | **189** |

> The checks are heuristics. "Delegation candidates" are formulas that *may* run into SharePoint delegation limits;
> confirm each one in Studio, where the delegation warnings (blue underline) are authoritative.

## Improved in 1.2 to 1.4

These were safe to apply mechanically and are enforced by `scripts/modernize.py` and CI.

| Area | Change |
|---|---|
| **Error handling** | `App.OnError` in all eight apps traces the technical message and shows a friendly notification, so unhandled errors no longer surface as raw formula errors. |
| **Accessibility** | 189 controls now carry an `AccessibleLabel`: buttons expose their text, clickable icons and arrows have labels and tooltips. Every input, drop-down, combo box and date picker has a 3 px focus ring. |
| **Interaction** | One hover/pressed rule for all buttons, derived from each button's own fill, and a soft disabled state. |
| **Readability** | 58 text-on-fill pairs that fell below 4.5:1 contrast after the first palette pass were repaired (for example ink text on a graphite fill, 1.7:1). |
| **Palette completeness** | Drop-downs, combo boxes, date pickers, toggles and radios no longer fall back to Studio's blue/orange defaults; buttons without an explicit fill get the brand colour. |
| **Standalone packaging** | Each solution owns its connection references and flows (the loan app no longer shares a flow with the HR app), and CI proves it. |
| **Maintainability** | Heavy 5-10 px button borders reduced, corner radii normalised, and design standards covered by unit tests and a CI gate. |

## Backlog

Ordered by value. These change application behaviour or need live data, so they should be done in Studio, one app at
a time, with the release checklist in [`DEVELOPMENT.md`](DEVELOPMENT.md).

### 1. Replace hard-coded colours with named formulas

**Finding:** 5 705 `RGBA(...)` literals across the apps. Changing a colour means editing thousands of properties; the
repository relies on `scripts/retheme.py` to do it safely.

**Fix:** define the palette once in `App.Formulas` and refer to it by name.

```powerfx
clrPrimary = RGBA(15, 118, 110, 1);
clrPrimaryDark = RGBA(11, 79, 74, 1);
clrDanger = RGBA(198, 40, 40, 1);
```

Then replace `RGBA(15, 118, 110, 1)` with `clrPrimary` per screen using Studio's **Find and replace** (Ctrl+H).
Start with the two largest apps (`EmployeeLoanRequest`, `HRLetter_SelfService`: about 3 900 literals).

### 2. Confirm submissions before reporting success

**Finding:** four buttons call `SubmitForm(...)` and immediately `Notify("... submitted successfully")` and
navigate, so the user sees success even when the save fails (the submit is asynchronous).

| File | Line |
|---|---|
| `EmployeeLoanRequest/Src/Create New Request.pa.yaml` | 1773 |
| `HRLetter_SelfService/Src/HRRequestForm.pa.yaml` | 52 |
| `HRLetter_SelfService/Src/HRRequestFormCodeEdit.pa.yaml` | 52, 2634 |

**Fix:** keep only `SubmitForm(Form)` on the button and move the follow-up to the form:

```powerfx
// Form.OnSuccess
Notify("Your request has been submitted successfully", NotificationType.Success);
Navigate(HomeScreen, ScreenTransition.Fade)

// Form.OnFailure
Notify("Your request could not be saved. Please try again.", NotificationType.Error)
```

### 3. Wrap writes in `IfError`

**Finding:** no `IfError` in the code base, and 48 `Patch` calls plus 9 flow `.Run()` calls. Failures are only caught by
the new global `OnError` handler.

**Fix:** wrap the writes whose failure the user should recover from, for example:

```powerfx
IfError(
    Patch('HR Letter List', LookUp('HR Letter List', ID = varItem.ID), {Status: "Approved"}),
    Notify("Could not update the request: " & FirstError.Message, NotificationType.Error),
    Notify("Request approved", NotificationType.Success)
)
```

Three `If(IsBlank(Patch(...)), ...)` blocks in `GalleryDetails.pa.yaml` and `LegalGalleryDetails.pa.yaml` test the
result of a write; `IfError` states that intent more clearly.

### 4. Slim down `App.OnStart`

**Finding:** `OnStart` is 241 lines in `HRLetter_SelfService`, 173 in `EmployeeLoanRequest`, 87 in
`SafetyInspection_MobileApp`, with 277 `Set()` globals overall and only 14 `Concurrent` calls for 344 collection
statements.

**Fix:**

* Group independent `ClearCollect` calls in `Concurrent(...)` to cut start-up time.
* Move constants and derived values (current user, role flags, colours) to named formulas in `App.Formulas`; they
  are evaluated on demand and cannot go stale.
* Set `App.StartScreen` instead of navigating from `OnStart`.

### 5. Review delegation candidates

**Finding:** 77 formulas combine `Filter` with `Lower`, `Left`, `in`, `Search` or `CountRows(Filter(...))`.
Hot spots: `SafetyBarriers_AdminPortal` (`BarcodeScanner`, `Dashboard`, `ItemDashboard*`) and
`MaintenanceTraceability_WebPortal/Counter`.

**Fix:** push filters to the data source (`StartsWith`, equality on indexed columns), replace `CountRows(Filter())`
with a view or a flow-maintained counter, and raise the data-row limit only as a stop-gap.

### 6. Adopt a naming convention

**Finding:** 1 099 controls keep Studio's default names (`Label1_7`, `Button2_3`).

**Fix:** use a prefix scheme (`btnSubmit`, `lblTitle`, `txtSearch`, `galRequests`, `icoBack`) and rename in Studio so
references update automatically. Do not rename by editing YAML.

### 7. Extract repeated UI into components

Headers, back arrows and footers are copied between screens (for example the 36 back arrows). A component library
would make future visual changes one edit instead of dozens.

### 8. Split very long formulas

27 properties exceed 40 lines, mostly `OnSelect` handlers in `SafetyBarriers_AdminPortal` and
`SafetyInspection_MobileApp`. Move reusable logic into named formulas or custom behaviour components.

### 9. Replace classic pickers with modern controls

Classic drop-downs, combo boxes and date pickers cannot have rounded corners, so they sit next to rounded text inputs
with square corners (16 screens mix both). The modern Fluent controls support a radius and give a larger touch target.
Replace them screen by screen in Studio and keep the data-card bindings.
