# GitHub Desktop checklist

- [ ] Clone/open the existing repository; fetch/pull and select version-2.
- [ ] Copy source folder CONTENTS to the clone root, including .github, .gitignore and .gitattributes.
- [ ] Never copy the source ZIP, APK, or a private signing key into the Git folder.
- [ ] Verify version.json says 2.2 and there are 2,464 WebP pages in assets/pages.
- [ ] Review changed files and commit, then publish branch/push origin.
- [ ] Wait for GitHub Actions development build to pass. Development test-signed APKs cannot update the original release APK.
- [ ] Optional: open a pull request and merge the version-2 branch into main when ready.
- [ ] Draft v2.2 release on GitHub.com with the correct branch/commit as tag target.
- [ ] Attach the already signed release APK provided separately and paste the release notes.
- [ ] Confirm the file appears under Assets; test the installation and reader on Android.
- [ ] Keep the repository private until permission for redistribution is confirmed.
