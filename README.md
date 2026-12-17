# Meta Muse — Public Prompts, Skills, Connectors & Docs Export (2026-12-12)

This repository is a browsable Git mirror of the plain-text prompt, skill, connector documentation/manifest, and policy documentation files exported from a freshly reset Meta Muse VM on 2026-12-12.

- **Archive.org mirror:** https://archive.org/details/muse-prompts-docs-skills-2026-12-12 (`muse-prompts-docs-skills-2026-12-12.zip`)
- **Archive.org zip SHA-256:** `e07cd3fdab32e9e7cdf755672e806ea80615bcca50feee37c07443727cee1eec`

*(Every Muse file in this repo is byte-for-byte identical to the Dec 12 Archive.org zip; only this `README.md` and its entry in `SHA256SUMS.txt` were updated for the Codeberg mirror.)*

## Contents
- `system_prompt.md` — Muse system prompt
- `docs/` — VM docs (`data-handling.md`, `privacy-and-credentials.md`, `browser.md`, `connectors.md`, `self_improvement.md`, `regulations/`, `devices/`)
- `skills/` — Built-in Muse skills (`/opt/muse/skills/`)
- `connectors/` — Plain-text connector documentation and YAML manifests (`/opt/hatch/connectors/`)
- `opt-hatch-prompts/` — Prompt templates and manifest (`/opt/hatch/prompts/`)
- `opt-muse-assets/` — Cited reference files (`off-the-record.html`, `browser-booking.md`)
- `SHA256SUMS.txt` — SHA-256 checksum for every file in this repository

## Intentionally Excluded
- Personal account data, user files, feed runs, locale/timezone config, and credentials
- Compiled connector binaries / CLI executables and proprietary runtime source trees (only the plain-text connector docs and YAML manifests are included here; if any security researcher needs additional context or verification details, feel free to reach out on Reddit at `u/notaMuseDMeta`)

## Verify Integrity
```bash
sha256sum -c SHA256SUMS.txt
```
