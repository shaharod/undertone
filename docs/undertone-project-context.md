# Undertone: Project Context

Reference for every chat in this project. It summarizes what has been decided so far (last updated 2026-12-08). Details and working notes live in the Notion workspace (links at the bottom). The current phase has its own detailed plan: **`docs/phase-1-plan.md`** (progress, decisions, data layout, working rules).

## Working style for this project

- The user wants to **understand** the project and build it himself. Explain and plan; don't take over the work unless asked.
- Be honest and critical. Push back when something is off.
- Before creating or changing anything big (Notion pages, docs), **plan first, explain the plan, and wait for approval**.
- For setup and other procedures, guide **step by step**, one small part at a time, and ask before moving to the next part. Don't jump ahead (e.g. to notebooks) while basics are still being set up.
- Notion content is **English only**. Chat can be in English or Hebrew (when writing Hebrew, use natural phrasing).
- **Terminology:** say **"others"** (other users / other people's data), never "friends". Folder: `data/raw/others/`.
- In Phase 1, the "How to work with the user" section of `docs/phase-1-plan.md` defines what Claude may write (data pipeline), where it must stop for his decision (definitions, thresholds), and what he writes himself (models, evaluation).

## The idea

A music player that **studies the user, not the songs**. It plays from the user's own Apple Music library (and later the full catalog) and learns, in real time, the pattern behind what he keeps, skips, searches and replays. That pattern *represents* his current mood, and it's used to choose what plays next.

- Different from a playlist (fixed in advance) and from shuffle (ignores the user).
- Different from existing mood apps (Attune, MeloTune), which ask the user to *state* a mood. Undertone infers it from behavior.
- Origin: while driving on shuffle, the user skips songs until one fits his mood. Not car-only, though: context (car, headphones, time) is just another input.
- **End goal:** publish. Once downloaded, the app learns in real time what each user likes from their own drives, with **no history export required**.

## Core concepts

- **Personal taste space:** songs are close because *the user* plays, keeps or searches them together, not because they sound alike. Searching several songs means "these belong together now," even with no obvious musical link.
- **Signals:** search then play (strongest), manual pick, full listen, replay or going back, skip timing *and* skip sequences, **seeks / replayed segments**, context (time, day, audio output).
- **Two layers / two speeds:** session state updates instantly (real-time part). The long-term model updates periodically on the phone (e.g. overnight while charging), not after every song.
- **Nothing is permanent:** no bans. Long-term memory is soft, fades, and recovers. The user removes songs himself if he wants.
- **Skip reasons are disentangled through repetition across contexts**, not from a single skip (song-level vs. session-level vs. noise).
- **Guest mode (passengers):** separate *control* from *learning*. "Adapt but don't remember": the session follows guests' picks, but nothing is written to the long-term model. Manual "Just me / With others" toggle (prompt when CarPlay connects). Past sessions can be relabeled ("that wasn't me") because training reads from a raw event log. Auto-detection only as a suggestion. Possible "with others" listening context, kept separate from solo listening.
- **Discover:** the end goal includes suggesting songs *not* in the library. Plan: a "Discover" button or dial (off / a little / a lot). Build v1 library-first, but design the architecture as **candidate generation → ranking** from day one. Candidates come from Apple Music API sources (personal recommendations, artist top songs, related artists/albums, genres, charts, search). Ranking an unknown song (cold start): learn a function from audio features + metadata (+ song knowledge) → position in the personal taste space on known songs, then apply it to unknown songs. Exploration rate as a bandit problem. Don't use Apple's own radio stations, because Apple would choose the songs.
- **Cold start for real users:** every new user starts from zero. Warm start from the library's per-song play count, skip count and last-played date (readable with permission), plus audio features and metadata. The model then learns from their own use.

## Song knowledge layer (added 2026-12-04)

A separate part of the project, as important as the behavior model for the end goal: everything Undertone knows about a song apart from how the user treats it. Behavior says *what* he wants now; song knowledge lets the model act on that with songs he never played and infer *why* something fit. Behavior stays the core, and Phase 1 still proves it first; song knowledge has its own research questions that run in parallel, and its own pipeline in the repo, separate from the behavior pipeline.

- **Separate axes per song**, not one blended vector: **sound** (tempo, energy, heaviness, sound-side mood, instruments; ideally per section), **lyrics** (meaning and mood for the whole song *and* per line/section; stored as embeddings/themes, not lyrics, for licensing), **background** (film/TV use, famous associations, occasions like wedding/breakup, crowd tags), **metadata** (genre, year, artist, language).
- **Why separate:** a song can be right on one axis and wrong on another (the user's example: looking for a wedding closing song, "Lonely Day" fit on sound but not subject), so a song can be an anchor on one axis only. Sound-side mood and lyric-side mood can disagree (happy-sounding breakup songs).
- **Replayed moments:** rewinding to a specific part is a signal about what he's craving now. The app must **never** jump to that part automatically. The replayed part can mean something different from the whole song (in "Lonely Day" the replayed line reads as devotion; the song is about loneliness), so keep both. The segment becomes a fading target in the session state; next songs are matched by containing a similar moment or having that energy as a whole.
- **The model decides the reason itself:** the reason behind a replay is a hidden variable. Start from a probability guess (from the user's past behavior), score songs under all hypotheses, sometimes play songs that tell the hypotheses apart (exploration applied to *why*), update from keeps/skips. Shared part: how to read a replay; personal part: his tendencies.
- **Limit:** the model can only discover reasons it has features for. Section-level audio may be impossible (DRM streams, 30-second previews), which makes the song-feature research important.
- **Optional description search** ("upbeat rock love song, not metal") for when he knows what he wants; feeds the same model.
- **Candidate sources:** Last.fm tags (free API, cheapest first test), Apple editorial playlists as labels, licensed lyrics provider (e.g. Musixmatch) + text embeddings, Wikipedia/Wikidata for famous film themes, Tunefind/WhatSong (no known open API), language-model knowledge as a weak signal. Apple Music itself has no "used in film" field.
- Test in the replay simulation with and without song-knowledge features; keep only what helps.

## Key decisions

| Decision | Reason |
|---|---|
| Apple Music, not Spotify | Spotify removed Audio Features / Analysis / Recommendations for new apps (Nov 2024). Since Feb 2026, Dev Mode requires Premium and is capped at 5 users. No audio access. |
| iOS first, no Android in v1 | MusicKit on iOS lets the app own playback. |
| **Undertone is the player** (MusicKit `ApplicationMusicPlayer`), not a remote for the Music app (`SystemMusicPlayer`) | Owning playback = own queue, real-time reaction to skips, background execution, sees every action. A remote can be suspended by iOS and is blind to actions in Apple Music. |
| All search and picking happen inside Undertone | Actions in the Apple Music app are invisible and take over playback. |
| Library-first, discovery is the end goal | The personal taste space must exist before unknown songs can be placed in it. |
| Learn from a raw event log | Allows relabeling sessions afterwards. |
| **No user history required** | Real users won't request exports from Apple. Exports (the user's and others') are for research, training the shared part, and evaluation only. |
| **Replay simulation is the core Phase 1 method** | Measures how fast the model learns a new user. |
| **Evaluation split by people** (leave-one-user-out), not only by time | The real question is "does it learn a *new* user?" |
| **Phase 1 uses the free iTunes Search API** | Metadata + 30-second previews without a developer account. |
| **Developer account: dad's existing Individual account** | Avoids a second $99/year. See the account plan below. |
| **Paths via a config file, not an installable package** | The user chose `config.toml` + `src/undertone/config.py` with a `sys.path` line in notebooks, instead of `pyproject.toml` / editable install. Don't push the package approach. |
| **Song knowledge is its own layer, on separate axes** (2026-12-04) | Songs can match on one axis and not another; the model can only learn reasons it has features for. |
| **Log seek events from the first event log** (2026-12-04) | Replayed segments are a strong signal, and unlogged data can't be recovered. Never auto-jump to a favorite part. |
| **Four data layers: events → songs → listens → sessions** (2026-12-08) | Turns Apple's raw log into one row per decision (keep/skip), grouped into sessions. Details in `docs/phase-1-plan.md`. |
| Name: **Undertone** | Easy to pronounce in Hebrew. Several App Store apps share the name (none for music). Before any commercial release, check the "Undrtone" music app/trademark. "Nuance" rejected (an Apple Music playlist app exists, and the trademark is owned by Nuance/Microsoft). Untested backups: Mojo, Groove. |

## Platform facts

- The user needs a **paid Apple Music subscription** (non-subscribers get only 30-second previews). Apple pays artists, so no licensing work for the developer.
- Undertone can play the **full Apple Music catalog**, not just the library.
- Sound quality: Apple's playback engine runs inside the app and honors the user's quality settings (Settings > Music). The app can't force or detect Lossless. Dolby Atmos via MusicKit was reported limited to stereo on Mac multichannel; test this.
- Opening the Apple Music app does not show what Undertone is playing. Pressing play there interrupts Undertone. Lock screen, Control Center and CarPlay Now Playing show Undertone.
- The library is shared (Sync Library must be on). Whether third-party plays count toward Apple Music history is unknown.
- Probably stays in the Apple Music app: subscription management, offline downloads, lyrics, editorial content. To verify.
- Apple Music song info has credits (not for all songs), album, genre (Soundtrack/Score exist as genres) and sometimes editorial notes, but **no "used in film/TV" field**. Shazam's "Featured In" lists albums/playlists, not films.
- As far as known, MusicKit playback does **not** work in the iOS Simulator, so real playback testing needs a physical iPhone.
- **Each iOS app has its own private storage, tied to its bundle ID.** A new bundle ID (e.g. after switching developer accounts) is a different app with empty storage, hence the need for event-log export/import.

## Developer account plan

- **Dad's account is Individual** (confirmed 2026-11-25), so no team members are possible. The user will use dad's Apple ID with his permission. His name appears as seller if published, and two-factor codes go to his devices.
- **Phase 1:** no account needed (iTunes Search API is free, no key).
- **Phase 2 onward:** dad's account for MusicKit, device runs and TestFlight. Be careful not to touch his existing app's certificates and settings.
- **Switching later is fine before publishing:** code lives in the user's own Git repo. The account only holds bundle ID, certificates, MusicKit key and TestFlight builds, which are recreated in a new account. Requirements: account details (Team ID, Key ID, `.p8`) in **one gitignored secrets file** (separate from `config.toml`), and an **event-log export/import** feature built early.
- **Decide before others test on TestFlight** whether to stay on dad's account, to avoid migrating their data too. After public release, moving needs Apple's app transfer process.
- The developer account and the Apple Music subscription are separate and don't have to be the same Apple ID.

## Modeling plan

**Data:** Apple privacy export (privacy.apple.com → Apple Media Services), **arrived 2026-12-02**, organized in `data/raw/me/apple_export/` (original) and `data/raw/me/selected/` (the Apple Music files Phase 1 uses). Core file: "Apple Music Play Activity.csv" (321k events, 2019–2026, with play duration, end reason, start/end position, shuffle, source). Library Tracks JSON (in the export) replaces the library XML and includes Apple Music catalog IDs. Most of the history comes from shuffle, so exposure was close to random, which makes skip/keep labels close to a randomized experiment. Findings about the export are in `docs/phase-1-plan.md`. Metadata and previews via the free iTunes Search API (rate-limited, cache results), only where catalog IDs don't cover it.

**Processing:** events → listens labeled kept / instant skip / late skip (thresholds from the data) → sessions (cut on gaps of ~30 min) → session × song matrix. See the data layers in `docs/phase-1-plan.md`.

**Replay simulation (core method):** go through a history in time order as if the app had been running from day one. For each play: predict keep/skip using only the past, reveal the outcome, update the session state. At the end of each day: the "overnight" long-term update. It gives the **cold-start learning curve** (performance after 1, 5, 20, 50 drives, the key product number), tunes the learning itself (update size per event, memory decay, update frequency), and trains the shared part through the same loop. Limits: it only sees reactions to songs that actually played (fair because shuffle was random, but not "what if the model had chosen"), and the export has no in-app searches or guest mode.

**Shared vs. per-user:** the **shared part** ("how to read behavior": what skips, streaks, timing, searches and replays mean) is trained on the user + others and ships inside the app. **Taste spaces are per person**, built on each phone. Keep the shared part small, since there are few people.

**Model ladder** (climb a step only if it beats the previous one on held-out data):
1. Baselines: random, popularity, same-artist.
2. Linear latent models: NMF / topic model (mood signatures H, session mixtures W) and item2vec. Real-time: estimate the mood mixture from the first events of a session.
3. Nonlinear scorer: embeddings + features (skip streak, context) → small neural network or gradient-boosted trees.
4. Sequence model (GRU / small transformer).

Analogy to the user's cfChIP deconvolution project (sample = θD + (1−θ)H): session behavior ≈ mixture of baseline taste + mood. The user pushed back that linearity can't be assumed for human behavior. Agreed: the linear mixture is a *first hypothesis / baseline*, not a claim. Linearity sits in the latent space with a nonlinear link, and the output is a probability P(keep | history, context), not a deterministic function. Residual analysis reveals which nonlinearities to add.

**Testing:** split by time within a person, and **by people** across people: leave-one-user-out (train the shared part on everyone but one person, replay that person from zero, rotate). Metrics: learning curve, next-song hit rate@10 / MRR, skip-prediction AUC on shuffled plays. Synthetic recovery checks *code correctness only*. Read the components by eye. The final metric is the in-app skip rate vs. plain shuffle.

**Others' data:** each person requests and shares their own export, identifying columns (IP, device IDs) are removed on receipt, files stay local in `data/raw/others/<name>/` (same `selected/` layout as `raw/me/`) and out of Git. People with different tastes help most.

## Development setup

- **Mac:** MacBook Pro, M4 Pro, 48 GB RAM. Train locally with PyTorch (MPS); no cloud needed.
- **Phones:** iPhone 17 Pro (main / daily use). An old iPhone can be the development device (needs iOS ≥ minimum, Developer Mode, Apple Music sign-in). Individual Apple Music plans likely allow streaming on only one device at a time.
- **Minimum target:** iOS 17 (about iPhone XS / XR and newer). To confirm.
- **Xcode:** installed.
- **Editor preference:** the user prefers **VS Code** over Xcode.
  - Python / modeling: VS Code + Jupyter.
  - Swift: VS Code with the Swift extension + a build/run extension (e.g. SweetPad), optionally XcodeGen. Xcode must still be installed. Open it for signing/capabilities, first device run, hard debugging/Instruments, and SwiftUI preview canvas when designing UI.
  - Swift is a large part of the project (Phases 2–3), not just "the end."
- **Python environment (done):** conda env `undertone`, Python 3.12, defined in `environment.yml` (committed). Conda for the env + Python version, pip for packages (PyTorch has no official conda packages anymore). Packages: pandas, numpy, pyarrow, scikit-learn, gensim, torch, matplotlib, jupyter, ipykernel, nbstripout. Add new packages to the file first, then `conda env update -f environment.yml --prune`. Audio libraries (librosa/Essentia) and coremltools are added when needed. No `requirements.txt` (would duplicate the list). PyTorch MPS verified.
- **Paths config (done):** `config.toml` at the repo root (`[paths]` section, all paths relative to the root, committed; no secrets in it). `src/undertone/config.py` reads it with the built-in `tomllib`, finds the root from its own file location, and exposes `PATHS` (full `Path` objects). `src/undertone/__init__.py` marks the package. Notebooks start with a `sys.path` line pointing at `../src`, then `from undertone.config import PATHS`. Still to add: paths for `data/raw/me/selected/` and its subfolders.
- **Git (no `gh` CLI):** the user uses plain `git` locally (Apple Git 2.50) and the GitHub website. Remote repo created via the website.

## Repository & conventions

Private GitHub repo `undertone`. First commit on `main` done (2026-11-25).

**Layout**

```
undertone/
├── README.md, CHANGELOG.md, CLAUDE.md, environment.yml, config.toml, .gitignore
├── docs/              # undertone-project-context.md (copy of this doc), phase-1-plan.md, design notes
├── data/              # gitignored except data/README.md
│   ├── raw/me/        # Library.xml, apple_export/ (full export), selected/ (files Phase 1 uses); raw is read-only
│   ├── raw/others/<name>/
│   └── processed/     # rebuildable from raw
├── notebooks/         # exploration, numbered (01_library_exploration, then 02_events, 03_songs, 04_listens, 05_sessions)
├── src/undertone/     # reusable Python code (__init__.py, config.py)
├── models/            # trained models, gitignored
├── results/           # aggregated results (committable); results/private/ gitignored
└── ios/               # Swift app, from Phase 2
```

- `CLAUDE.md` at the repo root (entry point for Claude Code) is short and imports this context via `@docs/undertone-project-context.md` and the current phase plan via `@docs/phase-1-plan.md`. The repo copies in `docs/` must be refreshed from the Claude project copies when they change.
- `.gitignore` covers: `data/*` (except `data/README.md`), `models/`, Python caches, `.DS_Store`, editor files, Xcode user data, secrets (`.env`, `*.p8` for the MusicKit key), `results/private/`.
- **nbstripout** is installed as a Git filter: notebook outputs are stripped from commits but kept locally. Results worth keeping are saved deliberately (metrics log, figures) instead of living in notebook outputs.

**Branches:** `main` always works. Work on branches with prefixes `feat/`, `fix/`, `exp/` (experiments that may be thrown away), `docs/`. Merge into `main`, delete the branch.

**Commits:** Conventional Commits, `type(scope): description`. Types: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`, `exp`. Scopes: `data`, `model`, `eval`, `ios`, `docs`. One logical change per commit.

**Tags & versions:** semantic versioning `vMAJOR.MINOR.PATCH`, annotated tags for **milestones only** (not every change or experiment), each with a `CHANGELOG.md` section. Stay on `0.x` during development. Planned: `v0.1.0` data pipeline (export → sessions), `v0.2.0` first model beats baselines, `v0.3.0` basic player plays and logs on iPhone, `v0.4.0` real-time model in the app, `v1.0.0` first daily-usable version. Record the tag/commit with every reported ML result for reproducibility.

**Room for growth:** new components get their own top-level folder (`android/`, `server/`, `web/`) and commit scope. Inside `src/undertone/`, data loading sits behind one "give me events" interface so the Apple export, the app's event log and others' exports feed the same pipeline. Song knowledge gets its own pipeline, separate from the behavior pipeline. Model files are named after the tag that produced them (e.g. `nmf_v0.2.0.pkl`). Git LFS and GitHub Actions only if needed later.

**Project version** lives in Git tags + CHANGELOG (later also the Xcode project), not in `environment.yml`.

## Roadmap phases

- **0. Setup & data:** ✅ Git repo, ✅ Python env, ✅ developer account question (dad's, Individual), ✅ Apple export requested and received, ✅ library XML exported, ✅ Xcode installed, ✅ paths config. Remaining: song-metadata research.
- **1. Prove the idea** ← **current phase**, plan: `docs/phase-1-plan.md`. Clean the CSV, sessions, metadata + previews via iTunes Search API, NMF / item2vec, check neighbors by eye (go/no-go), **replay simulation + cold-start learning curve**, offline evaluation, audio embeddings, others' exports with **leave-one-user-out**. Song-knowledge research questions can run in parallel.
- **2. Basic player:** secrets file for account details, MusicKit playback, in-app search/library, event logging **including seek events (FR-19)**, **event-log export/import**, dynamic queue with shuffle fallback, controls (lock screen / CarPlay / steering wheel).
- **3. Real-time model:** session state, bridging searched songs, replayed segments as session targets, long-term soft memory (on-device periodic update), warm start from library play/skip counts, guest modes + relabeling, skip rate vs. shuffle. Others test via TestFlight starting from zero (decide account first).
- **4. Polish & later:** Core ML on-device, sequence model / bandit, **song knowledge layer (FR-20)** and inferring the reason behind replays, description search, Discover, shared passenger sessions, trademark check, publish.

## Notion workspace

Separate top-level page, pinned in Favorites. The Project Planner only holds a single link to it (no sub-pages there; the old planner entry was deleted by the user). Note: some Notion pages still say "friends"; the user's preferred term is "others".

- Hub (with decisions log): https://app.notion.com/p/42265393adf481e88e07f8c05860c78c
- Ideas Scratchbook (incl. "Song knowledge layer" and "Replayed moments", 2026-12-04): https://app.notion.com/p/42265393adf48166a5a2ea0862317f4b
- Research Questions (incl. "Song knowledge" section, 2026-12-04): https://app.notion.com/p/42265393adf4811fb2f1cb7e810f4a6b
- Technical Requirements (FR = functional, NFR = non-functional requirement IDs; FR-17 warm start, FR-18 export/import, FR-19 seek events, FR-20 song knowledge layer, NFR-9 no user history required): https://app.notion.com/p/42265393adf481cc8bd2fd5b2fb34d99
- Tools & Platforms: https://app.notion.com/p/42265393adf481358735f7da62a7b800
- Roadmap & Tasks database (Board + By phase views): https://app.notion.com/p/42265393adf481dbb631c4f47e5c6a29

## Pending

Not yet added to Notion, offered and awaiting the user's go-ahead:
- Change "Library-only for v1" → "Library-first, discovery is the end goal" in the Notion decisions log.
- Candidates → ranking architecture, cold-start mapping for unknown songs, Discover dial → Scratchbook.
- Research questions: Apple Music API recommendation/relationship endpoints, stations, Lossless/Atmos behavior, whether third-party plays count in history, Music app deleted, offline/lyrics/playlist abilities.
- Platform facts (subscription required, Undertone as the main listening app).
- A "Modeling Plan" page (offered earlier).
- Replace "friends" with "others" across Notion pages (not yet asked).
- Song knowledge layer and FR-19 not yet in the Notion decisions log or Roadmap & Tasks database.
- Four data layers decision (2026-12-08) not yet in the Notion decisions log.
