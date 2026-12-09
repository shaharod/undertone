# Undertone: Phase 1 Plan (Prove the idea)

Written 2026-11-25, updated 2026-12-09 with progress and decisions. See `undertone-project-context.md` for the full project context.

**Goal:** find out, in Python only, whether learning the listener from behavior actually works, before writing any app code. Work happens in notebooks (`notebooks/`, numbered); code that works moves into `src/undertone/`. Paths come from `config.toml` via `undertone.config.PATHS` (notebooks add `../src` to `sys.path` first).

## How to work with the user

He wants to understand the project and own the important parts.

- **Data pipeline** (loading, cleaning, joining, saving tables): Claude may write the code. Put a short markdown cell before each code cell explaining what it does and why. Keep code simple and readable.
- **Decisions** (what counts as a listen, skip thresholds, session gap, what to keep or drop, anything that changes what the data means): show the evidence (plot, counts, examples), propose an option with its reasoning, then **stop until he decides**.
- **Modeling and evaluation** (replay, baselines, models, metrics): don't write it. Explain, give hints, review his code. Small snippets only if he asks.
- **One step at a time.** Ask before moving to the next step. Keep answers short; group related small steps, pause between unrelated ones.
- Brainstorming is welcome: when he asks "why" or wants to discuss, discuss first and don't jump to code.

## Progress so far

- **Phase 0 done:** private GitHub repo, conda env `undertone` (Python 3.12), paths config, Xcode.
- **Step 1 (partly done):** `notebooks/01_library_exploration.ipynb` (merged to `main`; branch deleted, start a new branch for the open checks).
  - Library XML: 1,497 songs. Median song: 14 plays, 30 skips. He listens mostly on shuffle over his whole library and skips a lot.
  - XML counts are lifetime totals since each song's `Date Added`; added per-year rates.
  - Open: he doubted the plays-per-year values; the check (top songs, total plays) wasn't finished.
- **Apple privacy export arrived** (2026-12-02), unzipped and organized (see Data layout).
- **Not done from Step 1:** Notion "Song metadata" research questions; iTunes Search API matching (may be mostly unnecessary, see Findings).
- **Step 2, `02_events` done (2026-12-08):** `data/processed/play_events.parquet`, 257,091 events × 28 columns (audio catalog songs, from 2021-01-01, identifying columns dropped, UTC + local start time). All decisions (D1-D5) are recorded in the notebook's markdown cells. Merged to `main`.
- **Step 2, `03_songs` done (branch `feat/songs`, 2026-12-09):** `data/processed/songs.parquet` (6,023 songs: 1,775 library songs, 327 of them since deleted, + 4,248 never in the library) and `song_catalog_ids.parquet` (6,907 catalog IDs → `song_id`). 93.7% of plays since 2021 link to library songs. Decisions S1-S6 are recorded in the notebook's markdown cells:
  - **S1 song key:** catalog IDs are not stable (Apple re-points a library song to another release: Nothing Else Matters changed ID in 2025, Royals has 6 IDs), so library songs are keyed by the library's own `Track Identifier` (`lib:<id>`), songs never in the library by catalog ID (`cat:<id>`).
  - **S2:** Library Tracks (a Nov 2026 snapshot) gives only static descriptions (artist, title, album, genre, year, duration); its lifetime counts, last-played dates and current IDs are not used (future leakage).
  - **S3:** library items that share a name, a catalog ID (ever) or a Daily Tracks name merge into one song (1,865 items → 1,775 songs).
  - **S4:** music videos and the 15 own uploaded files (no catalog ID) are dropped; Daily Tracks VIDEO rows too.
  - **S5:** deleted songs are kept, with `added_at` / `deleted_at` from Library Activity (removing a song is a signal).
  - **S6:** other editions count for the library song on an exact "artist - title" match (341 catalog IDs); live/acoustic/remix titles stay separate.

## Data layout

```
data/raw/me/
├── Library.xml                 # original library XML export (Step 1)
├── apple_export/               # the full Apple privacy export, untouched (zips + unzipped + guide PDFs in amp-app-stores/)
└── selected/                   # copies of the files Phase 1 uses, one folder each, with Apple's guide PDF
    ├── README.md
    ├── play_activity/          # Apple Music Play Activity.csv  ← core data
    ├── play_history_daily_tracks/
    ├── track_play_history/
    ├── library_tracks/         # Apple Music Library Tracks.json (unzipped)
    ├── library_albums/  library_artists/  library_playlists/  library_activity/
    ├── containers/             # Container Details + Container Origin
    ├── favorites/
    ├── carplay/                # CarPlay and Android Auto History.csv
    ├── play_statistics/  feature_statistics/  top_content/
    └── recent_impressions/  recently_played_containers/  recently_played_tracks/
```

`raw/` is read-only. `config.toml` has paths for `selected/` (`selected_me`) and the subfolders used so far (`play_activity_me`, `library_tracks_me`, `daily_tracks_me`, `library_activity_me`); add others when a notebook needs them. Use the same `selected/` layout for `data/raw/others/<name>/` later.

## Findings about the export

- **Play Activity:** 321,841 rows × 145 columns, 2019 → Nov 2026. Each row is an **event**, not a listen: `PLAY_END` (~223k), `PLAY_START` (~95k), `LYRIC_DISPLAY` (~3.5k). How START and END rows pair up for one listen is not yet verified.
- **End Reason Type:** `TRACK_SKIPPED_FORWARDS` ~148k vs `NATURAL_END_OF_TRACK` ~29k (about 5 skips per finished song). Also manual pause, scrub, skip backwards, manually selected a different item, etc.
- **Shuffle** is on in ~75% of events. Main source (`Feature Name`) is `library / songs`.
- **No artist column** in Play Activity, only `Song Name` and `Album Name`.
- **Identifying columns** to drop: Apple ID number, client IP address, IP city/lat/long/network, device identifier, client/metrics IDs, subscription user ID.
- **Containers** (playlist/album/station a song was played from) are in the same rows but mostly empty (5–23%), because he rarely plays from playlists. `Feature Name` (~82% filled) tells the screen playback started from.
- **No "start reason" column.** Infer it from the previous event's end reason: natural end / skipped forwards → next song picked by shuffle/queue; `MANUALLY_SELECTED_PLAYBACK_OF_A_DIFF_ITEM` → next song was his choice. Confirm with `Feature Name` (search), `Start Position In Milliseconds` (>0 = resumed), `Siri Request`. Only valid when the previous event was just before (same session).
- **Library Tracks JSON** replaces the XML: 1,885 songs (XML had 1,497; includes playlist-only and probably removed songs), with artist, genre, play/skip counts, and `Apple Music Track Identifier` (catalog ID), which can replace most iTunes Search API matching.
- **Play History Daily Tracks:** 162,910 rows, one per song per day (hours, play/skip count, duration, catalog ID, "Artist - Title"). Already aggregated, so no order or exact times. Uses: **bridge** from Play Activity song names to catalog IDs / artists, and a **sanity check** for the listens table.
- **Library Activity** (`library_activity/`, 4,977 transactions 2019-2026; the guide documents almost nothing, meanings inferred): every add, delete and catalog ID re-point per library item, with dates, plus playlist changes and 137 like/favorite changes (unused so far: possible playlist-membership table and timestamped likes later). Library Tracks keeps deleted items (1,885 = 1,496 current + 389 deleted, matching the XML's 1,497).
- **Daily Tracks names differ from Library Tracks names** for a third of library songs (Hebrew vs. English artist names, "(Edit)"), so name matching uses both.
- **CarPlay history:** 336 daily summaries, not per song. Can mark which days were drives.
- **Why shuffle data is valuable:** on shuffle the song was picked at random, so his keep/skip reaction is a clean signal of whether it fit at that moment (close to a natural experiment).
- **The product goal this serves:** he wants library shuffle to react to him: after a skip, pick the next song smartly instead of at random.

**From `02_events` (2026-12-08), for building listens in `04_listens`:**
- **Build listens from `PLAY_END` rows.** `PLAY_START` rows only exist from late 2022, while END rows carry start position, play duration and end reason. One song play can produce several END rows (pause/resume, scrub), which merge into one listen. The median END row lasts 3.4 s (mostly quick skips).
- **`Play Duration Milliseconds` is end − start position, not time listened.** It is negative for backward scrubs (2,073 rows, mostly `SCRUB_END` back to 0 = restarting the song, a replay signal) and slightly longer than the song at natural ends (rounding; cap at song length).
- **`Album Name` is on END rows** (18 missing of 160k) but missing on 94% of START rows, so song + album from END rows can be used to match plays to library songs.

## The data layers (decided 2026-12-08)

Four tables, each built from the one before, saved in `data/processed/` (rebuildable from raw):

| Table | One row = | Built from | File |
|---|---|---|---|
| **Events** | one thing Apple logged | `play_activity/`, cleaned: identifying columns dropped, song events only, sorted by time | `play_events.parquet` |
| **Songs** | one song (library or not) | `library_activity/` (keys, add/delete dates, ID history) + `library_tracks/` (descriptions) + daily tracks (songs outside the library, names) | `songs.parquet` + `song_catalog_ids.parquet` |
| **Listens** | one time a song played: start, start reason, time listened, end reason, label (kept / instant skip / late skip), context (shuffle, source, container) | events grouped per listen, linked to songs | `listens.parquet` |
| **Sessions** | one listening stretch (e.g. a drive) | listens cut at long gaps; `session_id` on listens + a summary table | `sessions.parquet` |

Other `selected/` files are joined only when a specific question needs them (CarPlay for drives, favorites for likes, containers for context).

Planned notebooks: `02_events`, `03_songs`, `04_listens`, `05_sessions`. Each builds and saves one table; the next notebook loads it.

## Step 1: Library exploration (partly done)

- ✅ Explore the library XML (song count, play/skip counts).
- ⬜ Answer the "Song metadata" research questions (Notion Research Questions page).
- ⬜ Match songs to the iTunes Search API, only for what the catalog IDs in Library Tracks don't cover (previews later). Rate-limited (~20 requests/min): run in the background, cache in `data/processed/`.

## Step 2: Understand the history (next)

- `02_events`: load Play Activity (only needed columns), check how START/END pair up, go through End Reason values (guide PDF in `selected/play_activity/`).
- Plot time-before-skip (seconds and fraction of song length), propose kept / instant skip / late skip thresholds. **He decides the thresholds.**
- Drop identifying columns, save `play_events.parquet`.
- ✅ `03_songs`: build the songs table (see Progress so far).
- `04_listens`: group events into listens, add start reason and labels, link to songs (via `song_catalog_ids.parquet`), check against daily tracks counts.

## Step 3: Sessions

- Plot gaps between listens and choose the session gap (start around 30 minutes). **He decides.**
- Build sessions, look at statistics (length, skips per session, time of day).
- Move loading + table-building code into `src/undertone/`.
- **Tag `v0.1.0`: data pipeline works.**

## Step 4: Replay framework + baselines

- Build the **replay simulation first**, before any real model: day by day, past-only predictions, an "overnight" update at the end of each day. It's the testing machine everything runs through.
- Plug in baselines (random, popularity). Their scores are the bar to beat.

## Step 5: First real models

- item2vec and NMF on sessions.
- Look by eye: do nearby songs make sense? Do the components look like real moods?
- Run them through the replay and get the **learning curve** (after 1, 5, 20, 50 drives).

## Step 6: Go / no-go

- **Go:** the model clearly beats the baselines and the learning curve rises quickly. **Tag `v0.2.0`.**
- **No-go:** climb the model ladder (nonlinear models), still in Python.

## Step 7: Later in Phase 1

- Others' exports (`data/raw/others/<name>/selected/`) → leave-one-user-out evaluation.
- Audio features from previews, for songs with little history.

## Outcome

A clear answer to "does this work," a measured cold-start learning curve, and tested code ready to bring into the app in Phase 2.
