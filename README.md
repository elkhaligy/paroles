<div align="center">

<img src="data/io.github.elkhaligy.Paroles.svg" width="96" alt="">

# Paroles

**Learn a language from the songs you love.**

Paroles shows the lyrics of the song playing in Spotify, in time with the music, with an English translation under each line.

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Platform: Linux](https://img.shields.io/badge/platform-Linux-lightgrey.svg)
![GTK 4 and libadwaita](https://img.shields.io/badge/GTK%204-libadwaita-4a86cf.svg)

[Website](https://elkhaligy.github.io/paroles/) · [Install](#install) · [Use](#use) · [Questions](#questions) · [Privacy](#privacy) · [Development](#development)

<img src="docs/screenshot.png" width="720" alt="Paroles showing French lyrics with English under each line, in front of the album cover">

</div>

## Features

- **Follows the music.** The current line grows, and the page scrolls along with the song.
- **Lets you guess first.** The English stays hidden until you point at a line, or you can keep it always visible.
- **Replays any line.** Click a line to hear it again.
- **Takes its look from the song.** The album cover sits behind the lyrics, in a gradient of its own colours.
- **Remembers your songs.** Lyrics and translations you have seen before load from your computer.
- **Needs no account.** There is no login and no API key.

It was made for learning French, but it translates lyrics from any language Google Translate can detect.

## Install

You need Linux and the [Spotify desktop app](https://www.spotify.com/download/linux/). Paroles doesn't work with the Spotify website.

### Download

[The latest release](https://github.com/elkhaligy/paroles/releases/latest) has a file for each way of installing. Download the one for your system, then run the command beside it in the folder you downloaded to.

| Your system | File | Install |
| --- | --- | --- |
| Debian 13, Ubuntu 25.04, or newer | `paroles_*_all.deb` | `sudo apt install ./paroles_*_all.deb` |
| Any distribution with Flatpak | `paroles-*.flatpak` | `flatpak install --user ./paroles-*.flatpak` |

To remove Paroles, run `sudo apt remove paroles`, or `flatpak uninstall io.github.elkhaligy.Paroles`.

### From source

Building it takes one or two commands. First get the code. You need Git and Make for this.

```bash
git clone https://github.com/elkhaligy/paroles.git
cd paroles
```

#### Debian 13, Ubuntu 25.04, or newer

This builds a package and installs it together with everything it needs:

```bash
make deb
sudo apt install ./dist/paroles_*_all.deb
```

To remove it, run `sudo apt remove paroles`.

#### Other distributions

Install these with your package manager first:

| Needed | Version |
| --- | --- |
| Python | 3.11 or newer |
| PyGObject | any recent version |
| GTK | 4.16 or newer |
| libadwaita | 1.6 or newer |

Then install Paroles for your user:

```bash
make install PREFIX="$HOME/.local"
```

To remove it, run `make uninstall PREFIX="$HOME/.local"` in the same folder.

### Update

Download the new release and install it the same way. If you built it from source, run `git pull` in the `paroles` folder, then repeat the install commands.

## Use

1. Open Spotify and play a song.
2. Open **Paroles** from your app menu.

| To | Do this |
| --- | --- |
| See the English for one line | Point at the line |
| Always show the English | Press the eye button |
| Hear a line again | Click it |
| Pause or resume | Press the button beside the eye |
| Read ahead | Scroll. Paroles follows the song again after a few seconds. |

The thin line around the window shows how far the song is.

## Questions

<details>
<summary><b>It says "No lyrics for this song"</b></summary>

Lyrics come from [LRCLIB](https://lrclib.net), a free library filled by its users, and it doesn't have every song. You can add missing lyrics there.

</details>

<details>
<summary><b>The lyrics don't follow the music</b></summary>

Some songs on LRCLIB have lyrics without timing. Paroles still shows and translates them, and tells you at the top of the window.

</details>

<details>
<summary><b>The translation is missing or sounds wrong</b></summary>

Paroles uses a free, unofficial Google Translate address. Google can limit it, so if a translation fails, press "Try again" a little later. It translates slang and wordplay too literally, so treat the English as a hint.

</details>

<details>
<summary><b>It says "Spotify is closed", but Spotify is open</b></summary>

Paroles only sees the Spotify desktop app on the same computer. It doesn't see Spotify in a browser.

</details>

<details>
<summary><b>Can it translate into another language?</b></summary>

There is no setting for it yet. You can change `TARGET_LANGUAGE` in [`paroles/main.py`](paroles/main.py) before you install, for example to `"de"` for German. Songs you have already opened keep their old translation until you delete `~/.cache/paroles`.

</details>

## Privacy

Paroles has no accounts, no tracking and no server of its own. It connects to three services:

| Service | What it receives | Why |
| --- | --- | --- |
| LRCLIB | The song's title, artist, album and length | To find the lyrics |
| Google Translate | The text of the lyrics | To translate them |
| Spotify's image server | A request for the album cover | To show the cover |

Lyrics, translations and covers are saved in `~/.cache/paroles`. You can delete that folder at any time.

## Development

Paroles is written in Python with GTK 4 and libadwaita, and uses no other libraries.

```bash
make run    # start it from this folder
make test   # run the tests
make deb    # build the Debian package into dist/
```

The code is split into layers, and each one only knows the layers further in. `tests/test_layers.py` checks this.

| Folder | What it does |
| --- | --- |
| `paroles/domain` | Defines songs, lyrics and colours, and decides which lyrics belong to a song |
| `paroles/services` | Holds the steps the app takes, and the interfaces it needs |
| `paroles/blocs` | Turns events into the state of the screen ([BLoC pattern](https://bloclibrary.dev/architecture/)) |
| `paroles/repositories` | Talks to Spotify, LRCLIB, Google Translate and the disk |
| `paroles/user_interface` | Shows the window and reports what you click |
| `paroles/main.py` | Creates everything and connects it |

To use another translator, lyrics library or music player, write a class with the methods listed in [`paroles/services/ports.py`](paroles/services/ports.py), and swap it in `paroles/main.py`. All the rules for the code are in [`CLAUDE.md`](CLAUDE.md).

### Contribute

Found a problem or have an idea? [Open an issue](https://github.com/elkhaligy/paroles/issues). For a problem, include the song, your distribution and what you saw. Before you send a pull request, run `make test` and add a test for new logic.

## Thanks

- [LRCLIB](https://lrclib.net) and the people who add lyrics to it
- [GTK](https://gtk.org), [libadwaita](https://gnome.pages.gitlab.gnome.org/libadwaita/) and [PyGObject](https://pygobject.gnome.org)

Paroles is not affiliated with Spotify, LRCLIB or Google. Lyrics and album covers belong to their owners.

## License

[MIT](LICENSE)
