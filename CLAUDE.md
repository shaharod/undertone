# Undertone

A music player for iOS that plays from Apple Music and learns, in real time,
the pattern behind what I keep, skip, search and replay, to choose what plays next.
"Study me, not the songs."

Full project context (idea, decisions, modeling plan, roadmap):
@docs/undertone-project-context.md

## Roadmap

| Phase | Goal | Plan |
|---|---|---|
| 0. Setup & data | Repo, env, config, Apple export | ✅ done (see context doc) |
| 1. Prove the idea | Python only: does learning from behavior work? | @docs/phase-1-plan.md ← **current** |
| 2. Basic player | MusicKit playback, event logging, queue | not written yet |
| 3. Real-time model | Model in the app, session state | not written yet |
| 4. Polish & later | Core ML, song knowledge, publish | not written yet |

Current work: Phase 1, Step 2 (`notebooks/03_songs.ipynb`, branch `feat/songs`). See "Progress so far" in the Phase 1 plan for the open decision.
The "How to work with the user" section in the Phase 1 plan applies to every session.

## How to work with me

- I want to understand and build this myself. Explain and guide; don't write
  large amounts of code or make big changes unless I explicitly ask.
- Be honest and critical. Push back when something is wrong or over-complicated.
- Before any significant change (new files, structure changes, dependencies),
  explain the plan and wait for my approval.
- Keep explanations clear. I come from ML and computational biology, so it's
  fine to use math and ML terms.

## Project rules

- `data/` contains personal listening history (mine and others'). It may be read
  and processed locally, but never committed, pushed, or shared outside this machine.
- `data/raw/` is strictly read-only: read it, never modify, move, rename or delete
  anything in it. All outputs go to `data/processed/` (rebuildable from raw).
- Code that works in a notebook moves into `src/undertone/` to be reused.
- Evaluation never splits randomly. Within a person, split by time (train on older
  data, test on newer). Across people, split by person (leave-one-user-out).
- I prefer VS Code. Only suggest Xcode when it's actually needed.

## Layout

- `docs/`: project documents
- `data/`: raw and processed data (gitignored)
- `notebooks/`: exploration, numbered in order
- `src/undertone/`: reusable Python code
- `models/`: trained models (gitignored), later
- `ios/`: the Swift app, from Phase 2