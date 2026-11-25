# Undertone: Project Context

Reference for every chat in this project. It summarizes what has been decided so far (as of 2026-11-24). Details and working notes live in the Notion workspace (links at the bottom).

## Working style for this project

- The user wants to **understand** the project and build it himself. Explain and plan; don't take over the work unless asked.
- Be honest and critical. Push back when something is off.
- Before creating or changing anything big (Notion pages, docs), **plan first, explain the plan, and wait for approval**.
- Notion content is **English only**. Chat can be in English or Hebrew (when writing Hebrew, use natural phrasing).

## The idea

A music player that **studies the user, not the songs**. It plays from the user's own Apple Music library (and later the full catalog) and learns, in real time, the pattern behind what he keeps, skips, searches and replays. That pattern *represents* his current mood, and it's used to choose what plays next.

- Different from a playlist (fixed in advance) and from shuffle (ignores the user).
- Different from existing mood apps (Attune, MeloTune), which ask the user to *state* a mood. Undertone infers it from behavior.
- Origin: while driving on shuffle, the user skips songs until one fits his mood. Not car-only, though: context (car, headphones, time) is just another input.

## Core concepts

- **Personal taste space:** songs are close because *the user* plays, keeps or searches them together, not because they sound alike. Searching several songs means "these belong together now," even with no obvious musical link.
- **Signals:** search then play (strongest), manual pick, full listen, replay or going back, skip timing *and* skip sequences, context (time, day, audio output).
- **Two layers of memory:** session state (fast, short-term) + long-term model (across months).
- **Nothing is permanent:** no bans. Long-term memory is soft, fades, and recovers. The user removes songs himself if he wants.
- **Skip reasons are disentangled through repetition across contexts**, not from a single skip (song-level vs. session-level vs. noise).
- **Guest mode (passengers):** separate *control* from *learning*. "Adapt but don't remember": the session follows guests' picks, but nothing is written to the long-term model. Manual "Just me / With others" toggle (prompt when CarPlay connects). Past sessions can be relabeled ("that wasn't me") because training reads from a raw event log. Auto-detection only as a suggestion. Possible "with friends" context, kept separate.
- **Discover:** the end goal includes suggesting songs *not* in the library. Plan: a "Discover" button or dial (off / a little / a lot). Build v1 library-first, but design the architecture as **candidate generation → ranking** from day one. Candidates come from Apple Music API sources (personal recommendations, artist top songs, related artists/albums, genres, charts, search). Ranking an unknown song (cold start): learn a function from audio features + metadata → position in the personal taste space on known songs, then apply it to unknown songs. Exploration rate as a bandit problem. Don't use Apple's own radio stations, because Apple would choose the songs.

## Key decisions

| Decision | Reason |
|---|---|
| Apple Music, not Spotify | Spotify removed Audio Features / Analysis / Recommendations for new apps (Nov 2024). Since Feb 2026, Dev Mode requires Premium and is capped at 5 users. No audio access. |
| iOS first, no Android in v1 | MusicKit on iOS lets the app own playback. |
| **Undertone is the player** (MusicKit `ApplicationMusicPlayer`), not a remote for the Music app (`SystemMusicPlayer`) | Owning playback = own queue, real-time reaction to skips, background execution, sees every action. A remote can be suspended by iOS and is blind to actions in Apple Music. |
| All search and picking happen inside Undertone | Actions in the Apple Music app are invisible and take over playback. |
| Library-first, discovery is the end goal | The personal taste space must exist before unknown songs can be placed in it. |
| Learn from a raw event log | Allows relabeling sessions afterwards. |
| Name: **Undertone** | Easy to pronounce in Hebrew. Several App Store apps share the name (none for music). Before any commercial release, check the "Undrtone" music app/trademark. "Nuance" rejected (an Apple Music playlist app exists, and the trademark is owned by Nuance/Microsoft). Untested backups: Mojo, Groove. |

## Platform facts

- The user needs a **paid Apple Music subscription** (non-subscribers get only 30-second previews). Apple pays artists, so no licensing work for the developer.
- Undertone can play the **full Apple Music catalog**, not just the library.
- Sound quality: Apple's playback engine runs inside the app and honors the user's quality settings (Settings > Music). The app can't force or detect Lossless. Dolby Atmos via MusicKit was reported limited to stereo on Mac multichannel; test this.
- Opening the Apple Music app does not show what Undertone is playing. Pressing play there interrupts Undertone. Lock screen, Control Center and CarPlay Now Playing show Undertone.
- The library is shared (Sync Library must be on). Whether third-party plays count toward Apple Music history is unknown.
- Probably stays in the Apple Music app: subscription management, offline downloads, lyrics, editorial content. To verify.
- As far as known, MusicKit playback does **not** work in the iOS Simulator, so real playback testing needs a physical iPhone.

## Modeling plan

**Data:** Apple privacy export (privacy.apple.com → Apple Media Services → "Apple Music Play Activity.csv") with timestamps, play duration and End Reason (skip info). Most of it comes from shuffle, so exposure was close to random, which makes skip/keep labels close to a randomized experiment.

**Processing:** label each play (kept / instant skip / late skip; thresholds from the data) → sessions (cut on gaps of ~30 min) → session × song matrix.

**Model ladder** (climb a step only if it beats the previous one on held-out *future* data):
1. Baselines: random, popularity, same-artist.
2. Linear latent models: NMF / topic model (mood signatures H, session mixtures W) and item2vec. Real-time: estimate the mood mixture from the first events of a session.
3. Nonlinear scorer: embeddings + features (skip streak, context) → small neural network or gradient-boosted trees.
4. Sequence model (GRU / small transformer).

Analogy to the user's cfChIP deconvolution project (sample = θD + (1−θ)H): session behavior ≈ mixture of baseline taste + mood. The user pushed back that linearity can't be assumed for human behavior. Agreed: the linear mixture is a *first hypothesis / baseline*, not a claim. Linearity sits in the latent space with a nonlinear link, and the output is a probability P(keep | history, context), not a deterministic function. Residual analysis reveals which nonlinearities to add.

**Testing:** split by time (never random). Next-song hit rate@10 / MRR. Skip-prediction AUC on shuffled test plays. Synthetic recovery checks *code correctness only* (it's circular about the assumption). Read the components by eye. The final metric is the in-app skip rate vs. plain shuffle.

**Data sources:** taste space = the user's data only. Behavior-reading patterns may be shared, so friends' data helps there (global model + per-user personalization). First use of friends' data (2–4 exports) = **validation** that the method generalizes. Privacy: friends request their own exports, identifying columns (IP, device IDs) are removed on receipt, files stay local and out of Git.

## Development setup

- **Mac:** MacBook Pro, M4 Pro, 48 GB RAM. Train locally with PyTorch (MPS); no cloud needed.
- **Phones:** iPhone 17 Pro (main / daily use). An old iPhone can be the development device (needs iOS ≥ minimum, Developer Mode, Apple Music sign-in). Individual Apple Music plans likely allow streaming on only one device at a time.
- **Minimum target:** iOS 17 (about iPhone XS / XR and newer). To confirm.
- **Editor preference:** the user prefers **VS Code** over Xcode.
  - Python / modeling: VS Code + Jupyter (pandas, scikit-learn, gensim, PyTorch, matplotlib, librosa/Essentia, coremltools).
  - Swift: VS Code with the Swift extension + a build/run extension (e.g. SweetPad), optionally XcodeGen. Xcode must still be installed. Open it for signing/capabilities, first device run, hard debugging/Instruments, and SwiftUI preview canvas when designing UI.
  - Swift is a large part of the project (Phases 2–3), not just "the end."
- Suggested repo layout: `data/` (gitignored), `notebooks/`, `src/undertone/`, `ios/`.

## Roadmap phases

- **0. Setup & data:** request the export (first), Developer Program (~$99/yr), Git, Python env, song-metadata research.
- **1. Prove the idea:** clean the CSV, sessions, NMF / item2vec, check neighbors by eye (go/no-go), offline evaluation, audio embeddings, friends' exports for validation.
- **2. Basic player:** MusicKit playback, in-app search/library, event logging, dynamic queue with shuffle fallback, controls (lock screen / CarPlay / steering wheel).
- **3. Real-time model:** session state, bridging searched songs, long-term soft memory, guest modes + relabeling, skip rate vs. shuffle.
- **4. Polish & later:** Core ML on-device, sequence model / bandit, Discover, shared passenger sessions, trademark check.

## Notion workspace

Separate top-level page, pinned in Favorites. The old Project Planner only holds a single link to it (no sub-pages there).

- Hub: https://app.notion.com/p/42265393adf481e88e07f8c05860c78c
- Ideas Scratchbook: https://app.notion.com/p/42265393adf48166a5a2ea0862317f4b
- Research Questions: https://app.notion.com/p/42265393adf4811fb2f1cb7e810f4a6b
- Technical Requirements (FR = functional, NFR = non-functional requirement IDs): https://app.notion.com/p/42265393adf481cc8bd2fd5b2fb34d99
- Tools & Platforms: https://app.notion.com/p/42265393adf481358735f7da62a7b800
- Roadmap & Tasks database (Board + By phase views): https://app.notion.com/p/42265393adf481dbb631c4f47e5c6a29

## Pending

Not yet added to Notion, offered and awaiting the user's go-ahead:
- Change "Library-only for v1" → "Library-first, discovery is the end goal."
- Candidates → ranking architecture, cold-start mapping, Discover dial → Scratchbook.
- Research questions: Apple Music API recommendation/relationship endpoints, stations, Lossless/Atmos behavior, whether third-party plays count in history, Music app deleted, offline/lyrics/playlist abilities.
- Platform facts (subscription required, Undertone as the main listening app).
- A "Modeling Plan" page (offered earlier).
