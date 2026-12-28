# BNBC Navigator 2.0 — reading improvements
The code data, original page images, clause and figure references, developer portraits, guide illustrations, appendices, comparison notes and glossary are unchanged.

## Reader
- Focus (default): compact reader header/footer without main dashboard/navigation.
- Standard: original app navigation available.
- Fullscreen: document fills the app viewport. Hide the floating controls with the minus button, then use the small menu handle to reveal them. Android status/navigation bars may remain.
- Tap the menu to open the dashboard with page jump, mode, source link, viewing mode, fit, zoom, reference, appendix and study tools. Tap X or the dimmed area to close.
- Fit width, whole page or height. Pinch to zoom. At zoomed-in width, drag to pan; horizontal edge swipes can turn pages.
- Pen button toggles highlight mode. Drag along text in the original-page image; ink is saved on the device. Undo or clear this page in the dashboard. Marking is deliberately separate from page swiping and link activation.
- Return and Reference forward preserve page/marker/zoom/position, work for same-page and nested references, and don't depend on Android's hardware Back button.

## Device acceptance test
1. Search Part VI 2.3.13.1 and open PDF page 545. Zoom and scroll so the reference to 2.3.13.5 is visible. Tap that precise link. Confirm PDF page 546 and target clause. Tap Return; confirm original viewport. Tap Reference; confirm target. Repeat with nested references and with same-page targets.
2. Tap dashboard menu and X. Switch Standard, Focus, Fullscreen. In Fullscreen hide/reveal floating tools. Test screen rotation and large system font.
3. At fit width, swipe left and right. Pinch with two fingers to magnify. Pan within a zoomed page. Swipe from edge and check page changes only as intended.
4. Enable marker mode; drag along a line; confirm mark remains over same original page when zooming and on leaving/returning. Undo. Reload; confirm saved highlights/preferences.
5. Verify chapter index, linked text, simplified explanations, appendix dock/undock, bookmarks and bilingual settings.
6. Install over v1 using the same original signing certificate, verify existing saved bookmarks/settings retained. Test on a physical Android phone.

Automated integrity and simulated DOM/gesture tests pass; real-device layout and touch interaction still require testing. Optional tests/test_reader_browser.js is available for a machine with Chromium & Playwright installed.

### Version 2.2
Tap the fullscreen icon to enter Android immersive reading. Both system bars are hidden (swipe the system edge to temporarily reveal them). The floating rotate button requests landscape or portrait, including while fullscreen. Landscape uses page-width reading unless you have custom zoom, while portrait fullscreen uses fill-height reading. Whole page, width and height fits are available in the floating dashboard. Page proportions are preserved; fill-height on a tall device may require horizontal panning. Hide the floating controls using the minus button, and use the small menu button to restore them. Android can override orientation requests on large screens or in some windowing modes. Leaving the reader restores the device's normal orientation behavior.
