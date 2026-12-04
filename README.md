# Paroles

Learn French (or any language) from the songs you play. Paroles shows the lyrics of the current song in the Spotify desktop app, in time with the music, with an English translation under each line.

<img src="docs/screenshot.png" width="400" alt="Paroles showing French lyrics with English under each line">

- The English stays hidden until you point at a line, so you can try to understand it first. The eye button keeps it visible.
- Click a line to play the song from there.
- Songs you have played before load from your computer.

No Spotify login or API key is needed.

## Install

Paroles runs on Linux with the Spotify desktop app. Download a file from the [latest release](https://github.com/elkhaligy/paroles/releases/latest).

**Ubuntu 25.04 or newer, Debian 13 or newer:** download the `.deb`, then run this in the download folder:

```bash
sudo apt install ./paroles_*_all.deb
```

**Other distributions:** set up [Flatpak and Flathub](https://flathub.org/setup), download the `.flatpak`, then run:

```bash
flatpak install ./paroles-*.flatpak
```

**From source:** you need Python 3.11, PyGObject, GTK 4.16 and libadwaita 1.6, or newer versions of them.

```bash
git clone https://github.com/elkhaligy/paroles
cd paroles
make install PREFIX="$HOME/.local"
```

Run `make uninstall PREFIX="$HOME/.local"` to remove it.

## Good to know

- Lyrics come from [LRCLIB](https://lrclib.net), a free library that doesn't have every song. Some songs there have no timing, so they show but don't follow the music.
- Translations come from a free Google Translate address that is unofficial. Google may limit or change it, and slang is often translated too literally.
- Song details are sent to LRCLIB and lyrics to Google. Nothing from your Spotify account is sent.
- Paroles is not affiliated with Spotify, LRCLIB or Google.

## Development

```bash
make run    # start from this folder
make test   # run the tests
make deb    # build dist/paroles_VERSION_all.deb
```

| Folder | Holds | May import |
| --- | --- | --- |
| `paroles/core` | Song matching and the loading steps. No GTK, network or disk access. | nothing else |
| `paroles/services` | Spotify, LRCLIB, Google Translate and the saved songs | `core` |
| `paroles/ui` | The window and the lyrics view | `core` |
| `paroles/app.py` | Puts the pieces together | everything |

`tests/test_layers.py` enforces these rules. To use another translator or lyrics source, write a class with the same method as the one in `services` and swap it in `app.py`.

To release, update the version in `paroles/__init__.py` and the release list in the metainfo file, then push a matching tag such as `v1.0.1`. GitHub builds the packages and publishes them.

## License

[MIT](LICENSE)
