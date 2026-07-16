# HIB-CHB-Finals-2026

Private collaborative repository for the HIB CHB 2026 finals event.

## Event

- Event title: `HIB-CHB-Finals-2026`
- Start: August 15, 2026 09:00 Asia/Jakarta
- End: August 15, 2026 17:00 Asia/Jakarta
- Stored in `.gzevent` as UTC: `2026-08-15T02:00:00Z` to `2026-08-15T10:00:00Z`

## Purpose

This repository is intended for problem setters to clone, branch, and open pull requests against a single finals event.

The repository is compatible with the `dimasma0305/GZCTF` repo-binding flow:

- `.gzevent` at repo root defines the event
- every `challenge.yml` under the root category directories is imported
- hidden directories such as `.example/` and `.structure/` are skipped by the importer

## Categories

- `Reverse`
- `Pwn`
- `Crypto`
- `Forensics`
- `Blockchain`
- `Web`
- `AI`
- `OSINT`
- `Misc`
- `Game Hacking`
- `Hardware`
- `Mobile`
- `PPC`
- `Pentest`

## Collaboration

- Fork the repository or create a branch from the private origin if your access model allows it.
- Add or update challenges directly under `<Category>/<challenge-slug>/`.
- Keep `challenge.yml`, `dist/`, and `solver/` in sync.
- Open a pull request with a short validation summary.

See [CONTRIBUTING.md](./CONTRIBUTING.md) for the required layout and PR notes.
