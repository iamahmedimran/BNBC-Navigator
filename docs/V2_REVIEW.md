# Version 2 review checklist

Baseline: v1.0, package bd.bnbc.navigator, Android target API 36. Track each item as a GitHub issue using the bug template.

## App testing
- [ ] Install on real Android devices (including Android 16 and older supported OS versions).
- [ ] Confirm text scaling, display cutouts, navigation bars, touch targets and orientation.
- [ ] Check pinch-zoom/readability, search, bookmark persistence and appendix dock/undock.
- [ ] Check original-page overlays against source references; confirm ambiguous references require user selection.
- [ ] Check English/Bengali switch, font rendering and no truncated Bengali text.
- [ ] Verify developer photos and the supplied roles.
- [ ] Verify offline access to all 2,464 original pages.
- [ ] Test update from v1 with the original release signature; do not release a development-signed APK as a production update.

## Engineering content review
- [ ] Review cross-reference targets individually, especially multiple Part/Chapter number collisions, table/figure/equation references and appendices.
- [ ] Review diagrams for clarity and fidelity; they are teaching sketches, not construction details.
- [ ] Audit ACI 318-11/ASCE comparisons against authorized exact editions and full source clauses; separate edition differences from confirmed technical differences.
- [ ] Distinguish ambiguous provisions, exclusions and genuine code silence; record scope, source, reviewer and date.
- [ ] Expand simplification and Bengali explanations with professional review. Label editorial explanations separately from the official code.
- [ ] Record original PDF physical page numbers, printed folio and clause for each changed note.
- [ ] Review content permissions before public distribution.

## Release gate
- [ ] Increment versionCode in version.json, update versionName and the visible app version string.
- [ ] Run content checks, logic tests, APK verification and on-device tests.
- [ ] Keep package ID unchanged for in-place updates; use the original signing key securely.
- [ ] Record reviewed changes in CHANGELOG.md.
