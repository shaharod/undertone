# Undertone

A music player for iOS that plays from Apple Music and learns, in real time,
the pattern behind what you keep, skip, search and replay - and uses it to
choose what plays next. *Study the listener, not the songs.*

**Status:** Phase 0 — setup & data.

## Repository layout

| Path | Contents |
|---|---|
| `docs/` | Project context, decisions, design notes |
| `data/` | Listening data — **local only, never committed** (see `data/README.md`) |
| `notebooks/` | Exploration, numbered in order |
| `src/undertone/` | Reusable Python code (data, models, evaluation) |
| `models/` | Trained models — not committed |
| `ios/` | The iOS app (from Phase 2) |

Full context: [`docs/undertone-project-context.md`](docs/undertone-project-context.md)

## Roadmap

0. Setup & data
1. Prove the idea (offline models on listening history)
2. Basic player (MusicKit playback, search, event logging)
3. Real-time model
4. Polish, on-device model, Discover

## Versioning

Semantic versioning (`vMAJOR.MINOR.PATCH`). Changes are recorded in `CHANGELOG.md`.