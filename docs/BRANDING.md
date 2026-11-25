# Branding and image assets

The images in this repository are **neutral, generated artwork** drawn in the [design system](DESIGN_SYSTEM.md)
palette. They contain no corporate logos, trademarks or photography, so the repository can be shared publicly.

## Image resources

| Resource name | Description |
|---|---|
| `Company Logo` | Wide canvas holding the brand mark, bundled with the maintenance and safety apps |
| `Platform Logo` | Three-disc (graphite, green, teal) platform mark shown in the maintenance and safety apps |
| `Brand Icon` | Square icon bundled with the Arabic edition |
| `Fire Extinguisher Icon` | Fire-safety pictogram bundled with the Arabic edition |
| `HR letter bg` and the other background resources | Screen backgrounds: soft mesh gradients, layered teal waves and fine grain |

The app tile of each solution (`CanvasApps/*_BackgroundImageUri`) shows the brand mark: a teal squircle holding an open
ring and a check.

## Applying your own identity

Do this in **your tenant**, not in this repository, so brand assets stay private:

1. Open the app in Power Apps Studio and go to **Media**.
2. Select the image resource (for example `Company Logo`) and choose **Replace**.
3. Keep the resource name so existing `Image:` formulas keep working.
4. Save and publish.

If you maintain a private fork, add your logo files under the matching `src/<app>/Assets/Images/` folder using the
same file names. Keep each logo's aspect ratio close to the placeholder's to avoid distortion.

## Third-party content

The QR-scanner pictograms bundled with the safety apps are generic icons that were recoloured to the palette. If you redistribute this repository commercially, replace
them with icons whose licence you control.
