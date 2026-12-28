# BNBC Navigator 2020 — Android v2.2

Offline code reference for civil engineers and architects. This complete source package contains the offline reader, all 2,464 original-page images, searchable indexes, editable app source, tests, build tools, and the GitHub Actions workflow. No Android SDK is required by the existing Python-based APK builder.

## Publish with GitHub Desktop (Windows or macOS)

1. Extract this source ZIP. It contains a single folder, `BNBC_Navigator_v2.2_Source`, with the complete project. Do not commit the enclosing ZIP or the compiled APK.
2. Open GitHub Desktop and sign in. For a repository already created on GitHub, choose File → Clone repository, select it or enter its URL, choose a local directory, and clone. If it is already cloned, select it and fetch/pull the latest changes. If you have no repository, first create an empty private repository on GitHub (or use GitHub Desktop to create one and publish it).
3. Choose the `version-2` branch from Current branch, or create a new branch with that name from the existing main branch if it does not exist.
4. In Desktop use Repository → Show in Explorer (Windows) or Show in Finder (macOS). Copy the **contents** of the extracted source folder into the root of the cloned repository. Preserve the existing hidden `.git` folder; include the supplied `.github`, `.gitignore`, and `.gitattributes`. Replace matching files only as appropriate for the version update; if your repository has other changes, review them before replacing.
5. Confirm that `build.py`, `version.json`, `assets/pages/0001.webp`, `assets/pages/2464.webp`, and `.github/workflows/ci.yml` are directly in the repository root or its intended subdirectories, not nested inside another source folder.
6. Review the Changes panel in GitHub Desktop. Commit with the summary: `Release BNBC Navigator v2.2 source`. Choose Publish branch (if new) or Push origin (if already published). Wait for the push to finish.
7. On GitHub, check the branch and the Actions workflow. If preferred, open and merge a pull request into main after successful tests.
8. To distribute the supplied original-certificate APK, open Releases → Draft a new release on GitHub.com. Create tag `v2.2` targeting the pushed version-2 branch (or main after merging). Name the release `BNBC Navigator v2.2`, paste `docs/RELEASE_NOTES_v2.2.md`, and attach the separately supplied APK under release assets. Save as a draft or mark as a pre-release until Android hardware testing and distribution rights are confirmed. Do not use the auto-generated source-code ZIP as an Android installer.

The full source folder is over 100 MB, but the largest individual file is under 6 MB. Normal GitHub Desktop pushes are suitable; no Git LFS is required. GitHub rejects regular Git files above 100 MiB, including the full APK. Releases accept individual assets smaller than 2 GiB. The private signing key is never part of the source archive. Keep the repository private until source and portrait redistribution rights are confirmed.

See the release notes and packaging details in `docs/RELEASE_NOTES_v2.2.md`.

## GitHub Actions

The `.github/workflows/ci.yml` workflow runs on the relevant branch pushes, pull requests and manual dispatch.
Open **Actions → Build and verify BNBC Android APK → Run workflow** and choose **development**. On success, open the run and download **BNBC-Navigator-development-test-key** from Artifacts, then extract the APK from the artifact ZIP.

Development artifacts intentionally use a newly generated test signature. They are standalone test installs and cannot update the original v1 APK. Do not use a development key as the production signature.

The original-signature workflow is manual and requires two encrypted repository Actions secrets, `BNBC_RELEASE_KEY_BASE64` and `BNBC_RELEASE_CERT_BASE64`, containing the base64 encodings of the original v1 PEM key and matching certificate. The original private key is intentionally not part of this source ZIP. You must arrange a secure handoff of that original key before using this mode, or have the original signing environment build v2. The workflow checks the public v1 certificate and fails rather than producing a mismatched release. Never paste any private key into an issue, source file, commit, or workflow.

## Build locally

Requires Python 3.10+, Node.js 18+ and OpenSSL on PATH (Git Bash or Linux/macOS are simplest). No Android SDK or npm dependencies are needed.

From the extracted project folder:

```bash
python scripts/check_content.py
node test_app.js
python scripts/create_dev_key.py
python build.py dist/BNBC_Navigator_DEV.apk
python tests/verify_apk.py dist/BNBC_Navigator_DEV.apk
```

If Python is named `python3`, substitute it in the commands. The key-generation script refuses to overwrite existing signing material. Reuse the local development key for repeat test builds if desired. Development builds do not share the original release signature. Android device installation may require the standard sideload flow; don't bypass Play Protect or other security warnings.

The builder accepts `BNBC_SIGNING_KEY` and `BNBC_SIGNING_CERT` environment variables for paths to the matching original signing files. A correct in-place release update also needs incremented `versionCode` and unchanged package ID.

## What to edit

| Path | Purpose |
| --- | --- |
| `assets/app.js` | Reader, search, reference resolution, bookmark, docking, translation and navigation behavior |
| `assets/style.css` | Responsive visual styling |
| `assets/index.html` | Main UI layout |
| `assets/sketches.js` | Original engineering sketch renderer |
| `assets/data/guides.js` | Editable sketches, comparisons, grey/scope notes, glossary and plain-language explanations |
| `assets/data/code.js` | Generated code page/chapter/clause/caption index |
| `assets/data/overlays.js` | Generated original-page tappable-reference geometry |
| `assets/pages/` | All 2,464 original source page images |
| `assets/images/` | Supplied developer photographs |
| `build.py` | SDK-free Android WebView APK wrapper and v2 signing |
| `version.json` | App version code/name and SDK targets |
| `test_app.js` | Mock-DOM navigation and study-aid regression tests |
| `scripts/check_content.py` | Offline asset/index validation |
| `tests/verify_apk.py` | APK signature, manifest, DEX, ZIP and bundled bytes validation |
| `docs/V2_REVIEW.md` | On-device and engineering QA checklist |

## Regenerating the source index (optional)

Only needed if the original content or overlay indexing must change; don't rerender pages just to fix UI. Obtain the exact user-supplied PDF, place it in `input/Bangladesh-National-Building-Code-2020-compressed.pdf`, then run:

```bash
python -m pip install -r requirements-content.txt
python scripts/extract_text.py
python index_code.py
python overlay_index.py
python scripts/check_content.py
```

For a full rebuild of page imagery, run `python render_png.py`, then `python optimize_pages.py`. These are computationally expensive (2,464 pages). Re-run the tests and inspect original-page overlays against regenerated images. The original PDF and duplicate PNG intermediate pages are excluded from Git. The existing bundled WebP assets and indexes are sufficient for every ordinary build.

## Baseline and limitations

This is a reference beta. It includes the full original supplied code, 49 chapters, 61 appendices, 6,923 original-page reference overlays, 38 source-linked sketch guides, six comparison/context entries, six grey-area/scope notes and selected English/Bengali study aids. It is not a complete Bengali translation, an exhaustive ACI/ASCE audit, or a certified engineering tool. APK signatures and offline navigation logic can be tested automatically, but these tests do not replace testing on Android hardware or professional engineering review.

**Credits supplied by the requester:** Ahmed Imran Kabir, Assistant Professor, United International University, Bangladesh (APP BUILDING & DEVELOPMENT); Soumya Suhreed Das, Assistant Professor, Stamford University, Bangladesh (APP TESTING AND CORRECTIONS role). See `docs/CONTENT_AND_RIGHTS.md` regarding source materials and distribution.
