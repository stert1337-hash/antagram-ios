# Antagram iOS — build patch repo

This repository does NOT contain the 1.1 GB Telegram-iOS source (pushing it
directly fails on shallow-object mismatch). Instead it holds:

- `patch/antagram.patch` — the Antagram rebrand changes (name, icon, bundle id)
- `.github/workflows/build-ipa.yml` — clones Telegram-iOS upstream on the macOS
  runner, applies the patch, injects api keys from GitHub Secrets, and builds
  the IPA.

## Required GitHub Secrets

| Name | Value |
|---|---|
| `ANTAGRAM_API_ID` | your api_id from my.telegram.org |
| `ANTAGRAM_API_HASH` | your api_hash (32 hex chars) |

Never commit these to the repo.

## Run

Actions → **Antagram IPA Build** → Run workflow. Download `Antagram-ipa` artifact.