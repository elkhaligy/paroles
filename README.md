# Paroles

Learn French (or any language) from the songs you play. Paroles shows the lyrics of the current song in the Spotify desktop app, in time with the music, with an English translation under each line.

<img src="docs/screenshot.png" width="400" alt="Paroles showing French lyrics with English under each line">

- The English stays hidden until you point at a line, so you can try to understand it first. The eye button keeps it visible.
- Click a line to play the song from there.
- The background takes its colours from the album cover.
- Songs you have played before load from your computer.

No Spotify login or API key is needed.

## Install

Paroles runs on Linux with the Spotify desktop app. There is no release yet, so install it from source. You need Git, Make, Python 3.11, PyGObject, GTK 4.16 and libadwaita 1.6, or newer versions of them.

```bash
git clone https://github.com/elkhaligy/paroles
cd paroles
```

**Ubuntu 25.04 or newer, Debian 13 or newer:** build a package, which also installs what Paroles needs:

```bash
make deb
sudo apt install ./dist/paroles_*_all.deb
```

**Other distributions:**

```bash
make install PREFIX="$HOME/.local"
```

Run `make uninstall PREFIX="$HOME/.local"` to remove it.

## Good to know

- Lyrics come from [LRCLIB](https://lrclib.net), a free library that doesn't have every song. Some songs there have no timing, so they show but don't follow the music.
- Translations come from a free Google Translate address that is unofficial. Google may limit or change it, and slang is often translated too literally.
- Song details are sent to LRCLIB and lyrics to Google. Album covers are downloaded from Spotify. Nothing from your Spotify account is sent.
- Paroles is not affiliated with Spotify, LRCLIB or Google.

## Development

```bash
make run    # start from this folder
make test   # run the tests
make deb    # build dist/paroles_VERSION_all.deb
```

Dependencies point inward, and `tests/test_layers.py` enforces it:

| Folder | Its one responsibility | May import, besides its own files |
| --- | --- | --- |
| `paroles/domain` | What a song and its lyrics are, and which lyrics belong to a song | nothing |
| `paroles/application` | The steps the app takes, and the interfaces it needs | `domain` |
| `paroles/blocs` | Turns events into the state of the screen ([BLoC pattern](https://bloclibrary.dev/architecture/)) | `application`, `domain` |
| `paroles/services` | Spotify, LRCLIB, Google Translate, album covers and the saved songs | `application`, `domain` |
| `paroles/user_interface` | The window and its components | `blocs`, `domain` |
| `paroles/main.py` | Chooses the services, creates the blocs and connects everything | everything |

To use another translator, lyrics library or player, write a class with the methods listed in `paroles/application/ports.py` and swap it in `paroles/main.py`.

To release, update the version in `paroles/__init__.py` and the release list in the metainfo file, then push a matching tag such as `v1.0.1`. GitHub builds the packages and publishes them.

## License

[MIT](LICENSE)
