# Changelog

## 1.0 — baseline
- Offline reference to all 2,464 pages in the supplied BNBC 2020 source; 10 parts, 49 chapters, 61 appendices.
- Clause search and reference resolution, original-page overlays, bookmark persistence and appendix docking.
- English/Bengali interface and selected bilingual editorial study notes, 38 source-linked sketch guides, six comparison/context entries and six scope/grey-area notes.
- Android target API 36, min API 24, no requested Android permissions.
- Known limitations: automated reference indexing is not an exhaustive verified crosswalk; the complete Bengali translation and standards review remain outstanding. Real-device and professional engineering validation remain outstanding.

## 2.0 — reader update
- Default Focus reading mode; Standard and Fullscreen modes, collapsible dashboard, hideable fullscreen overlay controls and persisted preferences.
- Dedicated Return and Reference forward actions; preserve original PDF page, clause, zoom, reader mode and scroll position, including same-page and nested reference jumps.
- Swipe left/right to turn pages, pinch to zoom original page, drag to pan, fit width/whole page/height and zoom controls.
- Toggleable marker mode, drag over original-page lines, locally saved per-page highlights, undo, and clear with confirmation.
- Complete v1 content and package ID preserved; version code 2, version name 2.0, original release certificate retained.
- Verified with simulated DOM and pointer regression tests; actual Android hardware testing remains outstanding. Fullscreen fills the app area; Android system bars may remain.


## 2.1 — icon, developer credit and exit confirmation
- Use the supplied teal building artwork as the Android launcher icon and the in-app brand.
- Developer testing credit now reads “App testing and corrections”.
- Native Android Back opens an Exit app / Cancel confirmation. Cancel leaves the reading position intact; Exit closes the activity. Android Home, switching apps and operating-system forced termination are not intercepted.
- All v2.0 reader features, source code pages, package ID and release certificate preserved.

## 2.2 — immersive PDF and rotation
- Matching developer-role badges, including **APP TESTING AND CORRECTIONS**.
- Android system bars are hidden in fullscreen; swipe from a system edge to temporarily restore them.
- Fullscreen portrait reading defaults to fill height; the dashboard offers whole page, fit width and fill height without distorting the original page.
- Native portrait/landscape toggle in the original-page reader and fullscreen controls. Orientation changes preserve the current page and reference; leaving the reader releases the orientation request.
- Version code 4, target API 36, minimum API 24, original package ID, icon and signing certificate retained. All 2,464 source pages retained.
