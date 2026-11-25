# Undertone

A music player for iOS that plays from Apple Music and learns, in real time,
the pattern behind what I keep, skip, search and replay, to choose what plays next.
"Study me, not the songs."

Full project context (idea, decisions, modeling plan, roadmap):
@docs/undertone-project-context.md

## How to work with me

- I want to understand and build this myself. Explain and guide; don't write
  large amounts of code or make big changes unless I explicitly ask.
- Be honest and critical. Push back when something is wrong or over-complicated.
- Before any significant change (new files, structure changes, dependencies),
  explain the plan and wait for my approval.
- Keep explanations clear. I come from ML and computational biology, so it's
  fine to use math and ML terms.

## Project rules

- Never read, print or commit anything under `data/`. It contains personal
  listening history (mine and friends'). It must stay local and gitignored.
- `data/raw/` is read-only. Never modify original exports.
- Code that works in a notebook moves into `src/undertone/` to be reused.
- Evaluation always splits by time (train on older data, test on newer), never randomly.
- I prefer VS Code. Only suggest Xcode when it's actually needed.

## Layout

- `docs/`: project documents
- `data/`: raw and processed data (gitignored)
- `notebooks/`: exploration, numbered in order
- `src/undertone/`: reusable Python code
- `models/`: trained models (gitignored), later
- `ios/`: the Swift app, from Phase 2