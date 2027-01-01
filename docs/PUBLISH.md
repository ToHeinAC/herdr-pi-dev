# Publishing an app

`/publish <target>` turns this into a plan for your project and rechecks prices and rules.
Figures below were read on 2027-01-01. "(secondary)" means from a blog or search summary, not the
vendor's page; "(unchecked)" means from model knowledge only.

## Pick the target

| Need | Choose | Yearly cost |
|---|---|---|
| Anyone with a browser, fastest updates | Web app on a VPS | about 80–180 USD plus domain |
| Phone icon without app stores | Web app as PWA (manifest, icons, HTTPS) | none extra |
| Works offline or on local files, PC/Mac | Desktop app (PySide6) | 0–99 USD |
| Store presence, notifications, sensors | Native app | 25 USD once (Android), 99 USD (iOS) |

Default: web first, PWA next, stores only when users ask.

## Before any release

- [ ] Gate passes; `/security-review` done; no secrets in the repo or image; `.env` on the server only.
- [ ] Errors logged without personal data; backup of the data and a tested restore; a rollback step.
- [ ] Licenses of dependencies allow distribution (`uv tree`).
- [ ] **Legal (Germany/EU, unchecked, not legal advice):** Impressum (§5 DDG) for anything beyond
  purely private use; privacy notice (GDPR Art. 13) and a processing agreement (AVV) with the host;
  consent before non-essential cookies or tracking; app stores ask for your DSA "trader" status;
  the Cyber Resilience Act requires reporting exploited vulnerabilities since 2026-09-11 and
  applies in full from 2027-12-11 to commercial software products.

## Web on a Hostinger VPS

You need a **VPS**: Hostinger's managed web hosting is advertised for Node.js only, not Python.

| Plan ([page](https://www.hostinger.com/vps-hosting)) | Size | Promo → renewal per month |
|---|---|---|
| KVM 1 (enough to start) | 1 vCPU, 4 GB | 6.49 → 11.99 USD |
| KVM 2 | 2 vCPU, 8 GB | 8.79 → 14.99 USD |

Promo prices are for 24 months paid upfront. A VPS will not run a useful LLM for your users.

1. **You:** order KVM 1 with an EU location, template "Ubuntu with Docker". Add your SSH key
   (`cat ~/.ssh/id_ed25519.pub`; create one with `ssh-keygen -t ed25519`).
2. **You:** buy a domain and point an `A` record at the server's IP.
3. **You, on the server:** `ssh root@<ip>`, then `ufw allow OpenSSH && ufw allow 80,443/tcp &&
   ufw enable`, `apt update && apt upgrade -y`, and set `PasswordAuthentication no` in
   `/etc/ssh/sshd_config`. Docker-published ports bypass ufw: publish only 80 and 443.
4. **Claude:** make the app serve HTTP on `0.0.0.0:8000` and set `CMD` in `deploy/Dockerfile`.
5. **You:** `git clone` the repo on the server (deploy key), create `.env` there, then
   `DOMAIN=app.example.com docker compose -f deploy/compose.yaml up -d --build`.
   Caddy gets the HTTPS certificate itself.
6. Check `https://app.example.com`, `docker compose -f deploy/compose.yaml logs`.
7. Update: `git pull` and the same `up` command. Rollback: `git checkout <last tag>`, same command.

Anything not meant for the whole internet needs a login (Streamlit has none by default). The
`deploy/` files have not been built or run yet: Docker is not installed on the build machine.

## Desktop (PC and Mac)

PySide6 for the UI, [Briefcase](https://briefcase.readthedocs.io) or PyInstaller to package
(unchecked). Build each OS on that OS, for example with a GitHub Actions matrix.

- **macOS:** Apple Developer Program, [99 USD/year](https://developer.apple.com/programs/whats-included/);
  sign with "Developer ID", notarize with `xcrun notarytool submit --wait`, then
  `xcrun stapler staple` (unchecked). Without it users get a Gatekeeper warning.
- **Windows:** Microsoft Store registration is
  [free for individuals](https://blogs.windows.com/windowsdeveloper/2025/09/10/free-developer-registration-for-individual-developers-on-microsoft-store/)
  and the Store signs MSIX packages (unchecked). Outside the Store you need a code-signing
  certificate; Azure Artifact Signing was not open to individuals in the EU (secondary).
- **Without either:** a zip on a GitHub release with checksums, fine for yourself and testers.

## Android

1. Start as PWA. For a real app: Flet (stays in Python) or React Native/Expo (unchecked).
2. Play Console account, 25 USD once (secondary).
3. Personal accounts need a [closed test with 12 testers for 14 days](https://support.google.com/googleplay/android-developer/answer/14151465)
   before production; review then usually takes up to 7 days.
4. New apps and updates must [target API 36](https://support.google.com/googleplay/android-developer/answer/11926878).
5. Upload a signed `.aab`; back up the upload key; fill in data safety and privacy URL.
6. Sideloading: Google's developer verification rolls out globally from 2027; unverified apps
   need an extra user step, `adb install` stays possible (secondary).

## iOS

1. PWA first: "Add to Home Screen" in Safari needs no account.
2. Apple Developer Program 99 USD/year; build with Xcode on your Mac.
3. Test with TestFlight, then App Store Connect: privacy details, screenshots, review.
4. A wrapped website is likely to be rejected
   ([guideline 4.2](https://developer.apple.com/app-store/review/guidelines/)): it needs real
   app features.
