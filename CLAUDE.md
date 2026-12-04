# Paroles

A Linux desktop app (Python, GTK 4, libadwaita) that shows synced Spotify lyrics with English under each line, for people learning a language from songs.

## Commands

- `make run`: start from this folder
- `make test`: run all tests. Run it before every commit.
- `make deb`: build the Debian package into `dist/`
- `make install PREFIX="$HOME/.local"`: update the copy in the app menu. Run `make uninstall` with the same prefix before renaming or removing files.

## Architecture

Dependencies point inward: `user_interface` → `blocs` → `services` → `domain`. `repositories` sits at the edge too, and fulfils the interfaces in `services`. `tests/test_layers.py` checks the imports; if it fails, fix the code, don't loosen the test.

| Layer | Its one responsibility | May import, besides its own files |
| --- | --- | --- |
| `domain` | What a song and its lyrics are, and which lyrics belong to a song | nothing |
| `services` | The steps the app takes, and the interfaces it needs (`ports.py`) | `domain` |
| `blocs` | Turns events into the state of the screen | `services`, `domain` |
| `repositories` | One class per outside provider, local or an api, each fulfilling an interface from `ports.py` | `services`, `domain` |
| `user_interface` | What the user sees and clicks, and all user-facing text | `blocs`, `domain` |
| `main.py` | Chooses the repositories, creates the blocs and connects everything | everything |

- `domain`, `services` and `blocs` never use GTK, the network, the disk, threads or the clock. They receive what they need.
- A bloc uses services. Services use repositories. A repository is local or an api, and only `services` and `main.py` import one.
- Names and formats from an outside service (LRCLIB fields, Spotify ids, LRC text) stay in its file in `repositories`. Convert them to `domain` types there.
- Repositories turn their failures into `ServiceUnavailable`. Storage is the exception: it never fails, it only has nothing stored.
- Work that can block runs in the background. Widgets change only on the main thread.
- Results for a song that is no longer playing must be dropped.

## Blocs

A component sends events to its bloc, and the bloc sends back states.

- Each bloc has its own folder with three files, such as `blocs/lyrics/`: `lyrics_events.py`, `lyrics_state.py` and `lyrics_bloc.py`. Only the shared base class, `bloc.py`, sits directly in `blocs/`.
- Events say what happened, in the past tense: `LineSelected`, `TrackChanged`. Each carries the data needed to handle it.
- A state is complete: it describes everything its component shows, without needing an earlier state.
- All events are handled in the bloc's `_handle_event`. Changes from the player and the loader arrive as events too.
- Blocs don't know each other. They listen to the same `PlaybackService`.
- `main.py` creates each bloc and gives it only to the component that owns it.
- Blocs run on the main thread only.

## Components

| Type | Gets its data from | Reports to | Now |
| --- | --- | --- | --- |
| 1. Has a bloc and feeds its children | its bloc | its bloc, with events | `LyricsPage`, `PlaybackFrame` |
| 2. Only takes input from its parent | its parent | its parent, with callbacks | `LyricsView`, `LyricLineButton`, `FadingEdges`, `MessagePage`, `NoticeBanner`, `GradientBackground`, `CoverBackdrop`, `SongHeader`, `ProgressBorder`, `TranslationSwitch` |
| 3. A child with its own bloc | its bloc, never its parent | its bloc, with events | none yet |

`MainWindow` is layout only: it arranges components and has no bloc. It puts the lyrics page inside `PlaybackFrame`, which draws the gradient and the cover behind it, the title bar above it and the progress line around the window.

The folder shows the type. `user_interface` is grouped by feature, with the same names as `blocs`:

```text
user_interface/
├── main_window.py, translation_switch.py, style.css
├── lyrics/
│   ├── lyrics_page.py      has a bloc, from blocs/lyrics
│   └── components/         type 2 components and their helpers
└── playback/
    ├── playback_frame.py   has a bloc, from blocs/playback
    └── components/         type 2 components and their helpers
```

- A component lives with its parent. Directly in a feature folder, it has that feature's bloc. In `components/`, it has none.
- Features don't import each other. `MainWindow` connects them.
- Create `user_interface/shared/` only when a second feature needs the same component, and adjust the layer test for it.

- A component has one bloc or none, never two.
- Type 2 components get plain data and callbacks, never a bloc, an event or a whole state.
- Data goes down, callbacks go up. Siblings never talk directly; their parent connects them.
- Type 1 components turn their children's callbacks into events, and give each child only its part of the state.
- Ephemeral state, which only affects how things look, stays in the component: hover, automatic scrolling, whether English is always visible. If it must be remembered or affects anything else, it belongs in a bloc.
- GTK does not rebuild from state. Compare with what is on screen and change only what differs, so the reader keeps their place.

## Single responsibility

- Each class does one job that fits in one sentence without "and". If it needs "and", split it.
- Its input and output are clear from the public method: typed parameters, a typed return value, and a docstring for what can go wrong.
- Pass data as `domain` types, not dictionaries or parallel lists. `domain` types are frozen; make a changed copy instead.

## Names

Readability comes first, for folders, files, classes, methods and variables.

- A file is named after the one class or job it holds: `lyrics_finder.py` holds `LyricsFinder`.
- A service is named after the provider and its role: `LrclibLibrary`, `GoogleTextTranslator`.
- Methods are verbs that say what happens: `find`, `show_lyrics`, `choose_best_lyrics`.
- Booleans read as a question: `is_timed`, `is_playing`. Callbacks start with `on_`, the methods that react to events with `handle_`.
- Put units in names: `duration_seconds`, `SCROLL_DURATION_MS`.
- Write whole words. No abbreviations or single letters, except common ones such as `id` and `url`.
- Name numbers that have a meaning: `MAX_BATCH_CHARACTERS`, not `1500`.

## Code

- Use the standard library, PyGObject, GTK and libadwaita only. Ask before adding a dependency, since each one must also go in the `.deb` and the Flatpak.
- Comments explain why, not what. If a comment explains what, find a better name first.
- Must run on Python 3.11, GTK 4.16 and libadwaita 1.6.

## Tests

- Tests never use the network or the real Spotify. Use fakes, as in `tests/services`.
- New logic outside `user_interface` needs a test, in the matching folder under `tests`. Test a bloc by adding events and checking its state. A bug fix starts with a test that fails.
- Check UI changes in the running app, with a colourful, a white and a black-and-white cover.

## Product rules

- English stays hidden until the user points at a line, unless they turn it on.
- Revealing or loading a translation must not move the French lines under the pointer.
- Every failure shows a plain message, with "Try again" when retrying can help. A failed translation still shows the original lyrics.
- Send only song details to LRCLIB and lyrics to Google, and download covers from the address Spotify gives. No accounts, no tracking.

## Look

- The window is always dark. Colours come from the album cover, but `color_palette.py` fixes how light each one is, so white text stays readable on every cover. The cover itself is darkened by its brightness, in `softened_cover.py`.
- Nothing moves without a reason. A constantly moving background was tried and removed: it redrew the whole window many times a second and was slow without a working graphics driver. For the same reason, prepare costly drawing once per song, not in `do_snapshot`.
- Changing the current line must not move other lines. Lines always take the space of the large text, and CSS draws the others smaller.

## Repository

- The repo is public. Never commit real song lyrics, personal details, keys or local paths. Use invented lyrics in tests. The one exception is `docs/screenshot.png`, which shows a real song by the owner's choice.
- Commit with the GitHub noreply address already set in this repo.
- Do not create a release or push a `v*` tag unless asked: a tag publishes a release automatically.
- The version lives in `paroles/__init__.py`. Add the same version to the metainfo file when releasing.
- `docs/` is the website, served by GitHub Pages from `main`. It loads nothing from other sites. Its demo lyrics are invented. Keep its install commands the same as in `README.md`.
